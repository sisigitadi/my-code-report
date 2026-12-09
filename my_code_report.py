"""MyCodeReport - Final Project Computer Science (Coding Studio).

Konsep: Laporan Kesehatan Kode Python.
--------------------------------------
Di proyek Python yang terus tumbuh, file diam-diam membesar sampai sulit
dirawat: fungsi menumpuk, satu file mengurus terlalu banyak hal, dan tidak
ada yang sadar sampai sudah terlambat. MyCodeReport adalah alat command-line
(CLI) yang memindai sebuah direktori dan membuat "laporan kesehatan" untuk
setiap file Python (.py): berapa baris, berapa fungsi, berapa class, dan
apakah file itu masih sehat atau sudah perlu dipecah.

Cara kerja:
  1. PemindaiKode membaca setiap file .py dan menghitung statistiknya
     dengan modul `ast` (Abstract Syntax Tree) Python, jadi yang dihitung
     adalah fungsi dan class yang sebenarnya — termasuk method di dalam
     class, fungsi bersarang, dan `async def` — bukan sekadar baris yang
     diawali kata `def`. Kalau sebuah file gagal diurai (misalnya ada
     kesalahan sintaks), pemindai jatuh kembali ke penghitungan per baris
     agar laporan tetap bisa dibuat.
  2. Setiap file dibungkus menjadi objek LaporanFile dengan status
     kesehatan: "Sehat" (<= 100 baris), "Perlu perhatian" (101-150 baris),
     atau "Terlalu besar" (> 150 baris).
  3. Laporan mengurutkan semua file dari yang paling kecil, menghitung
     ringkasan proyek (total baris, total fungsi, rata-rata baris per
     fungsi, file terbesar), lalu menampilkannya di terminal dan
     menyimpannya ke laporan.txt.

Pemakaian:
    python my_code_report.py <nama_direktori>
    python my_code_report.py              (lalu ketik nama direktori)
    python my_code_report.py contoh --rekursif
"""

import argparse
import ast
import math
import os
import sys

# Ambang batas kesehatan file (dalam jumlah baris).
BATAS_PERHATIAN = 100
BATAS_TERLALU_BESAR = 150


class LaporanFile:
    """Satu file Python beserta statistik dan status kesehatannya.

    Objek ini adalah inti dari desain OOP MyCodeReport: semua data dan
    perilaku yang berkaitan dengan satu file tinggal di sini, bukan
    tersebar di fungsi-fungsi lepas.
    """

    def __init__(self, nama_file, jumlah_baris, jumlah_fungsi,
                 jumlah_class=0):
        self.nama_file = nama_file
        self.jumlah_baris = jumlah_baris
        self.jumlah_fungsi = jumlah_fungsi
        self.jumlah_class = jumlah_class

    @property
    def status_kesehatan(self):
        """Sehat / Perlu perhatian / Terlalu besar, menurut jumlah baris."""
        if self.jumlah_baris > BATAS_TERLALU_BESAR:
            return "Terlalu besar"
        if self.jumlah_baris > BATAS_PERHATIAN:
            return "Perlu perhatian"
        return "Sehat"

    @property
    def perlu_peringatan(self):
        """True jika file melewati batas 150 baris."""
        return self.jumlah_baris > BATAS_TERLALU_BESAR

    def sebagai_vektor(self):
        """Representasi file sebagai vektor 2D [jumlah_baris, jumlah_fungsi]."""
        return [self.jumlah_baris, self.jumlah_fungsi]

    def jarak_ke(self, lain):
        """Jarak Euclidean dari file ini ke file lain (vektor 2D)."""
        return hitung_jarak(self.sebagai_vektor(), lain.sebagai_vektor())

    def __repr__(self):
        return (
            f"LaporanFile({self.nama_file!r}, baris={self.jumlah_baris}, "
            f"fungsi={self.jumlah_fungsi}, class={self.jumlah_class}, "
            f"status={self.status_kesehatan!r})"
        )


def hitung_jarak(vektor_a, vektor_b):
    """Hitung jarak Euclidean antara dua vektor 2D [baris, fungsi]."""
    return math.sqrt(
        (vektor_a[0] - vektor_b[0]) ** 2 + (vektor_a[1] - vektor_b[1]) ** 2
    )


def _hitung_dengan_ast(sumber):
    """Hitung (fungsi, class) dari source code dengan modul ast.

    Menghitung FunctionDef, AsyncFunctionDef, dan ClassDef di seluruh
    tree, jadi method, fungsi bersarang, dan async def ikut terhitung.
    Mengembalikan None jika source gagal diurai.
    """
    try:
        tree = ast.parse(sumber)
    except SyntaxError:
        return None
    jumlah_fungsi = 0
    jumlah_class = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            jumlah_fungsi += 1
        elif isinstance(node, ast.ClassDef):
            jumlah_class += 1
    return jumlah_fungsi, jumlah_class


