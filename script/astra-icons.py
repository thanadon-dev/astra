"""Astra app icon generator: geometric 'A' on a rounded-square gradient badge."""
import sys
from PIL import Image, ImageDraw

S = 4096          # supersample canvas
SIZES = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]

CHANNELS = {
    "app-icon.ico":         ((0x4F, 0x46, 0xE5), (0x7C, 0x3A, 0xED)),  # stable  indigo -> violet
    "app-icon-preview.ico": ((0x0D, 0x94, 0x88), (0x14, 0xB8, 0xA6)),  # preview teal
    "app-icon-nightly.ico": ((0x1E, 0x29, 0x3B), (0x47, 0x55, 0x69)),  # nightly slate
    "app-icon-dev.ico":     ((0xD9, 0x77, 0x06), (0xF5, 0x9E, 0x0B)),  # dev     amber
}

def k(v):  # 1024-space coord -> supersampled canvas
    return round(v * S / 1024)

def gradient(top, bottom):
    g = Image.new("RGB", (1, S))
    px = g.load()
    for y in range(S):
        t = y / (S - 1)
        px[0, y] = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return g.resize((S, S))

def badge_mask():
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=k(224), fill=255)
    return m

def letter_a_mask():
    """White = the 'A' glyph. Outer triangle, minus inner triangle, plus crossbar."""
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    d.polygon([(k(512), k(220)), (k(792), k(812)), (k(232), k(812))], fill=255)
    # inner triangle runs off the bottom edge -> separates the two legs
    d.polygon([(k(512), k(372)), (k(672), k(950)), (k(352), k(950))], fill=0)
    d.rectangle([k(380), k(636), k(644), k(730)], fill=255)
    return m

def build(top, bottom):
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icon.paste(gradient(top, bottom), (0, 0), badge_mask())
    icon.paste((255, 255, 255, 255), (0, 0), letter_a_mask())
    return icon

out_dir = sys.argv[1].rstrip("/")
for name, (top, bottom) in CHANNELS.items():
    master = build(top, bottom).resize((1024, 1024), Image.LANCZOS)
    frames = [master.resize(s, Image.LANCZOS) for s in SIZES]
    frames[0].save(f"{out_dir}/{name}", format="ICO", sizes=SIZES,
                   append_images=frames[1:])
    print(f"wrote {name}")

# one PNG so the shape is reviewable without opening an .ico
build(*CHANNELS["app-icon.ico"]).resize((512, 512), Image.LANCZOS).save(f"{out_dir}/astra-preview.png")
print("wrote astra-preview.png")
