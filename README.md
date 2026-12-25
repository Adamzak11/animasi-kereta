# animasi-kereta

Animasi kereta gaya wallpaper vector (9:16, 1080x1920, 30 fps): Nissan GT-R R35 putih, malam di KL.
Semua dilukis sebagai path vector dan dianimasikan ikut layer melalui kod.

Hasil: `out/gtr35-malam-kl.mp4`

## Bina semula

    pip install numpy scipy opencv-python-headless pillow
    cd src && ./build.sh

Perlu juga `ffmpeg`, dan `node` dengan `playwright` (Chromium).

## Fail

| Fail | Fungsi |
|---|---|
| `src/vec.py` | "Pen tool": senarai titik jadi path SVG licin |
| `src/car_front.py`, `src/car_rear.py` | Lukisan kereta (warna: `W0`-`W4`, plat: cari `GTR`) |
| `src/wheel.py` | Rim |
| `src/world.py` | Skyline KL, pokok, tepi jalan, kedai, watak |
| `src/render.py` | Kamera, gerakan, cahaya. Susunan babak dalam `SHOTS` |
| `src/music.py` | Muzik dan bunyi enjin (synth, asli) |

## Rujukan

Bentuk kereta di-trace dari dua foto CC0 di Wikimedia Commons:
"Nissan 4BA-R35 GT-R Black edition (23112610410)" dan "(23112610415)".
