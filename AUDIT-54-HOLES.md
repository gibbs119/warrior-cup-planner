# Warrior Cup Planner — 54-hole accuracy audit (Dec 27, 2026)

Method: automated replication of planner math for every hole (tee offset, F/C/B from green polygon, lidar elevation delta, surface-at-landing for Gibbs suggested club, mapped bunker/water positions projected onto hole line) + visual contact sheets of all 54 holes over original Esri imagery with OSM surface polygons, hole line, effective tee (black), green (red), hazard windows (orange): `planner-web-shots/audit-{mcdowell,raptor,talon}-contact.jpg` in the Scottsdale goal workspace. Card par/HDCP/yardage cross-checked against `full-course-data-dec27.md` tables.

## Verdict
- Par 72 + HDCP 1-18 permutation + card totals (McDowell Gold 6,489 / Raptor Palo Verde 6,526 / Talon Palo Verde 6,430) correct all 3 courses; every hole matches researched card table.
- Green alignment: hole-line end inside mapped green on all 54; green centroid 0.4-5.1m from line end. No wrong-green matches.
- Grayhawk tee alignment: OSM lines start at back tee; walking forward to Palo Verde lands on a tee box on 35/36 holes (exception Talon #15, 12m). Center yardage within 12y of card on 33/36; exceptions are doglegs where F/C/B is straight-line GPS (Talon #3 -22, #18 -34, #2 -12).
- Elevation deltas plausible vs sourced notes (McDowell #1 -25, #2 -34, #9 +49, #10 -48, #18 +42ft; Raptor #13 +15, #15 -23; Talon #17 +1ft). Lidar DEM itself validated earlier Dec 27 (MAE 0.07ft vs EPQS).
- Surface overlay aligns with imagery turf on contact sheets; McDowell sparse (3 bunkers, no rough polygons — fringe approximated, labeled).

## Bugs found & fixed this pass
1. **McDowell tee extrapolation**: forcing tee behind OSM line start to match card put tee 36-69y back in desert/houses on #1/#6/#9/#11/#15. Card>line there is dogleg measure + card conflicts (#9 524 vs GHIN 510, #15 503 vs 435≈OSM 434), not a tee that far back. Fix: cap backward extrapolation at 15y, snap tee onto nearest tee box when 18-45m off, flag `⚠ tee approx, card>mapped line` in hole meta. F/C/B on those holes now reads honest straight-line (e.g. #9 center 401 vs card 524 dogleg; #15 445 vs 503/435 conflict).
2. **Club suggestion**: par-3s >200y aimed at 110y layup — McDowell #17 suggested LW. Fix: par-3 / ≤235y remaining aims at green (#17 now 6 Iron, lands Green).
3. **Dogleg F/C/B labeling**: hole meta now says `dogleg: F/C/B straight-line` when center < card-15 (McDowell #1/#5/#6/#9/#11/#15, Talon #3/#18, Raptor #4 borderline).
4. **Hazard windows vs mapped bunkers**: Talon #3 Three Sisters 330-430→400-465 (mapped 437-455), #14 cross-bunkers 430-500→430-520 (mapped 434-519), #16 middle bunker 340-383→330-383 (mapped 333-341). Verified good: McDowell #13 bunker 244-282 (mapped 274 left), Raptor #6/#18, Talon #5/#17/#18 water.

## Source-data gaps (honest, per hole)
- McDowell bunkers unmapped in OSM except 3: hazard windows #9 split-fairway, #11 dissecting, #16 green guard, #18 waste bunker are sourced-note positions, not mapped polygons. #6 tee: OSM line start 60m from nearest tee polygon, tee approx flagged. #17 forward tee 20m from mapped tee box (snap applied). #9/#15 card-vs-GHIN yardage conflicts unresolved — verify printed card.
- Talon #18 corner bunkers (300-390 window) not in mapped set near line; window from notes. Raptor/Talon rough/fairway polygons occasionally narrower than imagery turf; landing surface can read Rough on centerline driver with Gibbs -11y bias (Raptor #3/#4/#7, Talon #1/#18) — plausible left rough, not alignment error.
- Yardages remain secondary-source; no primary card/GHIN record retrieved. Verify at courses.


## mcdowell (par 72, card 6489, surfaces {'b': 3, 'w': 2, 't': 18, 'g': 19, 'f': 30})

| # | Par/HDCP | Card | OSM line | Tee off | F/C/B | ΔC | Elev | Tee→teebox | Green gap | Suggested | Lands | Bunk/Wat near |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4/3 | 397 | 361 | -15y | 362/376/391 | -21 | -25ft | 6.6m | 1.5m | Driver 277 | Rough(approx) | 0/0 |
| 2 | 4/17 | 331 | 323 | -8y | 317/330/343 | -1 | -34ft | 0.5m | 1.0m | 4 Iron 218 | Fairway | 0/0 |
| 3 | 3/15 | 196 | 185 | -11y | 176/194/212 | -2 | -4ft | 0m | 2.0m | 6 Iron 196 | Green | 0/0 |
| 4 | 5/5 | 541 | 530 | -11y | 524/542/562 | +1 | +0ft | 4.0m | 1.2m | Driver 277 | Fairway | 0/0 |
| 5 | 4/11 | 374 | 350 | -15y | 295/308/327 | -66 | -4ft | 3.0m | 3.2m | 3 Wood 253 | Fairway | 0/0 |
| 6 | 4/13 | 337 | 272 | -15y | 257/271/285 | -66 | -16ft | 47.2m | 1.3m | 2 Iron 230 | Fairway | 0/0 |
| 7 | 4/1 | 404 | 392 | -12y | 387/405/423 | +1 | -16ft | 0.7m | 0.9m | Driver 279 | Fairway | 0/0 |
| 8 | 3/7 | 163 | 158 | -5y | 144/164/181 | +1 | -4ft | 0m | 1.9m | 9 Iron 157 | Green | 0/0 |
| 9 | 5/9 | 524 | 475 | -15y | 388/401/417 | -123 | +49ft | 6.0m | 2.8m | Driver 279 | Rough(approx) | 0/0 |
| 10 | 4/8 | 422 | 413 | -9y | 411/423/434 | +1 | -48ft | 0.9m | 2.4m | Driver 281 | Fairway | 0/0 |
| 11 | 4/4 | 421 | 368 | -15y | 361/380/395 | -41 | -19ft | 3.8m | 1.9m | Driver 281 | Fairway | 0/1 |
| 12 | 4/10 | 353 | 335 | -15y | 333/351/368 | -2 | +0ft | 1.7m | 1.1m | 2 Iron 231 | Fairway | 1/0 |
| 13 | 5/14 | 498 | 484 | -14y | 483/498/511 | +0 | -2ft | 3.2m | 2.8m | Driver 281 | Rough(approx) | 1/0 |
| 14 | 3/18 | 132 | 128 | -4y | 122/133/144 | +1 | +2ft | 0m | 1.2m | GW 126 | Green | 0/0 |
| 15 | 5/12 | 503 | 434 | -15y | 426/445/464 | -58 | +2ft | 8.8m | 2.7m | Driver 282 | Fairway | 1/0 |
| 16 | 4/16 | 310 | 327 | +17y | 291/308/327 | -2 | -6ft | 0m | 2.1m | 6 Iron 199 | Fairway | 1/0 |
| 17 | 3/6 | 201 | 231 | +30y | 182/198/216 | -3 | +1ft | 20.0m | 2.6m | 6 Iron 199 | Green | 0/1 |
| 18 | 4/2 | 382 | 375 | -7y | 359/373/389 | -9 | +42ft | 0m | 2.8m | Driver 282 | Fairway | 0/0 |

## raptor (par 72, card 6526, surfaces {'g': 26, 'b': 88, 'r': 61, 't': 84, 'f': 55, 'w': 2})

| # | Par/HDCP | Card | OSM line | Tee off | F/C/B | ΔC | Elev | Tee→teebox | Green gap | Suggested | Lands | Bunk/Wat near |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4/10 | 380 | 413 | +33y | 364/378/392 | -2 | -17ft | 0m | 0.4m | Driver 277 | Fairway | 4/0 |
| 2 | 4/16 | 360 | 391 | +31y | 344/360/374 | +0 | -14ft | 1.2m | 2.2m | 3 Wood 253 | Fairway | 6/0 |
| 3 | 4/4 | 419 | 445 | +26y | 400/419/433 | +0 | +7ft | 0m | 4.4m | Driver 277 | Rough | 5/0 |
| 4 | 5/2 | 530 | 558 | +28y | 503/520/536 | -10 | +40ft | 7.7m | 0.9m | Driver 277 | Rough | 11/0 |
| 5 | 3/14 | 180 | 202 | +22y | 161/178/197 | -2 | -1ft | 0m | 1.5m | 8 Iron 168 | Green | 2/0 |
| 6 | 4/12 | 334 | 344 | +10y | 315/331/346 | -3 | -23ft | 0m | 2.6m | 4 Iron 219 | Fairway | 10/0 |
| 7 | 5/8 | 474 | 496 | +22y | 458/473/486 | -1 | -13ft | 0m | 0.8m | Driver 279 | Rough | 5/0 |
| 8 | 3/18 | 156 | 183 | +27y | 139/154/169 | -2 | -3ft | 0m | 2.3m | PW 141 | Green | 4/0 |
| 9 | 4/6 | 427 | 459 | +32y | 405/422/437 | -5 | +21ft | 0m | 1.0m | Driver 279 | Fairway | 2/0 |
| 10 | 4/9 | 359 | 381 | +22y | 343/360/374 | +1 | +19ft | 0m | 2.1m | 3 Wood 256 | Fairway | 3/0 |
| 11 | 5/1 | 539 | 611 | +72y | 521/537/550 | -2 | -19ft | 13.8m | 2.1m | Driver 281 | Fairway | 9/0 |
| 12 | 4/5 | 441 | 464 | +23y | 423/436/454 | -5 | +22ft | 0m | 3.1m | Driver 281 | Fairway | 10/0 |
| 13 | 3/7 | 200 | 227 | +27y | 182/198/215 | -2 | +15ft | 0m | 1.5m | 6 Iron 198 | Green | 1/0 |
| 14 | 4/13 | 379 | 428 | +49y | 357/376/397 | -3 | +1ft | 0m | 2.2m | 3 Wood 258 | Fairway | 5/0 |
| 15 | 4/11 | 415 | 427 | +12y | 394/409/423 | -6 | -23ft | 3.4m | 1.4m | Driver 282 | Fairway | 7/0 |
| 16 | 3/17 | 138 | 144 | +6y | 123/137/153 | -1 | -11ft | 0.4m | 1.8m | GW 126 | Fairway | 2/0 |
| 17 | 4/15 | 301 | 329 | +28y | 278/297/316 | -4 | +25ft | 8.1m | 3.2m | 7 Iron 188 | Fairway | 3/0 |
| 18 | 5/3 | 494 | 518 | +24y | 475/492/510 | -2 | -44ft | 0m | 0.8m | Driver 282 | Fairway | 7/1 |

## talon (par 72, card 6430, surfaces {'b': 66, 'r': 26, 'g': 26, 't': 89, 'f': 29, 'w': 3})

| # | Par/HDCP | Card | OSM line | Tee off | F/C/B | ΔC | Elev | Tee→teebox | Green gap | Suggested | Lands | Bunk/Wat near |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4/9 | 385 | 423 | +38y | 369/385/401 | +0 | -27ft | 0m | 0.7m | Driver 277 | Rough | 4/0 |
| 2 | 4/13 | 309 | 347 | +38y | 280/297/313 | -12 | -18ft | 0m | 1.2m | 6 Iron 196 | Fairway | 2/0 |
| 3 | 5/5 | 465 | 501 | +36y | 426/443/461 | -22 | -7ft | 1.0m | 1.3m | Driver 277 | Fairway | 3/0 |
| 4 | 4/7 | 402 | 423 | +21y | 387/401/419 | -1 | -18ft | 0m | 1.7m | Driver 277 | Fairway | 3/0 |
| 5 | 3/17 | 133 | 150 | +17y | 117/136/152 | +3 | +7ft | 5.3m | 2.7m | GW 124 | Green | 5/0 |
| 6 | 4/1 | 422 | 454 | +32y | 400/415/433 | -7 | +14ft | 4.2m | 5.1m | Driver 279 | Fairway | 1/0 |
| 7 | 4/11 | 366 | 397 | +31y | 347/364/382 | -2 | +21ft | 0.1m | 0.5m | 3 Wood 255 | Fairway | 1/0 |
| 8 | 3/15 | 189 | 205 | +16y | 172/190/207 | +1 | +1ft | 0m | 1.3m | 7 Iron 186 | Green | 2/0 |
| 9 | 5/3 | 507 | 554 | +47y | 488/506/524 | -1 | +34ft | 1.4m | 0.7m | Driver 279 | Fairway | 5/0 |
| 10 | 4/4 | 422 | 448 | +26y | 394/411/428 | -11 | -20ft | 0m | 0.7m | Driver 281 | Fairway | 6/1 |
| 11 | 3/16 | 161 | 174 | +13y | 143/160/176 | -1 | +4ft | 0m | 0.7m | 9 Iron 158 | Green | 7/0 |
| 12 | 4/2 | 405 | 450 | +45y | 383/399/415 | -6 | -23ft | 2.6m | 4.2m | Driver 281 | Fairway | 1/0 |
| 13 | 4/14 | 277 | 298 | +21y | 254/271/289 | -6 | -15ft | 0.1m | 1.2m | 8 Iron 170 | Fairway | 8/0 |
| 14 | 5/10 | 519 | 522 | +3y | 501/519/538 | +0 | +20ft | 0m | 0.8m | Driver 282 | Fairway | 6/0 |
| 15 | 4/8 | 419 | 445 | +26y | 400/416/432 | -3 | -13ft | 12.2m | 0.9m | Driver 282 | Fairway | 3/0 |
| 16 | 4/12 | 383 | 415 | +32y | 364/381/397 | -2 | +28ft | 0m | 1.8m | Driver 282 | Fairway | 2/0 |
| 17 | 3/18 | 114 | 122 | +8y | 98/114/130 | +0 | +1ft | 0m | 1.6m | SW 104 | Green | 2/1 |
| 18 | 5/6 | 552 | 585 | +33y | 502/518/535 | -34 | +13ft | 0m | 3.3m | Driver 282 | Rough | 9/1 |
