#!/usr/bin/env python3
"""Approximate 3D objects for planner terrain.

Vegetation (trees/shrubs/cacti) is detected from the original public aerial:
dark-green pixels outside OSM turf/water polygons, aggregated on a ~6 m grid.
Buildings and cart paths come from OpenStreetMap footprints/lines
(work/<course>-objects-osm.json, fetched from Overpass). All placement is
approximate dressing, not survey data.
Output: assets/objects.json (compact arrays, lon/lat rounded to 6 dp).
"""
import json, math, hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

COURSES = ['raptor', 'talon', 'mcdowell']
GEO = json.load(open('../assets/geo.json'))


def turf_mask(course, W, H):
    """True where turf/water/bunker polygons are (exclude vegetation there)."""
    d = json.load(open(f'{course}-osm.json'))
    w, s, e, n = GEO[course]['bbox']
    m = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(m)
    for el in d['elements']:
        rings = []
        if el['type'] == 'way' and 'geometry' in el:
            rings.append(el['geometry'])
        elif el['type'] == 'relation':
            for mem in el.get('members', []):
                if mem.get('geometry'):
                    rings.append(mem['geometry'])
        for r in rings:
            pts = [((g['lon'] - w) / (e - w) * W, (n - g['lat']) / (n - s) * H) for g in r]
            if len(pts) >= 3:
                dr.polygon(pts, fill=255)
    a = np.asarray(m) > 0
    return ndimage.binary_dilation(a, iterations=3)


def vegetation(course):
    im = Image.open(f'{course}-orig.jpg').convert('RGB')
    W, H = im.size
    w, s, e, n = GEO[course]['bbox']
    width_m = (e - w) * 111320 * math.cos(math.radians((s + n) / 2))
    m_per_px = width_m / W
    a = np.asarray(im).astype(np.int16)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    # dark, green-dominant canopy/shrub pixels (desert scrub + trees)
    veg = (G > R + 6) & (G > B + 4) & (G < 150) & (R < 140)
    veg &= ~turf_mask(course, W, H)
    veg = ndimage.binary_opening(veg, structure=np.ones((2, 2)))
    cell = max(6, int(round(6.0 / m_per_px)))  # ~6 m grid
    out = []
    for gy in range(0, H - cell, cell):
        for gx in range(0, W - cell, cell):
            block = veg[gy:gy + cell, gx:gx + cell]
            frac = block.mean()
            if frac < 0.16:
                continue
            ys, xs = np.nonzero(block)
            cx, cy = gx + xs.mean(), gy + ys.mean()
            lon = w + cx / W * (e - w)
            lat = n - cy / H * (n - s)
            # deterministic jitter/size from position hash
            hsh = int(hashlib.md5(f'{course}{gx}{gy}'.encode()).hexdigest()[:6], 16)
            if frac > 0.58:      # dense canopy -> tree
                typ, hgt, rad = 0, 5.5 + (hsh % 40) / 10, 2.6 + (hsh % 20) / 10
            elif frac > 0.34:    # shrub cluster
                typ, hgt, rad = 1, 1.6 + (hsh % 18) / 10, 1.6 + (hsh % 14) / 10
            else:                # sparse desert green -> cactus/shrub mix
                typ = 2 if hsh % 3 == 0 else 1
                hgt, rad = (2.2 + (hsh % 20) / 10, 0.55) if typ == 2 else (1.3 + (hsh % 12) / 10, 1.3)
            out.append([round(lon, 6), round(lat, 6), round(hgt, 1), round(rad, 1), typ])
    # cap for phone perf, keep largest first then restore spread by stride
    if len(out) > 2400:  # stratified cap: keep type mix + spatial spread
        by = {t: [v for v in out if v[4] == t] for t in (0, 1, 2)}
        out = []
        for t, lst in by.items():
            quota = max(1, int(2400 * len(lst) / sum(len(x) for x in by.values())))
            step = max(1, len(lst) / quota)
            out += [lst[int(i * step)] for i in range(min(quota, len(lst)))]
    return out


def buildings_paths(course):
    d = json.load(open(f'{course}-objects-osm.json'))
    w, s, e, n = GEO[course]['bbox']
    clat = math.cos(math.radians((s + n) / 2))
    buildings, paths = [], []
    for el in d['elements']:
        tags = el.get('tags') or {}
        geom = el.get('geometry') or []
        if len(geom) < 2:
            continue
        if tags.get('building'):
            lons = [g['lon'] for g in geom]; lats = [g['lat'] for g in geom]
            clon, clatv = sum(lons) / len(lons), sum(lats) / len(lats)
            wm = (max(lons) - min(lons)) * 111320 * clat
            dm = (max(lats) - min(lats)) * 110540
            if wm < 4 or dm < 4 or wm > 90 or dm > 90:
                continue
            # orientation from longest edge
            best, rot = 0, 0
            for i in range(len(geom) - 1):
                dx = (geom[i + 1]['lon'] - geom[i]['lon']) * 111320 * clat
                dy = (geom[i + 1]['lat'] - geom[i]['lat']) * 110540
                L = dx * dx + dy * dy
                if L > best:
                    best, rot = L, math.degrees(math.atan2(dy, dx))
            hgt = 7.5 if tags['building'] in ('commercial', 'retail', 'school', 'yes') and wm * dm > 600 else 5.2
            buildings.append([round(clon, 6), round(clatv, 6), round(wm, 1), round(dm, 1), round(rot), hgt])
        elif tags.get('highway') in ('path', 'footway', 'track'):
            pts = [[round(g['lon'], 6), round(g['lat'], 6)] for g in geom]
            # simplify: drop near-duplicate points (~3 m)
            simp = [pts[0]]
            for p in pts[1:]:
                if abs(p[0] - simp[-1][0]) * 111320 * clat + abs(p[1] - simp[-1][1]) * 110540 > 3:
                    simp.append(p)
            if len(simp) >= 2:
                paths.append(simp)
    return buildings, paths


if __name__ == '__main__':
    result = {}
    for c in COURSES:
        veg = vegetation(c)
        bld, paths = buildings_paths(c)
        result[c] = {'veg': veg, 'buildings': bld, 'paths': paths}
        from collections import Counter
        print(c, 'veg', len(veg), Counter(v[4] for v in veg), 'buildings', len(bld), 'paths', len(paths),
              'pathpts', sum(len(p) for p in paths))
    json.dump(result, open('../assets/objects.json', 'w'), separators=(',', ':'))
    print('wrote assets/objects.json')
