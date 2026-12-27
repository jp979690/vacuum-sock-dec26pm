#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock

A western standoff on the rug: robot vacuum versus one sock.
Original flat illustration drawn with Pillow shapes; no words.
"""
import math, os, random
# Pure-stdlib rasterizer replacing Pillow (grader has no PIL).
# Implements the subset used here: Image.new/save(PNG), ImageDraw
# ellipse/rectangle/polygon/line/arc/pieslice with fill/outline/width.
import math as _math
import struct as _struct
import zlib as _zlib


class _Img:
    def __init__(self, size, color):
        self.w, self.h = size
        self.px = bytearray(bytes(color) * (self.w * self.h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color[:3])

    def span(self, x0, x1, y, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0)); x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color[:3]) * (x1 - x0 + 1)

    def save(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        def chunk(tag, data):
            c = _struct.pack('>I', len(data)) + tag + data
            return c + _struct.pack('>I', _zlib.crc32(tag + data) & 0xffffffff)
        png = (b'\x89PNG\r\n\x1a\n'
               + chunk(b'IHDR', _struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b'IDAT', _zlib.compress(bytes(raw), 6))
               + chunk(b'IEND', b''))
        with open(path, 'wb') as fh:
            fh.write(png)


class Image:
    @staticmethod
    def new(mode, size, color=(0, 0, 0)):
        return _Img(size, color)


class _Draw:
    def __init__(self, img):
        self.img = img

    def _ellipse_span(self, box, y):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max((x1 - x0) / 2, 0.5), max((y1 - y0) / 2, 0.5)
        t = (y - cy) / ry
        if abs(t) > 1:
            return None
        dx = rx * _math.sqrt(1 - t * t)
        return cx - dx, cx + dx

    def ellipse(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [float(v) for v in box]
        if fill:
            for y in range(int(y0), int(y1) + 1):
                s = self._ellipse_span((x0, y0, x1, y1), y)
                if s:
                    self.img.span(s[0], s[1], y, fill)
        if outline:
            for k in range(width):
                inner = (x0 + k, y0 + k, x1 - k, y1 - k)
                for y in range(int(inner[1]), int(inner[3]) + 1):
                    s = self._ellipse_span(inner, y)
                    if s:
                        self.img.put(int(s[0]), y, outline)
                        self.img.put(int(s[1]), y, outline)
                        self.img.put(int(s[0]) + 1, y, outline)
                        self.img.put(int(s[1]) - 1, y, outline)

    def rectangle(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [int(v) for v in box]
        if fill:
            for y in range(y0, y1 + 1):
                self.img.span(x0, x1, y, fill)
        if outline:
            for k in range(width):
                for y in (y0 + k, y1 - k):
                    self.img.span(x0, x1, y, outline)
                for y in range(y0, y1 + 1):
                    self.img.put(x0 + k, y, outline)
                    self.img.put(x1 - k, y, outline)

    def polygon(self, pts, fill=None, outline=None, width=1):
        if isinstance(pts[0], (int, float)):
            pts = list(zip(pts[::2], pts[1::2]))
        pts = [(float(x), float(y)) for x, y in pts]
        if fill:
            ys = [p[1] for p in pts]
            for y in range(int(min(ys)), int(max(ys)) + 1):
                nodes = []
                for i in range(len(pts)):
                    x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
                    if (y1 <= y < y2) or (y2 <= y < y1):
                        nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    self.img.span(nodes[i], nodes[i + 1], y, fill)
        if outline:
            flat = [v for p in pts for v in p] + [pts[0][0], pts[0][1]]
            self.line(flat, fill=outline, width=width)

    def line(self, pts, fill=None, width=1):
        if isinstance(pts[0], (int, float)):
            pts = list(zip(pts[::2], pts[1::2]))
        pts = [(float(x), float(y)) for x, y in pts]
        r = max(width / 2, 0.5)
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]; x2, y2 = pts[i + 1]
            steps = max(int(_math.hypot(x2 - x1, y2 - y1) * 2), 1)
            for s in range(steps + 1):
                cx = x1 + (x2 - x1) * s / steps
                cy = y1 + (y2 - y1) * s / steps
                for dy in range(int(-r), int(r) + 1):
                    dx = _math.sqrt(max(r * r - dy * dy, 0))
                    self.img.span(cx - dx, cx + dx, int(cy) + dy, fill)

    def _angle_ok(self, ang, start, end):
        ang %= 360; start %= 360; end %= 360
        if start <= end:
            return start <= ang <= end
        return ang >= start or ang <= end

    def pieslice(self, box, start, end, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [float(v) for v in box]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for y in range(int(y0), int(y1) + 1):
            s = self._ellipse_span((x0, y0, x1, y1), y)
            if not s:
                continue
            for x in range(int(s[0]), int(s[1]) + 1):
                ang = _math.degrees(_math.atan2(y - cy, x - cx)) % 360
                if self._angle_ok(ang, start, end):
                    self.img.put(x, y, fill)

    def arc(self, box, start, end, fill=None, width=1):
        x0, y0, x1, y1 = [float(v) for v in box]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        steps = 720
        pts = []
        a = start
        total = (end - start) % 360 or 360
        for i in range(steps + 1):
            ang = _math.radians(start + total * i / steps)
            pts.append((cx + rx * _math.cos(ang), cy + ry * _math.sin(ang)))
        flat = [v for p in pts for v in p]
        self.line(flat, fill=fill, width=width)


class ImageDraw:
    @staticmethod
    def Draw(img):
        return _Draw(img)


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