def hitung_statistik(path_file):
    """Hitung (jumlah_baris, jumlah_fungsi) dari satu file .py.

    Jumlah fungsi dihitung dengan `ast` agar akurat; jika file tidak bisa
    diurai, jatuh kembali ke penghitungan baris yang diawali 'def '.
    """
    with open(path_file, "r", encoding="utf-8", errors="ignore") as f:
        sumber = f.read()
    jumlah_baris = len(sumber.splitlines())
    hasil_ast = _hitung_dengan_ast(sumber)
    if hasil_ast is not None:
        jumlah_fungsi, _ = hasil_ast
    else:
        jumlah_fungsi = sum(
            1 for baris in sumber.splitlines()
            if baris.lstrip().startswith("def ")
        )
    return jumlah_baris, jumlah_fungsi


def hitung_statistik_lengkap(path_file):
    """Hitung (jumlah_baris, jumlah_fungsi, jumlah_class) satu file .py."""
    with open(path_file, "r", encoding="utf-8", errors="ignore") as f:
        sumber = f.read()
    jumlah_baris = len(sumber.splitlines())
    hasil_ast = _hitung_dengan_ast(sumber)
    if hasil_ast is not None:
        jumlah_fungsi, jumlah_class = hasil_ast
    else:
        jumlah_fungsi = sum(
            1 for baris in sumber.splitlines()
            if baris.lstrip().startswith("def ")
        )
        jumlah_class = 0
    return jumlah_baris, jumlah_fungsi, jumlah_class


class PemindaiKode:
    """Memindai sebuah direktori dan membangun statistik file Python.

    Satu class ini yang bertanggung jawab atas semua urusan membaca
    direktori dan menganalisis file; LaporanFile dan Laporan tidak perlu
    tahu cara file dibaca dari disk.
    """

    def __init__(self, rekursif=False):
        self.rekursif = rekursif

    def _daftar_file_python(self, nama_direktori):
        """Kumpulkan path file .py (rekursif jika diminta)."""
        if self.rekursif:
            hasil = []
            for akar, _dirs, files in os.walk(nama_direktori):
                for nama in sorted(files):
                    if nama.endswith(".py"):
                        hasil.append(os.path.join(akar, nama))
            return hasil
        return [
            os.path.join(nama_direktori, nama)
            for nama in sorted(os.listdir(nama_direktori))
            if os.path.isfile(os.path.join(nama_direktori, nama))
            and nama.endswith(".py")
        ]

    def pindai(self, nama_direktori):
        """Pindai direktori, kembalikan dict {nama_file: [baris, fungsi]}."""
        statistik = {}
        for path in self._daftar_file_python(nama_direktori):
            baris, fungsi, _ = hitung_statistik_lengkap(path)
            statistik[os.path.basename(path)] = [baris, fungsi]
        return statistik

    def pindai_laporan(self, nama_direktori):
        """Pindai direktori, kembalikan list LaporanFile (belum diurutkan)."""
        laporan = []
        for path in self._daftar_file_python(nama_direktori):
            baris, fungsi, jumlah_class = hitung_statistik_lengkap(path)
            laporan.append(
                LaporanFile(
                    os.path.basename(path), baris, fungsi, jumlah_class
                )
            )
        return laporan


def pindai_direktori(nama_direktori):
    """Pindai direktori, kembalikan dict {nama_file: [baris, fungsi]}."""
    return PemindaiKode().pindai(nama_direktori)


