"""Lembar jawaban Pertemuan 6 — penyamaran dan penyembunyian sel kecil.

Lengkapi tiga bagian bertanda TODO. Bagian lain sudah jadi dan tidak perlu
diubah. Taruh berkas ini di folder starter/ pada proyek
secure-academic-data-pipeline Anda. Setelah selesai, jalankan dari akar
proyek (folder yang berisi folder starter/):

    python starter/periksa_hasil_p06.py

Aturan yang berlaku sepanjang berkas ini:

  - kunci dibaca dari berkas melalui muat_kunci(), tidak pernah ditulis di
    dalam kode;
  - nilai yang disembunyikan diwakili None, bukan 0 dan bukan string kosong,
    supaya "disembunyikan" tidak tertukar dengan "memang nol".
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
    """Ubah kode mahasiswa menjadi pengenal tersamar.

    Yang harus dipenuhi:

      1. kode yang sama menghasilkan pengenal yang sama, supaya baris milik
         satu orang tetap dapat digabungkan di dalam satu laporan;
      2. kunci yang berbeda menghasilkan pengenal yang berbeda untuk kode
         yang sama, supaya dua laporan tidak dapat saling dikaitkan;
      3. pengenalnya tidak dapat dibalik dengan menebak seluruh kemungkinan
         NIM — inilah sebab hash biasa tidak cukup, seperti yang ditunjukkan
         bagian 1 pada contoh_penyamaran.py;
      4. hasilnya teks heksadesimal sepanjang 16 karakter.

    Petunjuk: hmac.new(kunci, pesan, hashlib.sha256).hexdigest() menghasilkan
    hash berkunci. Pesan harus berupa byte, jadi ubah kode mahasiswa lebih
    dahulu dengan .encode("utf-8"). Ambil 16 karakter pertamanya dengan
    potongan [:16].
    """
    pesan = kode_mahasiswa.encode("utf-8")
    hasil = hmac.new(kunci, pesan, hashlib.sha256).hexdigest()
    return hasil[:16]

# ---------------------------------------------------------------------
# TODO 2 — Peringkasan kelompok
# ---------------------------------------------------------------------


def ringkas_kelompok(baris: list[dict]) -> list[dict]:
    """Ringkas dataset menjadi satu baris per program studi dan semester.

    Kembalikan senarai kamus dengan kunci persis seperti ini:

        {
            "program_studi": str,
            "semester": int,
            "jumlah_mahasiswa": int,
            "jumlah_didampingi": int,
        }

    PERHATIAN: dataset memuat beberapa baris nilai untuk setiap mahasiswa.
    Yang dihitung adalah jumlah ORANG, bukan jumlah baris. Menghitung baris
    akan melipatgandakan angkanya, dan laporan yang salah hitung tidak hanya
    keliru, tetapi juga membuat sel yang sebenarnya kecil tampak besar dan aman.

    "jumlah_didampingi" adalah banyaknya mahasiswa berbeda yang memiliki
    sedikitnya satu baris dengan status_pendampingan bernilai "Ya".

    Petunjuk: collections.defaultdict(set) sudah diimpor di atas.
    """
    kelompok = collections.defaultdict(lambda: {
        "mahasiswa": set(),
        "didampingi": set()
    })

    for data in baris:
        program_studi = data["program_studi"]
        semester = int(data["semester"])
        kode = data["kode_mahasiswa"]

        kunci_kelompok = (program_studi, semester)

        kelompok[kunci_kelompok]["mahasiswa"].add(kode)

        if data["status_pendampingan"].strip().lower() == "ya":
            kelompok[kunci_kelompok]["didampingi"].add(kode)

    hasil = []

    for (program_studi, semester), anggota in sorted(kelompok.items()):
        hasil.append({
            "program_studi": program_studi,
            "semester": semester,
            "jumlah_mahasiswa": len(anggota["mahasiswa"]),
            "jumlah_didampingi": len(anggota["didampingi"])
        })

    return hasil

# ---------------------------------------------------------------------
# TODO 3 — Penyembunyian sel kecil
# ---------------------------------------------------------------------


def tekan_sel_kecil(ringkasan: list[dict], ambang: int = AMBANG_BAWAAN) -> list[dict]:
    """Sembunyikan nilai yang terlalu kecil sebelum laporan diterbitkan.

    Kembalikan senarai baru dengan kunci yang sama seperti masukan. Nilai
    yang disembunyikan diganti None. Jangan mengubah senarai masukan.

    Anggapan yang berlaku: laporan menerbitkan juga TOTAL jumlah_mahasiswa
    per program studi. Anggapan inilah yang membuat aturan 3 diperlukan.

    Aturan 1 — penyembunyian primer.
        Bila jumlah_mahasiswa < ambang, sembunyikan jumlah_mahasiswa DAN
        jumlah_didampingi pada sel itu. Menerbitkan jumlah_didampingi saat
        jumlah_mahasiswa disembunyikan tetap membocorkan, karena pembaca
        tahu jumlah orangnya sedikitnya sebesar angka itu.

    Aturan 2 — penyembunyian atribut sensitif.
        Untuk sel yang lolos aturan 1, sembunyikan jumlah_didampingi saja bila
        jumlah_didampingi < ambang ATAU (jumlah_mahasiswa - jumlah_didampingi)
        < ambang. Syarat kedua sama pentingnya: bila 8 dari 12 mahasiswa
        didampingi, yang terbaca adalah bahwa hanya 4 orang yang tidak, dan
        kelompok kecil yang terbentuk adalah kelompok yang tidak didampingi.

    Aturan 3 — penyembunyian sekunder.
        Dalam satu program studi, bila aturan 1 menyembunyikan tepat satu sel,
        sembunyikan satu sel lagi (jumlah_mahasiswa dan jumlah_didampingi-nya),
        karena satu sel yang disembunyikan dapat dihitung kembali dari selisih
        terhadap total. Pilih sel dengan jumlah_mahasiswa terkecil di antara
        yang tersisa; bila seri, pilih semester terkecil, supaya hasilnya
        tidak bergantung urutan masukan.

        Sembunyikan tepat satu sel tambahan, tidak lebih. Menyembunyikan lebih banyak
        memang lebih aman, tetapi laporan yang tidak lagi berguna akan
        ditinggalkan penggunanya, dan yang ditinggalkan tidak melindungi
        siapa pun.
    """
    hasil = [dict(data) for data in ringkasan]

    kelompok_prodi = collections.defaultdict(list)

    for data in hasil:
        kelompok_prodi[data["program_studi"]].append(data)

    for data in hasil:
        jumlah = data["jumlah_mahasiswa"]
        didampingi = data["jumlah_didampingi"]

        if jumlah < ambang:
            data["jumlah_mahasiswa"] = None
            data["jumlah_didampingi"] = None

        elif didampingi < ambang or (jumlah - didampingi) < ambang:
            data["jumlah_didampingi"] = None

    for data_prodi in kelompok_prodi.values():
        sel_primer = [
            data for data in data_prodi
            if data["jumlah_mahasiswa"] is None
        ]

        if len(sel_primer) == 1:
            kandidat = [
                data for data in data_prodi
                if data["jumlah_mahasiswa"] is not None
            ]

            if kandidat:
                tambahan = min(
                    kandidat,
                    key=lambda data: (
                        data["jumlah_mahasiswa"],
                        data["semester"]
                    )
                )

                tambahan["jumlah_mahasiswa"] = None
                tambahan["jumlah_didampingi"] = None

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

    print(f"\nLaporan setelah penyembunyian (ambang = {AMBANG_BAWAAN}):\n")
    print(f"  {'Program studi':<26} {'Sem':>4} {'Mahasiswa':>10} {'Didampingi':>11}")
    for satu in sorted(ditekan, key=lambda s: (s["program_studi"], s["semester"])):
        mhs = "*" if satu["jumlah_mahasiswa"] is None else satu["jumlah_mahasiswa"]
        dmp = "*" if satu["jumlah_didampingi"] is None else satu["jumlah_didampingi"]
        print(
            f"  {satu['program_studi']:<26} {satu['semester']:>4} "
            f"{str(mhs):>10} {str(dmp):>11}"
        )
    print("\n  * = disembunyikan")


if __name__ == "__main__":
    main()
