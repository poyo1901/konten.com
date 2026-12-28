#!/usr/bin/env python3
"""Alat potong kantor klipper. Butuh ffmpeg dan Pillow.

  python3 alat/klip.py lembar VIDEO [--dari 0 --lama 40 --fps 1]   lembar gambar bertanda detik
  python3 alat/klip.py cek    campaign/NAMA/rencana-1.json         periksa rencana (dan hasil jika ada)
  python3 alat/klip.py rakit  campaign/NAMA/rencana-1.json         periksa lalu rakit video

Semua path di dalam rencana dihitung dari folder tempat rencana berada.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = ["/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "C:/Windows/Fonts/arialbd.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
TEPI = 60            # jarak minimum teks dari tepi kiri/kanan
AMAN_BAWAH = 0.80    # di bawah ini biasanya tertutup caption TikTok
KATA_PER_DETIK = 3.2 # batas wajar kecepatan narasi


def font(ukuran, pilihan=None):
    for f in ([pilihan] if pilihan else []) + FONT:
        if os.path.exists(f):
            return ImageFont.truetype(f, ukuran)
    sys.exit("Font tidak ditemukan. Isi \"font\" di rencana dengan path file .ttf/.otf.")


def info(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", str(video)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    return float(d["format"]["duration"]), d["streams"][0]["width"], d["streams"][0]["height"]


def rapi(teks):
    return " ".join(re.sub(r"[^\w\s]", " ", teks.lower()).split())


def tata(adegan, r):
    """Posisi tiap baris teks: (x, y, lebar, tinggi_baris, teks)."""
    label = adegan.get("label", False)
    f = font(76 if label else 88, r.get("font"))
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lebar = r.get("ukuran", [1080, 1920])[0]
    y, hasil = adegan.get("y", 270), []
    for t in adegan.get("teks") or []:
        w = d.textlength(t, font=f)
        hasil.append(((lebar - w) / 2, y, w, 108, t))
        y += 108
    return f, label, hasil


def cek(jalur):
    r, akar = json.loads(jalur.read_text(encoding="utf-8")), jalur.parent
    salah, ingat = [], []
    W, H = r.get("ukuran", [1080, 1920])
    adegan, total, luar, durasi = r["adegan"], 0, 0, {}
    for i, a in enumerate(adegan, 1):
        src = akar / a["sumber"]
        lama = a.get("durasi", a["ambil"])
        total += lama
        luar += lama if a.get("luar_materi") else 0
        if not src.exists():
            salah.append(f"Adegan {i}: file {a['sumber']} tidak ada")
        else:
            durasi.setdefault(src, info(src)[0])
            if a["mulai"] + a["ambil"] > durasi[src] + 0.05:
                salah.append(f"Adegan {i}: potongan melewati akhir video ({durasi[src]:.1f} detik)")
        for x, y, w, h, t in tata(a, r)[2]:
            if x < TEPI:
                salah.append(f"Adegan {i}: teks \"{t}\" terlalu lebar, pecah jadi dua baris")
            if y + h > H * AMAN_BAWAH:
                ingat.append(f"Adegan {i}: teks \"{t}\" terlalu bawah, bisa tertutup caption TikTok")
    lo, hi = r.get("durasi_min", 0), r.get("durasi_max", 1e9)
    if not lo <= total <= hi:
        salah.append(f"Durasi {total:.1f} detik di luar syarat {lo}-{hi} detik")
    batas = r.get("luar_materi_maks", 100)
    if total and luar / total * 100 > batas:
        salah.append(f"Footage luar materi {luar / total:.0%}, batasnya {batas}%")

    narasi = sorted(r.get("narasi", []), key=lambda n: n["detik"])
    layar = rapi(" ".join(t for a in adegan for t in a.get("teks") or []))
    suara = rapi(" ".join(n["teks"] for n in narasi))
    caption = rapi(r.get("caption", ""))
    tempat = {"layar": layar, "narasi": suara, "caption": caption}
    for w in r.get("wajib", []):
        for di in w["di"]:
            if rapi(w["teks"]) not in tempat[di]:
                salah.append(f"\"{w['teks']}\" wajib ada di {di}")
    for l in r.get("larangan", []):
        for di, isi in tempat.items():
            if re.search(rf"\b{re.escape(rapi(l))}\b", isi):
                salah.append(f"Kata terlarang \"{l}\" ada di {di}")
    for i, n in enumerate(narasi):
        akhir = narasi[i + 1]["detik"] if i + 1 < len(narasi) else total
        sela, kata = akhir - n["detik"], len(n["teks"].split())
        if sela <= 0 or kata / sela > KATA_PER_DETIK:
            ingat.append(f"Narasi detik {n['detik']}: {kata} kata dalam {max(sela, 0):.1f} detik, terlalu cepat")
    hasil = akar / r["keluaran"]
    if hasil.exists():
        d, w, h = info(hasil)
        if (w, h) != (W, H) or abs(d - total) > 0.3:
            ingat.append(f"{r['keluaran']} tidak sama dengan rencana, rakit ulang")
    print(f"{jalur}: {len(adegan)} adegan, {total:.1f} detik")
    for s in salah: print("  SALAH ", s)
    for s in ingat: print("  INGAT ", s)
    if not salah: print("  Lolos cek otomatis. Tetap tonton videonya sampai habis.")
    return r, akar, not salah


def rakit(jalur):
    r, akar, lolos = cek(jalur)
    if not lolos:
        sys.exit(1)
    W, H = r.get("ukuran", [1080, 1920])
    keluar = akar / r["keluaran"]
    keluar.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        def satu(p):
            i, a = p
            gambar = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(gambar)
            f, label, baris = tata(a, r)
            for x, y, w, h, t in baris:
                if label:
                    d.rounded_rectangle((x - 28, y - 8, x + w + 28, y + h - 4), 20, fill=r.get("warna_label", "#EE541C"))
                    d.text((x, y), t, font=f, fill="white")
                else:
                    d.text((x, y), t, font=f, fill="white", stroke_width=8, stroke_fill="#141414")
            gambar.save(f"{tmp}/{i}.png")
            lama = a.get("durasi", a["ambil"])
            # Diperlambat paling banyak 2,2x; sisanya frame terakhir ditahan.
            laju = min(lama / a["ambil"], 2.2)
            fc = (f"[0:v]setpts={laju}*(PTS-STARTPTS),scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={W}:{H},fps=30,setsar=1,tpad=stop_mode=clone:stop_duration={lama}[v];[v][1:v]overlay=0:0,format=yuv420p")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a["mulai"]), "-t", str(a["ambil"]),
                            "-i", str(akar / a["sumber"]), "-i", f"{tmp}/{i}.png", "-filter_complex", fc, "-an",
                            "-frames:v", str(round(lama * 30)), "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                            "-threads", "1", f"{tmp}/{i}.mp4"], check=True)
        with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
            list(ex.map(satu, enumerate(r["adegan"])))
        Path(tmp, "daftar.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(r["adegan"]))))
        # Trek suara sengaja kosong: narasi dan musik ditambahkan di TikTok.
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{tmp}/daftar.txt", "-f", "lavfi", "-i",
                        "anullsrc=r=44100:cl=stereo", "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags",
                        "+faststart", str(keluar)], check=True)
    print("Jadi:", keluar)
    lembar(keluar, 0, info(keluar)[0], 2)


def lembar(video, dari, lama, fps):
    video = Path(video)
    lama = min(lama, info(video)[0] - dari)
    n = max(1, int(lama * fps))
    if n > 60:
        sys.exit(f"{n} gambar terlalu banyak untuk satu lembar. Perkecil --lama atau --fps.")
    keluar = video.with_name(f"lembar-{video.stem}-{dari:g}.jpg")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(dari), "-t", str(lama), "-i", str(video), "-vf",
                        f"fps={fps},scale=220:-2", f"{tmp}/%04d.png"], check=True)
        g = [Image.open(p).convert("RGB") for p in sorted(Path(tmp).glob("*.png"))]
        w, h = g[0].size
        papan, f = Image.new("RGB", (w * 8, h * -(-len(g) // 8))), font(22)
        for i, im in enumerate(g):
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 76, 28), fill="black")
            d.text((4, 1), f"{dari + i / fps:.1f}", font=f, fill="yellow")
            papan.paste(im, (i % 8 * w, i // 8 * h))
        papan.save(keluar, quality=85)
    print("Lembar:", keluar)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="perintah", required=True)
    for n in ("cek", "rakit"):
        s.add_parser(n).add_argument("rencana", type=Path)
    l = s.add_parser("lembar"); l.add_argument("video", type=Path)
    l.add_argument("--dari", type=float, default=0); l.add_argument("--lama", type=float, default=40); l.add_argument("--fps", type=float, default=1)
    a = p.parse_args()
    if a.perintah == "lembar": lembar(a.video, a.dari, a.lama, a.fps)
    elif a.perintah == "rakit": rakit(a.rencana)
    else: sys.exit(0 if cek(a.rencana)[2] else 1)
