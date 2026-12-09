"""Unit test untuk MyCodeReport.

Menguji pemindaian berbasis AST, status kesehatan file, pengurutan,
ringkasan proyek, jarak vektor 2D, dan penyimpanan laporan.
"""

import os
import tempfile
import unittest

from my_code_report import (
    Laporan,
    LaporanFile,
    MyCodeReport,
    PemindaiKode,
    hitung_jarak,
    hitung_statistik,
    hitung_statistik_lengkap,
    pindai_direktori,
)


class TestHitungStatistikAST(unittest.TestCase):
    def test_fungsi_biasa_dan_method_terhitung(self):
        isi = (
            "class Kalkulator:\n"
            "    def tambah(self, a, b):\n"
            "        return a + b\n"
            "\n"
            "    async def simpan(self):\n"
            "        pass\n"
            "\n"
            "\n"
            "def luar():\n"
            "    def dalam():\n"
            "        pass\n"
            "    return dalam\n"
        )
        with tempfile.NamedTemporaryFile(
            "w", suffix=".py", delete=False
        ) as tmp:
            tmp.write(isi)
            path = tmp.name
        try:
            baris, fungsi, jumlah_class = hitung_statistik_lengkap(path)
            # 1 method + 1 async method + 1 fungsi luar + 1 fungsi dalam.
            self.assertEqual(fungsi, 4)
            self.assertEqual(jumlah_class, 1)
            self.assertEqual(baris, 12)
        finally:
            os.unlink(path)

    def test_hitung_statistik_kompatibel(self):
        isi = (
            "def halo():\n"
            "    print('halo')\n"
            "\n"
            "\n"
            "def sapa(nama):\n"
            "    return nama\n"
        )
        with tempfile.NamedTemporaryFile(
            "w", suffix=".py", delete=False
        ) as tmp:
            tmp.write(isi)
            path = tmp.name
        try:
            baris, fungsi = hitung_statistik(path)
            self.assertEqual(baris, 6)
            self.assertEqual(fungsi, 2)
        finally:
            os.unlink(path)

    def test_file_sintaks_rusak_tetap_dihitung(self):
        isi = "def rusak(:\n    pass\n"
        with tempfile.NamedTemporaryFile(
            "w", suffix=".py", delete=False
        ) as tmp:
            tmp.write(isi)
            path = tmp.name
        try:
            # Fallback ke hitungan per baris: 1 baris diawali 'def '.
            baris, fungsi = hitung_statistik(path)
            self.assertEqual(baris, 2)
            self.assertEqual(fungsi, 1)
        finally:
            os.unlink(path)


class TestLaporanFile(unittest.TestCase):
    def test_status_kesehatan(self):
        self.assertEqual(
            LaporanFile("a.py", 50, 2).status_kesehatan, "Sehat"
        )
        self.assertEqual(
            LaporanFile("b.py", 120, 5).status_kesehatan,
            "Perlu perhatian",
        )
        self.assertEqual(
            LaporanFile("c.py", 151, 9).status_kesehatan, "Terlalu besar"
        )

    def test_peringatan_hanya_di_atas_150(self):
        self.assertFalse(LaporanFile("a.py", 150, 2).perlu_peringatan)
        self.assertTrue(LaporanFile("b.py", 151, 2).perlu_peringatan)

    def test_jarak_ke_file_lain(self):
        kecil = LaporanFile("kecil.py", 5, 1)
        besar = LaporanFile("besar.py", 13, 3)
        # Jarak = akar(8^2 + 2^2) = akar(68) = 8.25 (2 desimal).
        self.assertAlmostEqual(kecil.jarak_ke(besar), 8.25, places=2)

    def test_hitung_jarak(self):
        # File A: [100 baris, 5 fungsi], file B: [103 baris, 9 fungsi].
        # Jarak = akar(3^2 + 4^2) = 5.
        self.assertEqual(hitung_jarak([100, 5], [103, 9]), 5.0)


