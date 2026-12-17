# LKS SIJA Tingkat Sekolah - Cloud Computing 2026

Repository ini berisi file pendukung soal **Pipeline Laporan Nilai Sekolah**
(AWS Academy Learner Lab, region `us-east-1`).

> Naskah soal dibagikan oleh panitia pada saat lomba. Repository ini hanya berisi dataset dan kode.

## Isi repository

| Berkas | Keterangan | Dipakai pada |
|---|---|---|
| `data/nilai_siswa.csv` | Dataset utama (120 baris, 20 siswa x 6 mata pelajaran) | Modul 1 dan 2 |
| `data/nilai_susulan.csv` | Dataset susulan (30 baris) untuk menguji pipeline otomatis | Modul 3 |
| `lambda/lambda_function.py` | Kode AWS Lambda (Python 3.12) pemroses file nilai | Modul 3 |

## Cara mengambil file

**Lewat browser:** buka file di GitHub, klik tombol **Raw** atau ikon **Download raw file**, lalu simpan.

**Lewat AWS CloudShell:**

```bash
curl -O https://raw.githubusercontent.com/yuniantohermawan/lks-cloud-computing/main/data/nilai_siswa.csv
curl -O https://raw.githubusercontent.com/yuniantohermawan/lks-cloud-computing/main/data/nilai_susulan.csv
curl -O https://raw.githubusercontent.com/yuniantohermawan/lks-cloud-computing/main/lambda/lambda_function.py
```

Alamat Raw kode Lambda (untuk disalin ke editor Lambda):
https://raw.githubusercontent.com/yuniantohermawan/lks-cloud-computing/main/lambda/lambda_function.py

## Format data

Baris pertama adalah header:

```
nis,nama,kelas,mapel,nilai_tugas,nilai_uts,nilai_uas
```

Nilai akhir = 30% nilai_tugas + 30% nilai_uts + 40% nilai_uas. Siswa remedial jika nilai akhir < 75.

## Catatan

Seluruh data bersifat fiktif dan dibuat hanya untuk keperluan lomba.
