# Privacy Impact Analysis (PIA), Minimisasi, dan Retensi

> **Tahap:** P6 (Tahap 2).

## 1. Deskripsi Pemrosesan dan Peran (UU No. 27 Tahun 2022)
- **Pengendali data:** Institusi / Fakultas penyelenggara layanan akademik yang menentukan tujuan dan kendali atas pemrosesan data akademik mahasiswa (dalam lingkup simulasi proyek: Tim Kelompok Pengembang Sistem).
- **Prosesor data:** Layanan *pipeline* ETL Python, basis data relasional `secure_academic_lab`, dan layanan REST API FastAPI beserta operator sistem yang memproses data atas perintah pengendali data.
- **Subjek data:** mahasiswa (pada proyek ini: data sintetik)
- **Tujuan pemrosesan & dasar pemrosesan:**
  - **Tujuan:** Validasi dan pengelolaan nilai akademik mahasiswa, pemantauan status kelulusan, evaluasi kebutuhan pendampingan akademik, serta penyajian laporan statistik agregat bagi analis dan pimpinan akademik.
  - **Dasar pemrosesan (Pasal 20 ayat (2) UU PDP):** Pemenuhan kewajiban hukum/penyelenggaraan fungsi pendidikan tinggi serta pelaksanaan tugas dalam rangka kepentingan sah (*legitimate interest*) untuk penjaminan mutu pembelajaran dan evaluasi akademik mahasiswa.

## 2. Uji Minimisasi Atribut dan Penyamaran
| Berkas / Sumber | Klasifikasi Berkas | Atribut Sensitif / Keputusan Minimisasi | Kontrol (View / Masking / Penyembunyian Sel) |
|---|---|---|---|
| `data/raw/akademik_sintetik_raw.csv` | Terbatas | Memuat seluruh atribut mentah termasuk pengenal langsung (`nim`, `nama_mahasiswa`), kuasi-pengenal (`program_studi`, `semester`, `kode_mk`), nilai rinci, dan atribut sensitif (`status_pendampingan`) | Pembatasan akses direktori (*least privilege* hanya untuk operator *pipeline*), verifikasi integritas SHA-256, dan sanitasi sebelum masuk tabel inti |
| `v_nilai_mahasiswa` | Internal/Terbatas | Tidak menyertakan `status_pendampingan` | Pembatasan kolom melalui *database view* (`v_nilai_mahasiswa`), pemberian hak `SELECT` terbatas pada peran analis/aplikasi tanpa akses langsung ke tabel induk, serta penyamaran (*masking*) sebagian karakter identitas jika ditampilkan pada antarmuka umum |
| Laporan agregat (`/ringkasan` & `v_ringkasan_*`) | Internal | Ambang sel kecil (`API_AMBANG_SEL_KECIL`) | Penghapusan atribut pengenal langsung (`nim`, `nama`) melalui agregasi kelompok (`v_ringkasan_kelulusan`, `v_ringkasan_pendampingan`) dan penyembunyian/penyensoran nilai agregat (`disensor: true`) pada sel dengan `jumlah_record < 5` |

## 3. Keputusan Ambang Sel Kecil
- **Ambang yang ditetapkan:** `5` (`API_AMBANG_SEL_KECIL = 5`, prinsip *k-anonymity* minimal $k = 5$ per sel kombinasi `program_studi`, `semester`, dan `kode_mk`)
- **Alasan dan keterbatasan (penyembunyian primer vs sekunder):**
  - **Alasan:** Kombinasi kuasi-pengenal (`program_studi`, `semester`, `kode_mk`) pada kelas dengan populasi sangat kecil (terutama sel dengan `jumlah_record = 1` hingga `4`) memungkinkan pihak internal atau pengamat yang mengetahui profil mahasiswa melakukan *singling out* dan membaca nilai eksak individu dari kolom `rata_nilai`. Baris sel tetap dipertahankan dengan nilai agregat disensor (`disensor: true`) agar struktur laporan tetap utuh tanpa membocorkan data individu.
  - **Keterbatasan:** Penyembunyian primer (*primary suppression*) saja belum sepenuhnya kebal terhadap serangan pengurangan (*differencing attack*) apabila pengguna dapat melakukan kueri berulang dengan berbagai kombinasi parameter penyaring (`?program_studi=`, `?semester=`) atau jika suatu saat laporan menambahkan baris total/subtotal. Oleh karena itu, diperlukan kontrol pelengkap berupa penyembunyian sekunder (*secondary suppression* pada sel pendamping bila hanya satu sel yang disensor dalam satu kelompok) serta pembatasan frekuensi kueri (*rate limiting*) pada API.

## 4. Jadwal Retensi, Penghapusan, dan Backup
| Kategori Data | Masa Retensi | Dihitung Sejak | Tindakan Setelahnya | Perlakuan terhadap Backup | Penanggung Jawab |
|---|---|---|---|---|---|
| Berkas mentah unggahan | 30 hari | Tanggal berkas diterima dan dipromosikan ke *staging*/tabel utama | Penghapusan permanen (*secure delete*) dari direktori `data/raw/` setelah *manifest* SHA-256 dan log audit tercatat | Tidak dicadangkan dalam *backup* operasional harian; salinan arsip hanya disimpan terenkripsi selama masa sengketa nilai semester berjalan lalu dimusnahkan | Operator Pipeline |
| Baris karantina | 14 hari | Tanggal baris data ditolak oleh proses validasi P-01 | Dihapus permanen setelah dilakukan perbaikan data sumber dan unggah ulang yang valid | Dikecualikan dari cadangan jangka panjang; otomatis terhapus saat siklus rotasi *backup* berikutnya | Operator Pipeline & Admin Lab |
| Log aktivitas | 1 tahun (365 hari) | Tanggal pencatatan entri log (`log_aktivitas` / log akses API) | Diarsipkan dalam format baca-saja (*read-only*) dengan tanda tangan hash untuk kebutuhan audit, lalu dimusnahkan setelah melewati masa retensi | Disimpan pada media cadangan terpisah dengan akses terbatas bagi peran Auditor (`r_auditor`) dan dihancurkan secara aman saat masa berlaku habis | Admin Lab & Auditor |
| Nilai akademik & pendampingan | 5 tahun (atau sesuai masa studi aktif + 2 tahun setelah kelulusan) | Tanggal yudisium kelulusan mahasiswa atau berakhirnya status studi | Anonimisasi/agregasi untuk kebutuhan statistik institusi dan penghapusan atribut pengenal langsung serta `status_pendampingan` | Mengikuti siklus pencadangan penuh harian (RPO 24 jam, RTO 2 jam); data terhapus akan ikut tersapu secara bertahap seiring rotasi berkas *dump* lama | Pengendali Data (Admin Akademik & DBA) |