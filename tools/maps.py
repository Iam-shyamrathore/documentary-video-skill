"""Documentary map, Terrarium hillshade relief, pulsing pin, and route-arc toolkit."""
import math
from pathlib import Path
from urllib.request import Request, urlopen

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from studio import FONTS, GOLD, INK, CREAM


def merc(lat: float, lon: float, zoom: int = 7, tile_size: int = 256) -> np.ndarray:
    """Return global Web Mercator pixel (x, y) for (lat, lon) at `zoom`."""
    n = (2 ** zoom) * tile_size
    x = (lon + 180.0) / 360.0 * n
    sin_lat = math.sin(math.radians(lat))
    y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) * 0.5 * n
    return np.array([x, y], dtype=np.float64)


def terrarium_elevation(rgb: np.ndarray) -> np.ndarray:
    """Decode AWS/Mapzen Terrarium RGB elevation tiles into meters above sea level."""
    r, g, b = rgb[:, :, 0].astype(np.float32), rgb[:, :, 1].astype(np.float32), rgb[:, :, 2].astype(np.float32)
    return np.maximum(0.0, r * 256.0 + g + b / 256.0 - 32768.0)


def hillshade(dem_m: np.ndarray, px_meters: float = 918.0, exaggeration: float = 12.0) -> np.ndarray:
    """Compute directional relief shading array from elevation in meters."""
    z = cv.GaussianBlur(dem_m.astype(np.float32), (5, 5), 0.84) * (exaggeration / max(1.0, px_meters))
    dy, dx = np.gradient(z)
    return np.clip((0.93 + 0.82 * dx + 0.89 * dy) / np.sqrt(1.0 + dx * dx + dy * dy), 0.31, 1.65)


def tint_relief(rgb: np.ndarray, shade: np.ndarray, water_mask: np.ndarray = None) -> np.ndarray:
    """Apply dark-teal editorial grading across satellite/terrain imagery."""
    f_rgb = rgb.astype(np.float32)
    gray = cv.cvtColor(rgb.astype(np.uint8), cv.COLOR_RGB2GRAY).astype(np.float32)
    tinted = gray[:, :, None] * np.array([0.74, 1.05, 1.04]) + np.array([12.0, 43.0, 54.0]) + f_rgb * 0.17
    tinted = tinted * shade[:, :, None] + np.array([6.0, 14.0, 20.0])
    if water_mask is not None:
        tinted[water_mask] = [9.0, 41.0, 63.0]
    return np.clip(tinted, 0, 255).astype(np.uint8)


def draw_pin(im: Image.Image, x: float, y: float, r: int = 11, color: str = GOLD,
             pulse: float = 0.0, label: str = None, font_name: str = 'Montserrat', label_size: int = 28):
    """Draw a documentary locator pin with optional expanding halo ring and crisp stroke label."""
    d = ImageDraw.Draw(im)
    px, py = round(x), round(y)
    if pulse > 0.0:
        pr = round(r + 120 * pulse)
        d.ellipse((px - pr, py - pr, px + pr, py + pr), outline=color, width=3)
    d.ellipse((px - r - 4, py - r - 4, px + r + 4, py + r + 4), fill=INK)
    d.ellipse((px - r, py - r, px + r, py + r), fill=color)
    if label:
        fnt = ImageFont.truetype(str(FONTS / f'{font_name}.ttf'), label_size)
        d.text((px + r + 10, py + 4), label, font=fnt, anchor='lm', fill=CREAM, stroke_width=2, stroke_fill=INK)


def route_arc(im: Image.Image, pt_a, pt_b, progress: float = 1.0, arch_px: float = 90.0,
              color: str = GOLD, width: int = 4, segments: int = 28):
    """Draw a partial/full parabolic documentary route curve between two pixel points."""
    p = max(0.0, min(1.0, progress))
    if p <= 0.0:
        return
    d = ImageDraw.Draw(im)
    ax, ay = pt_a
    bx, by = pt_b

    def curve(u):
        return (ax + (bx - ax) * u, ay + (by - ay) * u - arch_px * 4.0 * u * (1.0 - u))

    for i in range(segments):
        u0 = i / segments
        if u0 >= p:
            break
        u1 = min(p, (i + 0.65) / segments)
        d.line([curve(u0), curve(u1)], fill=color, width=width)


def fetch_tile(url_template: str, z: int, x: int, y: int, out_path: Path, user_agent: str = 'HistoryStudio/1.0') -> Path:
    """Download and cache a slippy-map raster tile."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        return out_path
    req = Request(url_template.format(z=z, x=x, y=y), headers={'User-Agent': user_agent})
    with urlopen(req, timeout=30) as resp:
        out_path.write_bytes(resp.read())
    return out_path
