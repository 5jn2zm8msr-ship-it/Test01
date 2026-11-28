"""Vergleicht die vier Raeder der Original-Huelle (Ausreisser, Rundlauf) und exportiert sie. python wheel_pick.py <solid_full.stl> <ausgabeordner>"""
import sys, os, numpy as np, trimesh, manifold3d as mf
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
def to_man(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
def to_tm(M):
    r = M.to_mesh(); return trimesh.Trimesh(np.asarray(r.vert_properties)[:, :3].astype(float), np.asarray(r.tri_verts), process=False)
def cyl_y(y0, y1, x, z, r): return mf.Manifold.cylinder(abs(y1-y0), r, r, 64).rotate([-90, 0, 0]).translate([x, min(y0, y1), z])
S = to_man(trimesh.load(src)); W = {'VL': (-159.0, -1), 'VR': (-159.0, 1), 'HL': (116.0, -1), 'HR': (116.0, 1)}
res = {}
for k, (cx, sg) in W.items():
    y0, y1 = (62.4, 104.0) if sg > 0 else (-104.0, -62.4)
    m = to_tm(S ^ cyl_y(y0, y1, cx, 40.0, 41.0)); comps = sorted(m.split(only_watertight=False), key=lambda c: -abs(c.volume)); m = comps[0]
    m.export(os.path.join(out, 'Rad_%s.stl' % k))
    v = m.vertices; r = np.hypot(v[:, 0]-cx, v[:, 2]-40.0); ang = np.degrees(np.arctan2(v[:, 2]-40.0, v[:, 0]-cx))
    bins = np.array([r[(ang >= a) & (ang < a+10)].max() if ((ang >= a) & (ang < a+10)).any() else 0 for a in range(-180, 180, 10)])
    top = np.argsort(-r)[:3]
    res[k] = dict(vol_cm3=abs(m.volume)/1000, rmax=r.max(), r99=np.percentile(r, 99.9), n_ueber_40_5=int((r > 40.5).sum()), rundlauf_std=bins.std(), rundlauf_min=bins.min(),
                  spitzen=[(round(float(r[i]), 2), round(float(ang[i])), round(float(v[i][1]), 1)) for i in top], ybereich=(round(float(abs(v[:, 1]).min()), 1), round(float(abs(v[:, 1]).max()), 1)), stuecke=len(comps), kleinteile=[round(abs(c.volume)) for c in comps[1:4]])
    print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in res[k].items()})
