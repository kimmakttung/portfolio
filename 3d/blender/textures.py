"""Draw the lab's tileable textures (at most 1024 px) into 3d/textures.

    python 3d/blender/textures.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "textures"
rng = np.random.default_rng(7)


def noise(height, width, across, down):
    """Seamless noise; larger `across`/`down` means longer features (px)."""
    fy = np.fft.fftfreq(height)[:, None] * down
    fx = np.fft.fftfreq(width)[None, :] * across
    spectrum = np.fft.fft2(rng.standard_normal((height, width))) * np.exp(-(fx**2 + fy**2) * 4)
    field = np.fft.ifft2(spectrum).real
    return (field - field.mean()) / field.std()


def blend(dark, light, amount):
    amount = np.clip(amount, 0, 1)[..., None]
    return np.array(dark) * (1 - amount) + np.array(light) * amount


def save(name, pixels):
    Image.fromarray(np.clip(pixels, 0, 255).astype("uint8")).save(OUT / name, quality=88)


def wood(name, dark, light, contrast=.2):
    size = 1024
    grain = noise(size, size, 5, 420) * .5 + noise(size, size, 40, 900) * .7 + noise(size, size, 2, 90) * .25
    save(name, blend(dark, light, .5 + grain * contrast))


def black_marble(name, slabs=0, vein=.5):
    size = 1024
    y, x = np.mgrid[0:size, 0:size] / size
    warp = noise(size, size, 330, 330) * .9 + noise(size, size, 90, 90) * .22 + noise(size, size, 24, 24) * .05
    veins = 0
    # Long diagonal bands bent by noise; whole numbers keep the tile seamless.
    for across, down, width, strength in ((1, 1, .02, 1), (2, 1, .008, .5), (1, 2, .006, .4)):
        phase = np.sin(np.pi * 2 * (x * across + y * down) / 1 + warp * 1.1 + strength * 9)
        fade = np.clip(noise(size, size, 240, 240) * .55 + .05, 0, 1)
        veins = veins + (np.exp(-np.abs(phase) / width) + np.exp(-np.abs(phase) / (width * 9)) * .16) * fade * strength
    pixels = blend((17, 16, 17), (30, 28, 28), .5 + noise(size, size, 120, 120) * .25)
    pixels += (np.array((165, 155, 146)) - pixels) * np.clip(veins * vein, 0, 1)[..., None]
    if slabs:
        for i in range(slabs):
            line = i * size // slabs
            pixels[line:line + 2] = pixels[:, line:line + 2] = (6, 6, 6)
    save(name, pixels)


def night_facade():
    """One tile = 16 bays x 16 storeys of an office tower at night."""
    cell, count = 32, 16
    pixels = np.full((cell * count, cell * count, 3), (5, 6, 9), float)
    tones = np.array([(255, 196, 128), (255, 222, 178), (190, 208, 235)])
    for row in range(count):
        busy = rng.choice([.06, .18, .45], p=[.45, .4, .15])
        for col in range(count):
            lit = rng.random() < busy
            colour = tones[rng.choice(3, p=[.5, .35, .15])] * rng.uniform(.35, 1) if lit else (11, 13, 19)
            y, x = row * cell, col * cell
            pixels[y + 9:y + 26, x + 5:x + 28] = colour
    save("night_facade.jpg", pixels)


def night_sky():
    height = np.linspace(1, 0, 512)
    stops = [0, .30, .36, .46, .65, 1]
    colours = np.array([(12, 11, 14), (40, 30, 30), (62, 44, 40), (30, 27, 37), (12, 13, 22), (5, 6, 11)])
    column = np.stack([np.interp(height, stops, colours[:, c]) for c in range(3)], -1)
    pixels = np.repeat(column[:, None], 64, 1) + rng.uniform(-.8, .8, (512, 64, 1))
    save("night_sky.jpg", pixels)


def screen_idle():
    """What the exhibition screen shows until a case image replaces it."""
    width, height, big = 1024, 576, 2
    image = Image.new("RGB", (width * big, height * big), (13, 12, 13))
    draw = ImageDraw.Draw(image)
    x, y, r = width * big // 2, height * big // 2, 176 * big
    draw.ellipse((x - r, y - r, x + r, y + r), outline=(196, 158, 116), width=2 * big)
    draw.ellipse((x + r - 5 * big, y - 5 * big, x + r + 5 * big, y + 5 * big), fill=(206, 34, 44))
    draw.text((x, y), "conect labo", (236, 226, 212), ImageFont.truetype("DejaVuSerif.ttf", 42 * big), "mm")
    image.resize((width, height), Image.LANCZOS).save(OUT / "screen_idle.jpg", quality=92)


def placeholder_photos():
    """Quiet abstract landscapes that stand in until real photos arrive."""
    shapes = "PLPPLLP"              # portrait or landscape, as in photo_frames.py
    for number, shape in enumerate(shapes, 1):
        width, height = (768, 1024) if shape == "P" else (1024, 768)
        tone = rng.uniform(.85, 1.1)
        x, y = np.meshgrid(np.arange(width), np.linspace(0, 1, height))
        pixels = blend((22, 34, 50), (128, 164, 196), 1 - np.abs(y - .55) * 1.6)
        cx, cy, r = width * rng.uniform(.3, .7), height * rng.uniform(.26, .4), 68
        disc = np.clip(r - np.hypot(x - cx, y * height - cy), 0, 1)[..., None]
        sun = np.array((226, 240, 252))
        pixels = pixels * (1 - disc) + sun * disc
        for layer in range(4):
            line = .52 + layer * .12 + noise(1, width, 380, 1)[0] * .035 + noise(1, width, 52, 1)[0] * .005
            pixels[y > line] = np.array((84, 116, 146)) * (1 - layer * .24)
        pixels += rng.normal(0, 3, (height, width, 1))
        save(f"photo_{number:02}.jpg", pixels * tone)


def hologram_light():
    """Transparent strips: the projector's beam and the photos' scan lines."""
    colour = (191, 224, 255)

    def strip(name, alpha):
        pixels = np.zeros((len(alpha), 8, 4))
        pixels[..., :3], pixels[..., 3] = colour, np.asarray(alpha)[:, None] * 255
        Image.fromarray(pixels.astype("uint8"), "RGBA").save(OUT / name)
    up = np.linspace(1, 0, 256)     # first row is the top of the beam
    strip("holo_beam.png", .10 * (1 - up) ** 1.6)
    strip("holo_scan.png", np.where(np.arange(512) % 8 < 2, .13, .015))


OUT.mkdir(exist_ok=True)
wood("smoked_oak.jpg", (30, 21, 16), (74, 52, 39))
black_marble("marble_wall.jpg")
black_marble("marble_floor.jpg", slabs=4)
night_facade()
night_sky()
screen_idle()
placeholder_photos()
hologram_light()
black_marble("marble_table.jpg", vein=1.3)
