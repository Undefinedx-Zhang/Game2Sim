"""Procedural materials. These only write texture memory, never state or contacts."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def wood(rng, n, colour):
    y, x = np.mgrid[:n, :n] / n
    grain = (
        y * 52
        + 1.2 * np.sin(6.28 * x + 3 * np.cos(12.56 * y))
        + 0.35 * np.sin(x * 18.85 + y * 6.28)
    )
    r = grain + np.sin(6.28 * grain) * 0.12
    tone = (
        1
        + 0.115 * np.sin(6.28 * r)
        + 0.065 * np.sin(18.85 * grain)
        + 0.18 * np.sin(12.56 * y + x * 6.28)
    )
    tone += rng.normal(0, 0.075, (n, n))
    tone += rng.normal(0, 0.045, (n, 1))
    return np.clip(tone[..., None] * colour, 0, 255).astype("uint8")


def make(name, n):
    rng = np.random.default_rng(310 + sum(map(ord, name)))
    if name == "oak":
        return wood(rng, n, [127, 75, 45])
    if name == "walnut":
        return wood(rng, n, [93, 50, 29])
    if name == "paper":
        return pad(n)
    if name == "cloth":
        return felt(n, rng)
    if name.startswith("ivory"):
        a = Image.fromarray(wood(rng, n, [218, 178, 115]))
        dr = ImageDraw.Draw(a)
        dr.rounded_rectangle(
            (8, 8, n - 8, n - 8), radius=24, outline="#532c19", width=5
        )
        dr.rounded_rectangle(
            (16, 16, n - 16, n - 16), radius=19, outline="#fff1bd", width=2
        )
        dr.text(
            (n // 2, n // 2 - 7),
            name[-1],
            font=ImageFont.load_default(size=172),
            fill="#2e1a12",
            anchor="mm",
            stroke_width=5,
        )
        dr.line((108, 224, 148, 224), fill="#512610", width=5)
        return np.rot90(np.array(a))
    raise ValueError(name)


def paint(m):
    for i in range(m.ntex):
        tex = m.texture(i)
        img = make(tex.name, int(m.tex_width[i]))
        a = m.tex_adr[i]
        m.tex_data[a : a + img.size] = img.ravel()
    return m


def felt(n, rng):
    # Draw directly in millimetres in the player plane and convert to box UVs.
    xsize = 2184
    ysize = 1520
    z = rng.normal(1, 0.115, (ysize, xsize))
    z[::2, ::2] *= 0.82
    z[1::2, 1::2] *= 0.86
    z[::3] += 0.05
    y, x = np.ogrid[-1 : 1 : ysize * 1j, -1 : 1 : xsize * 1j]
    z *= 1 - 0.2 * (x * x + y * y)
    a = Image.fromarray(np.clip(z[..., None] * [33, 105, 89], 0, 255).astype("uint8"))
    dr = ImageDraw.Draw(a)
    brass = "#d4b882"

    def label(x, y, msg, size, colour=brass):
        dr.text(
            (x, y),
            msg,
            font=ImageFont.load_default(size=size),
            fill=colour,
            anchor="mm",
        )

    dr.rounded_rectangle((32, 32, xsize - 32, ysize - 32), 24, outline=brass, width=3)
    dr.rounded_rectangle(
        (41, 41, xsize - 41, ysize - 41), 22, outline="#988358", width=2
    )
    for k in range(65, 2115, 17):
        dr.line((k, 22, k + 7, 22), fill="#98aa90", width=2)
        dr.line((k, 1498, k + 7, 1498), fill="#98aa90", width=2)
    for y in (380, 1140):
        for i in range(9):
            x = xsize // 2 + (i - 4) * 224
            dr.rounded_rectangle(
                (x - 100, y - 123, x + 100, y + 123), 17, outline=brass, width=4
            )
            dr.rounded_rectangle(
                (x - 94, y - 117, x + 94, y + 117), 13, outline="#88ad91", width=2
            )
            label(x, y, str(i + 1), 74, "#8baf91")
            dr.polygon(
                [(x, y - 92), (x - 8, y - 84), (x, y - 76), (x + 8, y - 84)], fill=brass
            )
    for y, txt in [(145, "O P E N"), (1375, "C L O S E D")]:
        label(1092, y, txt, 46)
        for x1, x2 in ((190, 887), (1297, 1994)):
            dr.line((x1, y, x2, y), fill=brass, width=3)
            for x in (x1, x2):
                dr.polygon([(x, y - 9), (x - 9, y), (x, y + 9), (x + 9, y)], fill=brass)
    label(555, 751, "SHUT THE BOX", 80)
    label(555, 842, "-   N I N E   T I L E S   -", 34)
    dr.line((220, 677, 890, 677), fill=brass, width=3)
    dr.line((220, 904, 890, 904), fill=brass, width=3)
    label(1620, 888, "D I C E", 32)
    return np.rot90(np.asarray(a.resize((n, n))))


def pad(n):
    a = Image.new("RGB", (n, n), "#f2dfb7")
    dr = ImageDraw.Draw(a)
    for y in range(15, 255, 16):
        dr.line((15, y, 240, y), fill="#b7b19c")
    dr.line((45, 10, 45, 250), fill="#c98c7d")
    dr.text(
        (50, 20),
        "SCORE    /    09",
        font=ImageFont.load_default(size=13),
        fill="#2c3b48",
    )
    for j, txt in enumerate(
        (
            "01       14",
            "02       09",
            "03       16",
            "04       05",
            "05       18",
            "06       02",
        )
    ):
        dr.text(
            (50, 51 + 32 * j), txt, font=ImageFont.load_default(size=16), fill="#39496c"
        )
    return np.rot90(np.asarray(a))
