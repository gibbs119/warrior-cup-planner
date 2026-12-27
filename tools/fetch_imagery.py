#!/usr/bin/env python3
"""Fetch single-export aerial clips per course bbox (work/<course>-orig.jpg).

IMPORTANT (alignment bug Dec 27 2026): the previous clips were stitched /
vertically stretched (seam at mid-height, halves offset ~90-120 px), so
OSM overlay, hole lines and landing spots did not match the imagery.
Always fetch ONE export with bboxSR=imageSR=4326 and size proportional to
the bbox in metres, so pixel (x,y) maps linearly to lon/lat in the bbox:
  lon = w + x/W*(e-w);  lat = n - y/H*(n-s)
Source: Esri World Imagery basemap (attribution: Esri, Maxar, Earthstar
Geographics and the GIS User Community).
"""
import json, math, urllib.request, urllib.parse, io
from PIL import Image

GEO = json.load(open('../assets/geo.json'))
BASE = 'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export'

for course, info in GEO.items():
    w, s, e, n = info['bbox']
    w_m = (e - w) * 111320 * math.cos(math.radians((s + n) / 2))
    h_m = (n - s) * 110540
    scale = 4096 / max(w_m, h_m)
    W, H = round(w_m * scale), round(h_m * scale)
    params = dict(bbox=f'{w},{s},{e},{n}', bboxSR=4326, imageSR=4326,
                  size=f'{W},{H}', format='jpg', f='image')
    data = urllib.request.urlopen(BASE + '?' + urllib.parse.urlencode(params), timeout=120).read()
    im = Image.open(io.BytesIO(data)).convert('RGB')
    assert im.size == (W, H), (course, im.size, (W, H))
    im.save(f'{course}-orig.jpg', quality=92)
    print(course, im.size, f'{w_m/W:.3f} m/px')
