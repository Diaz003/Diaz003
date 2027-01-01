"""Nivel de poder en pixel art: pide a GitHub los números de verdad y los dibuja. Lo ejecuta cada día la acción del repositorio; solo usa lo que trae Python.
Cada mes es un edificio (su altura, las aportaciones) y cada lenguaje, una barra de energía en el cartel. Los dibujos fijos y la letra están en pixel.json.
uso: python poder.py USUARIO CARPETA_DE_SALIDA [datos.json para probar sin conexión]"""
import datetime, json, os, random, sys, urllib.request
from pathlib import Path

PIXEL = json.loads((Path(__file__).parent / "pixel.json").read_text(encoding="utf-8")); LETRAS, IMG = PIXEL["letras"], PIXEL["img"]
COLOR = {"JavaScript": "#ffd35c", "Python": "#5aa9ff", "GDScript": "#4fd8d0", "Java": "#ff8a4c", "Kotlin": "#b884ff", "C#": "#6fdc8c", "TypeScript": "#5f9dff", "Dart": "#4fd6cc", "PHP": "#a7a2ee", "C++": "#ff74ad"}
NO_CUENTAN = {"HTML", "CSS", "Shell", "Batchfile", "GDShader", "Dockerfile", "PowerShell", "Makefile", "SCSS", "Jupyter Notebook"}
PREGUNTA = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
PISOS = (("#8a2f7a", "#5f2160"), ("#b83d88", "#852c74"), ("#e25f9b", "#a93c80"))      # cara y costado, de abajo arriba
OBRA = (("#c96a2e", "#94452a"), ("#f09a3e", "#bd6430"), ("#ffc860", "#d98a3a"))       # el mes que aún no ha acabado


def pide(usuario):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": PREGUNTA, "variables": {"u": usuario}}).encode(), {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": "perfil"})
    u = json.load(urllib.request.urlopen(r, timeout=40))["data"]["user"]; c = u["contributionsCollection"]["contributionCalendar"]; len_ = {}
    for n in u["repositories"]["nodes"]:
        for e in n["languages"]["edges"]: len_[e["node"]["name"]] = len_.get(e["node"]["name"], 0) + e["size"]
    return {"total": c["totalContributions"], "dias": {d["date"]: d["contributionCount"] for s in c["weeks"] for d in s["contributionDays"]}, "lenguajes": len_}


def meses(d):
    """Los doce últimos meses, el de ahora al final."""
    hoy = datetime.date.fromisoformat(max(d)); y, m = hoy.year, hoy.month; s = []
    for _ in range(12): s.append((m, sum(n for f, n in d.items() if f[:7] == f"{y}-{m:02d}"))); y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return s[::-1]


def ancho(t): return sum(len((LETRAS.get(q) or LETRAS["-"])[0]) + 1 for q in t) - 1


class Lienzo:
    """Cuadritos por color (salen como un solo trazo cada uno) y relojes para lo que parpadea."""
    def __init__(s): s.todo, s.pix, s.orden, s.reloj = [], {}, [], {}
    def caja(s, x, y, w, h, c):
        if w > 0 and h > 0: s.pix.setdefault(c, []).append(f"M{x} {y}h{w}v{h}h-{w}z"); c in s.orden or s.orden.append(c)
    def vuelca(s):
        s.todo += [f'<path fill="{c}" d="{"".join(s.pix[c])}"/>' for c in s.orden]; s.pix, s.orden = {}, []
    def pon(s, t): s.vuelca(); s.todo.append(t)
    def turno(s, a, b, dur, desde=0):
        k = (round(a, 2), round(b, 2), dur, round(desde, 2)); return s.reloj.setdefault(k, f"t{len(s.reloj)}")
    def img(s, n, x, y, clase=""):
        w, h, _ = IMG[n]; s.pon(f'<use href="#{n}" x="{x}" y="{y}"{f" class={chr(34)}{clase}{chr(34)}" if clase else ""}/>'); s.usadas = getattr(s, "usadas", set()) | {n}
    def texto(s, t, x, y, c, lado="i"):
        g = [LETRAS.get(q) or LETRAS["-"] for q in t]; w = sum(len(q[0]) + 1 for q in g) - 1; x -= w // 2 if lado == "c" else w if lado == "d" else 0
        for q in g:
            for j, f in enumerate(q):
                i = 0
                while i < len(f):
                    if f[i] == "#":
                        k = i
                        while k < len(f) and f[k] == "#": k += 1
                        s.caja(x + i, y + j, k - i, 1, c); i = k
                    else: i += 1
            x += len(q[0]) + 1
    def css(s):
        r = ""
        for (a, b, dur, de), n in s.reloj.items():
            v = int(a == 0); r += f"@keyframes {n}{{0%{{opacity:{v}}}{f'{a}%{{opacity:1}}' if a else ''}{b}%,100%{{opacity:{0 if b < 100 else 1}}}}}.{n}{{opacity:{v};animation:{n} {dur}s step-end {-de}s infinite}}"
        return r


