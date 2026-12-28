#!/usr/bin/env python3
"""Build assets/surfaces.json from local Overpass pulls (work/*-osm.json).
Types: f=fairway r=rough g=green t=tee b=bunker w=water.
Polygons simplified (Douglas-Peucker ~1.1m) and rounded to 6dp.
McDowell has no OSM rough and only 3 bunkers: rough is approximated in-app
as a fringe around fairway/hole corridors and labeled as such."""
import json, math

KIND = {'fairway':'f','rough':'r','green':'g','tee':'t','bunker':'b',
        'water_hazard':'w','lateral_water_hazard':'w','water':'w'}

def simplify(pts, eps_deg):
    if len(pts) < 4: return pts
    def perp(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        return abs(dy*p[0]-dx*p[1]+b[0]*a[1]-b[1]*a[0])/L if L else math.hypot(p[0]-a[0],p[1]-a[1])
    keep=[False]*len(pts); keep[0]=keep[-1]=True; stack=[(0,len(pts)-1)]
    while stack:
        i,j=stack.pop()
        if j<=i+1: continue
        dmax,idx=0,-1
        for k in range(i+1,j):
            d=perp(pts[k],pts[i],pts[j])
            if d>dmax: dmax,idx=d,k
        if dmax>eps_deg:
            keep[idx]=True; stack+=[(i,idx),(idx,j)]
    return [p for p,k in zip(pts,keep) if k]

out={}
for course in ['mcdowell','raptor','talon']:
    d=json.load(open(f'work/{course}-osm.json'))
    feats=[]
    for el in d['elements']:
        tags=el.get('tags') or {}
        kind=KIND.get(tags.get('golf') or tags.get('natural'))
        if not kind: continue
        rings=[]
        if el['type']=='way' and 'geometry' in el:
            rings.append([(g['lon'],g['lat']) for g in el['geometry']])
        elif el['type']=='relation':
            for m in el.get('members',[]):
                if m.get('geometry'):
                    rings.append([(g['lon'],g['lat']) for g in m['geometry']])
        for r in rings:
            if len(r)<3: continue
            # natural=water includes regional canal/river polygons (McDowell:
            # 1.37 km2, bbox 48km wide) that paint a giant blue wedge over the
            # course when clipped. Keep only course-scale water (<400m span).
            if kind=='w' and (max(p[0] for p in r)-min(p[0] for p in r)>0.004 or
                              max(p[1] for p in r)-min(p[1] for p in r)>0.004):
                continue
            r=simplify(r, 1.0e-5)  # ~1.1m
            if len(r)>=3:
                feats.append([kind, [[round(x,6),round(y,6)] for x,y in r]])
    out[course]=feats
    from collections import Counter
    print(course, len(feats), dict(Counter(f[0] for f in feats)),
          'pts', sum(len(f[1]) for f in feats))
json.dump(out, open('assets/surfaces.json','w'), separators=(',',':'))
print('bytes', len(open('assets/surfaces.json','rb').read()))
