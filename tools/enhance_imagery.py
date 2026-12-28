#!/usr/bin/env python3
"""Enhance public NAIP/USGS aerials: honest color grade only.
OSM polygons guide selective turf/water/sand recolor; luminance texture
from the original photo is preserved everywhere (no invented features).
"""
import json, base64
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

COURSES = ['raptor', 'talon', 'mcdowell']
GEO = json.load(open('../assets/geo.json'))

def polys(course):
    """Return {kind: [ [(x,y),...], ... ]} in image pixel coords."""
    d = json.load(open(f'{course}-osm.json'))
    im = Image.open(f'{course}-orig.jpg'); W, H = im.size
    w, s, e, n = GEO[course]['bbox']
    def px(lon, lat):
        return ((lon - w) / (e - w) * W, (n - lat) / (n - s) * H)
    out = {}
    for el in d['elements']:
        tags = el.get('tags') or {}
        kind = tags.get('golf') or tags.get('natural')
        if kind in ('water_hazard', 'lateral_water_hazard'):
            kind = 'water'
        rings = []
        if el['type'] == 'way' and 'geometry' in el:
            rings.append([(g['lon'], g['lat']) for g in el['geometry']])
        elif el['type'] == 'relation':
            for m in el.get('members', []):
                if m.get('geometry'):
                    rings.append([(g['lon'], g['lat']) for g in m['geometry']])
        for r in rings:
            # skip regional natural=water polygons (course-scale water only)
            if kind == 'water' and r and (max(p[0] for p in r) - min(p[0] for p in r) > 0.004
                                          or max(p[1] for p in r) - min(p[1] for p in r) > 0.004):
                continue
            if len(r) >= 3:
                out.setdefault(kind, []).append([px(lon, lat) for lon, lat in r])
    return out, (W, H)

def mask(rings, size, feather):
    m = Image.new('L', size, 0)
    dr = ImageDraw.Draw(m)
    for r in rings:
        dr.polygon(r, fill=255)
    a = np.asarray(m, dtype=np.float32) / 255.0
    if feather:
        a = ndimage.gaussian_filter(a, feather)
    return np.clip(a, 0, 1)

def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def grade(course):
    im = Image.open(f'{course}-orig.jpg').convert('RGB')
    W, H = im.size
    orig = np.asarray(im, dtype=np.float32) / 255.0

    # --- gentle denoise: blend a light blur only where locally flat ---
    blur = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), dtype=np.float32) / 255.0
    grad = np.abs(orig - blur).mean(axis=2)
    flat = 1.0 - smoothstep(grad, 0.012, 0.05)
    img = orig * (1 - 0.55 * flat[..., None]) + blur * (0.55 * flat[..., None])

    # --- global dehaze / contrast / white balance ---
    img = np.clip((img - 0.035) / 0.93, 0, 1)              # black/white point
    img = img * img * (3 - 2 * img) * 0.35 + img * 0.65    # mild S-curve
    img[..., 0] *= 0.985; img[..., 2] *= 1.03               # cool the tan cast
    lum = img @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    img = np.clip(lum[..., None] + (img - lum[..., None]) * 1.14, 0, 1)  # saturation

    # texture detail from original luminance (keeps mowing stripes, trees, paths)
    lum0 = orig @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    lum_blur = ndimage.gaussian_filter(lum0, 6)
    detail = np.clip((lum0 / np.maximum(lum_blur, 0.05)) ** 1.35, 0.45, 1.65)

    rings, size = polys(course)
    feather = max(2.6, W / 1300)
    sat0 = orig.max(axis=2) - orig.min(axis=2)

    def recolor(kind, dark, bright, alpha, lum_lo=0.10, lum_hi=0.62):
        nonlocal img
        if kind not in rings:
            return
        m = mask(rings[kind], size, feather)
        t = smoothstep(lum0, lum_lo, lum_hi)[..., None]
        base = np.array(dark, np.float32) * (1 - t) + np.array(bright, np.float32) * t
        target = np.clip(base * detail[..., None], 0, 1)
        # protect trees (very dark) and cart paths / concrete (bright, low sat)
        protect = smoothstep(lum0, 0.05, 0.13) * (1 - smoothstep(lum0, 0.62, 0.8) * (1 - smoothstep(sat0, 0.05, 0.16)))
        gate = 1.0
        if kind == 'water':
            gate = (1 - smoothstep(lum0, 0.16, 0.30)) * smoothstep(orig[..., 2] + orig[..., 1] - 2 * orig[..., 0], -0.06, 0.02)
        a = (m * alpha * protect * gate)[..., None]
        img = img * (1 - a) + target * a

    # order: rough under fairway under tee/green; sand & water last
    recolor('rough',   (0.09, 0.20, 0.07),  (0.22, 0.40, 0.15), 0.52)
    recolor('fairway', (0.11, 0.28, 0.09),  (0.30, 0.52, 0.20), 0.68)
    recolor('tee',     (0.12, 0.31, 0.10),  (0.33, 0.55, 0.22), 0.66)
    recolor('green',   (0.15, 0.38, 0.13),  (0.40, 0.64, 0.27), 0.74)
    recolor('bunker',  (0.55, 0.44, 0.28),   (0.96, 0.87, 0.66), 0.62, lum_lo=0.18, lum_hi=0.75)
    recolor('water',   (0.03, 0.20, 0.34),   (0.08, 0.42, 0.58), 0.88, lum_lo=0.02, lum_hi=0.30)

    # desert vegetation outside turf: deepen existing green shrubs/trees
    greenish = smoothstep(orig[..., 1] - orig[..., 0], 0.005, 0.05) * smoothstep(lum0, 0.04, 0.12)
    boost = (greenish * 0.18 * (1 - smoothstep(lum0, 0.32, 0.5)))[..., None]
    veg = img.copy(); veg[..., 1] *= 1.18; veg[..., 0] *= 0.82; veg[..., 2] *= 0.85
    img = img * (1 - boost) + np.clip(veg, 0, 1) * boost

    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    out = out.filter(ImageFilter.UnsharpMask(radius=2.2, percent=85, threshold=2))
    out.save(f'{course}-enh.jpg', quality=88, subsampling=1)
    print(course, out.size)
    return out

if __name__ == '__main__':
    for c in COURSES:
        grade(c)
