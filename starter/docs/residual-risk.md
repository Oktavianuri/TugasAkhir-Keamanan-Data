# Pernyataan Risiko Residual dan Risk Acceptance

> **Tahap:** P14 (Tahap 4), dirujuk pada demonstrasi P15 (Tahap 5).
> Catatan: Risiko residual tidak pernah nol; nyatakan dengan jujur dan eksplisit.

## 1. Daftar Risiko Residual
| No | Risiko Residual | Sumber (Kontrol Tak Sempurna / Di Luar Cakupan / Pelajaran P12) | Mengapa Tidak Dapat Dihapus | Kontrol Pengurang yang Ada | Diterima? (Ya/Tidak) | Pemilik Keputusan |
|---:|---|---|---|---|---|---|
| 1 | Inferensi identitas mahasiswa melalui selisih total laporan agregat (*secondary suppression* belum otomatis pada endpoint `/ringkasan` API maupun *view* SQL) (`T-11`) | Kontrol Tak Sempurna (penekanan primer aktif di `api/main.py` dengan `API_AMBANG_SEL_KECIL=5` dan menyensor 36 sel kecil, namun penekanan sekunder otomatis baru tersedia pada `pipeline/ringkas.py`) | Menghapus seluruh sel atau menyembunyikan total agregat lintas program studi akan menghilangkan kegunaan analitik laporan kelulusan bagi `analyst` dan `dosen_wali_demo` | Ambang sel kecil primer (`jumlah_record < 5`) menahan `jumlah_lulus`, `rata_nilai`, dan `rata_kehadiran`; kolom sensitif `status_pendampingan` dipisahkan dan dikecualikan dari view API (`v_nilai_mahasiswa`, `v_ringkasan_kelulusan`); akses `/ringkasan` diautentikasi dengan `X-API-Key` dan dicatat pada log audit | Ya (Bersyarat) | Kelompok 5 (Rifa Gusti Pradipta — Governance, Audit & Triase) |
| 2 | Kebocoran data pribadi/rahasia melalui pesan pengecualian pustaka pihak ketiga atau log mentah apabila format rahasia tidak cocok pola deteksi (Pelajaran P12) | Kontrol Tak Sempurna & Pelajaran P12 (penyensoran regex `POLA_MIRIP_TOKEN` minimal 32 karakter dan `POLA_KATA_SANDI` dapat melewatkan rahasia berformat pendek atau tidak baku) | Pesan galat dari driver dan pustaka eksternal (`mysql-connector`, FastAPI/Uvicorn) berada di luar kendali penuh aplikasi dan tetap diperlukan untuk investigasi insiden | Penyensoran berlapis di `api/pencatatan.py` dan `pipeline/pencatatan.py` (`_rahasia_diketahui()`, regex kata sandi, regex token >= 32 karakter), pemisahan respons galat generik HTTP 500 dengan `korelasi_id`, serta pembatasan akses `log_aktivitas` (`INSERT`-only untuk aplikasi, `SELECT`-only untuk `auditor`) | Ya | Kelompok 5 (Rifa Gusti Pradipta — Governance, Audit & Triase) |
| 3 | Kehilangan ketersediaan data dan bukti audit apabila terjadi kerusakan penyimpanan lokal karena pencadangan (*backup*) masih dilakukan secara manual tanpa replikasi *off-site* otomatis (`T-08`) | Di Luar Cakupan (lingkungan laboratorium berjalan lokal pada `localhost` tanpa infrastruktur *cloud* atau *off-site backup* otomatis) | Otomatisasi pencadangan lintas server atau cloud berada di luar ruang lingkup praktikum laboratorium lokal sehingga bergantung pada disiplin eksekusi manual (`cadangan_pulih.py` / `mysqldump`) | Skrip pencadangan dan pemulihan lokal (`starter/cadangan_pulih.py`) disertai verifikasi integritas melalui `CHECKSUM TABLE` dan `data/manifest.sha256` (SHA-256) sebelum maupun sesudah pemulihan | Ya | Kelompok 5 (Rifa Gusti Pradipta — Governance, Audit & Triase) |