def cargando(l, cx, suelo):
    """El chico reuniendo energía: llamas, piedras que se levantan y chispas."""
    for k in range(6): l.img(f"aura{k}", cx - 39, suelo - 100, l.turno(k * 100 / 6, (k + 1) * 100 / 6, .66))
    for k, (x, y, c) in enumerate(((-31, 4, "#b3a8d6"), (-24, 9, "#8d83b4"), (25, 6, "#b3a8d6"), (31, 12, "#8d83b4"), (-36, 14, "#8d83b4"), (20, 2, "#8d83b4"))): l.pon(f'<path class="p{k % 3}" style="animation-delay:-{k * .47:.2f}s" fill="{c}" d="M{cx + x} {suelo - y}h{2 + k % 2}v2h-{2 + k % 2}z"/>')
    for k in range(4): l.img(f"chico{k}", cx - 25, suelo - 60, l.turno(k * 25, k * 25 + 25, .48))
    for k, (x, y, d) in enumerate(((-22, -47, "h1v3h2v1h-1v4h-1v-3h-2v-1h1z"), (21, -40, "h1v3h-2v2h-1v3h-1v-4h2v-2h1z"), (-17, -19, "h1v2h2v1h-1v3h-1v-2h-2v-1h1z"), (24, -66, "h1v3h2v1h-1v3h-1v-2h-2v-1h1z"))): l.pon(f'<path class="{l.turno(20 + k * 13, 28 + k * 13, 1.5 + k * .37, k * .6)}" fill="#ffffff" d="M{cx + x} {suelo + y}{d}"/>')


def numero(l, t, cx, y):
    """El total, en grande. Cada cifra late un poco después que la de al lado."""
    f, p = ("n", 27) if len(t) < 4 else ("e", 20 if len(t) == 4 else 17); w = p * (len(t) - 1) + IMG[f + "0"][0]; x = cx - w // 2
    for k, c in enumerate(t): l.pon(f'<g class="sube" style="animation-delay:{k * .14 - 3:.2f}s">'); l.img(f + c, x + k * p, y); l.pon("</g>")


