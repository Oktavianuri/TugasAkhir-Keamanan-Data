# Incident Response Plan & Post-P12 Review
**Proyek:** Secure Academic Data Pipeline (`SSD1033`)  
**Proyek:** Secure Academic Data Pipeline (`SSD1033`) 
**Kelompok:** 3  
**Penanggung Jawab Jalur:**Sifa Sabrina (`60124023`) 

---

## 6. Hasil Pengujian Keamanan UJI-05 sampai UJI-07

Pengujian dilakukan untuk memastikan keamanan proses validasi, konsistensi hasil pipeline, dan integritas berkas masukan pada proyek Secure Academic Data Pipeline.

### UJI-05 — Pengujian Validasi Data

- **Tujuan:** Memastikan data yang masuk diperiksa berdasarkan aturan validasi.
- **Prosedur:** Menjalankan pemeriksaan pipeline terhadap data akademik.
- **Hasil:** Tiga belas aturan validasi berhasil terdeteksi dan diperiksa satu per satu.
- **Status:** LULUS.

### UJI-06 — Pengujian Reproduksibilitas Pipeline

- **Tujuan:** Memastikan proses pipeline menghasilkan keluaran yang konsisten ketika dijalankan kembali.
- **Prosedur:** Menjalankan pipeline sebanyak dua kali dan membandingkan hash hasilnya.
- **Hasil:** Kedua proses menghasilkan SHA-256 yang sama:
  `329eba7e1ec71dfae15aafb369e0033733d43effdbddc6efdbd105148e38e20a`
- **Status:** LULUS.

### UJI-07 — Pengujian Integritas Berkas Masukan

- **Tujuan:** Memastikan berkas masukan yang tidak sesuai dengan manifest tidak dapat diproses.
- **Prosedur:** Menguji berkas yang tidak dikenal dan berkas tercatat yang telah mengalami perubahan.
- **Hasil:** Berkas yang tidak sesuai ditolak oleh pemeriksaan integritas.
- **Status:** LULUS.

### Ringkasan Hasil Pengujian

| Kode Uji | Aspek Pengujian | Hasil |
|---|---|---|
| UJI-05 | Validasi data | LULUS |
| UJI-06 | Reproduksibilitas pipeline | LULUS |
| UJI-07 | Integritas berkas masukan | LULUS |

Pemeriksaan dilakukan menggunakan perintah:

```powershell
python starter\periksa_hasil_p10.py
```

Hasil pemeriksaan menunjukkan bahwa **PIPELINE PERTEMUAN 10 LOLOS PEMERIKSAAN**. Pemeriksaan yang bergantung pada konfigurasi `.env` masih dilewati karena `.env` belum diisi.



**Penanggung Jawab Jalur:** Alfico Agra Rashya Valentino (`60124033`)  
**Tahap:** P06, ditinjau ulang pasca-Tabletop P12

---

## 1. Klasifikasi Kejadian (*Event*, *Alert*, *Insiden*)

| Tingkat | Definisi | Contoh pada Sistem | Tindakan |
|---|---|---|---|
| **Event** | Satu kejadian tunggal yang tercatat di log | 1 kali `baca_nilai` berhasil pada jam kerja, atau 1 kali penolakan kunci API anonim tunggal | Dicatat saja di `api.log` / `pipeline.log` / `log_aktivitas` |
| **Alert** | Pola anomali yang menonjol dalam rentang waktu singkat | Lonjakan 5 kali penolakan (`ditolak`) beruntun dari satu aktor (`dosen_wali_demo`) dalam ~2 menit pada dini hari | Ditinjau oleh manusia (auditor / administrator) |
| **Insiden** | Pelanggaran keamanan atau akses tidak wajar yang terbukti terjadi | Aktor yang sama mengekstrak 12 data nilai mahasiswa berbeda (48 catatan) dan membaca `v_ringkasan_kelulusan` (126 sel) dengan pola otomatis di luar jam kerja | Direspons penuh sesuai prosedur penanganan insiden |

---

## 2. Kriteria Triase

Setiap *alert* atau dugaan insiden dinilai berdasarkan 4 dimensi:
1. **Keparahan (Dampak CIA):** Apakah menyangkut kerahasiaan (kebocoran data nilai/identitas), integritas (perubahan data), atau ketersediaan (layanan mati).
2. **Cakupan:** Jumlah akun, *endpoint*, dan objek data mahasiswa yang terdampak.
3. **Kemendesakan:** Apakah aktivitas mencurigakan masih berlangsung atau sudah berhenti.
4. **Eskalasi:** Penentuan pihak yang wajib dihubungi (Administrator sistem/database, penanggung jawab keamanan, serta dosen/pengelola lab bila menyangkut insiden nyata).

