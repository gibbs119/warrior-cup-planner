#!/usr/bin/env python3
"""Fetch single-export aerial clips per course bbox (work/<course>-orig.jpg).

IMPORTANT (alignment bug Dec 27 2026): the previous clips were stitched /
vertically stretched (seam at mid-height, halves offset ~90-120 px), so
OSM overlay, hole lines and landing spots did not match the imagery.
Always fetch ONE export with bboxSR=imageSR=4326 and size aspect equal to
the bbox aspect IN DEGREES (not metres!). ArcGIS expands the returned
extent to match the requested size aspect in SR units; a metres-aspect
size (off by 1/cos(lat) ~1.20 in Scottsdale) silently stretches the
imagery ~20% N-S (portrait courses) or E-W (landscape), so OSM polygons,
hole lines and landing spots miss the turf by tens of metres away from
course centre (Joe's McDowell/Talon #17 screenshots, Dec 27 2026).
With degree-aspect size, pixel (x,y) maps linearly to lon/lat in bbox:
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
    deg_w, deg_h = e - w, n - s
    if deg_w > deg_h:
        W, H = 4096, round(4096 * deg_h / deg_w)
    else:
        H, W = 4096, round(4096 * deg_w / deg_h)
    params = dict(bbox=f'{w},{s},{e},{n}', bboxSR=4326, imageSR=4326,
                  size=f'{W},{H}', format='jpg', f='image')
    data = urllib.request.urlopen(BASE + '?' + urllib.parse.urlencode(params), timeout=120).read()
    im = Image.open(io.BytesIO(data)).convert('RGB')
    assert im.size == (W, H), (course, im.size, (W, H))
    im.save(f'{course}-orig.jpg', quality=92)
    print(course, im.size)
