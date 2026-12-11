"""プロフィール README の絵（波のヘッダーと、打ち込まれる一言）を assets/ に書き出す。

外部のサーバーに描かせると止まったときに壊れるので、SVG をここで作ってリポジトリに置く。
アニメは SMIL（<animate> / <set>）で書く。GitHub の README では画像として読まれるので
JavaScript は動かないが、SMIL のアニメは動く。

使い方: python3 scripts/make_assets.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 860
SANS = "'Hiragino Sans', 'Hiragino Kaku Gothic ProN', 'Noto Sans JP', 'Yu Gothic', 'Segoe UI', sans-serif"

# 打ち込む一言。1 行ずつ打って、消して、次へ
LINES = ["Claude Code で遊ぶエンジニア", "X で発信中", "YouTube でも発信中"]
TYPE, HOLD, DEL, GAP = 0.09, 1.8, 0.035, 0.35  # 1 文字打つ秒・打ち終わって止まる秒・1 文字消す秒・次までの間


def header() -> str:
    """オレンジから紫へのグラデの波に、名前を白抜きで載せる。波はゆっくり揺れる"""
    h = 200

    def wave(y: int, amp: int, period: float) -> str:
        # 正弦波を左右に W ずつはみ出して描き、左右に揺らしても端が切れないようにする
        import math
        pts = [f"{x:.0f},{y + amp * math.sin(2 * math.pi * x / period):.1f}" for x in range(-W, 2 * W + 1, 10)]
        return f"M{-W},{h} L" + " L".join(pts) + f" L{2 * W},{h} Z"

    waves = ""
    for y, amp, per, op, dur, dx in [(148, 12, 430, 0.35, 9, 120), (160, 10, 330, 0.5, 7, -100), (174, 8, 520, 0.9, 11, 90)]:
        waves += (f'<path d="{wave(y, amp, per)}" fill="url(#w)" opacity="{op}">'
                  f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx} 0;0 0" '
                  f'dur="{dur}s" repeatCount="indefinite"/></path>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="nobunosuke">'
            f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#f97316"/><stop offset="1" stop-color="#7c3aed"/></linearGradient>'
            f'<linearGradient id="w" x1="0" x2="1"><stop offset="0" stop-color="#fdba74"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>'
            f'<clipPath id="c"><rect width="{W}" height="{h}" rx="16"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="url(#g)"/>{waves}</g>'
            f'<text x="{W / 2}" y="98" text-anchor="middle" fill="#fff" font-family="{SANS}" font-size="64" font-weight="800" '
            f'letter-spacing="-1">nobunosuke<animate attributeName="opacity" values="0;1" dur="1.2s" fill="freeze"/></text>'
            f'</svg>\n')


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
