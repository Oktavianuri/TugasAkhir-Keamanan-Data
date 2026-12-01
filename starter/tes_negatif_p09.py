# Tempel tiga fungsi ini di tests/test_api.py, MENGGANTIKAN tiga fungsi lama
# bernama test_negatif_pilihan_anda_1, _2, dan _3 (yang isinya pytest.fail).
# Nama fungsinya dibiarkan sama. Hanya memakai alat bantu yang sudah ada di
# berkas itu: klien, kunci(...), dan MILIK_ORANG_LAIN.


def test_negatif_pilihan_anda_1(klien):
    """Pencarian /nilai harus tertutup bagi mahasiswa dan analis.

    /nilai mengembalikan catatan perorangan, sehingga aturan otorisasi yang
    sama dengan /nilai/{kode} berlaku di sini. Sebelum perbaikan, kedua
    permintaan ini dijawab 200 dan memuat catatan orang lain.
    """
    for nama_kunci in ("API_KEY_MAHASISWA", "API_KEY_ANALIS"):
        respons = klien.get("/nilai", headers=kunci(nama_kunci))
        assert respons.status_code == 403, nama_kunci
        # Penolakan tidak boleh membawa data apa pun.
        assert "nilai_angka" not in respons.text


def test_negatif_pilihan_anda_2(klien):
    """Dosen wali tidak boleh mencari di luar program studinya.

    Dosen wali pada data uji terikat ke Sains Data. Meminta Ekonomi Syariah
    harus ditolak. Sebelum perbaikan, permintaan ini dijawab 200.
    """
    respons = klien.get(
        "/nilai",
        headers=kunci("API_KEY_DOSEN_WALI"),
        params={"program_studi": "Ekonomi Syariah"},
    )
    assert respons.status_code == 403
    assert "nilai_angka" not in respons.text


def test_negatif_pilihan_anda_3(klien):
    """Kode yang tidak terdaftar dijawab sama dengan kode milik orang lain.

    Bila jawabannya berbeda (misalnya 404 untuk kode yang tidak ada dan 403
    untuk kode yang ada), endpoint ini menjadi alat untuk menguji apakah
    seseorang terdaftar di basis data.
    """
    terdaftar = klien.get(f"/nilai/{MILIK_ORANG_LAIN}", headers=kunci("API_KEY_MAHASISWA"))
    tidak_terdaftar = klien.get("/nilai/MHS-SYN-9999", headers=kunci("API_KEY_MAHASISWA"))

    assert terdaftar.status_code == 403
    assert tidak_terdaftar.status_code == 403
    assert terdaftar.json()["pesan"] == tidak_terdaftar.json()["pesan"]
