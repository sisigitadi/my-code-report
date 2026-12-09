# MyCodeReport — Final Project Computer Science (Coding Studio)

**Laporan Kesehatan Kode Python.** Di proyek Python yang terus tumbuh, file
diam-diam membesar sampai sulit dirawat: fungsi menumpuk, satu file mengurus
terlalu banyak hal, dan tidak ada yang sadar sampai sudah terlambat.
MyCodeReport adalah alat command-line (CLI) yang memindai sebuah direktori
dan membuat laporan kesehatan untuk setiap file Python (`.py`): berapa
baris, berapa fungsi, berapa class, dan apakah file itu masih sehat atau
sudah perlu dipecah. Hasilnya ditampilkan di terminal dan disimpan ke
`laporan.txt`.

Repository GitHub: https://github.com/sisigitadi/my-code-report

## Cara menjalankan

```bash
python my_code_report.py contoh
```

Atau tanpa argumen, lalu ketik nama direktori saat diminta:

```bash
python my_code_report.py
```

Pindai juga semua subdirektori:

```bash
python my_code_report.py contoh --rekursif
```

Hasil laporan juga disimpan ke `laporan.txt` di direktori kerja.

## Contoh output

```
==================================================
MyCodeReport - Laporan Kesehatan Kode Python
==================================================
sapa.py: 5 baris, 1 fungsi, 0 class [Sehat]
kalkulator.py: 13 baris, 3 fungsi, 0 class [Sehat]
data_besar.py: 163 baris, 2 fungsi, 0 class [Terlalu besar]
PERINGATAN: File terlalu besar!
==================================================
Total file Python: 3
Total baris: 181
Total fungsi: 6
Rata-rata baris per fungsi: 30.17
File terbesar: data_besar.py
Jarak antara sapa.py dan kalkulator.py: 8.25
```

## Struktur proyek

| File | Isi |
| --- | --- |
| `my_code_report.py` | Program utama: class `LaporanFile`, `PemindaiKode`, `Laporan`, dan `MyCodeReport` |
| `test_my_code_report.py` | Unit test (16 test) |
| `hello.c` | Program C terpisah, mencetak `Hello from C!` |
| `test_thread.py` | Simulasi dua thread sederhana |
| `contoh/` | Folder contoh berisi file `.py` untuk dicoba, termasuk satu file >150 baris |
| `laporan.txt` | Hasil laporan terakhir (dibuat saat program dijalankan) |

## Desain OOP

Semua logika tinggal di dalam class yang saling terhubung, bukan tersebar
di fungsi-fungsi lepas:

- **`LaporanFile`** — satu file Python: nama, jumlah baris, fungsi, class,
  status kesehatan (`Sehat` / `Perlu perhatian` / `Terlalu besar`),
  representasi vektor 2D `[baris, fungsi]`, dan jarak ke file lain.
- **`PemindaiKode`** — memindai direktori (biasa atau rekursif) dan
  membangun statistik file. Menghitung fungsi dan class dengan modul
  `ast`, jadi method, fungsi bersarang, dan `async def` ikut terhitung;
  kalau file gagal diurai, jatuh kembali ke hitungan per baris.
- **`Laporan`** — kumpulan `LaporanFile` yang terurut dari baris paling
  sedikit, beserta ringkasan proyek (total baris, total fungsi,
  rata-rata baris per fungsi, file terbesar) dan penyimpanan ke file teks.
- **`MyCodeReport`** — orkestrator CLI: membaca argumen, memanggil
  pemindai dan laporan, lalu menampilkan hasilnya.

## Fitur dan mata kuliah terkait

1. **Program utama (CLI)** — terima input nama direktori, jalankan analisis.
   *(Algorithm and Programming Basics)*
2. **Dictionary** — statistik tiap file disimpan sebagai
   `{'namafile.py': [jumlah_baris, jumlah_fungsi]}`. *(Data Structures)*
3. **Sorting** — laporan diurutkan berdasarkan jumlah baris, dari paling
   sedikit ke paling banyak. *(Algorithm Design & Analysis)*
4. **Class `LaporanFile`** — menampung nama file, jumlah baris, jumlah
   fungsi, dan jumlah class, lengkap dengan status kesehatan dan jarak
   vektor. *(Object-Oriented Programming)*
5. **Simpan ke file teks** — laporan disimpan ke `laporan.txt`.
   *(Database — konsep persistensi data)*
6. **Git + unit test** — proyek ini adalah repository Git
   (https://github.com/sisigitadi/my-code-report) dan berisi
   `test_my_code_report.py` dengan 16 test. *(Software Engineering Basics)*
7. **Logika peringatan** — file dengan lebih dari 150 baris mencetak
   `PERINGATAN: File terlalu besar!`, dan file 101–150 baris berstatus
   `Perlu perhatian`. *(Mathematics for Computer Science)*
8. **Jarak antar file** — dua file direpresentasikan sebagai vektor 2D
   `[jumlah_baris, jumlah_fungsi]`; jarak Euclidean dihitung dengan
   `LaporanFile.jarak_ke()` / `hitung_jarak()`. *(Linear Algebra for Computing)*
9. **`hello.c`** — file C terpisah; compile dengan `gcc hello.c -o hello`
   lalu jalankan `./hello`. *(Intro to Low-Level Programming)*
10. **`test_thread.py`** — menjalankan dua thread yang masing-masing
    mencetak pesan. *(Computer Systems Engineering)*

Fitur tambahan di luar 10 syarat di atas: penghitungan akurat dengan `ast`
(method, fungsi bersarang, `async def`, class), status kesehatan per file,
ringkasan proyek, mode `--rekursif`, dan fallback untuk file yang gagal
diurai.

## Menjalankan test dan program pendukung

```bash
python -m unittest test_my_code_report.py -v
python test_thread.py
gcc hello.c -o hello && ./hello
```
