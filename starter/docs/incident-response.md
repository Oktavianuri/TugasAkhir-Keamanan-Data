# Prosedur Respons Insiden Kelompok

> **Tahap:** Dibentuk pada P6 (bagian pemberitahuan kebocoran data), ditinjau kembali setelah *tabletop* P12, dan diverifikasi ulang pada P14.

## 1. Klasifikasi Tingkat dan Triase
- **Event / Alert / Insiden:**
  - **Event:** Aktivitas normal yang tercatat di `logs/api.log`, `logs/pipeline.log`, atau `log_aktivitas` (misalnya akses `berhasil` dengan `korelasi_id`).
  - **Alert:** Pola anomali yang memerlukan verifikasi, misalnya lonjakan status `ditolak` (`401`/`403`) dari satu aktor/kunci dalam waktu singkat atau kegagalan gerbang keutuhan SHA-256.
  - **Insiden:** Kejadian terkonfirmasi yang melanggar kerahasiaan, integritas, atau ketersediaan (misalnya kebocoran kunci API, pembacaan data lintas pemilik/BOLA, modifikasi data mentah, atau kegagalan pemulihan basis data).
- **Kriteria triase (keparahan, cakupan, kemendesakan, eskalasi):**
  - **Kritis/Tinggi (eskalasi segera):** Kebocoran kredensial/kunci (`.env`, log), akses tidak sah ke `status_pendampingan` atau tabel dasar `nilai_akademik`, atau perubahan berkas mentah tanpa otorisasi.
  - **Sedang:** Kegagalan validasi masukan API, percobaan BOLA berulang yang sudah tertahan `403`, atau kegagalan muat staging yang ter-rollback bersih.
  - **Rendah:** Kesalahan format permintaan tunggal dari klien tanpa dampak kebocoran data.

## 2. Langkah Penanganan Insiden
1. **Deteksi & Kronologi:** Kumpulkan log `logs/api.log`, `logs/pipeline.log`, dan `log_aktivitas` memakai `korelasi_id` (tanpa menyunting log asli).
2. **Containment (tanpa merusak bukti):** Nonaktifkan/rotasi kunci atau akun terdampak pada `.env` / MySQL (jangan hapus akun atau log agar jejak bukti tetap utuh).
3. **Eradication:** Tutup akar penyebab (misalnya perbaiki otorisasi, *parameterized query*, validasi `Query()`, atau sanitasi log pada `api/pencatatan.py`).
4. **Recovery & Verifikasi:** Pulihkan basis data bila perlu via `starter/cadangan_pulih.py`, verifikasi `CHECKSUM TABLE` / hash manifest SHA-256, dan jalankan uji positif serta negatif (`kumpulkan_bukti_p14.py` & `pytest`).
5. **Komunikasi Kebocoran Data Pribadi:** Pemberitahuan tertulis kepada subjek data dan pihak berwenang paling lambat 3×24 jam sesuai ketentuan UU PDP (memuat data pribadi yang terungkap, kapan dan bagaimana data terungkap, serta upaya penanganan dan pemulihan).

## 3. Lessons Learned dari Tabletop P12
- **Kontrol yang masih kurang dari latihan P12 (ditinjau kembali pada P14):**
  1. **Rotasi kunci API masih manual dan belum ada *rate limiting* otomatis:** Pada simulasi kebocoran kunci API di P12, pencabutan kunci memerlukan penyuntingan `.env` dan restart layanan secara manual, serta belum ada pembatasan laju (*rate limiter*) otomatis untuk menahan percobaan berulang sebelum tim merespons. Kondisi ini dinilai kembali pada P14 (`residual-risk.md` #2): sebagian risiko kebocoran di log sudah diperkecil melalui sanitasi field `objek` (`UJI-13`), namun ketiadaan token berumur pendek & *rate limiting* tetap dicatat sebagai **risiko residual yang diterima sementara** di lingkungan laboratorium.
  2. **Kesiapan bukti korelasi & sanitasi log:** Latihan P12 menegaskan pentingnya `korelasi_id` untuk menelusuri kronologi lintas `logs/api.log` dan `log_aktivitas`, serta memastikan field log tidak membocorkan token mentah (diperbaiki pada `TEMUAN-01` / `UJI-13`).
