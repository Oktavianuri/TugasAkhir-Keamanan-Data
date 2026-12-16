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
| Amalia Putri Setya Aryana | 60124040 | Arsitek Sistem & Manajemen Risiko | Sampul, Tujuan & Ruang Lingkup Proyek, Arsitektur DFD, Trust Boundary & Risk Register (`project-charter.md`, `data-flow-diagram.md`, `risk-register.md`) |
| Sifa Sabrina | 60124023 | Analisis Privasi & Keamanan Pipeline | Analisis Privasi (PIA), Minimisasi Data, Retensi & Integritas Pipeline (`privacy-impact-analysis.md`, `pipeline/`, `data/manifest.sha256`) |
| Daffa Oktavianuri Ramadhan | 60124024 | Pemodelan Ancaman & Keamanan API | Pemodelan Ancaman STRIDE & Hardening Starter FastAPI (`threat-model.md`, `api/`, `.env.example`) |
| Rifa Gusti Pradipta | 60124032 | Pengujian Keamanan & Tata Kelola Risiko Residual | Pengujian Keamanan P14, Remediasi & Risiko Residual (`security-test-results.md`, `residual-risk.md`, `bukti_p14.md`) |
| Alfico Agra Rasya Valentino | 60124033 | Kontrol Akses, Kriptografi & Respons Insiden | Database *Least Privilege*, View, Kriptografi & Respons Insiden (`access-control-and-cryptography.md`, `incident-response.md`, `database/`, `backup/`, `logs_insiden/`) |

## 4. Definisi Selesai (Definition of Done)
- Seluruh 9 dokumen arsitektur, tata kelola risiko, privasi, respons insiden, dan hasil pengujian di direktori `docs/` terisi lengkap dan konsisten lintas ID (`E-*`, `P-*`, `D-*`, `F-*`, `TB-*`, `T-*`, `R-*`, `UJI-*`).
- Tidak terdapat kredensial aktif, kata sandi *hardcoded*, berkas `.env`, maupun data pribadi nyata di dalam paket arsip pengumpulan.
- Seluruh *pipeline* validasi, promosi data P11, kontrol akses *database*, penyamaran data sensitif, dan rangkaian pengujian keamanan (`pytest` serta pengujian rancangan kelompok) lulus verifikasi dengan bukti terlampir.
```[cite: 3, 6]
