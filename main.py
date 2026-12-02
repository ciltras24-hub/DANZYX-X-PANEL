import os
import requests
from colorama import Fore, Style, init

init(autoreset=True)

GREEN = Fore.GREEN
RED = Fore.RED
CYAN = Fore.CYAN
WHITE = Fore.WHITE

API_URL = ""
API_KEY = ""
PROXY = None

def clear():
    os.system("clear")

def banner():
    print(GREEN + r"""
 ____   _    _   _ ______   __  __
|  _ \ / \  | \ | |__  / | |  \/  |
| | | / _ \ |  \| | / /| | |\/| |
| |_| / ___ \| |\  |/ /_| |_| |  | |
|____/_/   \_\_| \_/____|____/|_|
""" + CYAN + "          X PANEL - TERMUX\n")

def pause():
    input(WHITE + "\nTekan ENTER untuk kembali...")

def set_proxy():
    global PROXY
    print(CYAN + "\nCONTOH: http://127.0.0.1:8080")
    value = input("Proxy (kosong = tanpa proxy): ").strip()
    PROXY = {"http": value, "https": value} if value else None
    print(GREEN + "Proxy diperbarui.")
    pause()

def set_api():
    global API_URL, API_KEY
    API_URL = input("API URL resmi: ").strip()
    API_KEY = input("API Key: ").strip()
    print(GREEN + "Konfigurasi API disimpan dalam sesi ini.")
    pause()

def check_api():
    if not API_URL or not API_KEY:
        print(RED + "Atur API terlebih dahulu.")
        pause()
        return

    try:
        response = requests.get(
            API_URL,
            headers={"Authorization": f"Bearer {API_KEY}"},
            proxies=PROXY,
            timeout=15
        )
        print(CYAN + f"HTTP Status: {response.status_code}")
        print(response.text[:1500])
    except requests.RequestException as e:
        print(RED + f"Gagal terhubung: {e}")
    pause()

def save_numbers():
    os.makedirs("data", exist_ok=True)
    print("Masukkan nomor milik sendiri / yang memberi izin.")
    print("Ketik SELESAI untuk menyimpan.")
    numbers = []
    while True:
        number = input("> ").strip()
        if number.upper() == "SELESAI":
            break
        if number:
            numbers.append(number)

    with open("data/numbers.txt", "w") as f:
        f.write("\n".join(numbers))

    print(GREEN + f"{len(numbers)} nomor disimpan.")
    pause()

def show_numbers():
    path = "data/numbers.txt"
    if not os.path.exists(path):
        print("Belum ada daftar nomor.")
    else:
        with open(path) as f:
            for i, number in enumerate(f, 1):
                print(f"{i}. {number.strip()}")
    pause()

def menu():
    while True:
        clear()
        banner()
        print(WHITE + """
 [1] Konfigurasi API SMS resmi
 [2] Tes koneksi API
 [3] Pengaturan Proxy
 [4] Input daftar nomor
 [5] Lihat daftar nomor
 [0] Keluar
""")
        choice = input(GREEN + "DANZYX >> ").strip()

        if choice == "1":
            set_api()
        elif choice == "2":
            check_api()
        elif choice == "3":
            set_proxy()
        elif choice == "4":
            save_numbers()
        elif choice == "5":
            show_numbers()
        elif choice == "0":
            break
        else:
            print(RED + "Pilihan tidak tersedia.")
            pause()

if __name__ == "__main__":
    menu()
