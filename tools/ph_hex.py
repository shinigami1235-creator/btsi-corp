# Turns the Natural Earth outline of the Philippines (public domain) into hexagon tiles for the home page map.
# python tools/ph_hex.py ne_50m_countries.geojson
import json, math, os, sys
g=json.load(open(sys.argv[1],encoding='utf8'))
f=next(x for x in g['features'] if (x['properties'].get('ADMIN') or x['properties'].get('admin'))=='Philippines')
polys=f['geometry']['coordinates']; polys=[p[0] for p in (polys if f['geometry']['type']=='MultiPolygon' else [polys])]
LON,LAT=121.05,14.6; K=math.cos(math.radians(12.5))
P=[[((x-LON)*K,(y-LAT)) for x,y in p] for p in polys]
def inside(x,y,p):
    c=False; j=len(p)-1
    for i in range(len(p)):
        (xi,yi),(xj,yj)=p[i],p[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: c=not c
        j=i
    return c
R=.125   # hexagon radius in degrees, about 14 km
dx=R*1.5; dy=R*math.sqrt(3); out=[]
for i in range(-40,60):
    for j in range(-60,50):
        x=i*dx; y=j*dy+(dy/2 if i%2 else 0)
        pts=[(x,y)]+[(x+R*.62*math.cos(a*math.pi/3),y+R*.62*math.sin(a*math.pi/3)) for a in range(6)]
        n=sum(any(inside(a,b,p) for p in P) for a,b in pts)
        if n>=2: out.append((round(x/R,2),round(y/R,2)))
xs=[a for a,_ in out]; ys=[b for _,b in out]
print(len(polys),'islands',len(out),'tiles x',min(xs),max(xs),'y',min(ys),max(ys))
o=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'src','scene','ph-tiles.js')
os.makedirs(os.path.dirname(o),exist_ok=True)
open(o,'w').write('// Written by tools/ph_hex.py. Tile centres in hexagon radii, Metro Manila at 0,0.\nexport default '+json.dumps([v for t in out for v in t],separators=(',',':'))+';\n')
