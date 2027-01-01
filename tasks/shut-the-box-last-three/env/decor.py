"""All ornaments have zero mass and contact masks. Dynamics use the original solid faces."""

import xml.etree.ElementTree as ET


def decorate(p):
    w = p.find("worldbody")
    ET.SubElement(
        w,
        "camera",
        name="player",
        pos=".89 -.095 .79",
        xyaxes=".22 .976 0 -.85 .192 .49",
        fovy="38",
    )
    hand = p.find(".//body[@name='hand']")
    ET.SubElement(
        hand,
        "camera",
        name="wrist",
        pos="-.106 0 .023",
        xyaxes="0 1 0 .63 0 -.776",
        fovy="78",
    )
    ET.SubElement(
        w,
        "light",
        pos=".76 -.27 .86",
        dir="-.25 .31 -.93",
        cutoff="50",
        diffuse=".74 .66 .54",
        specular=".35 .32 .23",
        attenuation="1 0 .2",
    )
    ET.SubElement(
        w,
        "light",
        pos=".32 .3 .7",
        dir=".1 -.45 -1",
        cutoff="62",
        castshadow="false",
        diffuse=".25 .29 .34",
        specular=".16 .16 .16",
        attenuation="1 0 .2",
    )
    v = ET.SubElement(p, "visual")
    ET.SubElement(v, "global", offwidth="1280", offheight="720")
    ET.SubElement(
        v,
        "headlight",
        ambient=".29 .29 .31",
        diffuse=".14 .14 .14",
        specular=".06 .06 .06",
    )
    ET.SubElement(v, "quality", shadowsize="3072", offsamples="4")
    ET.SubElement(v, "map", znear=".003", zfar="6", shadowscale="1.0")
    assets = p.find("asset")
    for name, sz, rep in [
        ("oak", 1024, "2 2"),
        ("walnut", 512, "1 1"),
        ("cloth", 1536, "1 1"),
        ("paper", 256, "1 1"),
    ] + [("ivory" + str(n), 256, "1 1") for n in range(1, 10)]:
        ET.SubElement(
            assets,
            "texture",
            name=name,
            type="2d",
            builtin="flat",
            width=str(sz),
            height=str(sz),
        )
        ET.SubElement(
            assets,
            "material",
            name=name,
            texture=name,
            texrepeat=rep,
            specular=".09" if name == "cloth" else ".23",
            shininess=".38",
        )
    for name, mat in [("surface", "cloth"), ("table", "oak")] + [
        (f"piece{n}", "walnut") for n in range(1, 10)
    ]:
        g = p.find(f".//geom[@name='{name}']")
        g.attrib.pop("rgba", None)
        g.set("material", mat)
    for name, colour, gloss in [
        ("brass", ".87 .61 .28", 0.85),
        ("rim", ".39 .22 .08", 0.75),
        ("bone", ".96 .90 .73", 0.33),
        ("ink", ".045 .075 .080", 0.39),
        ("tea", ".18 .07 .028", 0.82),
        ("red", ".68 .105 .05", 0.42),
        ("porcelain", ".71 .81 .78", 0.65),
        ("rubber", ".07 .065 .047", 0.12),
    ]:
        ET.SubElement(
            assets,
            "material",
            name=name,
            rgba=colour + " 1",
            specular=str(gloss),
            shininess=".54",
        )

    def shape(kind, mat, xyz, sz, parent=w, **attr):
        def v(a):
            return " ".join(str(k) for k in a)

        return ET.SubElement(
            parent,
            "geom",
            type=kind,
            material=mat,
            pos=v(xyz),
            size=v(sz),
            mass="0",
            contype="0",
            conaffinity="0",
            group="2",
            **attr,
        )

    def box(mat, x, y, z, a, b, c, parent=w, **kw):
        return shape("box", mat, (x, y, z), (a, b, c), parent, **kw)

    def disc(mat, x, y, z, r, h, parent=w, **kw):
        return shape("cylinder", mat, (x, y, z), (r, h), parent, **kw)

    # Nine maple inlays on dark tiles. The physical contact box includes the face.
    for n in range(1, 10):
        t = w.find(f"body[@name='tile{n}']")
        box("ivory" + str(n), 0, 0, 0.0156, 0.0229, 0.0189, 0.00045, t)
        box("brass", 0, 0, 0.010, 0.02304, 0.01904, 0.00048, t)
        box("rim", 0, 0, -0.013, 0.02304, 0.01904, 0.0007, t)
    # Walnut case, mitred rail caps, brass hardware and felt liner.
    # Identical outer rail volumes constrain the arm in the rendered and replayed scene.
    for j, (x, y, a, b) in enumerate(
        [
            (0.27, 0, 0.010, 0.293),
            (0.67, 0, 0.010, 0.293),
            (0.47, -0.283, 0.19, 0.01),
            (0.47, 0.283, 0.19, 0.01),
        ]
    ):
        ET.SubElement(
            w,
            "geom",
            type="box",
            name="rail" + str(j),
            pos=f"{x} {y} .021",
            size=f"{a} {b} .019",
            group="3",
        )
    box("rubber", 0.47, 0, 0.002, 0.209, 0.293, 0.002)
    for sign in (-1, 1):
        x = 0.47 + sign * 0.200
        y = sign * 0.283
        box("walnut", x, 0, 0.021, 0.010, 0.293, 0.019)
        box("oak", x, 0, 0.039, 0.008, 0.291, 0.002)
        box("walnut", 0.47, y, 0.021, 0.190, 0.010, 0.019)
        box("oak", 0.47, y, 0.039, 0.19, 0.008, 0.002)
        box("brass", x, 0, 0.0411, 0.00075, 0.270, 0.00025)
        box("brass", 0.47, y, 0.0411, 0.177, 0.00075, 0.00025)
        box("rim", x - sign * 0.010, 0, 0.027, 0.001, 0.273, 0.001)
        box("rim", 0.47, y - sign * 0.010, 0.027, 0.19, 0.001, 0.001)
        for side in (-1, 1):
            box("brass", x, side * 0.270, 0.0415, 0.010, 0.023, 0.0007)
            box("brass", x - sign * 0.021, side * 0.283, 0.0415, 0.011, 0.010, 0.0007)
            box("brass", x + sign * 0.010, side * 0.270, 0.023, 0.0007, 0.023, 0.019)
            box("brass", x - sign * 0.011, side * 0.293, 0.023, 0.021, 0.0007, 0.019)
            for xx, yy in [(x, side * 0.259), (x - sign * 0.020, side * 0.283)]:
                disc("rim", xx, yy, 0.0423, 0.0025, 0.00035)
                box("ink", xx, yy, 0.0427, 0.0003, 0.0017, 0.00005, euler="0 0 .63")
    for yy in (-0.144, 0.144):
        box("brass", 0.681, yy, 0.022, 0.001, 0.021, 0.013)
        box("rim", 0.683, yy, 0.024, 0.001, 0.011, 0.011)
        box("brass", 0.685, yy, 0.024, 0.001, 0.008, 0.009)
        disc("brass", 0.684, yy, 0.019, 0.003, 0.017, euler="1.570796 0 0")
    # Plunger flange, moving key cap and two electronic dice.
    disc("rim", 0.47, 0, 0.029, 0.036, 0.003)
    disc("brass", 0.47, 0, 0.032, 0.034, 0.0015)
    disc("ink", 0.47, 0, 0.0335, 0.030, 0.0006)
    for dx in [-0.022, 0.022]:
        for dy in [-0.022, 0.022]:
            disc("rim", 0.47 + dx, dy, 0.0339, 0.0018, 0.0002)
    key = w.find("body[@name='key']")
    disc("red", 0, 0, 0.0055, 0.0269, 0.0007, key)
    disc("brass", 0, 0, 0.00625, 0.021, 0.0001, key)
    disc("red", 0, 0, 0.0064, 0.0198, 0.0001, key)
    for dx, dy in [(-0.008, -0.008), (0, 0), (0.008, 0.008)]:
        disc("bone", dx, dy, 0.0066, 0.003, 0.0002, key)
    box("rim", 0.464, 0.132, 0.027, 0.029, 0.056, 0.001)
    box("brass", 0.464, 0.132, 0.028, 0.027, 0.054, 0.0005)
    box("ink", 0.464, 0.132, 0.029, 0.026, 0.053, 0.0005)
    for side, y in enumerate((0.107, 0.157)):
        box("bone", 0.464, y, 0.0298, 0.020, 0.020, 0.0004)
        for i in range(9):
            disc(
                "ink",
                0.464 + (i // 3 - 1) * 0.0116,
                y + (i % 3 - 1) * 0.0116,
                0.0304,
                0.0036,
                0.00015,
                name=f"pip{side}_{i}",
            )
    # Desk dressing stays outside the robot tools' swept region.
    for y in [-0.766, -0.554, -0.342, -0.13, 0.082, 0.294, 0.506, 0.718]:
        box("rubber", 0.31, y, 0.0001, 0.848, 0.00045, 0.00009)
    mug = ET.SubElement(w, "body", name="mug", pos=".345 -.378 0")
    for mat, z, r, h in [
        ("walnut", 0.004, 0.074, 0.004),
        ("brass", 0.008, 0.071, 0.0006),
        ("walnut", 0.009, 0.069, 0.0005),
        ("porcelain", 0.011, 0.045, 0.002),
        ("porcelain", 0.053, 0.052, 0.041),
        ("bone", 0.094, 0.052, 0.001),
        ("tea", 0.095, 0.048, 0.0005),
        ("rim", 0.0956, 0.046, 0.0001),
        ("tea", 0.0959, 0.045, 0.0001),
    ]:
        disc(mat, 0, 0, z, r, h, mug)
    import math

    for j in range(15):
        a = (j + 0.5) * math.pi / 15
        shape(
            "capsule",
            "porcelain",
            (0, -0.05 - 0.031 * math.sin(a), 0.054 + 0.031 * math.cos(a)),
            (0.006, 0.0034),
            mug,
            euler=f"{a - math.pi / 2} 0 0",
        )
    book = ET.SubElement(w, "body", name="ledger", pos=".516 .421 0", euler="0 0 -.14")
    box("ink", 0, 0, 0.009, 0.125, 0.086, 0.009, book)
    box("bone", 0, 0, 0.018, 0.121, 0.081, 0.003, book)
    box("paper", 0, 0, 0.021, 0.120, 0.080, 0.0004, book)
    for j in range(14):
        xx = (j - 6.5) * 0.016
        disc("ink", xx, -0.073, 0.0215, 0.0027, 0.0002, book)
        disc("brass", xx, -0.080, 0.0225, 0.0015, 0.009, book, euler="1.570796 0 0")
    for x, mat, r, h in [
        (0.016, "ink", 0.005, 0.066),
        (-0.053, "brass", 0.0055, 0.003),
        (-0.062, "ink", 0.005, 0.006),
        (0.085, "brass", 0.0035, 0.005),
        (0.091, "ink", 0.001, 0.002),
    ]:
        disc(mat, x, 0.044 - x * 0.23, 0.027, r, h, book, zaxis="1 -.23 0")
