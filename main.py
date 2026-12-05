import os
import json
import requests
import random
from kivy.core.clipboard import Clipboard

from kivy.app import App
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager, Screen

Window.clearcolor = (0.025, 0.022, 0.018, 1)

# Isi setelah server autentikasi dibuat.
API_BASE = "https://danzyx-x-panel-api.nceksoiyee.workers.dev"

GOLD = (1, 0.80, 0.30, 1)

KV = '''
#:import dp kivy.metrics.dp

<GoldButton@Button>:
    background_normal: ''
    background_color: .55, .36, .08, 1
    color: 1, .88, .52, 1
    bold: True
    font_size: '14sp'

<GoldCard@BoxLayout>:
    orientation: 'vertical'
    padding: dp(12)
    spacing: dp(7)
    size_hint_y: None
    height: dp(100)
    canvas.before:
        Color:
            rgba: .065, .055, .04, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(13)]
        Color:
            rgba: .75, .51, .12, 1
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, dp(13))
            width: 1

<TitleLabel@Label>:
    color: 1, .81, .35, 1
    bold: True
    font_size: '20sp'
    size_hint_y: None
    height: dp(42)

<SmallLabel@Label>:
    color: .83, .79, .70, 1
    font_size: '13sp'

ScreenManager:
    LoginScreen:
    DashboardScreen:
    GachaScreen:
    WalletScreen:

<LoginScreen>:
    name: 'login'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(24)
        spacing: dp(13)
        Widget:
            size_hint_y: .5
        TitleLabel:
            text: '♛ DANZYX X PANEL'
            font_size: '27sp'
        SmallLabel:
            text: 'YOUR VIRTUAL NUMBER. YOUR CONTROL.'
        Widget:
            size_hint_y: .2
        TextInput:
            id: username
            hint_text: 'Username'
            multiline: False
            size_hint_y: None
            height: dp(48)
            background_color: .10, .09, .07, 1
            foreground_color: 1, 1, 1, 1
            hint_text_color: .65, .60, .50, 1
            padding: dp(13)
        TextInput:
            id: password
            hint_text: 'Password'
            password: True
            multiline: False
            size_hint_y: None
            height: dp(48)
            background_color: .10, .09, .07, 1
            foreground_color: 1, 1, 1, 1
            hint_text_color: .65, .60, .50, 1
            padding: dp(13)
        GoldButton:
            text: 'MASUK'
            size_hint_y: None
            height: dp(50)
            on_release: app.login(username.text, password.text)
        GoldButton:
            text: 'HUBUNGI ADMIN VIA TELEGRAM'
            size_hint_y: None
            height: dp(45)
            on_release: app.open_admin()
        SmallLabel:
            text: 'Akun hanya dibuat oleh administrator.'
        Widget:
            size_hint_y: .7

<DashboardScreen>:
    name: 'dashboard'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(10)
        spacing: dp(8)
        ScrollView:
            do_scroll_x: False
            GridLayout:
                cols: 1
                spacing: dp(10)
                size_hint_y: None
                height: self.minimum_height
                BoxLayout:
                    size_hint_y: None
                    height: dp(65)
                    TitleLabel:
                        text: '♛ DANZYX X PANEL'
                        halign: 'left'
                    GoldButton:
                        text: 'LOGOUT'
                        size_hint_x: .30
                        on_release: app.logout()
                GoldCard:
                    height: dp(115)
                    TitleLabel:
                        text: 'HALO, DANZYX!'
                    SmallLabel:
                        text: 'Selamat datang di panel kamu.'
                    SmallLabel:
                        text: 'Status: SIAP'
                GridLayout:
                    cols: 3
                    spacing: dp(6)
                    size_hint_y: None
                    height: dp(100)
                    GoldCard:
                        Label:
                            text: '0'
                            color: 'ffffff'
                            font_size: '24sp'
                            bold: True
                        SmallLabel:
                            text: 'Total Gacha'
                    GoldCard:
                        Label:
                            text: '0'
                            color: 'ffffff'
                            font_size: '24sp'
                            bold: True
                        SmallLabel:
                            text: 'Nomor'
                    GoldCard:
                        Label:
                            text: '0'
                            color: 'ffffff'
                            font_size: '24sp'
                            bold: True
                        SmallLabel:
                            text: 'Berhasil'
                GoldCard:
                    height: dp(120)
                    TitleLabel:
                        text: 'GASKEN GACHA BRO'
                    SmallLabel:
                        text: 'Pilih 4 nomor yang tersedia secara acak.'
                    GoldButton:
                        text: 'BUKA GASKEN GACHA BRO'
                        on_release: app.open_gacha()
                GoldCard:
                    height: dp(105)
                    TitleLabel:
                        text: 'MENU'
                    GoldButton:
                        text: 'RIWAYAT TRANSAKSI'
                        on_release: app.message('Riwayat', 'Riwayat akan tersedia setelah server tersambung.')
                    GoldButton:
                        text: 'PENGATURAN'
                        on_release: app.message('Pengaturan', 'Pengaturan akun dan notifikasi.')
                    GoldButton:
                        text: 'TENTANG APLIKASI'
                        on_release: app.message('Tentang', 'DANZYX X PANEL - Versi 1.0.0')
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            spacing: dp(5)
            GoldButton:
                text: 'HOME'
                on_release: app.go('dashboard')
            GoldButton:
                text: 'GACHA'
                on_release: app.open_gacha()
            GoldButton:
                text: 'WALLET'
                on_release: app.open_wallet()

<GachaScreen>:
    name: 'gacha'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(10)
        spacing: dp(8)
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            GoldButton:
                text: '< KEMBALI'
                size_hint_x: .35
                on_release: app.go('dashboard')
            TitleLabel:
                text: 'GASKEN GACHA BRO'
        ScrollView:
            do_scroll_x: False
            GridLayout:
                cols: 1
                spacing: dp(9)
                size_hint_y: None
                height: self.minimum_height
                GoldCard:
                    height: dp(105)
                    TitleLabel:
                        text: 'PILIH PLATFORM'
                    Spinner:
                        id: platform
                        text: 'WhatsApp'
                        values: ['WhatsApp', 'Facebook']
                        size_hint_y: None
                        height: dp(42)
                GoldCard:
                    height: dp(105)
                    TitleLabel:
                        text: 'PILIH NEGARA'
                    Spinner:
                        id: country
                        text: 'Indonesia'
                        values: ['Indonesia', 'Singapore', 'Malaysia']
                        size_hint_y: None
                        height: dp(42)
                GoldButton:
                    text: 'MULAI GACHA'
                    size_hint_y: None
                    height: dp(53)
                    on_release: app.load_numbers()
                GoldCard:
                    height: dp(65)
                    TitleLabel:
                        text: '4 NOMOR PILIHAN'
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: dp(420)
                    spacing: dp(7)
                    GoldCard:
                        height: dp(95)
                        Label:
                            id: number1
                            text: 'Nomor 1: Belum tersedia'
                            color: 1, 1, 1, 1
                        GoldButton:
                            text: 'SALIN'
                            size_hint_y: None
                            height: dp(30)
                            id: copy1
                            disabled: True
                            on_release: app.copy_number(0)
                        GoldButton:
                            text: 'CEK SMS / OTP'
                            size_hint_y: None
                            height: dp(30)
                            on_release: app.check_sms(0)
                    GoldCard:
                        height: dp(95)
                        Label:
                            id: number2
                            text: 'Nomor 2: Belum tersedia'
                            color: 1, 1, 1, 1
                        GoldButton:
                            id: copy2
                            text: 'SALIN'
                            size_hint_y: None
                            height: dp(30)
                            disabled: True
                            on_release: app.copy_number(1)
                        GoldButton:
                            text: 'CEK SMS / OTP'
                            size_hint_y: None
                            height: dp(30)
                            on_release: app.check_sms(1)
                    GoldCard:
                        height: dp(95)
                        Label:
                            id: number3
                            text: 'Nomor 3: Belum tersedia'
                            color: 1, 1, 1, 1
                        GoldButton:
                            id: copy3
                            text: 'SALIN'
                            size_hint_y: None
                            height: dp(30)
                            disabled: True
                            on_release: app.copy_number(2)
                        GoldButton:
                            text: 'CEK SMS / OTP'
                            size_hint_y: None
                            height: dp(30)
                            on_release: app.check_sms(2)
                    GoldCard:
                        height: dp(95)
                        Label:
                            id: number4
                            text: 'Nomor 4: Belum tersedia'
                            color: 1, 1, 1, 1
                        GoldButton:
                            id: copy4
                            text: 'SALIN'
                            size_hint_y: None
                            height: dp(30)
                            disabled: True
                            on_release: app.copy_number(3)
                        GoldButton:
                            text: 'CEK SMS / OTP'
                            size_hint_y: None
                            height: dp(30)
                            on_release: app.check_sms(3)
                GoldCard:
                    size_hint_y: None
                    height: dp(145)
                    TitleLabel:
                        text: 'HASIL SMS / OTP'
                    SmallLabel:
                        id: sms_result
                        text: 'Pilih CEK SMS / OTP pada nomor yang ingin diperiksa.'
                GoldCard:
                    height: dp(80)
                    TitleLabel:
                        text: 'STATUS GACHA'
                    SmallLabel:
                        id: status_sms
                        text: 'Menunggu nomor dipilih.'
                GoldButton:
                    text: 'UBAH 4 NOMOR'
                    size_hint_y: None
                    height: dp(52)
                    on_release: app.load_numbers()
                GoldButton:
                    text: 'KEMBALI KE DASHBOARD'
                    size_hint_y: None
                    height: dp(45)
                    on_release: app.go('dashboard')

<WalletScreen>:
    name: 'wallet'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(12)
        spacing: dp(10)
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            GoldButton:
                text: '< KEMBALI'
                size_hint_x: .35
                on_release: app.go('dashboard')
            TitleLabel:
                text: 'ADMIN WALLET'
        GoldCard:
            height: dp(145)
            TitleLabel:
                text: 'SALDO ADMIN'
            Label:
                id: balance
                text: 'Belum terhubung'
                color: 1, .85, .45, 1
                font_size: '23sp'
            SmallLabel:
                text: 'Saldo akan ditampilkan dari akun resmi.'
        GoldButton:
            text: 'PERBARUI SALDO'
            size_hint_y: None
            height: dp(50)
            on_release: app.refresh_wallet()
        GoldButton:
            text: 'WITHDRAW'
            size_hint_y: None
            height: dp(50)
            on_release: app.withdraw()
        SmallLabel:
            text: 'Menu ini hanya untuk akun dengan hak admin.'
'''

