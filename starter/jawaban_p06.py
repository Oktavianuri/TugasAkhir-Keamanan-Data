"""Lembar jawaban Pertemuan 6 — penyamaran dan penekanan sel kecil.

Lengkapi tiga bagian bertanda TODO. Bagian lain sudah jadi dan tidak perlu
diubah. Taruh berkas ini di folder starter/ pada proyek
secure-academic-data-pipeline Anda. Setelah selesai, jalankan dari akar
proyek (folder yang berisi folder starter/):

    python starter/periksa_hasil_p06.py

Aturan yang berlaku sepanjang berkas ini:

  - kunci dibaca dari berkas melalui muat_kunci(), tidak pernah ditulis di
    dalam kode;
  - nilai yang ditekan diwakili None, bukan 0 dan bukan string kosong,
    supaya "ditekan" tidak tertukar dengan "memang nol".
"""

from __future__ import annotations

import collections
import csv
import hashlib
import hmac
import os
import secrets
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

STARTER = Path(__file__).resolve().parent
BERKAS_KUNCI = STARTER / "secrets" / "kunci_samaran.txt"

NAMA_DATASET = Path("data") / "processed" / "akademik_sintetik_bersih.csv"


def _cari_proyek() -> Path | None:
    """Temukan akar proyek secure-academic-data-pipeline.

    Dicari berurutan: folder kerja saat ini beserta folder di atasnya (skrip
    dijalankan dari akar proyek), folder di atas skrip ini (skrip ditaruh di
    <proyek>/starter/), lalu susunan folder mata kuliah, yaitu
    03_Materi Pertemuan/<pertemuan>/starter/ bersebelahan dengan
    04_Proyek dan Praktikum/.
    """
    kandidat = [Path.cwd(), *Path.cwd().parents, *STARTER.parents]
    if len(STARTER.parents) > 2:
        kandidat.append(STARTER.parents[2] / "04_Proyek dan Praktikum" / "secure-academic-data-pipeline")
    return next((k for k in kandidat if (k / NAMA_DATASET).is_file()), None)


PROYEK = _cari_proyek()
# Bila proyek tidak ditemukan, DATASET menunjuk tempat yang seharusnya supaya
# pesan galat menyebut lokasi yang dapat diperiksa.
DATASET = (PROYEK or STARTER.parent) / NAMA_DATASET

# Ambang ukuran sel minimum. Nilai 5 adalah titik awal yang lazim dipakai
# lembaga statistik, bukan angka yang berlaku mutlak. Pada worksheet Anda
# diminta membela atau menolak angka ini untuk konteks data akademik.
AMBANG_BAWAAN = 5


# ---------------------------------------------------------------------
# Sudah jadi — tidak perlu diubah
# ---------------------------------------------------------------------


def muat_kunci() -> bytes:
    """Baca kunci penyamaran dari berkas; buat sekali bila belum ada.

    Kunci disimpan di folder secrets/ yang sudah terdaftar pada .gitignore.
    Kunci yang pernah tertulis di berkas yang dibagikan harus dianggap bocor
    dan wajib diganti, bukan sekadar dihapus.
    """
    dari_lingkungan = os.environ.get("PDP_KUNCI_SAMARAN")
    if dari_lingkungan:
        return dari_lingkungan.encode("utf-8")

    if not BERKAS_KUNCI.exists():
        BERKAS_KUNCI.parent.mkdir(parents=True, exist_ok=True)
        BERKAS_KUNCI.write_text(secrets.token_hex(32), encoding="utf-8")
        print(f"Kunci penyamaran baru dibuat di {BERKAS_KUNCI}")

    return BERKAS_KUNCI.read_text(encoding="utf-8").strip().encode("utf-8")


def baca_dataset() -> list[dict]:
    """Baca dataset proyek apa adanya."""
    if not DATASET.exists():
        raise FileNotFoundError(
            f"dataset tidak ditemukan di {DATASET}. Taruh berkas ini di folder "
            "starter/ pada proyek 'secure-academic-data-pipeline', lalu jalankan "
            "dari akar proyek. Dataset dibuat dengan tools/buat_dataset.py."
        )
    with DATASET.open(encoding="utf-8", newline="") as berkas:
        return list(csv.DictReader(berkas))


# ---------------------------------------------------------------------
# TODO 1 — Penyamaran pengenal
# ---------------------------------------------------------------------


def samarkan(kode_mahasiswa: str, kunci: bytes) -> str:
    # 1. Ubah teks kode mahasiswa menjadi byte
    pesan = kode_mahasiswa.encode("utf-8")
    
    # 2. Buat hash berkunci menggunakan hmac dan sha256
    hasil_hash = hmac.new(kunci, pesan, hashlib.sha256).hexdigest()
    
    # 3. Kembalikan 16 karakter pertama (format heksadesimal)
    return hasil_hash[:16]