def ciudad(l, d, x, suelo, alto):
    """Un edificio por mes. La altura es lo que mide: sin antenas ni tejados que engañen."""
    v = meses(d); top = max(1, max(n for _, n in v)); gato = False; r = random.Random(7)
    for i, (m, n) in enumerate(v):
        X = x + i * 12; ult = i == 11; h = max(3, round(alto * n / top)) if n else 0; col = OBRA if ult else PISOS; Y = suelo - h
        if not n and not ult:                                                                  # un mes sin nada: solar con hierba
            for q, a in ((0, 2), (2, 1), (3, 3), (6, 1), (7, 2), (9, 1)): l.caja(X + q, suelo - a, 1, a, "#3f8f6c" if a > 1 else "#2d6b58")
            if not gato: l.img("gato", X, suelo - 9); l.pon(f'<path class="{l.turno(0, 5, 4.1)}" fill="#0c0a1c" d="M{X + 2} {suelo - 6}h4v1h-4z"/>'); gato = True
        for k, (c, s) in enumerate(col):
            a, b = k * alto // 3, min(h, (k + 1) * alto // 3 if k < 2 else h)
            l.caja(X, suelo - b, 8, b - a, c); l.caja(X + 8, suelo - b, 2, b - a, s)
        if h: l.caja(X, Y, 10, 1, "#ffe6a6" if ult else "#ffc2dc")
        for q in range(3, h - 3, 4):
            for a in (1, 5):
                on = r.random() < .72; l.caja(X + a, suelo - q - 2, 2, 2, ("#fff3cf" if r.random() < .8 else "#9fe6f0") if on else ("#7a3a24" if ult else "#4d1b56"))
                if on and r.random() < .16: l.pon(f'<path class="{l.turno(0, r.choice((22, 35, 48)), r.choice((5.3, 7.1, 9.7)), r.randint(0, 8))}" fill="{"#7a3a24" if ult else "#4d1b56"}" d="M{X + a} {suelo - q - 2}h2v2h-2z"/>')
        if ult:                                                                                # el mes de ahora sigue en obras: la grúa sube con él
            g = Y - 15; l.caja(X + 10, g, 1, suelo - g, "#d98a3a"); l.caja(X - 2, g + 2, 14, 1, "#ffc860"); l.caja(X + 9, g + 1, 3, 1, "#ffc860"); l.caja(X + 11, g + 3, 2, 2, "#94452a"); [l.caja(X + 11, q, 1, 1, "#94452a") for q in range(g + 5, suelo, 3)]
            l.pon(f'<g class="gancho"><path fill="#b9add8" d="M{X + 1} {g + 3}h1v5h-1z"/><path fill="#ffe6a6" d="M{X - 1} {g + 8}h5v2h-5z"/></g><path class="{l.turno(0, 50, 1.6)}" fill="#ff4a4a" d="M{X + 10} {g - 1}h1v1h-1z"/>')
            l.texto(str(n), X + 5, g - 10, "#ffe08a", "c")
        elif n == top: l.texto(str(n), X + 5, Y - 9, "#ffffff", "c")
        l.texto("EFMAMJJASOND"[m - 1], X + 5, suelo + 8, "#ffd36a" if ult else "#b9add8", "c")


def cartel(l, d, x, y, w, suelo=None):
    """El cartel luminoso con los cinco lenguajes que más usa. La barra entera es el cien por cien."""
    q = {k: v for k, v in d.items() if k not in NO_CUENTAN}; tot = sum(q.values()) or 1; q = sorted(q.items(), key=lambda e: -e[1])[:5]; h = 10 + 18 * len(q)
    if not q: return
    if suelo: [(l.caja(a, y + h, 4, suelo - y - h, "#4a3a72"), l.caja(a, y + h, 1, suelo - y - h, "#8d83b4")) for a in (x + 14, x + w - 18)]
    l.caja(x + 1, y, w - 2, h, "#4fe0d8"); l.caja(x, y + 1, w, h - 2, "#4fe0d8"); l.caja(x + 1, y + 1, w - 2, h - 2, "#0d0a22"); l.caja(x + 1, y + h, w - 2, 1, "#1f6f7a")
    a = w - 14; X = x + 7
    for i, (k, v) in enumerate(q):
        Y = y + 7 + i * 18; c = COLOR.get(k, "#ff8fc4"); n = max(2, round(a * v / tot)); por = f"{max(1, round(100 * v / tot))}%"
        while ancho(k) > a - ancho(por) - 4: k = k[:-1].rstrip(" .")
        l.texto(k, X, Y, "#ffffff"); l.texto(por, X + a, Y, "#ffffff", "d")
        l.caja(X, Y + 10, a, 4, "#2c2456"); l.vuelca(); l.caja(X, Y + 10, n, 4, c); l.vuelca(); l.pon(f'<path fill="#fff" opacity=".45" d="M{X} {Y + 10}h{n}v1h-{n}z"/><path fill="#0d0a22" opacity=".3" d="M{X} {Y + 13}h{n}v1h-{n}z"/>')
        if n > 12: l.pon(f'<path class="b{i}" fill="#fff" opacity="0" d="M{X} {Y + 10}h3v4h-3z"/>'); l.extra = getattr(l, "extra", "") + f"@keyframes b{i}{{0%{{transform:translateX(0);opacity:.85}}30%,100%{{transform:translateX({n - 3}px);opacity:.85}}30.1%,100%{{opacity:0}}}}.b{i}{{animation:b{i} 4.2s steps({n - 3}) {i * .35:.2f}s infinite}}"
        for z in range(5, a, 6): l.caja(X + z, Y + 10, 1, 4, "#0d0a22")