class LoginScreen(Screen):
    pass

class DashboardScreen(Screen):
    pass

class GachaScreen(Screen):
    pass

class WalletScreen(Screen):
    pass


class DanzyxApp(App):
    def build(self):
        self.role = None
        self.token = None
        self.numbers = []
        self.root = Builder.load_string(KV)
        return self.root

    def message(self, title, message):
        Popup(
            title=title,
            content=Label(text=message, color=GOLD),
            size_hint=(.88, .38)
        ).open()

    def login(self, username, password):
        if not username or not password:
            self.message('Login', 'Isi username dan password terlebih dahulu.')
            return

        if not API_BASE:
            self.message(
                'Server belum tersedia',
                'Login belum dapat digunakan. Server autentikasi harus dibuat terlebih dahulu.'
            )
            return

        try:
            response = requests.post(
                API_BASE.rstrip('/') + '/api/login',
                json={'username': username, 'password': password},
                timeout=15
            )
            data = response.json()

            if response.ok and data.get('ok') and data.get('token'):
                self.token = data['token']
                self.role = data.get('role', 'member')
                self.go('dashboard')
            else:
                self.message('Login gagal', data.get('message', 'Akun tidak valid.'))
        except Exception:
            self.message('Koneksi gagal', 'Tidak dapat menghubungi server login.')

    def open_admin(self):
        from kivy.utils import platform
        import webbrowser
        webbrowser.open('https://t.me/DanzyxXPanel')

    def go(self, screen):
        self.root.current = screen

    def logout(self):
        self.token = None
        self.role = None
        self.root.current = 'login'

    def open_gacha(self):
        self.go('gacha')

    def load_numbers(self):
        if not API_BASE or not self.token:
            self.message("Belum terhubung", "Silakan login kembali.")
            return

        screen = self.root.get_screen("gacha")
        ids = screen.ids

        for i in range(1, 5):
            ids[f"number{i}"].text = f"Nomor {i}: Memuat..."
            ids[f"copy{i}"].disabled = True

        ids.status_sms.text = "Mengambil semua nomor dari server..."

        try:
            headers = {"Authorization": "Bearer " + self.token}
            all_numbers = []
            last_page = 1

            for page in range(1, 101):
                response = requests.get(
                    API_BASE.rstrip("/") + "/api/numbers",
                    params={"page": page, "per_page": 100},
                    headers=headers,
                    timeout=25
                )

                data = response.json()

                if not response.ok or data.get("success") is not True:
                    raise ValueError(data.get("message", "Gagal mengambil nomor."))

                page_numbers = data.get("data", [])
                if not isinstance(page_numbers, list):
                    raise ValueError("Format daftar nomor dari server tidak valid.")

                all_numbers.extend(page_numbers)

                pagination = data.get("pagination", {})
                last_page = max(1, int(pagination.get("last_page", 1)))

                if page >= last_page or not page_numbers:
                    break

            country = ids.country.text.strip().upper()

            if country and country != "SEMUA NEGARA":
                available = [
                    item for item in all_numbers
                    if country in str(item.get("range_name", "")).upper()
                ]
            else:
                available = all_numbers

            if not available:
                self.numbers = []
                for i in range(1, 5):
                    ids[f"number{i}"].text = f"Nomor {i}: Tidak tersedia"
                ids.status_sms.text = "Tidak ada nomor untuk negara ini."
                return

            self.numbers = random.sample(
                available, min(4, len(available))
            )

            for i in range(1, 5):
                if i <= len(self.numbers):
                    number = str(self.numbers[i-1].get("number", ""))
                    ids[f"number{i}"].text = f"Nomor {i}: {number}"
                    ids[f"copy{i}"].disabled = not bool(number)
                else:
                    ids[f"number{i}"].text = f"Nomor {i}: Tidak tersedia"

            ids.status_sms.text = (
                f"{len(self.numbers)} nomor berhasil dimuat dari "
                f"{len(available)} nomor tersedia. Menunggu SMS masuk."
            )

        except Exception as error:
            self.numbers = []
            ids.status_sms.text = "Gagal mengambil nomor."
            for i in range(1, 5):
                ids[f"number{i}"].text = f"Nomor {i}: Tidak tersedia"
                ids[f"copy{i}"].disabled = True
            self.message("Gagal mengambil nomor", str(error))

    def check_sms(self, index):
        if not self.token:
            self.message("Sesi berakhir", "Silakan login kembali.")
            return

        if index < 0 or index >= len(self.numbers):
            self.message("Nomor tidak tersedia", "Mulai Gacha terlebih dahulu.")
            return

        number = str(self.numbers[index].get("number", "")).strip()
        if not number:
            self.message("Nomor tidak tersedia", "Pilih nomor yang valid.")
            return

        ids = self.root.get_screen("gacha").ids
        ids.sms_result.text = f"Memeriksa SMS nomor {number}..."

        try:
            response = requests.get(
                API_BASE.rstrip("/") + "/api/messages",
                params={"number": number, "per_page": 50},
                headers={"Authorization": "Bearer " + self.token},
                timeout=25
            )

            data = response.json()

            if not response.ok or data.get("success") is not True:
                raise ValueError(data.get("message", "Gagal mengambil SMS."))

            messages = data.get("data", [])

            if not messages:
                ids.sms_result.text = (
                    f"Belum ada SMS masuk untuk nomor {number}."
                )
                return

            sms = messages[0]
            body = str(sms.get("message", ""))
            sender = str(sms.get("source", "Tidak diketahui"))
            received = str(sms.get("received_at", "Tidak diketahui"))

            import re
            codes = re.findall(r"(?<!\\d)\\d{4,8}(?!\\d)", body)
            otp = codes[0] if codes else "Tidak ditemukan"

            ids.sms_result.text = (
                f"Nomor: {number}\n"
                f"Pengirim: {sender}\n"
                f"OTP: {otp}\n"
                f"Pesan: {body}\n"
                f"Waktu: {received}"
            )

        except Exception as error:
            ids.sms_result.text = "Gagal memeriksa SMS."
            self.message("Pengecekan SMS gagal", str(error))

    def copy_number(self, index):
        if index < 0 or index >= len(self.numbers):
            return

        number = str(self.numbers[index].get("number", ""))
        if not number:
            self.message("Salin nomor", "Nomor tidak tersedia.")
            return

        Clipboard.copy(number)
        self.message("Berhasil", "Nomor berhasil disalin.")


    def open_wallet(self):
        if self.role != 'admin':
            self.message('Akses ditolak', 'Menu wallet hanya untuk admin.')
            return
        self.go('wallet')

    def refresh_wallet(self):
        if not API_BASE or not self.token:
            self.message('Saldo', 'Server saldo belum tersambung.')
            return
        self.message('Saldo', 'Endpoint saldo resmi belum dikonfigurasi.')

    def withdraw(self):
        if self.role != 'admin':
            self.message('Akses ditolak', 'Hanya admin yang dapat mengakses menu ini.')
            return
        self.message(
            'Withdraw',
            'Fitur penarikan menunggu konfirmasi dukungan resmi dari penyedia.'
        )


DanzyxApp().run()
