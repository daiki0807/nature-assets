#!/usr/bin/env python3
"""
Generates high-resolution (512x512) RGBA alpha-cutout botanical sprig textures
and tangent-space Sobel normal maps for Blender PBR materials & glTF 2.0 (.glb).
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX_DIR = "/home/antigravity/nature-assets/blender/textures"
os.makedirs(TEX_DIR, exist_ok=True)


def height_to_normal(height_img, strength=3.0):
    """Converts a grayscale PIL image to an RGB tangent-space normal map."""
    h = np.asarray(height_img.convert("L"), dtype=np.float32) / 255.0
    # Sobel gradients with edge padding
    hp = np.pad(h, 1, mode="edge")
    tl, t, tr = hp[:-2, :-2], hp[:-2, 1:-1], hp[:-2, 2:]
    l, r = hp[1:-1, :-2], hp[1:-1, 2:]
    bl, b, br = hp[2:, :-2], hp[2:, 1:-1], hp[2:, 2:]

    dx = (tr + 2.0 * r + br - (tl + 2.0 * l + bl)) * strength
    dy = (bl + 2.0 * b + br - (tl + 2.0 * t + tr)) * strength
    dz = np.ones_like(dx)

    inv = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    nx = (-dx * inv * 0.5 + 0.5) * 255.0
    ny = (dy * inv * 0.5 + 0.5) * 255.0
    nz = (dz * inv * 0.5 + 0.5) * 255.0

    rgb = np.stack([nx, ny, nz], axis=-1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def draw_veined_leaf(c_draw, h_draw, cx, cy, length, width, angle_rad, base_rgb, tip_rgb, veins=5):
    """Draws a pointed ovate botanical leaf with central midrib and lateral veins."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)

    def to_xy(u, v):
        # u along leaf length [0..1], v across width [-1..1]
        lx = u * length
        ly = v * width * 0.5
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Leaf outline polygon (pointed base, full mid, acuminate tip)
    steps = 18
    left_pts = []
    right_pts = []
    for i in range(steps + 1):
        u = i / steps
        # Classic botanical ovate leaf silhouette
        w_env = math.sin(math.pi * (u ** 0.78)) * (1.0 - 0.15 * u)
        left_pts.append(to_xy(u, w_env))
        right_pts.append(to_xy(u, -w_env))
    poly = left_pts + list(reversed(right_pts))

    # Subtle shaded outline + layered inner highlight for organic depth
    dark_edge = tuple(max(0, int(c * 0.76)) for c in base_rgb) + (255,)
    c_draw.polygon(poly, fill=dark_edge)
    h_draw.polygon(poly, fill=145)

    # Inner blade lighter gradient
    inner_left = [to_xy(i / steps, math.sin(math.pi * ((i / steps) ** 0.78)) * 0.78) for i in range(steps + 1)]
    inner_right = [to_xy(i / steps, -math.sin(math.pi * ((i / steps) ** 0.78)) * 0.78) for i in range(steps + 1)]
    c_draw.polygon(inner_left + list(reversed(inner_right)), fill=base_rgb + (255,))
    h_draw.polygon(inner_left + list(reversed(inner_right)), fill=195)

    # Sunlit upper half highlight
    hi_left = [to_xy(0.25 + 0.7 * (i / steps), math.sin(math.pi * ((i / steps) ** 0.85)) * 0.45) for i in range(steps + 1)]
    hi_right = [to_xy(0.25 + 0.7 * (i / steps), -math.sin(math.pi * ((i / steps) ** 0.85)) * 0.45) for i in range(steps + 1)]
    c_draw.polygon(hi_left + list(reversed(hi_right)), fill=tip_rgb + (210,))
    h_draw.polygon(hi_left + list(reversed(hi_right)), fill=225)

    # Central midrib vein (light green-yellow, raised in heightmap)
    mid_col = (min(255, base_rgb[0] + 42), min(255, base_rgb[1] + 46), min(255, base_rgb[2] + 22), 240)
    c_draw.line([to_xy(0.0, 0.0), to_xy(0.92, 0.0)], fill=mid_col, width=max(2, int(width * 0.045)))
    h_draw.line([to_xy(0.0, 0.0), to_xy(0.92, 0.0)], fill=255, width=max(2, int(width * 0.055)))

    # Lateral branching leaf veins
    for k in range(1, veins + 1):
        u0 = 0.14 + (k / (veins + 1)) * 0.68
        u1 = min(0.94, u0 + 0.18)
        w1 = math.sin(math.pi * (u1 ** 0.78)) * 0.82
        for side in (-1, 1):
            c_draw.line([to_xy(u0, 0.0), to_xy(u1, side * w1)], fill=mid_col, width=max(1, int(width * 0.02)))
            h_draw.line([to_xy(u0, 0.0), to_xy(u1, side * w1)], fill=240, width=max(1, int(width * 0.025)))


