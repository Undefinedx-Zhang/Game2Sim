"""Render a scored round from the archived plant states, including the wrist view."""
import argparse
import json
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg as ff
import mujoco as mj
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from env.scene import model
from env.views import Eyes

INK, PAPER, GOLD, MINT, GREY = "#102422", "#fffae9", "#f8bf69", "#83e4be", "#a7beb7"


@lru_cache(None)
def font(size):
    return ImageFont.load_default(size=size)


def frame(images, rec, i, plan, seed):
    canvas = Image.new("RGB", (1600, 900), INK)
    canvas.paste(Image.fromarray(images["player"]), (0, 90))
    canvas.paste(Image.fromarray(images["wrist"]), (1280, 90))
    dr = ImageDraw.Draw(canvas)

    def label(x, y, text, size=21, color=PAPER, anchor="lm"):
        dr.text((x, y), text, font=font(size), fill=color, anchor=anchor)

    def rule(y):
        dr.line((1304, y, 1576, y), fill="#416058", width=2)

    t = float(rec["time"][i])
    mask = int(rec["mask"][i])
    left = [n for n in range(1, 10) if mask & (1 << (n - 1))]
    penalty = int(rec["penalty"][i])
    dice = rec["dice"][i]
    end = rec["events"][-1]["event"]
    act = rec["action"][i]
    label(32, 45, "SHUT THE BOX", 35, GOLD)
    label(314, 45, "The last three", 30)
    label(750, 45, f"PLAN   {plan.upper()}", 22, MINT)
    label(950, 45, f"SEED   {seed}", 22)
    label(1130, 45, "1x", 22)
    label(1440, 45, "WRIST CAMERA", 20, GREY, "mm")
    label(1304, 373, "LAST ROLL", 18, GREY)
    label(1304, 418, f"{dice[0]} + {dice[1]}  =  {sum(dice)}" if any(dice) else "--", 37)
    rule(466)
    label(1304, 500, "OPEN TILES", 18, GREY)
    for n in range(1, 10):
        x = 1318 + (n - 1) * 30
        if n in left:
            dr.rounded_rectangle((x-13, 529, x+13, 568), 5, fill=GOLD)
        label(x, 548, str(n), 21, INK if n in left else "#718f88", "mm")
    rule(604)
    label(1304, 644, "PENALTY", 18, GREY)
    label(1576, 644, str(penalty), 36, PAPER, "rm")
    label(1304, 709, "SCORE", 18, GREY)
    label(1576, 709, f"{45-penalty} / 45", 32, MINT, "rm")
    rule(748)
    label(1304, 782, "SIM TIME", 18, GREY)
    label(1576, 782, f"{t:.2f} s", 22, PAPER, "rm")
    tools = [e["args"] for e in rec["events"] if e["t"] < max(0.001, round(t, 3)) and e["event"] == "tool"]
    tool = tools[-1]
    msg = "Press the key for a new roll."
    if tool[0] == "bank":
        take = " + ".join(map(str, tool[1:]))
        msg = f"Move {take} to the closed row."
        if left == [4, 5, 9] and sum(dice) == 9:
            keep = "4 and 5" if plan == "win" else "9"
            msg = f"Both choices total 9. Close {take} and leave {keep} open."
    if act == "end":
        act = end.replace("_", " ")
        if end == "shut":
            msg = "All nine tiles are closed. The penalty is zero."
        elif end == "no_move":
            msg = f"Only {left[0]} remains. The roll of {sum(dice)} cannot be used."
    dr.rectangle((0, 810, round(1599*t/rec["time"][-1]), 814), fill=GOLD)
    label(32, 855, act.upper(), 24, MINT if end != "no_move" or i != len(rec["time"])-1 else GOLD)
    label(242, 855, msg, 26)
    return canvas


def render(plan, seed, output, seconds):
    with np.load(f"recordings/{plan}-{seed}.npz", allow_pickle=False) as archive:
        rec = {key: archive[key] for key in ("qpos", "action", "time", "dice", "penalty", "mask")}
        rec["events"] = json.loads(str(archive["events"]))
    m = model()
    d = mj.MjData(m)
    eyes = Eyes(m, wide=True)
    output.parent.mkdir(exist_ok=True, parents=True)
    writer = ff.write_frames(str(output), (1600, 900), fps=20, codec="libx264",
                             quality=None, macro_block_size=1,
                             output_params=["-crf", "21", "-threads", "4", "-movflags", "+faststart"])
    try:
        writer.send(None)
        for i, t in enumerate(rec["time"]):
            if seconds and t >= seconds:
                break
            d.qpos[:] = rec["qpos"][i]
            mj.mj_forward(m, d)
            views = eyes.see(d, rec["dice"][i])
            rgb = frame(views, rec, i, plan, seed).tobytes()
            writer.send(rgb)
        if not seconds:
            for _ in range(40):  # keep the terminal state visible for two seconds
                writer.send(rgb)
    finally:
        writer.close()
        eyes.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=["win", "lose"])
    parser.add_argument("--seed", type=int, default=100)
    parser.add_argument("--seconds", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    render(args.plan, args.seed, args.output or Path(f"media/{args.plan}-{args.seed}.mp4"),
           args.seconds)
