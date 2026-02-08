import time
import csv
import requests
import json
import signal
import sys

# Endpoint
DATA_URL = "https://matchapro.web.bps.go.id/direktori-usaha/data"
REFERER = "https://matchapro.web.bps.go.id/direktori-usaha"


def load_cookies(path="cookies.json"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            cookie_data = json.load(f)
    except FileNotFoundError:
        return {}

    cookies = {}
    if isinstance(cookie_data, dict) and "cookies" in cookie_data:
        for c in cookie_data["cookies"]:
            if "matchapro.web.bps.go.id" in c.get("domain", ""):
                cookies[c["name"]] = c["value"]
    else:
        # support list of cookie objects
        for c in cookie_data:
            if "domain" in c and "matchapro.web.bps.go.id" in c.get("domain", ""):
                cookies[c["name"]] = c["value"]

    return cookies


def ambil_semua_data(on_batch=None):
    cookies = load_cookies()

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0",
        "X-Requested-With": "XMLHttpRequest",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Referer": REFERER,
    })

    if cookies:
        session.cookies.update(cookies)

    # Try to find CSRF token from cookies, otherwise perform a GET to obtain it
    token = cookies.get("XSRF-TOKEN") or cookies.get("_token") or cookies.get("csrf-token")
    if not token:
        try:
            session.get(REFERER, timeout=15)
        except Exception:
            pass
        token = session.cookies.get("XSRF-TOKEN") or session.cookies.get("_token") or session.cookies.get("csrf-token")

    if token:
        session.headers.update({"X-XSRF-TOKEN": token})

    start = 0
    length = 200
    semua = []

    print("🚀 Mulai ekstraksi data...")

    while True:
        payload = {
    "draw": "1",
    "columns[0][data]": "idsbr",
    "columns[0][name]": "idsbr",
    "columns[0][searchable]": "true",
    "columns[0][orderable]": "false",
    "columns[0][search][value]": "",
    "columns[0][search][regex]": "false",
    "columns[1][data]": "nama_usaha",
    "columns[1][name]": "nama_usaha",
    "columns[1][searchable]": "true",
    "columns[1][orderable]": "false",
    "columns[1][search][value]": "",
    "columns[1][search][regex]": "false",
    "columns[2][data]": "alamat_usaha",
    "columns[2][name]": "alamat_usaha",
    "columns[2][searchable]": "true",
    "columns[2][orderable]": "false",
    "columns[2][search][value]": "",
    "columns[2][search][regex]": "false",
    "columns[3][data]": "kode_wilayah",
    "columns[3][name]": "kode_wilayah",
    "columns[3][searchable]": "true",
    "columns[3][orderable]": "false",
    "columns[3][search][value]": "",
    "columns[3][search][regex]": "false",
    "columns[4][data]": "status_perusahaan",
    "columns[4][name]": "status_perusahaan",
    "columns[4][searchable]": "true",
    "columns[4][orderable]": "false",
    "columns[4][search][value]": "",
    "columns[4][search][regex]": "false",
    "columns[5][data]": "kegiatan_usaha",
    "columns[5][name]": "kegiatan_usaha",
    "columns[5][searchable]": "true",
    "columns[5][orderable]": "false",
    "columns[5][search][value]": "",
    "columns[5][search][regex]": "false",
    "columns[6][data]": "skala_usaha",
    "columns[6][name]": "skala_usaha",
    "columns[6][searchable]": "true",
    "columns[6][orderable]": "false",
    "columns[6][search][value]": "",
    "columns[6][search][regex]": "false",
    "columns[7][data]": "",
    "columns[7][name]": "status_locked",
    "columns[7][searchable]": "true",
    "columns[7][orderable]": "false",
    "columns[7][search][value]": "",
    "columns[7][search][regex]": "false",
    "columns[8][data]": "",
    "columns[8][name]": "history_profiling",
    "columns[8][searchable]": "true",
    "columns[8][orderable]": "false",
    "columns[8][search][value]": "",
    "columns[8][search][regex]": "false",
    "columns[9][data]": "sumber_data",
    "columns[9][name]": "sumber_data",
    "columns[9][searchable]": "true",
    "columns[9][orderable]": "false",
    "columns[9][search][value]": "",
    "columns[9][search][regex]": "false",
    "columns[10][data]": "action",
    "columns[10][name]": "action",
    "columns[10][searchable]": "false",
    "columns[10][orderable]": "false",
    "columns[10][search][value]": "",
    "columns[10][search][regex]": "false",
    "start": "0",
    "length": "10",
    "search[value]": "",
    "search[regex]": "false",
    "_token": "9jISnA58LYJqTfYEh8AbxoQDPkQd7aqRm8jTepy2",
    "kategori": "",
    "kbli": "",
    "provinsi": "108",
    "kabupaten": "2229",
    "kecamatan": "",
    "desa": "",
    "rtotal": "0"
}
        try:
            r = session.post(DATA_URL, data=payload, timeout=20)
        except requests.RequestException as e:
            raise SystemExit(f"Request error: {e}")

        if r.status_code == 419:
            raise Exception("CSRF/session expired. Login ulang diperlukan.")

        if r.status_code != 200:
            raise Exception(f"Request gagal: {r.status_code}")

        try:
            j = r.json()
        except ValueError:
            raise Exception("Response bukan JSON — kemungkinan halaman login atau blokir")

        rows = j.get("data", [])
        if not rows:
            break
            
        semua.extend(rows)
        if on_batch:
            try:
                on_batch(semua)
            except Exception:
                pass
        start += length
        print(f"📦 Total terkumpul: {len(semua)}")
        time.sleep(0.3)

    print(f"🎉 Selesai. Total data: {len(semua)}")
    return semua


def simpan_csv(data, path="data_usaha.csv"):
    if not data:
        print("Tidak ada data untuk disimpan.")
        return

    keys = list(data[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)

    print(f"💾 Data disimpan ke {path}")


if __name__ == "__main__":
    partial_data = []

    def _on_batch(data):
        nonlocal_partial = data
        # update the outer-scope partial_data reference
        try:
            partial_data.clear()
            partial_data.extend(data)
        except Exception:
            pass

    def _save_and_exit(signum=None, frame=None):
        if partial_data:
            print("\n⚠️  Proses dihentikan — menyimpan data parsial...")
            try:
                simpan_csv(partial_data)
            except Exception as e:
                print(f"Gagal menyimpan data parsial: {e}")
        else:
            print("\n⚠️  Proses dihentikan — tidak ada data untuk disimpan.")
        sys.exit(0)

    signal.signal(signal.SIGINT, _save_and_exit)
    signal.signal(signal.SIGTERM, _save_and_exit)

    try:
        data = ambil_semua_data(on_batch=_on_batch)
    except KeyboardInterrupt:
        _save_and_exit()
    else:
        simpan_csv(data)