def gen_broadleaf_sprig():
    """1. Broadleaf camphor sprig: woody twig + 7 detailed veined ovate leaves."""
    S = 512
    col = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hgt = Image.new("L", (S, S), 60)
    cd = ImageDraw.Draw(col)
    hd = ImageDraw.Draw(hgt)

    # Central slender twig from bottom center upward
    cd.line([(256, 500), (254, 340), (260, 180), (256, 95)], fill=(86, 62, 42, 255), width=8)
    hd.line([(256, 500), (254, 340), (260, 180), (256, 95)], fill=210, width=9)

    leaves = [
        (255, 425, 195, 92, math.radians(-142), (48, 108, 36), (76, 146, 52)),
        (255, 415, 195, 92, math.radians(-38), (52, 114, 38), (82, 154, 54)),
        (254, 325, 215, 100, math.radians(-136), (56, 122, 40), (92, 166, 58)),
        (256, 315, 215, 100, math.radians(-44), (58, 126, 42), (96, 172, 60)),
        (258, 215, 190, 88, math.radians(-128), (64, 134, 46), (108, 182, 66)),
        (258, 205, 190, 88, math.radians(-52), (66, 138, 48), (112, 188, 68)),
        (256, 150, 165, 82, math.radians(-90), (74, 148, 52), (124, 198, 74)),
    ]
    for cx, cy, l, w, ang, bcol, tcol in leaves:
        draw_veined_leaf(cd, hd, cx, cy, l, w, ang, bcol, tcol, veins=5)

    hgt_blur = hgt.filter(ImageFilter.GaussianBlur(radius=1.2))
    norm = height_to_normal(hgt_blur, strength=3.4)
    col.save(os.path.join(TEX_DIR, "broadleaf_sprig_albedo.png"))
    norm.save(os.path.join(TEX_DIR, "broadleaf_sprig_normal.png"))


def gen_cedar_frond():
    """2. Japanese Cedar (Sugi) feathery conifer needle frond."""
    S = 512
    col = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hgt = Image.new("L", (S, S), 50)
    cd = ImageDraw.Draw(col)
    hd = ImageDraw.Draw(hgt)
    rng = random.Random(22)

    # Central brown-green woody stem
    cd.line([(256, 495), (256, 40)], fill=(78, 52, 34, 255), width=9)
    hd.line([(256, 495), (256, 40)], fill=220, width=9)

    # Sub-fronds branching off left & right with dense fine pointed needles
    for i in range(18):
        t = i / 17.0
        sy = 465 - t * 405
        branch_len = (1.0 - t * 0.72) * 205 + 32
        for side in (-1, 1):
            ang = math.radians(-90 + side * (56 - t * 22))
            ex = 256 + math.cos(ang) * branch_len
            ey = sy + math.sin(ang) * branch_len
            cd.line([(256, sy), (ex, ey)], fill=(54, 72, 36, 255), width=max(2, int(5 * (1 - t * 0.5))))
            hd.line([(256, sy), (ex, ey)], fill=185, width=max(2, int(5 * (1 - t * 0.5))))

            # Fine feathery cedar needles along each sub-branch
            n_needles = max(7, int(branch_len / 9))
            for k in range(n_needles):
                nt = k / max(1, n_needles - 1)
                nx = 256 + (ex - 256) * nt
                ny = sy + (ey - sy) * nt
                for nside in (-1, 1):
                    nang = ang + nside * rng.uniform(0.42, 0.78)
                    nlen = rng.uniform(22, 38) * (1.0 - nt * 0.35)
                    tx = nx + math.cos(nang) * nlen
                    ty = ny + math.sin(nang) * nlen
                    g_base = int(82 + t * 48 + nt * 24 + rng.randint(-10, 14))
                    r_base = int(g_base * 0.42)
                    b_base = int(g_base * 0.36)
                    cd.line([(nx, ny), (tx, ty)], fill=(r_base, min(255, g_base), b_base, 255), width=rng.randint(3, 5))
                    hd.line([(nx, ny), (tx, ty)], fill=rng.randint(175, 245), width=4)

    hgt_blur = hgt.filter(ImageFilter.GaussianBlur(radius=0.9))
    norm = height_to_normal(hgt_blur, strength=3.6)
    col.save(os.path.join(TEX_DIR, "cedar_frond_albedo.png"))
    norm.save(os.path.join(TEX_DIR, "cedar_frond_normal.png"))


