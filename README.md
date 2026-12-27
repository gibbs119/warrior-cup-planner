# Warrior Cup Planner — 3D Lidar

Team shot-planning for Warrior Cup Scottsdale Feb 26–28, 2027.
McDowell Mountain (Fri) · Grayhawk Raptor (Sat) · Grayhawk Talon (Sun).

Full-screen satellite hole view (Blue Tees-style layout): real aerial imagery
draped over USGS 3DEP lidar DEM terrain in Three.js, big front/center/back
yardage bar, hole strip, shot line with club chips, hazard outlines,
shot types, hazard-aware auto-plan, player profiles/bags, match context,
shared team plans/notes (Vercel Blob via /api/shared).

## Data & attribution
- Imagery: USGS Imagery basemap (NAIP-based, public domain), clipped per course,
  color-enhanced (dehaze/contrast/sharpen + OSM-polygon-guided turf/water/sand
  grade, original luminance texture preserved — no features added or moved).
  Reproduce with tools/enhance_imagery.py.
- Elevation: USGS 3DEP lidar DEM (public domain), encoded heightmaps in assets/*.b64
  (base64 so the repo stays text-only), vertical exaggeration ×1.4 in-app.
- Hole/green/bunker geometry: © OpenStreetMap contributors (ODbL).
- Yardages/ratings: secondary-source card tables Dec 27, 2026 — verify printed card/GHIN.
- Temps: sample late-Feb Scottsdale normals for 8–9am tees, not a forecast.

Live: https://warrior-cup-planner-joseph-gibbs-projects.vercel.app/
