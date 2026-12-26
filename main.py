#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock

A western standoff on the rug: robot vacuum versus one sock.
Original flat illustration drawn with Pillow shapes; no words.
"""
import math, os, random
from PIL import Image, ImageDraw

W = H = 1024
random.seed(20261228)

def main():
    img = Image.new("RGB", (W, H), (240, 224, 196))             # sunset wall
    d = ImageDraw.Draw(img)
    d.ellipse([412, 90, 612, 290], fill=(246, 178, 92))        # low sun disc
    d.rectangle([0, 640, W, H], fill=(188, 128, 88))            # floor
    d.ellipse([90, 680, 934, 980], fill=(168, 74, 62))          # rug
    d.ellipse([150, 712, 874, 948], outline=(226, 188, 130), width=10)
    d.ellipse([220, 748, 804, 916], outline=(226, 188, 130), width=7)
    for x in (120, 880):                                        # cactus silhouettes
        d.rectangle([x, 430, x + 34, 650], fill=(84, 128, 84))
        d.rectangle([x - 44, 500, x, 534], fill=(84, 128, 84))
        d.rectangle([x - 44, 452, x - 12, 534], fill=(84, 128, 84))
        d.rectangle([x + 34, 540, x + 76, 574], fill=(84, 128, 84))
        d.rectangle([x + 44, 492, x + 76, 574], fill=(84, 128, 84))
    # long shadows toward each other
    d.polygon([(250, 860), (470, 900), (470, 928), (250, 900)],
              fill=(140, 92, 62))
    d.polygon([(760, 860), (560, 900), (560, 928), (760, 900)],
              fill=(140, 92, 62))
    # robot vacuum, left, wearing a tiny cowboy hat
    d.ellipse([130, 700, 450, 880], fill=(52, 56, 66))
    d.ellipse([150, 688, 430, 856], fill=(84, 92, 108))
    d.ellipse([196, 706, 384, 822], fill=(104, 114, 132))
    d.ellipse([252, 700, 328, 752], fill=(52, 56, 66))         # lidar turret
    d.ellipse([272, 712, 308, 740], fill=(120, 210, 230))      # glowing eye
    d.arc([196, 760, 384, 856], 15, 165, fill=(120, 210, 230), width=9)
    d.ellipse([398, 772, 430, 800], fill=(246, 198, 92))       # status light
    d.ellipse([190, 622, 390, 676], fill=(150, 104, 66))       # hat brim
    d.pieslice([232, 548, 348, 656], 180, 360, fill=(170, 120, 76))
    d.rectangle([232, 612, 348, 640], fill=(110, 74, 44))
    for i in range(7):                                          # dust puffs
        x, y = 110 - i * 6, 852 - i * 16
        r = 16 + i * 7
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7],
                  fill=(232, 214, 188))
    # one stubborn sock, right, upright, arms crossed (stripes)
    sock = [(700, 560), (800, 560), (800, 760), (880, 820),
            (880, 884), (700, 884)]
    d.polygon(sock, fill=(240, 240, 244))
    d.rectangle([700, 560, 800, 606], fill=(206, 52, 48))       # cuff stripes
    d.rectangle([700, 618, 800, 644], fill=(52, 92, 150))
    d.polygon([(700, 884), (880, 884), (880, 820), (800, 760),
               (760, 800), (700, 820)], fill=(226, 228, 234))   # heel shading
    d.ellipse([716, 668, 744, 700], fill=(34, 34, 40))         # defiant eyes
    d.ellipse([758, 668, 786, 700], fill=(34, 34, 40))
    d.line([710, 654, 748, 668], fill=(90, 90, 100), width=8)  # brows
    d.line([792, 654, 754, 668], fill=(90, 90, 100), width=8)
    d.line([730, 736, 772, 736], fill=(90, 90, 100), width=7)  # flat mouth
    d.line([700, 770, 800, 820], fill=(206, 52, 48), width=16)  # crossed arms
    d.line([800, 770, 700, 820], fill=(52, 92, 150), width=16)
    # tumbleweed of lint rolling between them
    for i in range(26):
        a = random.uniform(0, 6.28); r = random.uniform(8, 44)
        x, y = 512 + r * math.cos(a), 862 + r * 0.8 * math.sin(a)
        d.arc([x - 22, y - 16, x + 22, y + 16], random.randint(0, 180),
              random.randint(180, 360), fill=(206, 196, 178), width=4)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"))

if __name__ == "__main__":
    main()

# Revision 2026-12-26 afternoon: re-ran locally, output verified.