CSS = "image{image-rendering:pixelated}" + "".join(f"@keyframes p{k}{{0%{{transform:translateY(0);opacity:1}}70%{{opacity:1}}100%{{transform:translateY(-{22 + k * 9}px);opacity:0}}}}.p{k}{{animation:p{k} {1.7 + k * .4:.1f}s steps({22 + k * 9}) infinite}}" for k in range(3)) + "@keyframes sube{0%,6%,100%{transform:translateY(0)}2%,4%{transform:translateY(-1px)}3%{transform:translateY(-2px)}}.sube{animation:sube 3.4s step-end infinite}@keyframes gancho{0%,100%{transform:translateY(0)}45%,60%{transform:translateY(3px)}}.gancho{animation:gancho 5s steps(3) infinite}"


def guarda(nombre, sal, l, W, H, tarjetas, t):
    l.vuelca(); usa = sorted(getattr(l, "usadas", ())); defs = "".join(f'<image id="{n}" width="{IMG[n][0]}" height="{IMG[n][1]}" href="data:image/png;base64,{IMG[n][2]}"/>' for n in usa) + '<clipPath id="z">' + "".join(f'<rect y="{y}" width="{W}" height="{h}" rx="{r}"/>' for y, h, r in tarjetas) + "</clipPath>"
    r = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * 2}" height="{H * 2}" viewBox="0 0 {W} {H}" role="img" aria-label="{t}"><title>{t}</title><style>{CSS}{getattr(l, "extra", "")}{l.css()}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><defs>{defs}</defs><g clip-path="url(#z)" shape-rendering="crispEdges">{"".join(l.todo)}</g></svg>'
    Path(sal).mkdir(parents=True, exist_ok=True); (Path(sal) / nombre).write_text(r, encoding="utf-8"); print(nombre, len(r) // 1024, "KB")


if __name__ == "__main__":
    d = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else pide(sys.argv[1]); n = str(d["total"]); t = f"{n} aportaciones en un año"
    l = Lienzo(); l.img("fondo", 0, 0); cargando(l, 40, 112); numero(l, n, 110, 24); l.texto("aportaciones", 110, 75, "#ffffff", "c"); l.texto("en un año", 110, 87, "#c9bfe6", "c"); ciudad(l, d["dias"], 160, 112, 78); cartel(l, d["lenguajes"], 313, 5, 103, 112); guarda("poder.svg", sys.argv[2], l, 423, 134, [(0, 134, 5)], t)
    l = Lienzo(); l.img("fondo-a", 0, 0); cargando(l, 40, 104); numero(l, n, 110, 20); l.texto("aportaciones", 110, 71, "#ffffff", "c"); l.texto("en un año", 110, 83, "#c9bfe6", "c"); l.img("fondo-b", 0, 120); ciudad(l, d["dias"], 6, 196, 56); cartel(l, d["lenguajes"], 0, 222, 154); guarda("poder-movil.svg", sys.argv[2], l, 154, 323, [(0, 116, 5), (120, 98, 5), (222, 101, 0)], t)