def draw_sakura_flower(cd, hd, cx, cy, radius, rot_rad, blush_tone):
    """Draws an authentic 5-petal Japanese cherry blossom with notched tips (切れ込み) and golden stamens."""
    for p in range(5):
        ang = rot_rad + p * (math.tau / 5.0)
        ca, sa = math.cos(ang), math.sin(ang)

        def pxy(r_f, a_off):
            aa = ang + a_off
            return (cx + math.cos(aa) * radius * r_f, cy + math.sin(aa) * radius * r_f)

        # Classic sakura petal with central tip notch (kirekomi)
        petal_pts = [
            pxy(0.10, -0.18),
            pxy(0.55, -0.44),
            pxy(0.95, -0.26),
            pxy(0.98, -0.10),
            pxy(0.80, 0.0),   # signature notch!
            pxy(0.98, 0.10),
            pxy(0.95, 0.26),
            pxy(0.55, 0.44),
            pxy(0.10, 0.18),
        ]
        # Pale pink outer petal
        outer_col = (255, min(255, blush_tone + 26), min(255, blush_tone + 38), 255)
        cd.polygon(petal_pts, fill=outer_col)
        hd.polygon(petal_pts, fill=215)

        # Soft rosy blush near base of each petal
        inner_pts = [
            pxy(0.08, -0.16),
            pxy(0.45, -0.26),
            pxy(0.52, 0.0),
            pxy(0.45, 0.26),
            pxy(0.08, 0.16),
        ]
        cd.polygon(inner_pts, fill=(246, max(120, blush_tone - 22), max(150, blush_tone - 2), 235))
        hd.polygon(inner_pts, fill=185)

        # Delicate petal center vein
        cd.line([pxy(0.12, 0.0), pxy(0.75, 0.0)], fill=(238, max(130, blush_tone - 15), max(160, blush_tone + 5), 140), width=2)

    # Crimson-pink flower calyx center & golden-amber stamens
    cd.ellipse((cx - radius * 0.14, cy - radius * 0.14, cx + radius * 0.14, cy + radius * 0.14), fill=(214, 96, 128, 255))
    hd.ellipse((cx - radius * 0.14, cy - radius * 0.14, cx + radius * 0.14, cy + radius * 0.14), fill=150)

    for s in range(11):
        sa = rot_rad + s * (math.tau / 11.0)
        sx = cx + math.cos(sa) * radius * 0.28
        sy = cy + math.sin(sa) * radius * 0.28
        cd.line([(cx, cy), (sx, sy)], fill=(245, 196, 150, 230), width=2)
        cd.ellipse((sx - 3.5, sy - 3.5, sx + 3.5, sy + 3.5), fill=(245, 198, 72, 255))
        hd.ellipse((sx - 3.5, sy - 3.5, sx + 3.5, sy + 3.5), fill=255)


def gen_sakura_sprig():
    """3. Sakura blossom cluster: dark slender twig + 6 notched 5-petal cherry blossoms + buds."""
    S = 512
    col = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hgt = Image.new("L", (S, S), 50)
    cd = ImageDraw.Draw(col)
    hd = ImageDraw.Draw(hgt)

    # Slender dark cherry twig
    cd.line([(256, 490), (244, 340), (266, 200), (248, 100)], fill=(72, 46, 44, 255), width=7)
    cd.line([(244, 340), (145, 255)], fill=(72, 46, 44, 255), width=5)
    cd.line([(258, 240), (368, 195)], fill=(72, 46, 44, 255), width=5)
    hd.line([(256, 490), (244, 340), (266, 200), (248, 100)], fill=175, width=7)

    # 6 overlapping full-bloom 5-petal sakura flowers
    flowers = [
        (162, 355, 86, 0.2, 196),
        (352, 340, 88, 0.8, 204),
        (142, 210, 92, 1.3, 210),
        (366, 195, 90, 0.5, 200),
        (252, 118, 86, 1.9, 214),
        (258, 255, 98, 0.4, 208),
    ]
    for cx, cy, rad, rot, tone in flowers:
        draw_sakura_flower(cd, hd, cx, cy, rad, rot, tone)

    # Cute deep-pink unopened buds
    for bx, by in [(105, 315), (415, 275), (205, 85), (325, 110)]:
        cd.ellipse((bx - 13, by - 17, bx + 13, by + 17), fill=(235, 128, 162, 255))
        hd.ellipse((bx - 13, by - 17, bx + 13, by + 17), fill=235)

    hgt_blur = hgt.filter(ImageFilter.GaussianBlur(radius=1.1))
    norm = height_to_normal(hgt_blur, strength=2.8)
    col.save(os.path.join(TEX_DIR, "sakura_sprig_albedo.png"))
    norm.save(os.path.join(TEX_DIR, "sakura_sprig_normal.png"))


