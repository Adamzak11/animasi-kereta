# animasi-kereta

Animasi kereta gaya wallpaper vector 2D (9:16, 1080x1920, 30 fps, 44 saat): Nissan GT-R R35 putih, malam di KL.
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
| `src/world.py` | Bangunan KL, tepi jalan, tiang lampu, kedai, watak |
| `src/bg.py` | Langit + bangunan + pokok jadi satu jalur latar bertekstur |
| `src/render.py` | Gelongsor layer, jalan, lampu, pudar babak. Susunan babak dalam `SHOTS`, teks LED dalam `LEDS` |
| `src/music.py` | Muzik dan bunyi enjin (synth, asli) |

## Rujukan

Bentuk kereta di-trace dari dua foto CC0 di Wikimedia Commons:
"Nissan CBA-R35 GT-R Premium edition (23090315542)" (depan) dan
"Nissan DBA-R35 GT-R Pure edition (23102912504)" (belakang).
