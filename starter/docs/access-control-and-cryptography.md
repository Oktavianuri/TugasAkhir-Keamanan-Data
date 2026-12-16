# Access Control and Cryptography

**Proyek:** Secure Academic Data Pipeline (`SSD1033`)  
**Kelompok:** 3  
**Penanggung Jawab Jalur:** Alfico Agra Rashya Valentino (`60124033`)  
**Tahap:** P04–P06, diperbarui pada P07 dan P11

---

## 1. Prinsip Kontrol Akses (*Least Privilege*)

Seluruh akses ke basis data `secure_academic_lab` mengikuti prinsip hak minimum (*least privilege*):
- Akun aplikasi (`app_service`), analitik (`analyst`), pipeline (`operator_pipeline`), auditor (`auditor`), dan promotor (`promotor_p11`) **tidak pernah** menggunakan hak administratif (`admin_lab` / `root`).
- Tidak ada akun aplikasi atau analitik yang memiliki akses langsung ke tabel dasar `mahasiswa` maupun kolom sensitif `status_pendampingan`.
- Akses baca aplikasi dibatasi melalui *database view* (`v_nilai_mahasiswa`, `v_ringkasan_kelulusan`, `v_ringkasan_pendampingan`).

### Matriks *Role–Permission*

| Akun / Role | Tugas yang Dilayani | Hak yang Diberikan | Hak yang Dilarang | Perubahan / Catatan Pasca-PIA (P06 & P11) |
|---|---|---|---|---|
| `admin_lab` | Setup skema, *seed*, pengelolaan role/akun, dan pembersihan batch uji | `ALL PRIVILEGES ON secure_academic_lab.*` | Tidak boleh dipakai oleh API maupun pipeline | Hanya dipakai untuk administrasi lab dan pembersihan `staging_nilai` |
| `app_service` (`r_app_service`) | Layanan Starter API (membaca nilai & ringkasan, menulis log) | `SELECT` pada `v_nilai_mahasiswa`, `v_ringkasan_kelulusan`; `INSERT` pada `log_aktivitas` | `SELECT` tabel dasar (`mahasiswa`, `nilai_akademik`), `UPDATE`, `DELETE`, `DROP` | Tidak dapat menjangkau `status_pendampingan`; wajib diberi ulang `GRANT SELECT` pada *view* setelah *restore* ke DB baru |
| `analyst` (`r_analyst`) | Membuat ringkasan dan laporan agregat kelulusan/pendampingan | `SELECT` pada `v_ringkasan_kelulusan`, `v_ringkasan_pendampingan` | Membaca data tingkat *record* (`nilai_akademik`, `mahasiswa`), `INSERT`, `UPDATE`, `DELETE` | Dibatasi aturan penyembunyian sel kecil (`API_AMBANG_SEL_KECIL = 5`); nilai di bawah ambang disensor (`None`) |
| `operator_pipeline` (`r_operator_pipeline`) | Menjalankan pipeline validasi dan memuat data bersih ke *staging* | `INSERT, SELECT` pada `staging_nilai`; `SELECT` pada `mata_kuliah`; `INSERT` pada `log_aktivitas` | Mengakses `mahasiswa`, `nilai_akademik`, atau menghapus data di `staging_nilai` | Kolom yang tidak lolos uji minimisasi (`persentase_kehadiran`) tidak diproses ke laporan akhir |
| `auditor` (`r_auditor`) | Memeriksa kepatuhan sistem dan menelusuri jejak audit | `SELECT` pada `log_aktivitas` | `INSERT`, `UPDATE`, `DELETE`, `DROP`, serta membaca kunci/rahasia | Dapat memantau log aktivitas dan rotasi kunci tanpa bisa mengubah log atau melihat nilai kunci |
| `promotor_p11` | Meninjau dan menyetujui promosi *batch* dari `staging_nilai` ke `nilai_akademik` | `SELECT` pada `staging_nilai`/referensi; `INSERT` terkontrol ke tabel utama | Mengubah data mentah atau mempromosikan *batch* tanpa verifikasi SHA-256 | Dipisahkan dari `operator_pipeline` agar pemuat data tidak bisa sekaligus menyetujui promosi *batch* |

