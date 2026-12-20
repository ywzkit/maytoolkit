"""Buat assets/icon.ico & icon.png: kartu foto (matahari + gunung) + badge play = "gambar + video".

    uv run python scripts/make_icon.py

Ganti dengan icon lain kapan saja (nama file tetap: assets/icon.ico & assets/icon.png).
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "assets"
S = 1024  # kanvas kerja; di-downscale agar halus


def gradient(size: int, c1: tuple, c2: tuple) -> Image.Image:
    """Gradasi diagonal kiri-atas (c1) -> kanan-bawah (c2)."""
    v = Image.linear_gradient("L").resize((size, size))
    h = v.transpose(Image.Transpose.ROTATE_90).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    mask = ImageChops.add(h, v, scale=2)
    return Image.composite(Image.new("RGB", (size, size), c2), Image.new("RGB", (size, size), c1), mask)


def shadow(layer: Image.Image, offset=(0, 26), blur=28, opacity=95) -> Image.Image:
    a = layer.getchannel("A").point(lambda p: p * opacity // 255)
    sh = Image.new("RGBA", layer.size, (20, 10, 60, 0))
    sh.putalpha(a)
    sh = ImageChops.offset(sh, *offset)
    return sh.filter(ImageFilter.GaussianBlur(blur))


def make_master() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # latar: squircle gradasi biru -> ungu
    bg = gradient(S, (56, 189, 248), (124, 58, 237)).convert("RGBA")
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((28, 28, S - 28, S - 28), radius=232, fill=255)
    img.paste(bg, (0, 0), mask)

    # kartu foto (miring sedikit)
    cw, ch = 640, 480
    card = Image.new("RGBA", (cw + 120, ch + 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    ox, oy = 60, 60
    d.rounded_rectangle((ox, oy, ox + cw, oy + ch), radius=56, fill=(250, 251, 255, 255))
    px0, py0, px1, py1 = ox + 38, oy + 38, ox + cw - 38, oy + ch - 38
    photo = gradient(max(cw, ch), (186, 230, 253), (224, 231, 255)).crop((0, 0, px1 - px0, py1 - py0)).convert("RGBA")
    pm = Image.new("L", photo.size, 0)
    ImageDraw.Draw(pm).rounded_rectangle((0, 0, photo.width, photo.height), radius=30, fill=255)
    pd = ImageDraw.Draw(photo)
    w, h = photo.size
    pd.ellipse((w * 0.62, h * 0.12, w * 0.62 + 92, h * 0.12 + 92), fill=(251, 191, 36, 255))          # matahari
    pd.polygon([(0, h), (0, h * 0.70), (w * 0.26, h * 0.34), (w * 0.52, h * 0.78), (w * 0.60, h)],
               fill=(99, 102, 241, 255))                                                                # gunung belakang
    pd.polygon([(w * 0.34, h), (w * 0.68, h * 0.46), (w, h * 0.80), (w, h)], fill=(124, 58, 237, 255))  # gunung depan
    card.paste(photo, (px0, py0), pm)
    card = card.rotate(8, resample=Image.Resampling.BICUBIC)
    pos = (112, 150)
    img.alpha_composite(shadow(card), pos)
    img.alpha_composite(card, pos)

    # badge play (kanan-bawah)
    r = 205
    cx, cy = 705, 690
    badge = Image.new("RGBA", (2 * r + 80, 2 * r + 80), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    c = r + 40
    g = gradient(2 * r, (251, 113, 133), (244, 63, 94)).convert("RGBA")
    gm = Image.new("L", g.size, 0)
    ImageDraw.Draw(gm).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    bd.ellipse((c - r - 16, c - r - 16, c + r + 16, c + r + 16), fill=(255, 255, 255, 255))   # cincin putih
    badge.paste(g, (c - r, c - r), gm)
    tri = r * 0.62
    bd.polygon([(c - tri * 0.42, c - tri * 0.62), (c - tri * 0.42, c + tri * 0.62), (c + tri * 0.66, c)],
               fill=(255, 255, 255, 255))
    bpos = (cx - c, cy - c)
    img.alpha_composite(shadow(badge, (0, 20), 22, 110), bpos)
    img.alpha_composite(badge, bpos)
    return img


def main() -> None:
    OUT.mkdir(exist_ok=True)
    master = make_master()
    master.resize((256, 256), Image.Resampling.LANCZOS).save(OUT / "icon.png")
    sizes = [16, 24, 32, 48, 64, 128, 256]
    master.save(OUT / "icon.ico", sizes=[(s, s) for s in sizes])
    print("icon dibuat di", OUT)


if __name__ == "__main__":
    main()
