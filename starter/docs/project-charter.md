# Project Charter — Secure Academic Data Pipeline

> **Tahap:** P3 (Tahap 1). Perbarui bila ruang lingkup atau pembagian peran berubah.
> Jangan menuliskan kredensial aktif atau data pribadi nyata di berkas ini.

## 1. Tujuan Proyek
- Merancang, membangun, dan menguji keamanan *pipeline* pemrosesan data akademik sintetik secara menyeluruh (*end-to-end*), mulai dari validasi berkas masukan (*staging* & karantina), penerapan kontrol akses berbasis peran (*least privilege*), perlindungan integritas serta kerahasiaan data (kriptografi & privasi sesuai prinsip UU PDP), hingga pencatatan audit dan pengujian kerentanan terintegrasi.

## 2. Ruang Lingkup dan Batas Otorisasi
- **Dalam ruang lingkup:** dataset akademik sintetik (`data/raw/akademik_sintetik_raw.csv`), *pipeline* ETL/promosi data berbasis Python, basis data relasional `secure_academic_lab` (MySQL/MariaDB dengan pemisahan peran akun), starter REST API FastAPI di lingkungan lokal (`localhost`), mekanisme *hashing*/manifest SHA-256, serta pengujian keamanan otomatis dan manual.
- **Di luar ruang lingkup:** sistem akademik produksi kampus, pemrosesan data pribadi mahasiswa nyata, pengujian penetrasi terhadap server atau target pihak ketiga, serta *deployment* ke infrastruktur *cloud* publik.

## 3. Anggota Kelompok dan Peran
| Nama | NIM | Peran Utama | Bagian yang Dikerjakan |
|---|---|---|---|
| Amalia | 60124040 | Arsitek Sistem & Manajemen Risiko | Sampul, Tujuan & Ruang Lingkup Proyek, Arsitektur DFD, Trust Boundary & Risk Register (`project-charter.md`, `data-flow-diagram.md`, `risk-register.md`) |
| *(Isi Nama Anggota 2)* | *(Isi NIM)* | *(Peran Anggota 2)* | *(Bagian Anggota 2 — diisi oleh anggota terkait)* |
| *(Isi Nama Anggota 3)* | *(Isi NIM)* | *(Peran Anggota 3)* | *(Bagian Anggota 3 — diisi oleh anggota terkait)* |

## 4. Definisi Selesai (Definition of Done)
- Seluruh 9 dokumen arsitektur, tata kelola risiko, privasi, respons insiden, dan hasil pengujian di direktori `docs/` terisi lengkap dan konsisten lintas ID (`E-*`, `P-*`, `D-*`, `F-*`, `TB-*`, `T-*`, `R-*`, `UJI-*`).
- Tidak terdapat kredensial aktif, kata sandi *hardcoded*, berkas `.env`, maupun data pribadi nyata di dalam paket arsip pengumpulan.
- Seluruh *pipeline* validasi, promosi data P11, kontrol akses *database*, penyamaran data sensitif, dan rangkaian pengujian keamanan (`pytest` serta pengujian rancangan kelompok) lulus verifikasi dengan bukti terlampir.