def gen_bamboo_fan():
    """4. Graceful bamboo leaf spray: 7 slender pointed lance-shaped bamboo leaves."""
    S = 512
    col = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hgt = Image.new("L", (S, S), 55)
    cd = ImageDraw.Draw(col)
    hd = ImageDraw.Draw(hgt)

    # Thin green bamboo twig
    cd.line([(256, 495), (256, 260)], fill=(78, 114, 48, 255), width=5)
    hd.line([(256, 495), (256, 260)], fill=190, width=5)

    blades = [
        (256, 385, 240, 38, math.radians(-148), (62, 122, 42), (96, 162, 62)),
        (256, 385, 240, 38, math.radians(-32), (66, 128, 44), (102, 168, 64)),
        (256, 330, 265, 42, math.radians(-128), (72, 136, 46), (112, 178, 68)),
        (256, 330, 265, 42, math.radians(-52), (76, 142, 48), (118, 184, 70)),
        (256, 285, 270, 42, math.radians(-108), (82, 148, 52), (126, 192, 76)),
        (256, 285, 270, 42, math.radians(-72), (82, 148, 52), (126, 192, 76)),
        (256, 265, 255, 40, math.radians(-90), (92, 158, 58), (138, 202, 82)),
    ]
    for cx, cy, l, w, ang, bcol, tcol in blades:
        draw_veined_leaf(cd, hd, cx, cy, l, w, ang, bcol, tcol, veins=2)

    hgt_blur = hgt.filter(ImageFilter.GaussianBlur(radius=1.0))
    norm = height_to_normal(hgt_blur, strength=3.0)
    col.save(os.path.join(TEX_DIR, "bamboo_fan_albedo.png"))
    norm.save(os.path.join(TEX_DIR, "bamboo_fan_normal.png"))


def gen_hydrangea_floret():
    """5. Dense cluster of 4-sepal rounded hydrangea florets (white-tinted so vertex color tints blue/violet!)."""
    S = 512
    col = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hgt = Image.new("L", (S, S), 50)
    cd = ImageDraw.Draw(col)
    hd = ImageDraw.Draw(hgt)
    rng = random.Random(55)

    # 14 overlapping 4-sepal rounded florets in neutral bright pastel so vertex colors tint them cleanly
    centers = [
        (256, 256, 72), (165, 210, 68), (345, 210, 68), (175, 325, 68), (338, 325, 68),
        (256, 145, 66), (256, 368, 66), (112, 268, 58), (400, 268, 58),
        (185, 130, 56), (328, 130, 56), (190, 395, 54), (322, 395, 54),
    ]
    for cx, cy, rad in centers:
        rot = rng.uniform(0, math.pi / 2)
        shade = rng.randint(218, 252)
        for p in range(4):
            a = rot + p * (math.pi / 2)
            px = cx + math.cos(a) * rad * 0.52
            py = cy + math.sin(a) * rad * 0.52
            r_s = rad * 0.48
            # Outer soft rim + bright rounded sepal
            cd.ellipse((px - r_s, py - r_s, px + r_s, py + r_s), fill=(shade - 26, shade - 18, min(255, shade + 2), 255))
            cd.ellipse((px - r_s * 0.82, py - r_s * 0.82, px + r_s * 0.82, py + r_s * 0.82), fill=(shade, shade, 255, 255))
            hd.ellipse((px - r_s, py - r_s, px + r_s, py + r_s), fill=225)
        # Tiny bright bud eye in center of each 4-petal floret
        cd.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(255, 248, 215, 255))
        hd.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=255)

    hgt_blur = hgt.filter(ImageFilter.GaussianBlur(radius=1.1))
    norm = height_to_normal(hgt_blur, strength=3.2)
    col.save(os.path.join(TEX_DIR, "hydrangea_floret_albedo.png"))
    norm.save(os.path.join(TEX_DIR, "hydrangea_floret_normal.png"))


