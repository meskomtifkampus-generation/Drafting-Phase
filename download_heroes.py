# Download portrait hero MLBB ke folder heroes/ dengan nama file yang sesuai overlay.
# Jalankan: python download_heroes.py   (butuh internet, Python 3, tanpa library tambahan)
# Kalau Pillow terinstall (pip install pillow), gambar otomatis dikonversi ke PNG asli.
import json, os, re, io, urllib.request

JSON_URL = ("https://gist.githubusercontent.com/vsec7/73c6dedea092fca8e0a94d448000226c/"
            "raw/ae35324ad67cff78ef09743d533bf108bd810861/mlbb-hero.json")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heroes")
os.makedirs(OUT, exist_ok=True)
HDR = {"User-Agent": "Mozilla/5.0"}

def get(url):
    req = urllib.request.Request(url.strip(), headers=HDR)
    return urllib.request.urlopen(req, timeout=30).read()

try:
    from PIL import Image
except ImportError:
    Image = None
    print("(Pillow tidak ada: file disimpan apa adanya dengan ekstensi .png, tetap bisa tampil di browser)")

heroes = json.loads(get(JSON_URL))["data"]
ok, fail = 0, []
for h in heroes:
    name = h["hero_name"]
    fn = re.sub(r"[^a-z0-9]", "", name.lower()) + ".png"
    try:
        data = get(h["portrait"])
        path = os.path.join(OUT, fn)
        if Image:
            Image.open(io.BytesIO(data)).convert("RGBA").save(path, "PNG")
        else:
            open(path, "wb").write(data)
        ok += 1
        print("OK  ", name, "->", fn)
    except Exception as e:
        fail.append(name)
        print("GAGAL", name, e)

print(f"\nSelesai: {ok} berhasil, {len(fail)} gagal")
if fail:
    print("Gagal:", ", ".join(fail), "(gambar dummy tetap dipakai untuk hero ini)")
print("Hero yang rilis setelah Chip (mis. Zhuxin, Suyou, Lukas, Kalea, Zetian, Obsidia, Sora)"
      " tidak ada di data ini, isi manual.")