*(Catatan P04: akun latihan `asisten_dosen` juga dibatasi hanya `INSERT` ke `staging_nilai` dan `SELECT` pada `v_ringkasan_kelulusan`, tanpa akses ke tabel identitas.)*

---

## 2. Strategi Kriptografi dan Pengelolaan Kunci

| Yang Dilindungi | Perlu Dibaca Kembali? | Ancaman Utama | Mekanisme | Penyimpanan & Rotasi Kunci | Yang Tetap Tidak Terlindungi |
|---|---|---|---|---|---|
| `kode_mahasiswa` (NIM asli) | Tidak untuk pembuat dasbor; hanya admin sistem jika ada pembaruan prodi | Serangan *brute force* / tebakan NIM berulang jika data bocor | Pseudonimisasi dengan **HMAC-SHA256** (hash berkunci, 16 karakter heksadesimal) | Kunci disimpan terpisah di `starter/secrets/kunci_samaran.txt` (diabaikan `.gitignore`, tidak pernah masuk repositori/kode). Diganti jika diduga bocor | Nilai pengenal samaran tetap muncul di `processed/`; rentan *profiling* jika penyerang memiliki tabel pembanding eksternal |
| Kredensial DB & Kunci API (`DB_PASSWORD`, `PIPELINE_DB_PASSWORD`, `API_KEY_*`) | Ya, oleh program saat runtime | Kebocoran kredensial di kode sumber, repositori, atau log | Disimpan di variabel lingkungan (`.env` lokal), **tidak** di kode atau SQL | `.env` hanya di lokal (masuk `.gitignore`); `.env.example` dan `database/roles.sql` hanya memuat *placeholder* `__GANTI_..._`. Rotasi berkala jika terjadi insiden | Kredensial tetap berisiko jika file `.env` tersalin ke luar atau dibaca oleh proses tidak berwenang di host lokal |
| Berkas data (`raw/`, `processed/`) & *batch* promosi | Verifikasi satu arah | Modifikasi berkas diam-diam (*tampering*) sebelum/sesudah pemrosesan | Pemeriksaan integritas **SHA-256** (`manifest.sha256`, `.sha256`, dan sidik *batch* `promosi_p11.py`) | Nilai hash pembanding disimpan di `data/manifest.sha256` | Hash hanya mendeteksi perubahan; tidak mencegah pihak berwenang mengubah data sebelum hash dihitung ulang |

---

## 3. Catatan Implementasi (P07 & P11)

1. **Pencegahan SQL Injection (P07):**
   - Seluruh nilai masukan pengguna pada query SQL wajib menggunakan *parameterized query* (`%s` dan *tuple*).
   - Nama kolom/tabel dan arah pengurutan (`ASC`/`DESC`) divalidasi menggunakan *allowlist* (daftar yang diizinkan).
2. **Pemulihan Basis Data & Jebakan `DEFINER` (P07 & P11):**
   - Cadangan dibuat menggunakan `mysqldump` (`starter/cadangan_pulih.py`) dengan verifikasi penanda `Dump completed`, jumlah baris, dan *checksum* SHA-256.
   - Saat *restore*, definisi *view* disesuaikan menjadi `DEFINER=CURRENT_USER` agar tidak membutuhkan hak berlebih `SET_ANY_DEFINER`.
   - **Temuan penting P11 (`Recovery Check`):** `mysqldump` hanya mencadangkan skema dan isi tabel/view, **bukan** hak akses akun MySQL. Saat memulihkan ke basis data baru (misalnya `secure_academic_lab_pulih`), wajib menjalankan ulang perintah `GRANT SELECT` pada *view* untuk `app_service` agar API tidak mengembalikan `HTTP 500 (Access Denied)`.
3. **Promosi *Batch* Terkendali (P11):**
   - Alur promosi `P11-DEMO` menggunakan `starter/promosi_p11.py --tinjau` untuk menghitung SHA-256 *batch*, lalu `--setujui` dengan hash yang cocok. Jika isi *batch* berubah atau bertabrakan dengan tabel utama, transaksi dibatalkan (*rollback*).