# ---------------------------------------------------------------------
# TODO 2 — Peringkasan kelompok
# ---------------------------------------------------------------------


def ringkas_kelompok(baris: list[dict]) -> list[dict]:
    mahasiswa = collections.defaultdict(set)
    didampingi = collections.defaultdict(set)
    
    # Hitung orang menggunakan set()
    for satu in baris:
        kunci = (satu["program_studi"], int(satu["semester"]))
        mahasiswa[kunci].add(satu["kode_mahasiswa"])
        if satu["status_pendampingan"] == "Ya":
            didampingi[kunci].add(satu["kode_mahasiswa"])

    # Bentuk senarai keluaran sesuai struktur yang diminta
    hasil = []
    for kunci in sorted(mahasiswa):
        hasil.append({
            "program_studi": kunci[0],
            "semester": kunci[1],
            "jumlah_mahasiswa": len(mahasiswa[kunci]),
            "jumlah_didampingi": len(didampingi[kunci]),
        })
    
    return hasil


# ---------------------------------------------------------------------
# TODO 3 — Penekanan sel kecil
# ---------------------------------------------------------------------


def tekan_sel_kecil(ringkasan: list[dict], ambang: int = AMBANG_BAWAAN) -> list[dict]:
    # Salin senarai masukan agar tidak mengubah aslinya
    hasil = [dict(sel) for sel in ringkasan]
    
    # Kelompokkan indeks berdasarkan program studi untuk Aturan 3
    indeks_per_prodi = collections.defaultdict(list)
    for i, sel in enumerate(hasil):
        indeks_per_prodi[sel["program_studi"]].append(i)

    # Evaluasi per program studi
    for prodi, daftar_indeks in indeks_per_prodi.items():
        tertekan_primer = 0
        
        # Aturan 1 dan 2
        for i in daftar_indeks:
            sel = hasil[i]
            jm = sel["jumlah_mahasiswa"]
            jd = sel["jumlah_didampingi"]
            
            # Aturan 1 (Primer): Jika mahasiswa < ambang, tekan keduanya
            if jm < ambang:
                sel["jumlah_mahasiswa"] = None
                sel["jumlah_didampingi"] = None
                tertekan_primer += 1
            # Aturan 2 (Sensitif): Jika yang lolos Aturan 1 memiliki nilai didampingi yang rentan
            else:
                if jd < ambang or (jm - jd) < ambang:
                    sel["jumlah_didampingi"] = None
                    
        # Aturan 3 (Sekunder): Jika tepat 1 sel terkena Aturan 1, cari sel sekunder untuk ditekan
        if tertekan_primer == 1:
            tersisa = [i for i in daftar_indeks if hasil[i]["jumlah_mahasiswa"] is not None]
            if tersisa:
                # Cari sel dengan jumlah mahasiswa terkecil, lalu semester terkecil jika seri
                indeks_sekunder = min(tersisa, key=lambda i: (hasil[i]["jumlah_mahasiswa"], hasil[i]["semester"]))
                hasil[indeks_sekunder]["jumlah_mahasiswa"] = None
                hasil[indeks_sekunder]["jumlah_didampingi"] = None

    return hasil


# ---------------------------------------------------------------------
# Sudah jadi — pratinjau hasil kerja Anda
# ---------------------------------------------------------------------


def main() -> None:
    kunci = muat_kunci()
    baris = baca_dataset()

    print("PRATINJAU HASIL JAWABAN P06")
    print(f"Baris dataset: {len(baris)}")

    contoh = baris[0]["kode_mahasiswa"]
    print(f"\nPenyamaran  : {contoh} -> {samarkan(contoh, kunci)}")

    ringkasan = ringkas_kelompok(baris)
    ditekan = tekan_sel_kecil(ringkasan, AMBANG_BAWAAN)

    print(f"\nLaporan setelah penekanan (ambang = {AMBANG_BAWAAN}):\n")
    print(f"  {'Program studi':<26} {'Sem':>4} {'Mahasiswa':>10} {'Didampingi':>11}")
    for satu in sorted(ditekan, key=lambda s: (s["program_studi"], s["semester"])):
        mhs = "*" if satu["jumlah_mahasiswa"] is None else satu["jumlah_mahasiswa"]
        dmp = "*" if satu["jumlah_didampingi"] is None else satu["jumlah_didampingi"]
        print(
            f"  {satu['program_studi']:<26} {satu['semester']:>4} "
            f"{str(mhs):>10} {str(dmp):>11}"
        )
    print("\n  * = ditekan")


if __name__ == "__main__":
    main()
