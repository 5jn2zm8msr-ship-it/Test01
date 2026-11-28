"""Abschlusspruefung der Teile: Netz-Integritaet, Kollisionen im Zusammenbau, Wandstaerken um Bohrungen.
python pruefung_final.py <teile-ordner (teile7)> <druckpaket-ordner (paket7)>"""
import sys, os, numpy as np, trimesh, manifold3d as mf
d, pk = sys.argv[1:3]
def to_man(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
SEG = 64
def cyl_x(x0, x1, y, z, r): return mf.Manifold.cylinder(abs(x1-x0), r, r, SEG).rotate([0, 90, 0]).translate([min(x0, x1), y, z])
def cyl_y(y0, y1, x, z, r): return mf.Manifold.cylinder(abs(y1-y0), r, r, SEG).rotate([-90, 0, 0]).translate([x, min(y0, y1), z])
def cyl_z(z0, z1, x, y, r): return mf.Manifold.cylinder(abs(z1-z0), r, r, SEG).translate([x, y, min(z0, z1)])
print('=== 1. Netz-Integritaet (Druckdateien) ===')
bad = 0
for f in sorted(os.listdir(pk)):
    if not f.endswith('.stl'): continue
    m = trimesh.load(os.path.join(pk, f)); m.merge_vertices()
    fa = m.area_faces; deg = int((fa < 1e-9).sum()); dup = len(m.faces) - len(np.unique(np.sort(m.faces, axis=1), axis=0))
    bodies = len(m.split(only_watertight=False))
    ok = m.is_watertight and m.is_winding_consistent and m.volume > 0 and deg == 0 and dup == 0 and bodies == 1
    bad += 0 if ok else 1
    print('%-42s wasserdicht=%s winding=%s Vol>0=%s Euler=%d degenerierte=%d doppelte=%d Koerper=%d  %s' % (f, m.is_watertight, m.is_winding_consistent, m.volume > 0, m.euler_number, deg, dup, bodies, 'OK' if ok else 'PRUEFEN'))
    sz = m.bounds[1] - m.bounds[0]
    if max(sz[0], sz[1]) > 250 or sz[2] > 250: print('   WARNUNG: Groesse %s ueberschreitet 250 mm' % sz.round(1))
print('Dateien mit Befund:', bad)
print('\\n=== 2. Zusammenbau: Kollisionen (Volumen in mm3, soll ~0 sein) ===')
P = {k: to_man(trimesh.load(os.path.join(d, k + '.stl'))) for k in ('Karosserie_1_Front_Kabine', 'Karosserie_2_Heck', 'Karosserie_3_Aufbau', 'Rad_Reifen_schwarz', 'Rad_Felge_weiss')}
FK, HK, AU = P['Karosserie_1_Front_Kabine'], P['Karosserie_2_Heck'], P['Karosserie_3_Aufbau']
def inter(a, b): return (a ^ b).volume()
print('Front+Kabine x Heck      %.3f' % inter(FK, HK)); print('Front+Kabine x Aufbau    %.3f' % inter(FK, AU)); print('Heck x Aufbau            %.3f' % inter(HK, AU))
W = {'VL': (-159.0, -1), 'VR': (-159.0, 1), 'HL': (116.0, -1), 'HR': (116.0, 1)}
for k, (cx, sg) in W.items():
    for nm in ('Rad_Reifen_schwarz', 'Rad_Felge_weiss'):
        w = P[nm]
        if sg > 0: w = w.rotate([0, 0, 180])
        w = w.translate([cx, 0, 40.0]); host = FK if cx < 0 else HK
        print('Rad %s %-20s x %s  %.3f' % (k, nm, 'Front+Kabine' if cx < 0 else 'Heck', inter(w, host)))
POST = [(-74.0, 83.0), (74.0, 83.0), (-64.0, 181.0), (64.0, 181.0)]; AUF = [(94.0, -22.0), (178.0, 54.0), (114.0, 38.0), (170.0, -22.0)]
XJ, ZC = 33.0, 78.0
dow = [cyl_x(XJ-12.0, XJ+12.0, y, z, 2.9) for (y, z) in POST]
print('Dueb. gross x Front+Kabine: %s   x Heck: %s' % ([round(inter(x, FK), 3) for x in dow], [round(inter(x, HK), 3) for x in dow]))
pins = [cyl_z(72.0, 83.5, x, y, 1.5) for (x, y) in AUF]
print('Pins klein x Heck: %s   x Aufbau: %s' % ([round(inter(p, HK), 3) for p in pins], [round(inter(p, AU), 3) for p in pins]))
print('\\n=== 3. Bohrungen: Wand um das Loch (>=1,0 mm Ring) und Boden (2 mm hinter dem Lochende), Anteil Material ===')
rows = []
for k, (cx, sg) in W.items():
    host = FK if cx < 0 else HK; y0, y1 = (48.5, 63.8) if sg > 0 else (-63.8, -48.5); r = 3.2
    ya, yb = (y0, 62.3) if sg > 0 else (-62.3, y1)
    ring = cyl_y(ya, yb, cx, 40.0, r+1.0) - cyl_y(ya-1, yb+1, cx, 40.0, r)
    bot = cyl_y(-2.0 + (y0 if sg > 0 else y1) + (0 if sg > 0 else 2.0), (y0 if sg > 0 else y1) + (0 if sg < 0 else 0) if False else (y0 if sg > 0 else y1), cx, 40.0, r) if False else (cyl_y(y0-2.0, y0, cx, 40.0, r) if sg > 0 else cyl_y(y1, y1+2.0, cx, 40.0, r))
    rows.append(('Radachse %s' % k, inter(host, ring)/ring.volume(), inter(host, bot)/bot.volume()))
for i, (y, z) in enumerate(POST):
    r = 3.1
    ringF = cyl_x(XJ-0.15-13, XJ-0.15, y, z, r+1.0) - cyl_x(XJ-0.15-14, XJ+1, y, z, r); botF = cyl_x(XJ-0.15-15, XJ-0.15-13, y, z, r)
    ringH = cyl_x(XJ+0.15, XJ+0.15+13, y, z, r+1.0) - cyl_x(XJ-1, XJ+0.15+14, y, z, r); botH = cyl_x(XJ+0.15+13, XJ+0.15+15, y, z, r)
    rows.append(('Duebel %d Front-Seite' % (i+1), inter(FK, ringF)/ringF.volume(), inter(FK, botF)/botF.volume()))
    rows.append(('Duebel %d Heck-Seite' % (i+1), inter(HK, ringH)/ringH.volume(), inter(HK, botH)/botH.volume()))
for i, (x, y) in enumerate(AUF):
    r = 1.7
    ringA = cyl_z(ZC+0.15, ZC+0.15+7.0, x, y, r+1.0) - cyl_z(ZC, ZC+9, x, y, r); botA = cyl_z(ZC+0.15+7.0, ZC+0.15+9.0, x, y, r)
    ringH = cyl_z(ZC-0.15-6.0, ZC-0.15, x, y, r+1.0) - cyl_z(ZC-9, ZC, x, y, r); botH = cyl_z(ZC-0.15-8.0, ZC-0.15-6.0, x, y, r)
    rows.append(('Pin %d Aufbau-Seite' % (i+1), inter(AU, ringA)/ringA.volume(), inter(AU, botA)/botA.volume()))
    rows.append(('Pin %d Heck-Seite' % (i+1), inter(HK, ringH)/ringH.volume(), inter(HK, botH)/botH.volume()))
for n, a, b in rows: print('%-24s Wand %5.0f %%   Boden %5.0f %%  %s' % (n, 100*a, 100*b, '' if a > 0.97 and b > 0.97 else '<-- PRUEFEN'))

print('\n=== 4. Alle Bohrungen im fertigen Teil frei? (Restmaterial im Loch, mm3, soll 0 sein) ===')
res = []
for k, (cx, sg) in W.items():
    host = FK if cx < 0 else HK; y0, y1 = (48.5, 63.8) if sg > 0 else (-63.8, -48.5)
    res.append(('Radachse %s' % k, inter(host, cyl_y(y0, y1, cx, 40.0, 3.2))))
for i, (y, z) in enumerate(POST):
    res.append(('Duebel %d Front' % (i+1), inter(FK, cyl_x(XJ-0.15-13, XJ-0.15, y, z, 3.1)))); res.append(('Duebel %d Heck' % (i+1), inter(HK, cyl_x(XJ+0.15, XJ+0.15+13, y, z, 3.1))))
for i, (x, y) in enumerate(AUF):
    res.append(('Pin %d Aufbau' % (i+1), inter(AU, cyl_z(ZC+0.15, ZC+0.15+7.0, x, y, 1.7)))); res.append(('Pin %d Heck' % (i+1), inter(HK, cyl_z(ZC-0.15-6.0, ZC-0.15, x, y, 1.7))))
for n, v in res: print('%-18s %8.3f %s' % (n, v, 'OK' if v < 0.5 else '<-- VERSTOPFT'))
print('verstopft:', sum(1 for _, v in res if v >= 0.5))
