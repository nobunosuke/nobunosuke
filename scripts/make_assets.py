"""プロフィール README の絵（波のヘッダーと、打ち込まれる一言）を assets/ に書き出す。

外部のサーバーに描かせると止まったときに壊れるので、SVG をここで作ってリポジトリに置く。
アニメは SMIL（<animate> / <set>）で書く。GitHub の README では画像として読まれるので
JavaScript は動かないが、SMIL のアニメは動く。

使い方: uv run --with fonttools python3 scripts/make_assets.py
（フォントは Google Fonts の SpaceGrotesk[wght].ttf と JetBrainsMono[wght].ttf を ~/.cache/nobunosuke-profile/fonts/ に置く）
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 860
SANS = "'Hiragino Sans', 'Hiragino Kaku Gothic ProN', 'Noto Sans JP', 'Yu Gothic', 'Segoe UI', sans-serif"

# 打ち込む一言。1 行ずつ打って、消して、次へ
LINES = ["Claude Code で遊ぶエンジニア", "X で発信中", "YouTube でも発信中"]
TYPE, HOLD, DEL, GAP = 0.09, 1.8, 0.035, 0.35  # 1 文字打つ秒・打ち終わって止まる秒・1 文字消す秒・次までの間


FONTS = Path.home() / ".cache/nobunosuke-profile/fonts"  # Google Fonts の TTF（なければ README の手順で取る）


def text_path(font_file: str, text: str, size: float, wght: int, tracking: float = 0) -> tuple[str, float]:
    """文字をフォントの輪郭のパスにする。README の画像は外のフォントを読めないので、字は図形で持つ"""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    font = instantiateVariableFont(TTFont(FONTS / font_file), {"wght": wght})
    gs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    k = size / font["head"].unitsPerEm
    pen, x = SVGPathPen(gs), 0.0
    for ch in text:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, 0)))
        x += hmtx[g][0] * k + tracking
    return pen.getCommands(), x - tracking


def header() -> str:
    """裂けた帯が集まる。名前を横に 7 本の帯に裂き、左右から交互に集めて組み上げる。
    組み上がったあとも、ときどき帯がずれて戻る。帯ごとにシアンとマゼンタの残像が付く"""
    h, size = 220, 132
    d, w = text_path("SpaceGrotesk.ttf", "nobunosuke", size, 700, -5)
    x0, base = (W - w) / 2, 136
    sub, sw = text_path("JetBrainsMono.ttf", "engineer · claude code · x · youtube", 14, 400, 2.2)
    # 帯の上下（字の高さにかけて、太さをばらす）
    cuts = [30, 58, 80, 98, 114, 128, 142, 168]
    defs, bands = "", ""
    for j in range(len(cuts) - 1):
        a, b = cuts[j], cuts[j + 1]
        side = "l" if j % 2 == 0 else "r"
        ghost = "#ff2bd6" if j % 2 == 0 else "#00e5ff"
        defs += f'<clipPath id="nb-b{j}"><rect x="0" y="{a}" width="{W}" height="{b - a}"/></clipPath>'
        bands += (f'<g clip-path="url(#nb-b{j})"><g class="nb-in nb-{side}" style="animation-delay:{0.15 + j * 0.06:.2f}s">'
                  f'<g class="nb-j{side}" style="animation-delay:{4 + j * 0.03:.2f}s">'
                  f'<use href="#nb-n" x="{x0 + 5:.1f}" y="{base}" fill="{ghost}" opacity=".85"/>'
                  f'<use href="#nb-n" x="{x0:.1f}" y="{base}" fill="#f5f5f7"/></g></g></g>')
    style = """<style>
.nb-in{opacity:0;animation:.9s cubic-bezier(.7,0,.2,1) both}
.nb-l{animation-name:nb-l}.nb-r{animation-name:nb-r}
.nb-jl,.nb-jr{animation:7s cubic-bezier(.7,0,.2,1) infinite}
.nb-jl{animation-name:nb-jl}.nb-jr{animation-name:nb-jr}
.nb-sub{opacity:0;animation:nb-fade .6s 1.1s ease-out both}
@keyframes nb-l{from{transform:translateX(-180px);opacity:0}1%{opacity:1}to{transform:none;opacity:1}}
@keyframes nb-r{from{transform:translateX(180px);opacity:0}1%{opacity:1}to{transform:none;opacity:1}}
@keyframes nb-jl{0%,88%,100%{transform:none}91%{transform:translateX(46px)}94%{transform:translateX(-14px)}}
@keyframes nb-jr{0%,88%,100%{transform:none}91%{transform:translateX(-46px)}94%{transform:translateX(14px)}}
@keyframes nb-fade{to{opacity:1}}
@media (prefers-reduced-motion:reduce){.nb-in,.nb-sub{animation:none;opacity:1}.nb-jl,.nb-jr{animation:none}}
</style>"""
    scan = '<pattern id="nb-sl" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".045"/></pattern>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="nobunosuke">'
            f'{style}<defs><path id="nb-n" d="{d}"/>{scan}{defs}<clipPath id="nb-c"><rect width="{W}" height="{h}" rx="14"/></clipPath></defs>'
            f'<g clip-path="url(#nb-c)"><rect width="{W}" height="{h}" fill="#0b0b12"/>{bands}'
            f'<path class="nb-sub" d="{sub}" transform="translate({(W - sw) / 2:.1f} 194)" fill="#8b8ba7"/>'
            f'<rect width="{W}" height="{h}" fill="url(#nb-sl)"/></g></svg>\n')


def typing(color: str, cursor: str) -> str:
    """1 文字ずつ表示を切り替える。字の幅を測らなくても、カーソルが最後の字のすぐ後ろに付く"""
    h = 56
    # 1 周の長さと、各行の始まり
    starts, t = [], 0.4
    for line in LINES:
        starts.append(t)
        t += len(line) * TYPE + HOLD + len(line) * DEL + GAP
    total = t
    k = lambda s: f"{max(0.0, min(1.0, s / total)):.4f}"
    spans = []
    for line, s0 in zip(LINES, starts):
        n = len(line)
        gone_start = s0 + n * TYPE + HOLD  # 消し始め
        for i, ch in enumerate(line):
            on = s0 + (i + 1) * TYPE
            off = gone_start + (n - i) * DEL  # 後ろの字から消える
            spans.append(f'<tspan display="none">{escape(ch)}<animate attributeName="display" '
                         f'values="none;inline;none" keyTimes="0;{k(on)};{k(off)}" calcMode="discrete" '
                         f'dur="{total:.2f}s" repeatCount="indefinite"/></tspan>')
    caret = (f'<tspan fill="{cursor}" font-weight="400" dx="2">|<animate attributeName="opacity" values="1;0" calcMode="discrete" '
             f'dur="1s" repeatCount="indefinite"/></tspan>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" '
            f'aria-label="{escape(" / ".join(LINES))}">'
            f'<text x="{W / 2}" y="37" text-anchor="middle" fill="{color}" font-family="{SANS}" font-size="26" '
            f'font-weight="700">{"".join(spans)}{caret}</text></svg>\n')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    files = {
        "header.svg": header(),
        "typing-light.svg": typing("#1f2328", "#f97316"),
        "typing-dark.svg": typing("#e6edf3", "#fb923c"),
    }
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print("wrote", OUT / name)