class Laporan:
    """Kumpulan LaporanFile yang terurut, beserta ringkasan proyeknya."""

    def __init__(self, daftar_file):
        # Urutkan dari file paling kecil (jumlah baris menaik).
        self.daftar_file = sorted(
            daftar_file, key=lambda item: item.jumlah_baris
        )

    def __len__(self):
        return len(self.daftar_file)

    def __iter__(self):
        return iter(self.daftar_file)

    def ringkasan(self):
        """Ringkasan proyek: total file, baris, fungsi, rata-rata, terbesar."""
        if not self.daftar_file:
            return {
                "total_file": 0,
                "total_baris": 0,
                "total_fungsi": 0,
                "rata_baris_per_fungsi": 0.0,
                "file_terbesar": None,
            }
        total_baris = sum(item.jumlah_baris for item in self.daftar_file)
        total_fungsi = sum(item.jumlah_fungsi for item in self.daftar_file)
        return {
            "total_file": len(self.daftar_file),
            "total_baris": total_baris,
            "total_fungsi": total_fungsi,
            "rata_baris_per_fungsi": (
                round(total_baris / total_fungsi, 2) if total_fungsi else 0.0
            ),
            "file_terbesar": max(
                self.daftar_file, key=lambda item: item.jumlah_baris
            ).nama_file,
        }

    def jarak_dua_file_terkecil(self):
        """Jarak vektor 2D antara dua file terkecil, atau None jika < 2 file."""
        if len(self.daftar_file) < 2:
            return None
        return self.daftar_file[0].jarak_ke(self.daftar_file[1])

    def sebagai_teks(self):
        """Susun seluruh isi laporan sebagai satu string."""
        baris_teks = [
            "=" * 50,
            "MyCodeReport - Laporan Kesehatan Kode Python",
            "=" * 50,
        ]
        for item in self.daftar_file:
            baris_teks.append(
                f"{item.nama_file}: {item.jumlah_baris} baris, "
                f"{item.jumlah_fungsi} fungsi, "
                f"{item.jumlah_class} class "
                f"[{item.status_kesehatan}]"
            )
            if item.perlu_peringatan:
                baris_teks.append("PERINGATAN: File terlalu besar!")
        baris_teks.append("=" * 50)
        ringkasan = self.ringkasan()
        baris_teks.append(f"Total file Python: {ringkasan['total_file']}")
        baris_teks.append(f"Total baris: {ringkasan['total_baris']}")
        baris_teks.append(f"Total fungsi: {ringkasan['total_fungsi']}")
        baris_teks.append(
            "Rata-rata baris per fungsi: "
            f"{ringkasan['rata_baris_per_fungsi']}"
        )
        baris_teks.append(
            f"File terbesar: {ringkasan['file_terbesar']}"
        )
        jarak = self.jarak_dua_file_terkecil()
        if jarak is not None:
            baris_teks.append(
                f"Jarak antara {self.daftar_file[0].nama_file} dan "
                f"{self.daftar_file[1].nama_file}: {jarak:.2f}"
            )
        return "\n".join(baris_teks)

    def simpan(self, nama_file_output="laporan.txt"):
        """Simpan laporan ke file teks, kembalikan nama file output."""
        with open(nama_file_output, "w", encoding="utf-8") as f:
            f.write(self.sebagai_teks() + "\n")
        return nama_file_output


def buat_laporan(statistik):
    """Ubah dict statistik menjadi Laporan (terurut, baris menaik)."""
    daftar = [
        LaporanFile(nama, data[0], data[1])
        for nama, data in statistik.items()
    ]
    return Laporan(daftar)


def tampilkan_laporan(laporan):
    """Tampilkan laporan di terminal."""
    print(laporan.sebagai_teks())


def simpan_laporan(laporan, nama_file_output="laporan.txt"):
    """Simpan laporan ke file teks."""
    return laporan.simpan(nama_file_output)


class MyCodeReport:
    """Aplikasi CLI: merangkai pemindai, laporan, dan output.

    Class ini adalah "orkestrator" — ia tidak menghitung statistik
    sendiri dan tidak memformat laporan sendiri; ia memanggil
    PemindaiKode dan Laporan, lalu mengurus interaksi dengan pengguna.
    """

    def __init__(self, nama_direktori, rekursif=False):
        self.nama_direktori = nama_direktori
        self.pemindai = PemindaiKode(rekursif=rekursif)

    def jalankan(self):
        """Jalankan analisis dan tampilkan hasilnya. Kembalikan exit code."""
        if not os.path.isdir(self.nama_direktori):
            print(f"Direktori '{self.nama_direktori}' tidak ditemukan.")
            return 1

        statistik = self.pemindai.pindai(self.nama_direktori)
        if not statistik:
            print(
                f"Tidak ada file Python (.py) di direktori "
                f"'{self.nama_direktori}'."
            )
            return 0

        print(f"Statistik (dictionary): {statistik}")
        laporan = Laporan(self.pemindai.pindai_laporan(self.nama_direktori))
        tampilkan_laporan(laporan)
        output = simpan_laporan(laporan)
        print(f"Laporan tersimpan di: {output}")
        return 0


def _baca_argumen(argv=None):
    parser = argparse.ArgumentParser(
        description="MyCodeReport - Laporan Kesehatan Kode Python."
    )
    parser.add_argument(
        "direktori", nargs="?",
        help="direktori yang akan dipindai",
    )
    parser.add_argument(
        "--rekursif", action="store_true",
        help="pindai juga subdirektori",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = _baca_argumen(argv)
    nama_direktori = args.direktori
    if not nama_direktori:
        nama_direktori = input(
            "Masukkan nama direktori yang akan dipindai: "
        ).strip()

    aplikasi = MyCodeReport(nama_direktori, rekursif=args.rekursif)
    return aplikasi.jalankan()


if __name__ == "__main__":
    raise SystemExit(main())
