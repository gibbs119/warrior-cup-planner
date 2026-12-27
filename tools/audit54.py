#!/usr/bin/env python3
"""Audit all 54 holes: card vs OSM geometry vs DEM vs surfaces/hazards.
Replicates index.html math (proj, teeOffset, effPoint, greenPoly, F/C/B, surfaceAt)."""
import json, math, base64, io, subprocess, re
from PIL import Image
import numpy as np

ROOT='.'
html=open('index.html').read()
# extract COURSES, HAZ, GIBBS, TEMPS via node
m=re.search(r'const COURSES=(\{.*?\});\nconst PLAYERS',html,re.S)
m2=re.search(r'const HAZ=(\{.*?\});\nconst HAZ_STYLE',html,re.S)
m3=re.search(r'const GIBBS=(\[.*?\]);',html,re.S)
js=f"console.log(JSON.stringify({{COURSES:{m.group(1)},HAZ:{m2.group(1)},GIBBS:{m3.group(1)}}}))"
data=json.loads(subprocess.check_output(['node','-e',js]))
COURSES,HAZ,GIBBS=data['COURSES'],data['HAZ'],data['GIBBS']
GEO=json.load(open('assets/geo.json')); SURF=json.load(open('assets/surfaces.json'))
YD=0.9144

def load_dem(course):
    raw=base64.b64decode(open(f'assets/{course}-dem.png.b64').read())
    im=Image.open(io.BytesIO(raw)).convert('RGB'); a=np.asarray(im).astype(np.float64)
    elev=350+((a[:,:,0].astype(int)<<8)|a[:,:,1].astype(int))/50.0
    return elev  # [row,col], row0=north

class Course:
    def __init__(self,key):
        self.key=key; self.bbox=GEO[key]['bbox']; self.dem=load_dem(key)
        b=self.bbox; self.clon=(b[0]+b[2])/2; self.clat=(b[1]+b[3])/2
        self.kx=111320*math.cos(math.radians(self.clat)); self.ky=110540
    def proj(self,lon,lat): return ((lon-self.clon)*self.kx, -(lat-self.clat)*self.ky)  # x,z
    def elev_m(self,x,z):
        b=self.bbox; lon=self.clon+x/self.kx; lat=self.clat-z/self.ky
        h,w=self.dem.shape
        u=(lon-b[0])/(b[2]-b[0])*(w-1); v=(b[3]-lat)/(b[3]-b[1])*(h-1)
        x0=max(0,min(w-2,int(math.floor(u)))); y0=max(0,min(h-2,int(math.floor(v))))
        fx=max(0,min(1,u-x0)); fy=max(0,min(1,v-y0))
        g=self.dem
        return g[y0,x0]*(1-fx)*(1-fy)+g[y0,x0+1]*fx*(1-fy)+g[y0+1,x0]*(1-fx)*fy+g[y0+1,x0+1]*fx*fy
    def elev_ft(self,x,z): return round(self.elev_m(x,z)*3.28084)

def dist(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])
def path_len(pts): return sum(dist(pts[i],pts[i-1]) for i in range(1,len(pts)))
def point_along(pts,d):
    if d<0:
        dirv=(pts[1][0]-pts[0][0],pts[1][1]-pts[0][1]); L=math.hypot(*dirv); dirv=(dirv[0]/L,dirv[1]/L)
        return (pts[0][0]+dirv[0]*d,pts[0][1]+dirv[1]*d),dirv
    acc=0
    for i in range(1,len(pts)):
        seg=dist(pts[i],pts[i-1])
        if acc+seg>=d:
            t=(d-acc)/seg if seg else 0
            pos=(pts[i-1][0]+(pts[i][0]-pts[i-1][0])*t, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*t)
            dirv=((pts[i][0]-pts[i-1][0])/seg,(pts[i][1]-pts[i-1][1])/seg)
            return pos,dirv
        acc+=seg
    dirv=(pts[-1][0]-pts[-2][0],pts[-1][1]-pts[-2][1]); L=math.hypot(*dirv)
    return pts[-1],(dirv[0]/L,dirv[1]/L)

def in_poly(pt,poly):
    inside=False; j=len(poly)-1
    for i in range(len(poly)):
        xi,zi=poly[i]; xj,zj=poly[j]
        if ((zi>pt[1])!=(zj>pt[1])) and (pt[0]<(xj-xi)*(pt[1]-zi)/(zj-zi)+xi): inside=not inside
        j=i
    return inside
