"""Nivel de poder: pide a GitHub los números de verdad y los dibuja en vector. Lo ejecuta cada día la acción del repositorio; solo usa lo que trae Python.
uso: python poder.py USUARIO CARPETA_DE_SALIDA [datos.json para probar sin conexión]"""
import datetime, json, os, sys, urllib.request
from pathlib import Path

LETRAS = json.loads((Path(__file__).parent / "letras.json").read_text(encoding="utf-8"))
COLOR = {"JavaScript": "#ffd35c", "Python": "#5aa9ff", "GDScript": "#6fd8e8", "Java": "#ff8a4c", "Kotlin": "#b884ff", "C#": "#6fdc8c", "TypeScript": "#5f9dff", "Dart": "#4fd6cc", "PHP": "#a7a2ee", "C++": "#ff74ad"}
NO_CUENTAN = {"HTML", "CSS", "Shell", "Batchfile", "GDShader", "Dockerfile", "PowerShell", "Makefile", "SCSS", "Jupyter Notebook"}
PREGUNTA = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
DEFS = """<defs><clipPath id="z"><rect width="ANCHO" height="ALTO" rx="14"/></clipPath><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0524"/><stop offset="1" stop-color="#1d0d42"/></linearGradient>
<linearGradient id="n" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fffbe8"/><stop offset=".45" stop-color="#ffd76e"/><stop offset="1" stop-color="#ff8a2a"/></linearGradient><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8fc4"/><stop offset="1" stop-color="#c42a86"/></linearGradient>
<linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe08a"/><stop offset="1" stop-color="#ff7a2a"/></linearGradient><radialGradient id="a"><stop offset="0" stop-color="#ffb03a" stop-opacity=".5"/><stop offset=".5" stop-color="#ff6a2a" stop-opacity=".16"/><stop offset="1" stop-color="#ff6a2a" stop-opacity="0"/></radialGradient></defs>"""
CSS = ".a{animation:a 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes a{0%,100%{opacity:.7;transform:scale(.96)}50%{opacity:1;transform:scale(1.06)}}.l{animation:l 1.8s ease-in-out infinite}@keyframes l{50%{opacity:.72}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def pide(usuario):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": PREGUNTA, "variables": {"u": usuario}}).encode(), {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": "perfil"})
    u = json.load(urllib.request.urlopen(r, timeout=40))["data"]["user"]; c = u["contributionsCollection"]["contributionCalendar"]; len_ = {}
    for n in u["repositories"]["nodes"]:
        for e in n["languages"]["edges"]: len_[e["node"]["name"]] = len_.get(e["node"]["name"], 0) + e["size"]
    return {"total": c["totalContributions"], "dias": {d["date"]: d["contributionCount"] for s in c["weeks"] for d in s["contributionDays"]}, "lenguajes": len_}


def ancho(l, t, tam): f = LETRAS[l]; return sum(f["g"].get(c, f["g"].get(" ", [500]))[0] for c in t) * tam / f["u"]


def texto(l, t, x, y, tam, color, lado="i"):
    """Texto en trazos con la base en y. l: T(ítulo), N(egrita), X(normal). lado: i(zquierda), c(entro), d(erecha)."""
    f = LETRAS[l]; w = ancho(l, t, tam); x -= w / 2 if lado == "c" else w if lado == "d" else 0; e = tam / f["u"]; s = ""; p = 0
    for c in t:
        a, d = f["g"].get(c, f["g"].get(" ", [500, ""])); s += f'<path transform="translate({p} 0)" d="{d}"/>' if d else ""; p += a
    return f'<g fill="{color}" transform="translate({x:.2f} {y:.2f}) scale({e:.5f} -{e:.5f})">{s}</g>'


def meses(d):
    """Los doce últimos meses, el de ahora al final."""
    hoy = datetime.date.fromisoformat(max(d)); y, m = hoy.year, hoy.month; s = []
    for _ in range(12): s.append((m, sum(n for f, n in d.items() if f[:7] == f"{y}-{m:02d}"))); y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return s[::-1]


def barras(d, x, y, w, h, let):
    v = meses(d); top = max(1, max(n for _, n in v)); p = w / 12; b = p * .62; s = ""
    for i, (m, n) in enumerate(v):
        X = x + i * p + (p - b) / 2; r = b / 2; ult = i == 11; s += f'<rect x="{X:.1f}" y="{y}" width="{b:.1f}" height="{h}" rx="{r:.1f}" fill="#fff" opacity=".06"/>'
        if n: a = max(5, h * n / top); s += f'<rect{" class=l" if ult else ""} x="{X:.1f}" y="{y + h - a:.1f}" width="{b:.1f}" height="{a:.1f}" rx="{min(r, a / 2):.1f}" fill="url(#{"h" if ult else "b"})"/>'.replace("class=l", 'class="l"')
        if n == top or ult and n > top * .12: s += texto("N", str(n), X + b / 2, y + h - max(5, h * n / top) - 6, let, "#ffe9c4" if ult else "#ffc4e0", "c")
        s += texto("X", "EFMAMJJASOND"[m - 1], X + b / 2, y + h + let + 7, let, "#ffd98a" if ult else "#a99bd0", "c")
    return s


def lenguajes(d, x, y, w, paso, let):
    q = {k: v for k, v in d.items() if k not in NO_CUENTAN}; tot = sum(q.values()) or 1; s = ""
    for i, (k, v) in enumerate(sorted(q.items(), key=lambda e: -e[1])[:5]):
        Y = y + i * paso; c = COLOR.get(k, "#ff8fc4"); n = max(6, w * v / tot); s += texto("X", k, x, Y, let, "#ece6ff") + texto("N", f"{max(1, round(100 * v / tot))}%", x + w, Y, let, c, "d") + f'<rect x="{x}" y="{Y + 7}" width="{w}" height="5" rx="2.5" fill="#fff" opacity=".08"/><rect x="{x}" y="{Y + 7}" width="{n:.1f}" height="5" rx="2.5" fill="{c}"/>'
    return s


def pinta(nombre, sal, d, W, H, cx, cy, tam, let, bar, len_):
    n = str(d["total"]); t = f"{n} aportaciones en un año"
    s = f'<rect width="{W}" height="{H}" fill="url(#f)"/><circle class="a" cx="{cx}" cy="{cy - tam * .34:.0f}" r="{tam * 1.15:.0f}" fill="url(#a)"/>' + texto("T", n, cx, cy, tam, "url(#n)", "c") + texto("X", "aportaciones", cx, cy + let * 1.75, let, "#ffffff", "c") + texto("X", "en un año", cx, cy + let * 3, let, "#a99bd0", "c") + barras(d["dias"], *bar) + lenguajes(d["lenguajes"], *len_)
    r = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{t}"><title>{t}</title><style>{CSS}</style>{DEFS.replace("ANCHO", str(W)).replace("ALTO", str(H))}<g clip-path="url(#z)">{s}</g></svg>'
    Path(sal).mkdir(parents=True, exist_ok=True); (Path(sal) / nombre).write_text(r, encoding="utf-8"); print(nombre, len(r) // 1024, "KB ·", n, "aportaciones")


if __name__ == "__main__":
    d = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else pide(sys.argv[1])
    pinta("poder.svg", sys.argv[2], d, 846, 236, 128, 134, 118, 16, (258, 40, 288, 142, 12.5), (596, 44, 222, 38, 14.5))
    pinta("poder-movil.svg", sys.argv[2], d, 400, 576, 200, 112, 124, 19, (22, 212, 356, 112, 14.5), (28, 388, 344, 38, 17))
