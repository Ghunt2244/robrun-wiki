#!/usr/bin/env python3
"""Render ORIGINAL map backgrounds from factual game geometry.

The factual geometry (coastlines, road network, building footprints, terrain
classes, floor-plan walls) is segmented from reference material into semantic
masks; everything visible is then re-rasterized from those masks with our own
palette, outlines and shading. No source pixels are copied: colors, edges and
shading are our own render. Sources never ship - only our renders do.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

INK = (15, 17, 21)

def classify(a, protos):
    """Nearest-prototype classification, chunked over rows. a: HxWx3, protos: Nx3."""
    P = np.asarray(protos, dtype=float)
    out = np.empty(a.shape[:2], np.uint8)
    step = max(1, int(4e8 / (a.shape[1] * len(P) * 3 * 8)))  # cap chunk at ~400MB
    for y0 in range(0, a.shape[0], step):
        blk = a[y0:y0 + step].astype(float)
        d = ((blk[:, :, None, :] - P[None, None, :, :]) ** 2).sum(-1)
        out[y0:y0 + step] = d.argmin(-1)
    return out

def mode_filter(cls, size=9):
    """Majority-vote filter to erase thin overlays/icons baked into sources. Memory-light."""
    n = cls.max() + 1
    best = np.zeros(cls.shape, np.float32)
    out = np.zeros(cls.shape, np.uint8)
    for i in range(n):
        s = ndimage.uniform_filter((cls == i).astype(np.float32), size=size)
        upd = s > best
        out[upd] = i
        best[upd] = s[upd]
    return out

def render(cls, palette, outlines=None, out_dim=2):
    h, w = cls.shape
    img = np.zeros((h, w, 3), float)
    for i, col in enumerate(palette):
        img[cls == i] = col
    if outlines is not None:
        # darker 1px seams where the class changes (our own edge styling)
        edge = np.zeros((h, w), bool)
        edge[:, 1:] |= cls[:, 1:] != cls[:, :-1]
        edge[1:, :] |= cls[1:, :] != cls[:-1, :]
        edge = ndimage.binary_dilation(edge, iterations=out_dim)
        img[edge] *= 0.82
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

# ======================= LOOTY BAY CITY (4096x3355) =======================
src = np.array(Image.open("/tmp/maphunt/city-map-original.png").convert("RGB"))
PROTO = [  # factual classes: deep water, shallow water, land, beach, road, bldg light, bldg mid, detail white
    (96, 160, 176), (112, 192, 192), (240, 240, 224), (240, 240, 192),
    (128, 128, 128), (208, 208, 208), (192, 192, 176), (240, 240, 240),
]
cls = classify(src, PROTO)
cls = mode_filter(cls, 5)
# my palette: same cartographic family, our own values
PAL = [
    (78, 152, 166),   # deep water
    (110, 178, 184),  # shallow water
    (236, 233, 212),  # land
    (233, 226, 182),  # beach
    (122, 124, 128),  # roads
    (203, 204, 206),  # light buildings
    (186, 183, 168),  # mid buildings
    (244, 244, 240),  # road markings / highlights
]
img = render(cls, PAL, outlines=True, out_dim=1)
img.save("/tmp/render-city.png")
img.resize((img.width // 4, img.height // 4)).save("/tmp/thumb-render-city.png")
print("city rendered", img.size)

# ======================= GLOBAL DESERT (2694x1984) =======================
src = np.array(Image.open("/tmp/maphunt/global-map.webp").convert("RGB")).astype(float)
sm = ndimage.gaussian_filter(src, sigma=(3, 3, 0))  # erase baked-in hex lines/UI diamonds
PROTO_D = [
    (64, 130, 132),    # water
    (188, 138, 84),    # sand light
    (168, 120, 70),    # sand mid
    (146, 106, 62),    # sand dark
    (96, 76, 56),      # rock / canyon
    (38, 50, 48),      # mountain shadow
    (110, 118, 66),    # vegetation
    (158, 148, 92),    # fields
    (110, 116, 100),   # urban blocks (Looty Bay on the coast)
]
cls = classify(sm.astype(np.uint8), PROTO_D)
cls = mode_filter(cls, 13)
PAL_D = [
    (62, 124, 136),    # water
    (196, 150, 96),    # sand light
    (176, 128, 80),    # sand mid
    (152, 110, 70),    # sand dark
    (104, 84, 62),     # rock
    (52, 60, 56),      # mountain
    (118, 126, 72),    # vegetation
    (170, 158, 100),   # fields
    (154, 148, 128),   # urban
]
img = render(cls, PAL_D, outlines=None)
# our own relief shading: elevation from class rank, shaded from a fixed light
elev_rank = {0: 0.0, 1: 1.0, 2: 1.05, 3: 1.1, 4: 1.6, 5: 2.2, 6: 1.2, 7: 1.15, 8: 1.05}
elev = np.vectorize(elev_rank.get)(cls).astype(float)
elev = ndimage.gaussian_filter(elev, 8)
gy, gx = np.gradient(elev)
shade = np.clip(1.0 - 2.2 * gx - 1.2 * gy, 0.82, 1.18)
a = np.array(img).astype(float) * shade[:, :, None]
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
img.save("/tmp/render-desert.png")
img.resize((img.width // 4, img.height // 4)).save("/tmp/thumb-render-desert.png")
print("desert rendered", img.size)

# ======================= LENNY'S MOTEL (2048x1205) =======================
src = np.array(Image.open("/tmp/maphunt/hub-floorplan.png").convert("RGB"))
PROTO_M = [
    (32, 48, 48),      # exterior void
    (224, 224, 208),   # floor
    (96, 112, 96),     # walls
    (48, 64, 48),      # interior shadow/doors
    (144, 160, 128),   # wall tops / trim
    (224, 176, 96),    # amber markers
]
cls = classify(src, PROTO_M)
cls = mode_filter(cls, 3)
PAL_M = [
    (16, 20, 26),      # void -> our ink
    (232, 229, 210),   # floor
    (102, 116, 102),   # walls
    (52, 66, 56),      # doors/shadow
    (148, 160, 132),   # trim
    (228, 178, 96),    # accents
]
img = render(cls, PAL_M, outlines=True, out_dim=1)
img.save("/tmp/render-motel.png")
img.resize((img.width // 4, img.height // 4)).save("/tmp/thumb-render-motel.png")
print("motel rendered", img.size)