## 2. Keputusan Risk Acceptance
1. **Risiko Residual #1 — Re-identifikasi Sel Kecil Sekunder pada Laporan Agregat (`T-11`):**
   - **Pernyataan Penerimaan:** Risiko diterima secara bersyarat (*Conditional Risk Acceptance*) untuk lingkup operasional laboratorium `secure_academic_lab`.
   - **Alasan Diterima:** Penekanan primer (`API_AMBANG_SEL_KECIL = 5`) pada endpoint `GET /ringkasan` telah menutup kebocoran langsung pada kelompok beranggotakan kurang dari 5 catatan (menahan 36 sel kecil pada dataset uji), sementara atribut paling sensitif (`status_pendampingan`) tidak pernah diekspos oleh view `v_nilai_mahasiswa` maupun `v_ringkasan_kelulusan`. Penerapan penekanan sekunder otomatis pada API memerlukan restrukturisasi skema respons dan berisiko menurunkan utilitas laporan agregat secara berlebihan.
   - **Batas Waktu Peninjauan Ulang:** Ditinjau kembali pada evaluasi demonstrasi Pertemuan 15 (P15) atau sebelum sistem dikembangkan melampaui dataset sintetik laboratorium.
   - **Pihak yang Menyetujui:** Kelompok 5 — Rifa Gusti Pradipta (Lead Governance, Audit & Triase) bersama seluruh anggota tim (Daffa, Alia, Sifa, Fiko).

2. **Risiko Residual #2 — Keterbatasan Penyensoran Pola Rahasia pada Log Aplikasi & Pipeline (Pelajaran P12):**
   - **Pernyataan Penerimaan:** Risiko diterima (*Risk Acceptance*) dengan pengawasan audit berkala.
   - **Alasan Diterima:** Fungsi `bersihkan()` pada `api/pencatatan.py` dan `pipeline/pencatatan.py` telah menyensor nilai kredensial aktif dari `.env`, pola `password`/`secret`, dan token panjang (>= 32 karakter), serta memisahkan detail galat internal dari respons pengguna (HTTP 500 generik dengan `korelasi_id`). Sisa risiko berupa string pendek tak terduga tidak dapat dihapus sepenuhnya tanpa mengorbankan keterbacaan log diagnostik.
   - **Batas Waktu Peninjauan Ulang:** Ditinjau pada setiap audit mingguan log (`auditor`) dan saat rotasi kredensial/kunci API pada P15.
   - **Pihak yang Menyetujui:** Kelompok 5 — Rifa Gusti Pradipta (Lead Governance, Audit & Triase).

3. **Risiko Residual #3 — Ketiadaan Otomatisasi Backup *Off-Site* pada Lingkungan Lokal (`T-08`):**
   - **Pernyataan Penerimaan:** Risiko diterima (*Risk Acceptance*) sesuai batasan ruang lingkup proyek.
   - **Alasan Diterima:** Sesuai *Project Charter*, deployment cloud dan infrastruktur server terpisah berada di luar ruang lingkup praktikum. Pencadangan berkala menggunakan `cadangan_pulih.py` dan `mysqldump` ke direktori `backup/` serta verifikasi hash SHA-256 (`data/manifest.sha256`) sudah memadai untuk pemulihan di lingkungan laboratorium `localhost`.
   - **Batas Waktu Peninjauan Ulang:** Ditinjau sebelum demonstrasi akhir P15 dan wajib dimitigasi ulang apabila sistem dipindahkan ke lingkungan produksi.
   - **Pihak yang Menyetujui:** Kelompok 5 — Rifa Gusti Pradipta (Lead Governance, Audit & Triase).

## 3. Keterbatasan dan Pengungkapan Penggunaan AI Generatif
- **Keterbatasan Sistem dan Lingkungan Laboratorium:**
  1. Seluruh pemrosesan berjalan pada lingkungan pengembangan lokal (`127.0.0.1` / `localhost`) menggunakan protokol HTTP tanpa terminasi TLS/HTTPS, tanpa *rate limiting* tingkat *reverse proxy*, dan menggunakan dataset sintetik (`akademik_sintetik_raw.csv`, 831 baris mentah / 808 baris bersih) sehingga tidak mencerminkan beban lalu lintas maupun ancaman jaringan produksi nyata.
  2. Autentikasi layanan menggunakan kunci API statis pada header `X-API-Key` yang disimpan di berkas `.env` lokal, belum menggunakan manajemen identitas terpusat (OAuth 2.0 / OIDC) atau *secrets manager* terenkripsi dengan rotasi token otomatis.
  3. Penekanan sel kecil pada endpoint `GET /ringkasan` hanya menerapkan penekanan primer (*primary suppression*) terhadap `jumlah_record < 5`, sedangkan penekanan sekunder otomatis baru diimplementasikan pada tahap peringkasan batch `pipeline/ringkas.py`.
- **Pengungkapan Penggunaan AI Generatif:**
  - Sesuai *Definition of Done*, kelompok menggunakan AI generatif (Google Gemini) sebagai asisten penelaahan dokumen, penyusunan struktur *Risk Acceptance*, dan verifikasi konsistensi silang antarartefak dokumentasi (`docs/`). Seluruh isi teknis, angka bukti pengujian (`UJI-01` s.d. `UJI-15`), konfigurasi kode, serta keputusan penerimaan risiko telah diverifikasi dan divalidasi secara manual oleh anggota kelompok terhadap hasil eksekusi aktual pada repositori `secure-academic-data-pipeline`.
