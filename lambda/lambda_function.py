"""
LKS SIJA - Cloud Computing
Lambda: lks-sija-processor

Terpicu saat file CSV nilai diunggah ke S3 (prefix raw/).
Langkah kerja:
  1. Membaca file CSV dari S3
  2. Menghitung nilai akhir = 30% tugas + 30% UTS + 40% UAS
  3. Membuat ringkasan (rata-rata per mapel, jumlah remedial)
  4. Menyimpan ringkasan JSON ke S3 (processed/ringkasan/)
  5. Mengirim email ringkasan lewat SNS

Environment variable yang WAJIB diisi peserta:
  SNS_TOPIC_ARN   : ARN topic SNS
  KKM             : nilai batas lulus (contoh: 75)
  OUTPUT_PREFIX   : folder tujuan hasil (contoh: processed/ringkasan/)
"""
import csv
import io
import json
import os
import urllib.parse
from datetime import datetime, timezone

import boto3

s3 = boto3.client("s3")
sns = boto3.client("sns")

KOLOM_WAJIB = ["nis", "nama", "kelas", "mapel", "nilai_tugas", "nilai_uts", "nilai_uas"]


def hitung_nilai_akhir(baris):
    return (
        0.3 * float(baris["nilai_tugas"])
        + 0.3 * float(baris["nilai_uts"])
        + 0.4 * float(baris["nilai_uas"])
    )


def proses_csv(isi_teks, kkm):
    pembaca = csv.DictReader(io.StringIO(isi_teks))
    if pembaca.fieldnames is None or any(k not in pembaca.fieldnames for k in KOLOM_WAJIB):
        raise ValueError("Kolom CSV tidak sesuai. Kolom wajib: " + ", ".join(KOLOM_WAJIB))

    per_mapel = {}
    siswa = set()
    remedial = []
    jumlah_baris = 0

    for baris in pembaca:
        jumlah_baris += 1
        nilai = hitung_nilai_akhir(baris)
        per_mapel.setdefault(baris["mapel"], []).append(nilai)
        siswa.add(baris["nis"])
        if nilai < kkm:
            remedial.append(
                {"nama": baris["nama"], "mapel": baris["mapel"], "nilai_akhir": round(nilai, 2)}
            )

    rata_rata = {m: round(sum(v) / len(v), 2) for m, v in sorted(per_mapel.items())}
    return {
        "jumlah_baris": jumlah_baris,
        "jumlah_siswa": len(siswa),
        "kkm": kkm,
        "rata_rata_per_mapel": rata_rata,
        "jumlah_remedial": len(remedial),
        "daftar_remedial": remedial,
    }


def buat_email(nama_file, ringkasan):
    baris = [
        "Ringkasan nilai untuk file: " + nama_file,
        "Jumlah baris data   : " + str(ringkasan["jumlah_baris"]),
        "Jumlah siswa        : " + str(ringkasan["jumlah_siswa"]),
        "KKM                 : " + str(ringkasan["kkm"]),
        "Jumlah remedial     : " + str(ringkasan["jumlah_remedial"]),
        "",
        "Rata-rata nilai akhir per mata pelajaran:",
    ]
    for mapel, nilai in ringkasan["rata_rata_per_mapel"].items():
        baris.append("  - " + mapel + ": " + str(nilai))
    return "\n".join(baris)


def lambda_handler(event, context):
    topic_arn = os.environ["SNS_TOPIC_ARN"]
    kkm = float(os.environ.get("KKM", "75"))
    prefix_output = os.environ.get("OUTPUT_PREFIX", "processed/ringkasan/")

    hasil = []
    for rec in event["Records"]:
        bucket = rec["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(rec["s3"]["object"]["key"])
        nama_file = key.split("/")[-1]
        try:
            obj = s3.get_object(Bucket=bucket, Key=key)
            isi = obj["Body"].read().decode("utf-8-sig")
            ringkasan = proses_csv(isi, kkm)
            ringkasan["sumber_file"] = key
            ringkasan["waktu_proses"] = datetime.now(timezone.utc).isoformat()

            key_output = prefix_output + nama_file.rsplit(".", 1)[0] + "_ringkasan.json"
            s3.put_object(
                Bucket=bucket,
                Key=key_output,
                Body=json.dumps(ringkasan, indent=2, ensure_ascii=False).encode("utf-8"),
                ContentType="application/json",
            )
            sns.publish(
                TopicArn=topic_arn,
                Subject="[LKS-SIJA] Ringkasan nilai: " + nama_file,
                Message=buat_email(nama_file, ringkasan),
            )
            hasil.append({"file": key, "output": key_output, "status": "OK"})
        except Exception as e:
            sns.publish(
                TopicArn=topic_arn,
                Subject="[LKS-SIJA] GAGAL memproses: " + nama_file,
                Message="Terjadi kesalahan saat memproses " + key + ": " + str(e),
            )
            raise
    return {"statusCode": 200, "body": json.dumps(hasil)}
