"""
InESPugnabile - verifica meccanica del modello (si lancia dopo genera_monolite.py):

    /Applications/Blender.app/Contents/MacOS/Blender -b stampa/cad/monolite.blend \
        --python stampa/cad/verifica_meccanica.py

Controlla: pezzi separati e mesh, percorsi di montaggio, corse di porta e chiavistello a passi di 1 grado con il
gioco minimo, porta calata o inclinata per i giochi, forzatura della porta, sbalzi di stampa.
"""
import bpy, bmesh, math, os, re
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# parametri letti dal generatore (solo la parte delle quote)
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "genera_monolite.py")).read()
P = {"math": math}
exec(src[src.index("# --- Corpo"):src.index("# SCENA")].rsplit("# ===", 1)[0], P)
AX, AY, SVX, SVZ = P["AX"], P["AY"], P["SVX"], P["SVZ"]
O = bpy.data.objects
G = {"corpo": ("corpo_basso", "corpo_alto"), "paratia": ("paratia_bassa", "paratia_alta"),
     "coperchio": ("coperchio_basso", "coperchio_alto", "giunto_coperchio")}
ex = lambda n: G.get(n, (n,))
T, R = Matrix.Translation, Matrix.Rotation
ko = 0

def esito(ok, testo):
    global ko
    ko += not ok
    print(("OK  " if ok else "!!  ") + testo)

def bm_of(o, m=None):
    bm = bmesh.new(); bm.from_mesh(o.data)
    if m is not None: bm.transform(m)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return bm

