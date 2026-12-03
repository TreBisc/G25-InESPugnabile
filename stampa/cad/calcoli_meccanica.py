"""
InESPugnabile - calcoli di coppia, resistenza e campo magnetico (solo Python standard):

    python3 stampa/cad/calcoli_meccanica.py

Dati dei motori: datasheet 28BYJ-48 (34,3 mN.m a 120 Hz, spunto a vuoto oltre 600 Hz) e SG90 (1,6 kgf.cm a 4,8 V,
il valore piu' basso trovato). Le ipotesi sono prudenti: attrito PLA 0,4 e coppie ridotte per tensione e velocita'.
"""
import math

g = 9.81
MU = 0.4
def riga(nome, serve, c_e, u="mN.m"):
    print(f"  {nome:58s} serve {serve:6.2f} {u}   disponibile {c_e:6.1f} {u}   margine x{c_e / serve:.1f}")

print("1) STEPPER 28BYJ-48 - muovere la porta")
m = 0.051 + 0.003 + 0.0076          # porta + simbolo + magnete (kg)
b = 0.0625                          # distanza baricentro - asse cerniera (m)
P = m * g
h = 0.090                           # distanza tra i due appoggi (perno sotto, albero sopra)
f_lat = P * b / h                   # forza laterale su ciascun appoggio: la porta e' a sbalzo
attr = MU * (P * 0.001 + f_lat * 0.0015 + f_lat * 0.0025)       # punta della vite, fianco vite, albero
J = m * 0.135 ** 2 / 3
tot = attr * 1000
print(f"  massa {m * 1000:.0f} g, spinta laterale sugli appoggi {f_lat:.2f} N")
for ms in (3, 5):
    hz = 1000 / ms
    c_vel = 34.3 * min(1.0, (600 - hz) / (600 - 120))       # retta tra 120 Hz e lo spunto a vuoto
    c_disp = c_vel * (4.1 / 5.0)                            # l'ULN2003 si tiene circa 0,9 V
    acc = J * (2 * math.pi * hz / 4096) / 0.02 * 1000       # partenza secca: a regime in 20 ms (ipotesi)
    print(f"  --- INTERVALLO_STEPPER_MS = {ms}: 90 gradi in {1024 * ms / 1000:.1f} s, coppia {c_vel:.1f} -> {c_disp:.1f} mN.m")
    riga("solo attrito, in piano", tot, c_disp)
    riga("attrito + avvio, in piano", tot + acc, c_disp)
    for ang in (5, 10):
        riga(f"attrito + avvio + tavolo inclinato di {ang} gradi", tot + acc + P * math.sin(math.radians(ang)) * b * 1000, c_disp)
print(f"  spinta massima sul bordo della porta: {c_disp / 135:.2f} N a 135 mm (non schiaccia le dita, non rompe la battuta)")
print(f"  da spento tiene la porta con {600 * g / 100:.0f}-{1200 * g / 100:.0f} mN.m (600-1200 gf.cm): non si muove da sola")
s, z = 1.55, None
for k in range(0, 1000):
    t = math.radians(k / 100)
    if 2.0 * math.sin(t) + 1.5 * math.cos(t) > s: z = k / 100; break
print(f"  gioco della sede a D: +-{z:.1f} gradi = +-{math.radians(z) * 132.5:.1f} mm sul bordo (piu' 1-2 gradi circa degli ingranaggi)")

print("\n2) SERVO SG90 - muovere il chiavistello")
c_sv = 1.6 * g * 10                 # mN.m
m_l = 0.0015
peso = m_l * g * 0.010 * 1000
riga("solo peso del chiavistello", peso, c_sv)
for F in (2, 5, 10):
    riga(f"porta che preme sul chiavistello con {F} N", peso + MU * F * 18.8 + MU * F * 10, c_sv)
print(f"  forza con cui tira la porta a filo con lo smusso a 45 gradi: circa {c_sv / 18.8 * (1 - MU) / (1 + MU):.1f} N (allo stallo)")
print("  90 gradi in 0,15-0,2 s: i 600 ms di attesa del firmware bastano")

print("\n3) SCASSO - strappo sul bordo della porta (chiavistello in PLA, appoggio fisso davanti)")
bz, hz2 = 8.0, 4.5 - 1.6
Wf = bz * hz2 ** 2 / 6
bracc = 66.2 - 60.0
lim = 25.0                          # MPa, meta' della resistenza a trazione del PLA
F = lim * Wf / bracc
print(f"  flessione del chiavistello: W={Wf:.1f} mm3, braccio {bracc:.1f} mm -> {F:.0f} N al riscontro ({F / g:.1f} kg)")
leg = 2 * 4.0 * 5.0
print(f"  riscontro sulla porta: 2 gambe, {leg:.0f} mm2 tra strati a 10 MPa -> {leg * 10:.0f} N")
print("  senza l'appoggio fisso il carico andrebbe tutto sull'alberino del servo")

print("\n4) GANCI DEL PANNELLO (deformazione, PLA stampato in verticale: meglio sotto 1%)")
for L, n in ((11.6, "prima"), (17.0, "adesso")):
    print(f"  {n:7s} braccio {L:4.1f} mm, flessione 1 mm: {1.5 * 1.5 * 1.0 / L ** 2 * 100:.2f}%")

print("\n5) SENSORE HALL - campo del magnete (disco Ø18x4, asse lungo Y) sulla direzione sensibile, porta che si apre")
def By(dx, dy, dz, Br=1.2, R=9.0, t=4.0, nr=14, nt=36):
    B = 0.0
    for sg, yf in ((1, t / 2), (-1, -t / 2)):
        for i in range(nr):
            r = R * (i + .5) / nr
            for k in range(nt):
                a = 2 * math.pi * (k + .5) / nt
                X, Y, Z = dx - r * math.cos(a), dy - yf, dz - r * math.sin(a)
                B += sg * Y / (X * X + Y * Y + Z * Z) ** 1.5 * r * (R / nr) * (2 * math.pi / nt)
    return B * Br / (4 * math.pi) * 1000
ax, ay, mxx, my, mz = -62.5, 9.5, 44.0, 5.6, 95.0
sens = (44.0, 5.4, 108.6)
for a in (0, 1, 2, 3, 4, 5, 6, 8, 10, 15, 30, 90):
    t = math.radians(a)
    # sensore riportato nel riferimento della porta (rotazione inversa)
    px, py = sens[0] - ax, sens[1] - ay
    qx, qy = px * math.cos(t) - py * math.sin(t), px * math.sin(t) + py * math.cos(t)
    print(f"  {a:3d} gradi: {By(qx + ax - mxx, qy + ay - my, sens[2] - mz):7.1f} mT")
