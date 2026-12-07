"""Generate the pre-rendered road frames, car sprites and icons for Horizon Rush.

Run from the project root:  python3 assets-src/gen_assets.py   (needs Pillow)

The road geometry here must match roadCenter()/roadHalf() in src/main.ts.
"""
from PIL import Image, ImageDraw

W, H = 150, 80          # usable back-display area (firmware status column on the right)
CX = 75
HORIZON = 26
L = H - HORIZON
OUT = "src/images"
PHASES = 4
CURVES = [-2, -1, 0, 1, 2]


def z_of(i):
    return (i + 1) / L


def half(z):
    return 3 + z * 62


def center(z, curve):
    return CX + (curve / 2) * (1 - z) ** 2 * 45


def skyline(d, curve):
    """Distant hills and a moon, shifted sideways with the curve."""
    shift = -curve * 12
    d.ellipse([110 + shift, 4, 120 + shift, 14], fill=200)
    d.ellipse([113 + shift, 3, 123 + shift, 13], fill=0)
    pts = [(-40 + shift, HORIZON)]
    x = -40
    heights = [6, 10, 4, 12, 7, 3, 9, 13, 5, 8, 11, 4, 7, 10, 5, 9]
    for k, h in enumerate(heights):
        pts.append((x + shift + 8, HORIZON - h))
        x += 16
        pts.append((x + shift, HORIZON - h // 2))
    pts.append((x + shift, HORIZON))
    d.polygon(pts, fill=60)
    for sx, sy in [(10, 5), (30, 12), (52, 3), (70, 9), (95, 6), (138, 15), (20, 18), (84, 16)]:
        d.point((sx + shift // 2, sy), fill=150)


def road(phase, curve):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    skyline(d, curve)
    d.line([(0, HORIZON), (W, HORIZON)], fill=90)
    for i in range(L):
        z = z_of(i)
        y = HORIZON + i
        stripe = (int(phase + 8 / (z + 0.05)) // 2) % 2 == 0
        c = center(z, curve)
        h = half(z)
        left, right = round(c - h), round(c + h)
        kerb = max(1, round(z * 7))
        if stripe:  # grass rumble bands give the feeling of speed
            d.line([(0, y), (left - kerb - 1, y)], fill=28)
            d.line([(right + kerb, y), (W, y)], fill=28)
        d.line([(left, y), (right, y)], fill=12)
        col = 255 if stripe else 120
        d.line([(left - kerb, y), (left - 1, y)], fill=col)
        d.line([(right, y), (right + kerb - 1, y)], fill=col)
        if stripe:
            dw = max(1, round(z * 3))
            dl = round(c - dw / 2)
            d.line([(dl, y), (dl + dw - 1, y)], fill=230)
    return im


def car(w, h, body=255, glass=0, lights=180):
    """Rear view of a car, w x h, transparent background."""
    im = Image.new("LA", (w, h), (0, 0))
    d = ImageDraw.Draw(im)
    wh = max(1, h // 3)
    d.rectangle([0, h - wh, max(0, w // 5), h - 1], fill=(body, 255))           # left wheel
    d.rectangle([w - 1 - max(0, w // 5), h - wh, w - 1, h - 1], fill=(body, 255))  # right wheel
    d.rectangle([w // 8, h // 3, w - 1 - w // 8, h - 2], fill=(body, 255))     # body
    d.rectangle([w // 4, 0, w - 1 - w // 4, h // 3], fill=(body, 255))        # cabin
    if w >= 8:
        d.rectangle([w // 4 + 1, 1, w - 2 - w // 4, max(1, h // 3 - 1)], fill=(glass, 255))
        d.rectangle([w // 8 + 1, h // 2, w // 8 + max(1, w // 8), h // 2 + max(0, h // 8)], fill=(lights, 255))
        d.rectangle([w - 2 - w // 8 - max(0, w // 8 - 1), h // 2, w - 2 - w // 8, h // 2 + max(0, h // 8)],
                    fill=(lights, 255))
    return im


def main():
    for p in range(PHASES):
        for ci, c in enumerate(CURVES):
            road(p, c).save(f"{OUT}/road_{ci}_{p}.png")
    # Player: solid white car. Rivals: grey cars with dark windows, four depth sizes.
    car(22, 11).save(f"{OUT}/player.png")
    car(22, 11, body=255, glass=255, lights=255).save(f"{OUT}/player_hit.png")
    for k, (w, h) in enumerate([(4, 2), (8, 4), (13, 7), (20, 10)]):
        car(w, h, body=150, glass=0, lights=255).save(f"{OUT}/rival_{k}.png")

    # Icons
    front = Image.new("RGB", (8, 8), (0, 0, 0))
    fd = ImageDraw.Draw(front)
    fd.polygon([(3, 1), (4, 1), (7, 7), (0, 7)], fill=(40, 40, 60))
    fd.line([(3, 1), (0, 7)], fill=(255, 160, 0))
    fd.line([(4, 1), (7, 7)], fill=(255, 160, 0))
    fd.point((3, 4), fill=(255, 255, 255))
    fd.point((4, 6), fill=(255, 255, 255))
    front.save("src/appmeta/icon_front_8x8.png")
    back = Image.new("L", (11, 11), 0)
    bd = ImageDraw.Draw(back)
    bd.line([(5, 0), (0, 10)], fill=255)
    bd.line([(5, 0), (10, 10)], fill=255)
    bd.line([(5, 3), (5, 4)], fill=200)
    bd.line([(5, 7), (5, 9)], fill=200)
    back.save("src/appmeta/icon_back_11x11.png")


if __name__ == "__main__":
    main()