def vol(a, b, ma=None, mb=None):
    """Volume di intersezione (mm3) tra due pezzi, con un eventuale spostamento di ciascuno."""
    tot = 0.0
    for na in ex(a):
        for nb in ex(b):
            obs = []
            for n, m in ((na, ma), (nb, mb)):
                me = O[n].data.copy()
                if m is not None: me.transform(m)
                ob = O.new("t", me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
            mod = obs[0].modifiers.new("b", 'BOOLEAN'); mod.operation = 'INTERSECT'; mod.solver = 'EXACT'; mod.object = obs[1]
            e = obs[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
            bm = bmesh.new(); bm.from_mesh(e.to_mesh()); tot += abs(bm.calc_volume()); bm.free()
            for ob in obs: bpy.data.objects.remove(ob, do_unlink=True)
    return tot

def dist(a, b, ma=None, mb=None):
    """Distanza minima tra le superfici (vertici + punti sui lati lunghi, nei due versi)."""
    def prep(n, m):
        bms = [bm_of(O[x], m) for x in ex(n)]
        return [(BVHTree.FromBMesh(q), [p for e in q.edges for k in range(0, max(1, int(e.calc_length() / 3)) + 1)
                 for p in [e.verts[0].co.lerp(e.verts[1].co, k / max(1, int(e.calc_length() / 3)))]]) for q in bms]
    A, B = prep(a, ma), prep(b, mb)
    best = 99.0
    for X, Y in ((A, B), (B, A)):
        for tree, _ in X:
            for _, pts in Y:
                for p in pts:
                    h = tree.find_nearest(p, best)
                    if h[0] is not None: best = min(best, h[3])
    return best

door = lambda d, dx=0, dy=0, dz=0: T((dx, dy, dz)) @ T((AX, AY, 0)) @ R(math.radians(-d), 4, 'Z') @ T((-AX, -AY, 0))
latch = lambda d: T((SVX, 0, SVZ)) @ R(math.radians(d), 4, 'Y') @ T((-SVX, 0, -SVZ))

print("\n=== 1) PEZZI: un solo corpo, mesh chiusa ===")
for o in bpy.data.collections["Parti_stampa"].objects:
    bm = bm_of(o)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    seen, isole = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, n = [v], 0
        seen.add(v)
        while st:
            w = st.pop(); n += 1
            for e in w.link_edges:
                u = e.other_vert(w)
                if u not in seen: seen.add(u); st.append(u)
        isole.append(n)
    esito(nm == 0 and len(isole) == 1, f"{o.name:22s} isole={len(isole)} {isole if len(isole) > 1 else ''} non-manifold={nm}")

print("\n=== 2) MONTAGGIO: ogni pezzo percorre la sua strada senza toccare (mm3 massimi) ===")
def strada(pezzo, contro, v, passi, testo, m0=None):
    m = [max(vol(pezzo, c, T(Vector(v) * k) @ (m0 or Matrix())) for k in passi) for c in contro]
    esito(max(m) < 0.5, f"{testo:58s} {dict(zip(contro, [round(x, 1) for x in m]))}")
su = latch(90)
strada("rif_servo_SG90", ["corpo_basso"], (-1, 0, 0), (2, 5, 9, 14, 20), "servo nella slitta, da sinistra")
strada("chiavistello", ["corpo_basso"], (-1, 0, 0), (2, 5, 9, 14, 20, 30), "chiavistello (verticale) insieme al servo", su)
strada("porta", ["corpo_basso", "rif_servo_SG90"], (0, -1, 0), (1, 2, 4, 7, 12, 18, 25, 33, 40), "porta, dritta dal davanti")
strada("rif_stepper", ["corpo", "porta"], (0, 0, 1), (1, 3, 6, 9, 12), "stepper, dall'alto")
strada("staffa_stepper", ["corpo_basso", "rif_stepper"], (0, 0, 1), (1, 4, 8, 14, 20, 25), "staffa dello stepper, dall'alto")
strada("corpo_alto", ["corpo_basso", "staffa_stepper", "rif_stepper"], (0, 0, 1), (1, 3, 6, 9, 15), "corpo alto sul corpo basso")
strada("paratia_alta", ["corpo"], (0, 1, 0), (1, 5, 10, 14, 20, 30, 45, 55), "paratia alta, dritta dal retro")
strada("paratia_bassa", ["corpo"], (0, 1, 0), (1, 5, 10, 14, 20, 30, 45, 55), "paratia bassa, dal retro sollevata di 11 mm", T((0, 0, 11)))
strada("paratia_bassa", ["corpo"], (0, 0, 1), (1, 3, 5, 7, 9, 11), "paratia bassa, giu' di 11 mm contro le battute", T((0, 0.6, 0)))
for q in ("coperchio_basso", "coperchio_alto"):
    strada(q, ["corpo"], (0, 1, 0), (1, 3, 8), f"{q}, dal retro")
strada("rif_batteria", ["corpo", "coperchio"], (0, 1, 0), (1, 5, 15, 25), "batteria dallo sportello")
for a, b in (("rif_breadboard", "corpo"), ("rif_ULN2003", "corpo")):
    strada(a, [b], (0, 1, 0), (5, 15, 30, 45), f"{a} (sulla paratia), dal retro")

print("\n=== 3) CORSE (a passi di 1 grado) ===")
d = {a: dist("porta", "corpo", door(a)) for a in range(0, 97, 1)}
coll = [a for a in range(0, 97, 1) if vol("porta", "corpo_basso", door(a)) > 0.3]
a0 = min((a for a in range(1, 91)), key=lambda a: d[a])
esito(not [a for a in coll if a <= 90], f"porta 0-90: nessun contatto; gioco minimo {d[a0]:.2f} mm a {a0} gradi")
print(f"    primo contatto col telaio a {min(coll) if coll else '>96'} gradi")
l = {a: dist("porta", "chiavistello", None, latch(a)) for a in range(0, 91, 3)}
lv = max(vol("porta", "chiavistello", None, latch(a)) for a in range(0, 91, 2))
esito(lv < 0.1, f"chiavistello 0-90 verso l'alto: contatto {lv:.1f} mm3; gioco minimo {min(l.values()):.2f} mm")
lc = max(vol("corpo_basso", "chiavistello", None, latch(a)) for a in range(0, 91, 2))
esito(lc < 0.1, f"chiavistello vs corpo: contatto {lc:.1f} mm3; gioco da chiuso {dist('corpo_basso', 'chiavistello'):.2f} mm")
def scost(a):
    return max(vol("porta", "chiavistello", door(a), latch(k)) for k in range(0, 91, 5))
ok_fino = max(a / 10 for a in range(0, 12) if scost(a / 10) < 0.05)
print(f"    il chiavistello entra senza toccare fino a {ok_fino:.1f} gradi di porta scostata ({math.radians(ok_fino) * (P['KP_X0'] - AX):.1f} mm al riscontro)")

print("\n=== 4) GIOCHI REALI: porta calata e inclinata (perno con gioco) ===")
L = P["DOOR_Z1"] - P["DOOR_Z0"]
g_top, g_bot = P["SHAFT_HOLE_R"] - 2.5, P["HINGE_DOOR_R"] - 1.5
tilt = (g_top + g_bot) / (L - 8)
cala = tilt * (2 * P["DOOR_X"] - 7.5)
print(f"    gioco radiale {g_top:.2f} in alto, {g_bot:.2f} in basso -> il lato maniglia cala di {cala:.2f} mm (gioco sotto la porta {P['GZ']})")
inc = T((AX, AY, P["DOOR_Z0"])) @ R(tilt, 4, 'Y') @ T((-AX, -AY, -P["DOOR_Z0"]))
w = max(vol("porta", "corpo", door(a) @ inc) for a in (0, 2, 5, 10, 20, 45, 90))
esito(w < 0.3, f"porta inclinata del gioco massimo, 0-90: contatto {w:.2f} mm3")
w = max(vol("porta", "chiavistello", inc, latch(a)) for a in range(0, 91, 5))
esito(w < 0.3, f"porta inclinata, chiavistello 0-90: contatto {w:.2f} mm3")

print("\n=== 5) SERRATURA: chiusa trattiene davvero la porta ===")
for a in (0.3, 0.5, 1.0, 3.0):
    print(f"    porta forzata di {a} gradi: riscontro contro chiavistello {vol('porta', 'chiavistello', door(a)):.1f} mm3")
esito(vol("porta", "chiavistello", door(1.0)) > 1, "entro 1 grado il chiavistello ferma la porta")
esito(vol("porta", "corpo_basso", door(-0.3)) > 0.05, "la battuta ferma la porta entro 0.3 gradi verso l'interno")

print("\n=== 6) SBALZI oltre 45 gradi (servono supporti), orientamento di stampa ===")
for o in bpy.data.collections["Parti_stampa"].objects:
    su_v = {"simbolo": (0, -1, 0), "coperchio_basso": (0, -1, 0), "coperchio_alto": (0, -1, 0), "sportello_batteria": (0, -1, 0),
            "staffa_stepper": (0, 0, -1)}.get(o.name, (0, 1, 0))
    su_v = Vector(su_v)
    bm = bm_of(o)
    z0 = min(v.co.dot(su_v) for v in bm.verts)
    bad = {}
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(su_v) < -0.75 and c.dot(su_v) - z0 > 0.3:
            k = tuple(int(round(x / 12.0)) * 12 for x in c)
            bad[k] = bad.get(k, 0) + f.calc_area()
    tot = sum(bad.values())
    print(f"    {o.name:22s} {tot:7.0f} mm2  " + ", ".join(f"{k}:{v:.0f}" for k, v in sorted(bad.items(), key=lambda t: -t[1])[:9] if v > 12))
print(f"\nCONTROLLI FALLITI: {ko}")