class TestPemindaiKode(unittest.TestCase):
    def test_pindai_direktori_dict_dan_abaikan_bukan_python(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.py"), "w") as f:
                f.write("x = 1\n")
            with open(os.path.join(d, "b.txt"), "w") as f:
                f.write("bukan python\n")
            hasil = pindai_direktori(d)
            self.assertEqual(hasil, {"a.py": [1, 0]})

    def test_pindai_laporan_menghasilkan_objek(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.py"), "w") as f:
                f.write("def f():\n    pass\n")
            pemindai = PemindaiKode()
            laporan = pemindai.pindai_laporan(d)
            self.assertEqual(len(laporan), 1)
            self.assertIsInstance(laporan[0], LaporanFile)
            self.assertEqual(laporan[0].jumlah_fungsi, 1)

    def test_rekursif_memindai_subdirektori(self):
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(d, "sub")
            os.mkdir(sub)
            with open(os.path.join(d, "a.py"), "w") as f:
                f.write("x = 1\n")
            with open(os.path.join(sub, "b.py"), "w") as f:
                f.write("y = 2\n")
            self.assertEqual(len(PemindaiKode().pindai(d)), 1)
            self.assertEqual(len(PemindaiKode(rekursif=True).pindai(d)), 2)


class TestLaporan(unittest.TestCase):
    def test_diurutkan_baris_menaik(self):
        laporan = Laporan([
            LaporanFile("besar.py", 200, 9),
            LaporanFile("kecil.py", 10, 1),
            LaporanFile("sedang.py", 80, 4),
        ])
        nama = [item.nama_file for item in laporan]
        self.assertEqual(nama, ["kecil.py", "sedang.py", "besar.py"])

    def test_ringkasan(self):
        laporan = Laporan([
            LaporanFile("a.py", 10, 2),
            LaporanFile("b.py", 20, 3),
        ])
        ringkasan = laporan.ringkasan()
        self.assertEqual(ringkasan["total_file"], 2)
        self.assertEqual(ringkasan["total_baris"], 30)
        self.assertEqual(ringkasan["total_fungsi"], 5)
        self.assertEqual(ringkasan["rata_baris_per_fungsi"], 6.0)
        self.assertEqual(ringkasan["file_terbesar"], "b.py")

    def test_teks_memuat_peringatan_untuk_file_besar(self):
        laporan = Laporan([LaporanFile("besar.py", 200, 9)])
        teks = laporan.sebagai_teks()
        self.assertIn("PERINGATAN: File terlalu besar!", teks)
        self.assertIn("[Terlalu besar]", teks)

    def test_simpan_menulis_file(self):
        laporan = Laporan([LaporanFile("a.py", 10, 2)])
        with tempfile.TemporaryDirectory() as d:
            tujuan = os.path.join(d, "laporan.txt")
            laporan.simpan(tujuan)
            with open(tujuan, encoding="utf-8") as f:
                isi = f.read()
            self.assertIn("a.py: 10 baris, 2 fungsi", isi)

    def test_jarak_dua_file_terkecil(self):
        laporan = Laporan([
            LaporanFile("a.py", 5, 1),
            LaporanFile("b.py", 13, 3),
        ])
        self.assertAlmostEqual(
            laporan.jarak_dua_file_terkecil(), 8.25, places=2
        )


class TestAplikasi(unittest.TestCase):
    def test_direktori_tidak_ada_kode_keluar_1(self):
        aplikasi = MyCodeReport("/direktori/ini/pasti/tidak/ada")
        self.assertEqual(aplikasi.jalankan(), 1)

    def test_direktori_tanpa_python_kode_keluar_0(self):
        with tempfile.TemporaryDirectory() as d:
            aplikasi = MyCodeReport(d)
            self.assertEqual(aplikasi.jalankan(), 0)


if __name__ == "__main__":
    unittest.main()
