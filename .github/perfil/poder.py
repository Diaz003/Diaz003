"""Nivel de poder: pide a GitHub los números de verdad y los dibuja con letras de píxel. Lo ejecuta cada día la acción del repositorio; solo usa lo que trae Python.
uso: python poder.py USUARIO CARPETA_DE_SALIDA [datos.json para probar sin conexión]"""
import datetime, json, os, sys, urllib.request
from pathlib import Path

AQUI = Path(__file__).parent; LETRAS = json.loads((AQUI / "letras.json").read_text(encoding="utf-8")); CAP = 6
CLARO, ROSA, ROSA3, AMBAR, HUECO = "#ffd1ec", "#ff5fa2", "#ff8fd0", "#ffc46b", "#2a0b4f"
COLOR = {"JavaScript": "#ffd894", "Python": "#6fb7ff", "GDScript": "#7dd3e8", "Java": "#ff8a5c", "Kotlin": "#b98cff", "C#": "#7ddc8a", "TypeScript": "#6fa8ff", "Dart": "#5ad1c8", "PHP": "#a9a4e8", "C++": "#ff7ab0"}
NO_CUENTAN = {"HTML", "CSS", "Shell", "Batchfile", "GDShader", "Dockerfile", "PowerShell", "Makefile", "SCSS", "Jupyter Notebook"}
PREGUNTA = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""


def pide(usuario):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": PREGUNTA, "variables": {"u": usuario}}).encode(), {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": "perfil"})
    u = json.load(urllib.request.urlopen(r, timeout=40))["data"]["user"]; c = u["contributionsCollection"]["contributionCalendar"]; len_ = {}
    for n in u["repositories"]["nodes"]:
        for e in n["languages"]["edges"]: len_[e["node"]["name"]] = len_.get(e["node"]["name"], 0) + e["size"]
    return {"total": c["totalContributions"], "dias": {d["date"]: d["contributionCount"] for s in c["weeks"] for d in s["contributionDays"]}, "lenguajes": len_}


def mide(t):
    """Primera y última celda con tinta."""
    x, a, b = 0, None, 0
    for c in t:
        av, f = LETRAS.get(c, LETRAS[" "]); m = 0
        for r in f: m |= r
        if m: p = (m & -m).bit_length() - 1; a = x + p if a is None else a; b = x + m.bit_length()
        x += av
    return a or 0, b


def texto(t, x, y, color, k=1, lado="i", grado=None):
    """Texto con la mayúscula empezando en y. lado: i(zquierda), c(entro), d(erecha). grado: colores de arriba abajo."""
    a, b = mide(t); w = (b - a) * k; x = x - w / 2 if lado == "c" else x - w if lado == "d" else x; x = round(x) - a * k; filas = {}
    for c in t:
        av, f = LETRAS.get(c, LETRAS[" "])
        for j, r in enumerate(f):
            i = 0
            while r >> i:
                if (r >> i) & 1:
                    n = 0
                    while (r >> (i + n)) & 1: n += 1
                    filas.setdefault(j, []).append(f"M{x + i * k} {y + (j - CAP) * k}h{n * k}v{k}h-{n * k}z"); i += n
                else: i += 1
        x += av * k
    if not grado: return f'<path fill="{color}" d="{"".join(p for f in filas.values() for p in f)}"/>'
    return "".join(f'<path fill="{grado[min(len(grado) - 1, max(0, (j - CAP) * len(grado) // 10))]}" d="{"".join(p)}"/>' for j, p in filas.items())


def meses(d):
    """Los doce últimos meses, el de ahora al final."""
    hoy = datetime.date.fromisoformat(max(d)); y, m = hoy.year, hoy.month; s = []
    for _ in range(12): s.append((m, sum(n for f, n in d.items() if f[:7] == f"{y}-{m:02d}"))); y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return s[::-1]


def barras(d, x, y, w, h):
    v = meses(d); top = max(1, max(n for _, n in v)); p = w / 12; b = int(p) - 2; s = ""
    for i, (m, n) in enumerate(v):
        X = round(x + i * p); a = max(2, round(h * n / top)) if n else 0; ult = i == 11; c = AMBAR if ult else ROSA
        s += f'<path fill="{HUECO}" d="M{X} {y}h{b}v{h}h-{b}z"/>'
        if a:
            s += f'<path fill="{c}" d="M{X} {y + h - a}h{b}v{a}h-{b}z"/><path fill="{"#fff1c2" if ult else CLARO}" d="M{X} {y + h - a}h{b}v1h-{b}z"/>' + "".join(f'<path fill="#0b0420" opacity=".35" d="M{X} {q}h{b}v1h-{b}z"/>' for q in range(y + h - 4, y + h - a, -4))
        if ult: s += f'<path class="k" fill="#fff1c2" d="M{X} {y + h - a - 3}h{b}v2h-{b}z"/>'
        s += texto("EFMAMJJASOND"[m - 1], X + b / 2, y + h + 4, "#fff1c2" if ult else ROSA3, lado="c")
    return s


def lenguajes(d, x, y, w, paso):
    q = {k: v for k, v in d.items() if k not in NO_CUENTAN}; tot = sum(q.values()) or 1; s = ""
    for i, (k, v) in enumerate(sorted(q.items(), key=lambda e: -e[1])[:5]):
        Y = y + i * paso; c = COLOR.get(k, ROSA3); n = max(3, round(w * v / tot)); s += texto(k, x, Y, CLARO) + texto(f"{max(1, round(100 * v / tot))}%", x + w, Y, c, lado="d") + f'<path fill="{HUECO}" d="M{x} {Y + 13}h{w}v3h-{w}z"/><path fill="{c}" d="M{x} {Y + 13}h{n}v3h-{n}z"/>'
    return s


def pinta(nombre, sal, d, cx, cy, frase, bar, len_):
    n = str(d["total"]); g = ["#ffffff", "#fff6da", "#fff1c2", "#ffe08a", "#ffc46b", "#ffb347"]
    s = texto(n, cx + 2, cy + 3, "#5a0f3c", 4, "c") + texto(n, cx, cy, AMBAR, 4, "c", g) + texto("aportaciones", cx, cy + frase, "#ffffff", lado="c") + texto("en un año", cx, cy + frase + 15, CLARO, lado="c")
    t = (AQUI / nombre).read_text(encoding="utf-8").replace("<!--DATOS-->", s + barras(d["dias"], *bar) + lenguajes(d["lenguajes"], *len_)).replace("NUMERO", n); Path(sal).mkdir(parents=True, exist_ok=True); (Path(sal) / nombre).write_text(t, encoding="utf-8"); print(nombre, len(t) // 1024, "KB ·", n, "aportaciones")


if __name__ == "__main__":
    d = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else pide(sys.argv[1])
    pinta("poder.svg", sys.argv[2], d, 76, 19, 46, (158, 12, 126, 80), (300, 11, 110, 20)); pinta("poder-movil.svg", sys.argv[2], d, 120, 16, 45, (14, 116, 216, 54), (14, 195, 212, 20))
