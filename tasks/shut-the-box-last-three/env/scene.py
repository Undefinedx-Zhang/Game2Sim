"""One MJCF for dynamics and both views."""

import xml.etree.ElementTree as ET
from pathlib import Path
from functools import lru_cache
import mujoco as mj
from env.layout import FELT, KEY, STEP

ROOT = Path(__file__).resolve().parents[1]
PANDA = ROOT / "downloads" / "franka_emika_panda"


def vec(items):
    return " ".join(str(i) for i in items)


@lru_cache(maxsize=1)
def model():
    p = ET.parse(PANDA / "panda.xml").getroot()
    p.find("compiler").set("meshdir", str(PANDA / "assets"))
    p.remove(p.find("keyframe"))
    p.find("option").attrib.update(timestep=str(STEP), cone="elliptic", impratio="10")
    for pad in p.iter("default"):
        if pad.get("class", "").startswith("fingertip_pad"):
            pad.find("geom").attrib.update(
                friction="2 .005 .0001", priority="1", solref=".004 1"
            )
    # Keep the tendon and force cap, increase the closing servo stiffness.
    p.find("./actuator/general[@name='actuator8']").attrib.update(
        gainprm="0.125490196 0 0", biasprm="0 -800 -19"
    )
    w = p.find("worldbody")
    ET.SubElement(
        w,
        "geom",
        name="surface",
        type="box",
        size=".19 .273 .013",
        pos=".47 0 .013",
        rgba=".04 .33 .22 1",
        solref=".005 1",
    )
    ET.SubElement(
        w,
        "geom",
        name="table",
        type="box",
        size=".85 .94 .045",
        pos=".31 0 -.045",
        rgba=".34 .2 .12 1",
    )
    key = ET.SubElement(w, "body", name="key", pos=vec((*KEY, FELT + 0.016)))
    ET.SubElement(
        key,
        "joint",
        type="slide",
        name="spring",
        axis="0 0 -1",
        stiffness="620",
        damping="6",
        range="0 .011",
    )
    ET.SubElement(
        key,
        "geom",
        name="cap",
        type="cylinder",
        size=".027 .006",
        mass=".04",
        rgba=".82 .23 .065 1",
        solref=".004 1",
    )
    for n in range(1, 10):
        tile = ET.SubElement(
            w, "body", name=f"tile{n}", pos=vec((0.375, (n - 5) * 0.056, FELT + 0.016))
        )
        ET.SubElement(tile, "freejoint", name=f"free{n}")
        ET.SubElement(
            tile,
            "geom",
            name=f"piece{n}",
            type="box",
            size=".023 .019 .016",
            mass=".035",
            rgba=".96 .74 .38 1",
            solref=".004 1",
        )
    from env.decor import decorate

    decorate(p)
    from env.finish import paint

    return paint(mj.MjModel.from_xml_string(ET.tostring(p, encoding="unicode")))
