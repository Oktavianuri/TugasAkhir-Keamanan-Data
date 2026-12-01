"""Bukti SEBELUM perbaikan - Pertemuan 9.

Taruh di folder starter/, lalu jalankan dari akar proyek:
    python starter/bukti_p09.py

Skrip ini hanya memanggil API milik Anda sendiri (lewat TestClient) dan
mencetak status code, jumlah baris, dan isi galat. Kunci API TIDAK dicetak.
"""
import os
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))
os.chdir(AKAR)

from dotenv import load_dotenv

load_dotenv(AKAR / ".env")

from fastapi.testclient import TestClient
from api.main import app

klien = TestClient(app, raise_server_exceptions=False)


def kunci(nama):
    return {"X-API-Key": os.environ.get(nama, "")}


MHS = kunci("API_KEY_MAHASISWA")
DOSEN = kunci("API_KEY_DOSEN_WALI")
ANALIS = kunci("API_KEY_ANALIS")

PERCOBAAN = [
    ("D.1  /sehat tanpa kunci", "/sehat", None, None),
    ("D.3a /nilai/MHS-SYN-0002 tanpa kunci", "/nilai/MHS-SYN-0002", None, None),
    ("D.3b /nilai/MHS-SYN-0002 kunci ngawur", "/nilai/MHS-SYN-0002", None, {"X-API-Key": "ngawur"}),
    ("E.1a /nilai/MHS-SYN-0002 (mhs)", "/nilai/MHS-SYN-0002", None, MHS),
    ("E.1b /nilai/MHS-SYN-0004 (mhs)", "/nilai/MHS-SYN-0004", None, MHS),
    ("E.1c /nilai/MHS-SYN-0001 (mhs)", "/nilai/MHS-SYN-0001", None, MHS),
    ("E.7a /nilai?batas=50 (mhs)", "/nilai", {"batas": 50}, MHS),
    ("E.7b /nilai?batas=50 (analis)", "/nilai", {"batas": 50}, ANALIS),
    ("E.7c /nilai?program_studi=Ekonomi Syariah (dosen wali)", "/nilai", {"program_studi": "Ekonomi Syariah"}, DOSEN),
    ("E.7d /nilai?batas=50 (dosen wali)", "/nilai", {"batas": 50}, DOSEN),
    ("F.1a /nilai?batas=100000", "/nilai", {"batas": 100000}, DOSEN),
    ("F.1b /nilai?batas=-5", "/nilai", {"batas": -5}, DOSEN),
    ("F.1c /nilai?semester=999", "/nilai", {"semester": 999}, DOSEN),
    ("F.1d /nilai?urut=nama_mk", "/nilai", {"urut": "nama_mk"}, DOSEN),
]


def jumlah_baris(respons):
    try:
        data = respons.json()
    except Exception:
        return "-"
    if isinstance(data, list):
        return len(data)
    return "-"


print("=" * 70)
for label, jalur, params, header in PERCOBAAN:
    r = klien.get(jalur, params=params, headers=header)
    print(f"{label}")
    print(f"    status = {r.status_code}   baris = {jumlah_baris(r)}   X-Korelasi-Id = {r.headers.get('x-korelasi-id', '-')}")
    if r.status_code >= 400 or jalur == "/sehat":
        print(f"    badan  = {r.text[:300]}")
print("=" * 70)

# H.1 - /ringkasan
r = klien.get("/ringkasan", headers=ANALIS)
print(f"H.1  /ringkasan (analis)  status = {r.status_code}")
if r.status_code == 200:
    sel = r.json()
    print(f"    jumlah sel seluruhnya       = {len(sel)}")
    print(f"    jumlah_record == 1          = {sum(1 for s in sel if s['jumlah_record'] == 1)}")
    print(f"    jumlah_record < 5           = {sum(1 for s in sel if s['jumlah_record'] < 5)}")
    contoh = next((s for s in sel if s["jumlah_record"] == 1), None)
    print(f"    contoh sel dengan 1 record  = {contoh}")
print("=" * 70)
print("Selesai. Sekarang buka logs/api.log untuk worksheet G.1.")