---

## 3. Prosedur Penanganan Inti

1. **Deteksi & Triase:**
   - Gabungkan dan saring log menggunakan `python starter/baca_log.py` (`--ringkas`, `--aktor`, `--hasil ditolak`, `--sejak`/`--sampai`) dengan menautkan kejadian lewat `korelasi_id`.
   - Aturan utama: *bukti lebih dahulu, tuduhan mengikuti* — setiap klaim kronologi harus merujuk baris log; keterbatasan log (misalnya tidak adanya alamat IP) dicatat apa adanya.
2. **Containment (Pembatasan Tanpa Merusak Bukti):**
   - Salin dan amankan berkas log asli terlebih dahulu (*chain of custody*: catat waktu pengambilan, petugas, sumber log, dan hitung hash **SHA-256** berkas log).
   - Lakukan pembatasan sementara (cabut/nonaktifkan sementara kunci API atau akses akun terkait). **Jangan langsung menghapus akun** agar jejak investigasi dan bukti tidak hilang.
3. **Eradication (Penutupan Akar Penyebab):**
   - Cabut permanen kredensial yang diduga bocor, hapus salinan *plaintext* yang tidak semestinya, dan terbitkan kunci baru (rotasi kunci).
   - Perketat hak akses sesuai *least privilege* (misalnya mencabut akses ke *view* yang tidak dibutuhkan peran tersebut).
4. **Recovery & Verification (Pemulihan & Pembuktian):**
   - Meskipun insiden hanya berupa pembacaan data, tetap lakukan verifikasi integritas dengan mencocokkan jumlah baris dan *checksum* SHA-256 tabel utama terhadap cadangan terakhir (`starter/cadangan_pulih.py`), serta pastikan `GRANT SELECT` pada *view* tetap sesuai.
   - Uji ulang jalan masuk lama (harus mengembalikan `HTTP 401`/`403`) dan pantau log pascapemulihan.
5. **Pemberitahuan Insiden (*Breach Notification*):**
   - Jika terbukti terjadi kebocoran data pribadi mahasiswa, catat cakupan data terdampak, laporkan ke pengelola sistem/dosen pengampu, dan siapkan pemberitahuan sesuai prinsip kepatuhan UU No. 27 Tahun 2022 (UU PDP).

---

## 4. Pembaruan & *Lessons Learned* Pasca-Tabletop P12

Berdasarkan latihan *tabletop* P12 (analisis insiden anomali akses `dosen_wali_demo` pada log sintetik):

1. **Kontrol yang Terbukti Bekerja:**
   - Autentikasi kunci API (menolak akses anonim tanpa kunci valid).
   - Pembatasan hak akses berbasis peran / RBAC (menolak 5 percobaan akses mahasiswa lintas prodi).
   - Pencatatan aktivitas (*logging* terstruktur dengan `korelasi_id`) yang membuat pola akses dini hari dapat ditelusuri.
2. **Celah Kontrol yang Ditemukan (*Kontrol yang Kurang*):**
   - **Belum ada *rate limiting* & pemblokiran otomatis:** Sistem membiarkan 18 permintaan beruntun dengan jeda 2–14 detik dan 5 penolakan berturut-turut tanpa pemblokiran sementara.
   - **Belum ada peringatan dini otomatis (*alerting*):** Anomali pukul 02:03–02:05 baru disadari saat tinjauan manual auditor pukul 09:15.
   - **Hak akses masih terlalu longgar pada peran tertentu:** `dosen_wali_demo` masih dapat membaca `v_ringkasan_kelulusan` yang pada pola normal hanya dipakai analis.
   - **Keterbatasan log:** `api.log` belum mencatat alamat IP atau identitas perangkat pengirim.
3. **Tindak Lanjut ke Risiko Residual (`docs/residual-risk.md`):**
   - Temuan dari P12 mengenai keterbatasan *alerting* otomatis, *rate limiting*, dan pelacakan IP/perangkat pada `api.log` dicatat sebagai masukan langsung untuk evaluasi risiko residual pada Tahap 4 (P14).
