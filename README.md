# Warrior Cup Planner — 3D Lidar

Team shot-planning for Warrior Cup Scottsdale Feb 26–28, 2027.
McDowell Mountain (Fri) · Grayhawk Raptor (Sat) · Grayhawk Talon (Sun).

Full-screen hole view (Blue Tees-style layout) with three view modes on the
same USGS 3DEP lidar DEM terrain in Three.js: **Satellite** (real aerial
imagery), **3D Clean** (stylized smooth desert, striped fairways, mesquite/
saguaro vegetation, paths/bunkers/water from OSM surfaces), and **Heat**
(lidar elevation ramp with 10 ft contours + surface outlines). Mode persists
per device. **True Distance** panel breaks center yardage into wind
(direction + head/tail part vs shot bearing), air density, density
altitude, elevation (lidar Δft/3), and green slope (last-35y rise).
Stock carries are a home baseline (default Jacksonville sea level,
70°F, 35% RH; home elevation/temp/RH editable). One moist-air density
calculation — absolute lidar elevation at the ball + temperature +
humidity + station pressure estimated from editable sea-level pressure —
replaces separate temp/humidity terms so nothing is double-counted:
carry factor = (ρ_home/ρ_here)^k, k≈0.36 driver → 0.54 mid-iron →
0.42 LW (≈1.1%/1,000 ft driver, ≈1.5%/1,000 ft irons, in line with
Titleist's 1.16%/1,000 ft rule and club-specific models). Wind
(−0.85%/mph head, +0.45%/mph tail, density-scaled), crosswind drift,
reduced curve/apex in thin air, and a touch more rollout also apply to
club carries/landing spots. Sample late-Feb Scottsdale defaults: hole
temp from 8–9am tee curve, 5 mph NW, 30% humidity, 29.92 inHg. big front/center/back
yardage bar, hole strip, shot line with club chips, crisp surface overlay (fairway mowing stripes /
rough / green+fringe / tee / bunker / water / cart paths, OSM polygons
draped on terrain, legend + hazard/OB dashed lines, surface readout at
tap & landing; McDowell rough fringe approximated from hole corridors
where OSM is sparse — only 3 mapped bunkers there),
shot types, hazard-aware auto-plan, player profiles/bags, match context,
shared team plans/notes (Vercel Blob via /api/shared). Tap the map for a
marker with distance / to-green / elevation / plays-like readout.

## Data & attribution
- Imagery: Esri World Imagery basemap (attribution: Esri, Maxar, Earthstar
  Geographics and the GIS User Community), single-export clips per course
  bbox (tools/fetch_imagery.py), color-enhanced (dehaze/contrast/sharpen +
  OSM-polygon-guided turf/water/sand grade, original luminance texture
  preserved — no features added or moved; tools/enhance_imagery.py).
  - Alignment fix Dec 27, 2026 (two rounds): first clips were stitched/
    stretched; the single-export replacement still missed by tens of metres
    (Joe's McDowell/Talon #17 screenshots: water/green polygons covering
    land/houses) because the export size aspect was computed in metres
    while bboxSR=4326 is degrees — ArcGIS expands the returned extent to
    the requested aspect in SR units, stretching imagery ~20%
    (1/cos(lat)) N-S on portrait courses, E-W on Raptor. Fixed by
    requesting size aspect = bbox aspect in degrees
    (tools/fetch_imagery.py), so imagery, DEM, OSM polygons and surface
    texture share one exact linear lon/lat grid; polygon outlines now hug
    lake/green edges in imagery crops. Vegetation regenerated. Also
    dropped the regional natural=water polygon at McDowell (1.37 km2
    canal/river) from surfaces — course-scale water only
    (tools/build_surfaces.py). Building blocks hidden in all modes
    (imagery houses read better), camera framing scales with hole length,
    course switch re-suggests club (McDowell #17 no longer keeps SW).
- Elevation: USGS 3DEP **1 m lidar DEM** tiles AZ_MaricopaPinal_2020_B20
  (x41/x42, y372/y373; public domain, NAVD88 m), window-read from S3 and
  reprojected to ~1.0–1.3 m/px course clips in assets/*-dem.png.b64
  (base64 so the repo stays text-only). Reproduce with tools/fetch_dem.py
  (requires rasterio). Vertical exaggeration ×1.4 is display-only;
  elevation deltas and plays-like yardages use true feet.
  - Audit Dec 27, 2026: previous DEM (ImageServer export, ~2–2.6 m/px)
    disagreed with USGS EPQS point queries by MAE 4.8 ft, max 10.9 ft
    (18 tee/green points). After the 1 m tile rebuild: **MAE 0.07 ft,
    max 0.23 ft**, tee→green deltas within 0.2 ft of EPQS. Note this
    corrected some deltas materially (e.g. Talon #17 tee→green +1 ft,
    not +16 ft).
- 3D objects (approximated dressing, not survey): trees/shrubs/cacti detected
  from dark-green aerial pixels outside OSM turf; buildings + cart paths from
  OpenStreetMap footprints/lines; rocks scattered on steep DEM slopes.
  Instanced meshes with shadows; toggle in Plan drawer. Buildings are
footprint-capped/muted and hidden within ~300m of the current hole;
trees are low wide multi-blob canopies.
  Reproduce with tools/build_objects.py (needs work/*-osm.json Overpass pulls).
- Surfaces: assets/surfaces.json from same OSM pulls via
  tools/build_surfaces.py (fairway/rough/green/tee/bunker/water).
- Hole/green/bunker geometry: © OpenStreetMap contributors (ODbL).
- Yardages/ratings: secondary-source card tables Dec 27, 2026 — verify printed card/GHIN.
- Temps: sample late-Feb Scottsdale normals for 8–9am tees, not a forecast.
- Ball flight: density-altitude model added Dec 30, 2026 (see above); verify on the range — coefficients are estimates, not launch-monitor calibrated for Joe.

Live: https://warrior-cup-planner-joseph-gibbs-projects.vercel.app/
- 54-hole accuracy audit Dec 27, 2026 (AUDIT-54-HOLES.md): par/HDCP/card
  totals correct all courses, green alignment all 54, Grayhawk Palo Verde
  tee walk lands on tee boxes. Fixes: McDowell backward tee extrapolation
  capped at 15y (was placing tees 36-69y into desert/houses on
  #1/#6/#9/#11/#15 to force card yardage; F/C/B there is straight-line
  GPS, flagged in hole meta), tee snap to tee box, par-3 club suggestion
  aims at green, dogleg F/C/B labeled, Talon #3/#14/#16 hazard windows
  aligned to mapped bunkers. McDowell #9/#15 card-vs-GHIN conflicts and
  sparse McDowell bunker mapping remain source gaps, flagged in-app.
