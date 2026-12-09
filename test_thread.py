"""Simulasi thread sederhana untuk MyCodeReport.

Menjalankan dua thread; setiap thread hanya mencetak pesan ke layar.
"""

import threading


def cetak_pesan(nama_thread):
    print(f"Halo dari {nama_thread}!")


def main():
    thread1 = threading.Thread(target=cetak_pesan, args=("Thread 1",))
    thread2 = threading.Thread(target=cetak_pesan, args=("Thread 2",))
    thread1.start()
    thread2.start()
    thread1.join()
    thread2.join()
    print("Semua thread selesai.")


if __name__ == "__main__":
    main()