def dist_seg(pt,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]; L2=dx*dx+dz*dz
    t=max(0,min(1,((pt[0]-a[0])*dx+(pt[1]-a[1])*dz)/L2)) if L2 else 0
    return math.hypot(pt[0]-(a[0]+dx*t),pt[1]-(a[1]+dz*t))
def dist_edge(pt,poly): return min(dist_seg(pt,poly[i-1],poly[i%len(poly)]) for i in range(1,len(poly)+1))
def centroid(poly): return (sum(p[0] for p in poly)/len(poly),sum(p[1] for p in poly)/len(poly))
def poly_area(poly):
    return abs(sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly))))/2

results={}
for key in ['mcdowell','raptor','talon']:
    C=Course(key); holes=COURSES[key]['holes']
    surf=[(f[0],[C.proj(p[0],p[1]) for p in f[1]]) for f in SURF[key]]
    feats=[(f[0],[C.proj(p[0],p[1]) for p in f[1]]) for f in GEO[key]['feats']]
    greens=[p for k,p in feats if k=='g']
    rows=[]
    for hn in range(1,19):
        par,hdcp,card,name,note=holes[hn-1]
        raw=GEO[key]['holes'].get(str(hn))
        if not raw: rows.append(dict(hole=hn,error='NO OSM HOLE LINE')); continue
        pts=[C.proj(p[0],p[1]) for p in raw]
        L=path_len(pts); off=max(-15*YD,L-card*YD)  # post-fix clamp
        tee,tdir=point_along(pts,off); end=pts[-1]
        # greenPoly: nearest green centroid to hole end
        gp=min(greens,key=lambda g:dist(centroid(g),end)); gc=centroid(gp)
        green_gap=dist(gc,end); end_in_green=in_poly(end,gp)
        ds=[dist(tee,p)/YD for p in gp]
        F,CTR,B=round(min(ds)),round(dist(tee,gc)/YD),round(max(ds))
        straight=dist(tee,gc)/YD
        # tee alignment: nearest tee poly distance to eff tee / to OSM start
        tees=[p for k,p in surf if k=='t']
        tee_poly_d=min([0 if in_poly(tee,t) else dist_edge(tee,t) for t in tees],default=999)
        start_tee_d=min([0 if in_poly(pts[0],t) else dist_edge(pts[0],t) for t in tees],default=999)
        # fairway coverage along hole line (sample every 10yd from tee to green-20)
        fair=[p for k,p in surf if k=='f']; rough=[p for k,p in surf if k=='r']
        bunk=[p for k,p in surf if k=='b']; water=[p for k,p in surf if k=='w']
        def surf_at(pos):
            for k,polys in [('Green', [gp]),('Bunker',bunk),('Water',water),('Tee',[t for t in tees]),('Fairway',fair),('Rough',rough)]:
                for p in polys:
                    if in_poly(pos,p): return k
            if tees and min(dist_edge(pos,t) for t in tees)<14: return 'Tee'
            near_fair=min([dist_edge(pos,p) for p in fair+[gp]],default=999)
            near_hole=min(dist_seg(pos,pts[i-1],pts[i]) for i in range(1,len(pts)))
            if near_fair<17 or near_hole<30: return 'Rough(approx)'
            return 'Desert'
        samples=[]
        d=30
        while d<card-25:
            pos,_=point_along(pts,off+d*YD); samples.append(surf_at(pos)); d+=10
        from collections import Counter
        sc=Counter(samples)
        # hazards: actual bunker/water polys projected onto hole (arclength from tee, lateral)
        def along_lat(pos):
            # closest point on hole line
            best=(1e18,0,0); acc=0
            for i in range(1,len(pts)):
                a,b=pts[i-1],pts[i]; seg=dist(a,b)
                dx,dz=b[0]-a[0],b[1]-a[1]
                t=max(0,min(1,((pos[0]-a[0])*dx+(pos[1]-a[1])*dz)/(seg*seg))) if seg else 0
                q=(a[0]+dx*t,a[1]+dz*t); dd=dist(pos,q)
                if dd<best[0]:
                    right=(-dz/seg,dx/seg)
                    lat=((pos[0]-q[0])*right[0]+(pos[1]-q[1])*right[1])/YD
                    best=(dd,(acc+seg*t-off)/YD,lat)
                acc+=seg
            return best  # dist_m, along_yd_from_tee, lateral_yd(+right)
        near_bunk=[]
        for p in bunk:
            c=centroid(p); dd,along,lat=along_lat(c)
            if dd<70 and -20<along<card+30: near_bunk.append((round(along),round(lat)))
        near_water=[]
        for p in water:
            c=centroid(p); dd,along,lat=along_lat(c)
            if dd<90 and -20<along<card+30: near_water.append((round(along),round(lat)))
        haz=HAZ.get(key,{}).get(str(hn),[])
        # elevation
        d_elev=C.elev_ft(*end)-C.elev_ft(*tee)
        d_elev_gc=C.elev_ft(*gc)-C.elev_ft(*tee)
        # default landing: Gibbs suggested club approx (temp 8.5+)
        temp=52 if hn<=5 else 56 if hn<=9 else 60 if hn<=13 else 64
        def carry(cl): return round(cl[1]*(1-(70-temp)*0.0015))
        rem=card; leave=0 if (par==3 or rem<=235) else 110; bi=min(range(len(GIBBS)),key=lambda i:( (carry(GIBBS[i])-rem)*2+40 if rem-carry(GIBBS[i])<0 else abs(rem-carry(GIBBS[i])-leave)))
        cl=GIBBS[bi]; car=carry(cl)
        base,bdir=point_along(pts,off)
        right=(-bdir[1],bdir[0]); landx=(cl[3] or 0)
        land=(base[0]+bdir[0]*car*YD+right[0]*landx*YD, base[1]+bdir[1]*car*YD+right[1]*landx*YD)
        rows.append(dict(hole=hn,par=par,hdcp=hdcp,card=card,name=name,
            osm_line_yd=round(L/YD),tee_offset_yd=round(off/YD),straight_yd=round(straight),
            F=F,C=CTR,B=B,center_minus_card=CTR-card,green_gap_m=round(green_gap,1),
            end_in_green=end_in_green,green_area_m2=round(poly_area(gp)),
            tee_poly_dist_m=round(tee_poly_d,1),osm_start_tee_dist_m=round(start_tee_d,1),
            elev_delta_ft=d_elev,elev_delta_gc_ft=d_elev_gc,
            surf_samples=dict(sc),near_bunkers=sorted(near_bunk),near_water=sorted(near_water),
            haz_windows=haz,club=cl[0],carry=car,landing_surface=surf_at(land),
            tee_surface=surf_at(tee),green_surface=surf_at(gc)))
    results[key]=dict(par_total=sum(h[0] for h in holes),card_total=sum(h[2] for h in holes),
        hdcp_sorted=sorted(h[1] for h in holes),rows=rows,
        surf_counts=dict(Counter(k for k,_ in surf)))
    print(key,'par',results[key]['par_total'],'card',results[key]['card_total'],'hdcp ok',results[key]['hdcp_sorted']==list(range(1,19)),'surf',results[key]['surf_counts'])
    for r in rows:
        if 'error' in r: print(' ',r); continue
        flags=[]
        if abs(r['center_minus_card'])>12: flags.append(f"C-card {r['center_minus_card']:+d}")
        if abs(r['tee_offset_yd'])>35: flags.append(f"teeOff {r['tee_offset_yd']:+d}y")
        if r['green_gap_m']>25: flags.append(f"greenGap {r['green_gap_m']}m")
        if not r['end_in_green']: flags.append('endNotInGreen')
        if r['tee_poly_dist_m']>20: flags.append(f"teePoly {r['tee_poly_dist_m']}m")
        if r['green_area_m2']<180 or r['green_area_m2']>1100: flags.append(f"greenArea {r['green_area_m2']}")
        print(f" {r['hole']:2d} p{r['par']} h{r['hdcp']:2d} card{r['card']:3d} osm{r['osm_line_yd']:3d} off{r['tee_offset_yd']:+4d} F/C/B {r['F']}/{r['C']}/{r['B']} dC{r['center_minus_card']:+3d} elev{r['elev_delta_ft']:+3d}ft teeD{r['tee_poly_dist_m']:5.1f}m grnGap{r['green_gap_m']:5.1f}m {r['club']} {r['carry']}->{r['landing_surface']:13s} bunk{len(r['near_bunkers'])} wat{len(r['near_water'])} {' '.join(flags)}")
json.dump(results,open('work/audit54.json','w'),indent=1)
print('wrote work/audit54.json')
