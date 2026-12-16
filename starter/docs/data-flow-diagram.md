# Data Flow Diagram (DFD) dan Trust Boundary

> **Tahap:** P3 (Tahap 1). Perbarui bila arsitektur berubah (misalnya penambahan langkah promosi P11).

## 1. Berkas Sumber Diagram
- **Alat yang digunakan:** Mermaid / draw.io
- **Lokasi berkas sumber:** `docs/diagram/dfd-secure-academic-pipeline.drawio` (atau diagram Mermaid di bawah ini)

```mermaid
flowchart LR
    E01[E-01: Operator Pipeline]
    E02[E-02: Analyst / Pengguna API]
    E03[E-03: Admin Lab & Auditor]

    subgraph TB01 [TB-01: Batas Sistem Lokal & Staging]
        D01[(D-01: Berkas Mentah & Manifest)]
        P01((P-01: Validasi & Sanitasi Staging))
        D02[(D-02: Karantina Data Anomali)]
    end

    subgraph TB02 [TB-02: Batas Database & Hak Istimewa]
        P02((P-02: Promosi Data P11))
        D03[(D-03: DB secure_academic_lab)]
        D04[(D-04: Tabel log_aktivitas & Log File)]
    end

    subgraph TB03 [TB-03: Batas Layanan API & Klien]
        P03((P-03: Layanan FastAPI & Kontrol Akses))
    end

    E01 -->|F-01: Unggah CSV & Manifest| D01
    D01 -->|F-02: Baca Berkas & Verifikasi SHA-256| P01
    P01 -->|F-03: Baris Tidak Valid| D02
    P01 -->|F-04: Data Tervalidasi ke Staging| D03
    E01 -->|F-05: Eksekusi Skrip Promosi| P02
    P02 -->|F-06: Promosi Staging ke Tabel Inti| D03
    E02 -->|F-07: Request HTTP + API Key/Token| P03
    P03 -->|F-08: Parameterized Query & View Minimisasi| D03
    P01 -->|F-09: Catat Event Pipeline| D04
    P03 -->|F-10: Catat Audit Akses API| D04
    E03 -->|F-11: Audit Log & Verifikasi Checksum| D04