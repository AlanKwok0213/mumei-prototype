#!/usr/bin/env python3
"""Assemble leather parts onto the v23 in-place run rig. Poses are unchanged."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/workspace/paperdoll_1228/self_rig_inplace_run/v23/_work")
import rig

BODY = "/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts"
LEATH = "/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts"
OUT = "/workspace/paperdoll_1228/leather_parts_1230/from_generated"

# leather key -> (body key it is registered to, file)
LEATHER = {
    "lbrR": ("faR", "leather_bracer_forearm_imgR.png"),
    "lbrL": ("faL", "leather_bracer_forearm_imgL.png"),
    "lthR": ("thR", "leather_trousers_thigh_imgR.png"),
    "lthL": ("thL", "leather_trousers_thigh_imgL.png"),
    "lshR": ("shR", "leather_trousers_shin_imgR.png"),
    "lshL": ("shL", "leather_trousers_shin_imgL.png"),
    "lfoR": ("foR", "leather_boot_foot_imgR.png"),
    "lfoL": ("foL", "leather_boot_foot_imgL.png"),
    "lpel": ("briefs", "leather_trousers_pelvis_briefs.png"),
    "ljer": ("torso", "leather_jerkin_torso.png"),
}

# Leather follows the limb it belongs to.
# Far shin/foot stay above far thigh. Near thigh stays above near shin.
# Pelvis leather sits above briefs and below torso/jerkin.
# Jerkin sits above torso. Near arm stays topmost, with its bracer.
ORDER = [
    "uaR", "faR", "lbrR", "haR",
    "thR", "lthR",
    "shR", "lshR",
    "foR", "lfoR",
    "briefs", "lpel",
    "torso", "ljer",
    "neck", "head",
    "shL", "lshL",
    "foL", "lfoL",
    "thL", "lthL",
    "uaL", "faL", "lbrL", "haL",
]


def load():
    P = rig.load_dir(BODY)
    L = {}
    for lk, (bk, fn) in LEATHER.items():
        L[lk] = Image.open(os.path.join(LEATH, fn)).convert("RGBA")
    return P, L


def posed_leather(P, L, i):
    """Pose each leather part by substituting it for the body part it is registered to."""
    out = {}
    for lk, (bk, fn) in LEATHER.items():
        Q = dict(P)
        Q[bk] = L[lk]
        named = dict(rig.posed(Q, i))
        out[lk] = named[bk]
    return out


def assemble_frame(P, L, i, bg=(242, 242, 242, 255)):
    body = dict(rig.posed(P, i))
    leath = posed_leather(P, L, i)
    layers = []
    for n in ORDER:
        layers.append((n, leath[n] if n in leath else body[n]))
    im, c = rig.layers.composite(layers, bg=bg)
    return im, c, layers


def main():
    P, L = load()
    frames_dir = os.path.join(OUT, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    frames = []
    for i in range(16):
        im, c, _ = assemble_frame(P, L, i)
        im.convert("RGB").save(os.path.join(frames_dir, f"frame_{i:02d}.png"))
        frames.append(im.convert("RGB"))
    gif = os.path.join(OUT, "leather_run_assembled.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=80, loop=0, disposal=2)
    still = os.path.join(OUT, "leather_run_assembled_still.png")
    frames[0].save(still)
    print("gif", gif)
    print("still", still)

    # compare body-only render to v23 frame to confirm poses unchanged
    diffs = []
    for i in range(16):
        base = rig.render(P, i).convert("RGB")
        ref = Image.open(f"/workspace/paperdoll_1228/self_rig_inplace_run/v23/frames/frame_{i:02d}.png").convert("RGB")
        d = np.abs(np.array(base).astype(int) - np.array(ref).astype(int)).sum()
        diffs.append(int(d))
    print("body rerender diff vs v23 frames", diffs)


if __name__ == "__main__":
    main()
