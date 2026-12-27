#!/usr/bin/env python3
"""Build DEM clips from USGS 3DEP 1 m lidar DEM tiles (AZ_MaricopaPinal_2020_B20).

Window-reads the public GeoTIFF tiles on S3 via GDAL /vsicurl (range
requests, no 300 MB downloads), reprojects each course bbox to a ~1 m/px
lon/lat grid, and encodes 16-bit PNG base64 for the repo.
Encoding (shared with index.html): elevation_m = 350 + ((R<<8)|G)/50.
Vertical datum NAVD88 metres as served. Requires rasterio.
Validated Dec 27 2026 against USGS EPQS point queries (see README).
"""
import json, math, base64, io, os
import numpy as np
from PIL import Image
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_bounds

os.environ.setdefault('GDAL_HTTP_UNSAFESSL', 'YES')  # sandbox proxy MITM only
GEO = json.load(open('../assets/geo.json'))
TILES = [
    'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/'
    f'AZ_MaricopaPinal_2020_B20/TIFF/USGS_1M_12_{t}_AZ_MaricopaPinal_2020_B20.tif'
    for t in ('x41y373', 'x42y373', 'x41y372', 'x42y372')
]

for course, info in GEO.items():
    w, s, e, n = info['bbox']
    width_m = (e - w) * 111320 * math.cos(math.radians((s + n) / 2))
    height_m = (n - s) * 110540
    scale = min(1.0, 2048 / max(width_m, height_m))
    W, H = int(round(width_m * scale)), int(round(height_m * scale))
    dest = np.full((H, W), np.nan, dtype=np.float32)
    transform = from_bounds(w, s, e, n, W, H)
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',
                      CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',
                      GDAL_HTTP_UNSAFESSL='YES'):
        for url in TILES:
            with rasterio.open('/vsicurl/' + url) as ds:
                tmp = np.full((H, W), np.nan, dtype=np.float32)
                reproject(source=rasterio.band(ds, 1), destination=tmp,
                          dst_transform=transform, dst_crs='EPSG:4326',
                          dst_nodata=np.nan, resampling=Resampling.bilinear)
                fill = np.isnan(dest) & ~np.isnan(tmp) & (tmp > -100)
                dest[fill] = tmp[fill]
    assert not np.isnan(dest).any(), (course, 'nodata holes remain')
    code = np.clip(np.round((dest - 350) * 50), 0, 65535).astype(np.uint16)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)
    rgb[..., 0] = (code >> 8) & 255
    rgb[..., 1] = code & 255
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, format='PNG', optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    open(f'../assets/{course}-dem.png.b64', 'w').write(b64)
    print(course, f'{W}x{H}', f'{width_m/W:.2f} m/px',
          f'elev {dest.min():.1f}-{dest.max():.1f} m', f'b64 {len(b64)//1024} KiB')