def gen_bark_texture(prefix, base_rgb, furrow_rgb, lenticels=False, moss=False, seed=10):
    """Generates rich 512x512 fissured tree bark albedo & tangent-space normal map."""
    S = 512
    col = Image.new("RGB", (S, S), base_rgb)
    hgt = Image.new("L", (S, S), 145)
    cd = ImageDraw.Draw(col, "RGBA")
    hd = ImageDraw.Draw(hgt)
    rng = random.Random(seed)

    # Vertical furrowed bark ridges and deep dark crevices
    for _ in range(360):
        x = rng.randint(0, S - 1)
        is_ridge = rng.random() > 0.48
        w = rng.randint(3, 11)
        if is_ridge:
            c = (min(255, base_rgb[0] + 28), min(255, base_rgb[1] + 22), min(255, base_rgb[2] + 16), 165)
            hv = rng.randint(195, 245)
        else:
            c = (furrow_rgb[0], furrow_rgb[1], furrow_rgb[2], 210)
            hv = rng.randint(25, 75)

        pts = []
        cx = float(x)
        for y in range(0, S + 32, 32):
            cx += rng.uniform(-6.0, 6.0)
            pts.append((cx, y))
        cd.line(pts, fill=c, width=w)
        hd.line(pts, fill=hv, width=w)

    # Characteristic horizontal pale lenticel rings for Sakura cherry bark (皮目)
    if lenticels:
        for _ in range(130):
            lx = rng.randint(0, S - 40)
            ly = rng.randint(0, S - 4)
            ll = rng.randint(18, 52)
            cd.rectangle((lx, ly, lx + ll, ly + 4), fill=(155, 118, 102, 160))
            hd.rectangle((lx, ly, lx + ll, ly + 4), fill=235)

    # Subtle olive forest moss patches near crevices
    if moss:
        for _ in range(60):
            mx, my = rng.randint(0, S), rng.randint(0, S)
            mr = rng.randint(8, 24)
            cd.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(62, 92, 42, 75))

    # Fine organic wood grain noise
    arr = np.asarray(col, dtype=np.float32)
    n = np.random.default_rng(seed + 77).normal(0, 8.0, size=(S, S, 1))
    col = Image.fromarray(np.clip(arr + n, 0, 255).astype(np.uint8), mode="RGB")

    norm = height_to_normal(hgt.filter(ImageFilter.GaussianBlur(1.0)), strength=3.8)
    col.save(os.path.join(TEX_DIR, f"{prefix}_albedo.png"))
    norm.save(os.path.join(TEX_DIR, f"{prefix}_normal.png"))


def gen_bamboo_culm_texture():
    """Generates rich glossy green segmented bamboo culm albedo & normal map."""
    S = 512
    col = Image.new("RGB", (S, S), (72, 122, 48))
    hgt = Image.new("L", (S, S), 140)
    cd = ImageDraw.Draw(col, "RGBA")
    hd = ImageDraw.Draw(hgt)
    rng = random.Random(88)

    for _ in range(240):
        x = rng.randint(0, S - 1)
        bright = rng.random() > 0.48
        c = (118, 166, 72, 75) if bright else (44, 82, 30, 85)
        cd.line([(x, 0), (x, S)], fill=c, width=rng.randint(1, 3))
        hd.line([(x, 0), (x, S)], fill=175 if bright else 110, width=2)

    # Subtle pale bamboo node bands
    for ny in (128, 256, 384):
        cd.rectangle((0, ny - 5, S, ny + 5), fill=(158, 182, 102, 180))
        hd.rectangle((0, ny - 4, S, ny + 4), fill=240)

    norm = height_to_normal(hgt.filter(ImageFilter.GaussianBlur(0.8)), strength=2.2)
    col.save(os.path.join(TEX_DIR, "bamboo_culm_albedo.png"))
    norm.save(os.path.join(TEX_DIR, "bamboo_culm_normal.png"))


if __name__ == "__main__":
    gen_broadleaf_sprig()
    gen_cedar_frond()
    gen_sakura_sprig()
    gen_bamboo_fan()
    gen_hydrangea_floret()
    gen_bark_texture("bark_broadleaf", (102, 76, 52), (48, 34, 22), moss=True, seed=11)
    gen_bark_texture("bark_cedar", (118, 66, 44), (54, 28, 18), seed=12)
    gen_bark_texture("bark_sakura", (84, 58, 52), (38, 24, 22), lenticels=True, seed=13)
    gen_bamboo_culm_texture()
    print("GENERATED_ALL_BOTANICAL_AND_BARK_TEXTURES_OK")
