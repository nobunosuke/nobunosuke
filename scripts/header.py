"""プロフィール README の冒頭に出す、ターミナル風ヘッダー SVG を作る。

nobunosuke.im のトップ（$ whoami → ./introduce.sh → ls interests/）と同じ流れを、
打ち込みのアニメ付きで描く。ライト用とダーク用の 2 枚を assets/ に書き出す。
アニメは SMIL（<animate>）で書く。GitHub の README では画像として読まれるので、
JavaScript は動かないが SMIL と CSS のアニメは動く。

使い方: python3 scripts/header.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 860, 372
FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
FS = 15  # 本文の字の大きさ
CW = FS * 0.602  # 等幅 1 文字の幅（だいたい）
X0 = 36  # 本文の左端
TYPE = 0.055  # 1 文字打つ秒数

THEMES = {
    "light": dict(bg="#ffffff", grid="#d1fae5", bar="#f0fdf4", line="#a7f3d0", text="#064e3b",
                  prompt="#10b981", key="#059669", mute="#6b7280", name="#064e3b", dot=("#fca5a5", "#fcd34d", "#6ee7b7")),
    "dark": dict(bg="#0d1117", grid="#12261d", bar="#111a16", line="#1f3b2f", text="#d1fae5",
                 prompt="#34d399", key="#6ee7b7", mute="#8b949e", name="#ecfdf5", dot=("#f87171", "#fbbf24", "#34d399")),
}

# ls interests/ の結果として右側に並べるカード（記号は nobunosuke.im と同じ。\uFE0E で絵文字化を止める）
INTERESTS = [("\u2660", "poker"), ("\u26A1\uFE0E", "product-dev"), ("\u25CE", "incense"), ("\u25A4", "manga"),
             ("\u25B3", "workout"), ("\u266A", "music"), ("\u25B6\uFE0E", "movies"), ("+", "more…")]

# 画面に出す行。kind: cmd=打ち込むコマンド / name=名前 / kv=キーと値 / ls=一覧 / cursor=最後のカーソル
LINES = [
    ("cmd", "whoami"),
    ("name", "nobunosuke"),
    ("cmd", "./introduce.sh"),
    ("kv", ("role", "engineer")),
    ("kv", ("with", "Claude Code — apps, X, YouTube")),
    ("kv", ("status", "under construction")),
    ("cmd", "ls interests/"),
    ("ls", ""),
    ("cursor", ""),
]


def typed(clip_id: str, x: float, y: float, text: str, begin: float) -> tuple[str, float]:
    """1 文字ずつ現れる clipPath を作る。終わる時刻を返す"""
    n = len(text)
    widths = ";".join(f"{(i + (1 if i == n else 0)) * CW:.1f}" for i in range(n + 1))
    times = ";".join(f"{i / n:.4f}" for i in range(n + 1))
    dur = n * TYPE
    clip = (f'<clipPath id="{clip_id}"><rect x="{x - 2}" y="{y - FS}" height="{FS * 1.6}" width="0">'
            f'<animate attributeName="width" values="{widths}" keyTimes="{times}" calcMode="discrete" '
            f'begin="{begin:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>')
    return clip, begin + dur


def appear(begin: float) -> str:
    """出力の行をぱっと出す"""
    return f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="0.15s" fill="freeze"/>'


def build(t: dict) -> str:
    defs, body = [], []
    y, clock = 92, 0.6
    for i, (kind, val) in enumerate(LINES):
        if kind == "cmd":
            clip, end = typed(f"c{i}", X0 + CW * 2, y, val, clock)
            defs.append(clip)
            body.append(f'<text x="{X0}" y="{y}" fill="{t["prompt"]}">$</text>'
                        f'<text x="{X0 + CW * 2}" y="{y}" fill="{t["text"]}" clip-path="url(#c{i})">{escape(val)}</text>')
            clock, y = end + 0.25, y + 30
        elif kind == "name":
            body.append(f'<text x="{X0}" y="{y + 16}" fill="{t["name"]}" font-size="44" font-weight="800" '
                        f'letter-spacing="-1" opacity="0">{escape(val)}{appear(clock)}</text>')
            clock, y = clock + 0.45, y + 64
        elif kind == "kv":
            k, v = val
            dot = ""
            if k == "status":
                cx = X0 + CW * 10 + len(v) * CW + 10
                dot = (f'<circle cx="{cx:.1f}" cy="{y - 5}" r="3.5" fill="{t["prompt"]}">'
                       f'<animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/></circle>')
            body.append(f'<g opacity="0">{appear(clock)}<text x="{X0 + 4}" y="{y}" fill="{t["key"]}">{k}:</text>'
                        f'<text x="{X0 + CW * 10}" y="{y}" fill="{t["text"]}">{escape(v)}</text>{dot}</g>')
            clock, y = clock + 0.18, y + 24
            if k == "status":
                clock, y = clock + 0.3, y + 10
        elif kind == "ls":
            # 右側にカードを 2 列で 1 枚ずつ出す
            cw, chh, gap, gx, gy = 168, 56, 12, W - 68 - 168 * 2 - 12, 72
            for j, (icon, label) in enumerate(INTERESTS):
                cx, cy = gx + (j % 2) * (cw + gap), gy + (j // 2) * (chh + gap)
                last = label == "more…"
                body.append(f'<g opacity="0">{appear(clock + j * 0.09)}'
                            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{chh}" rx="8" fill="{t["bg"]}" '
                            f'stroke="{t["line"]}"{' stroke-dasharray="4 4"' if last else ''}/>'
                            f'<text x="{cx + 16}" y="{cy + 35}" fill="{t["prompt"]}" font-size="20">{icon}</text>'
                            f'<text x="{cx + 46}" y="{cy + 34}" fill="{t["mute"] if last else t["text"]}">{escape(label)}{'' if last else '/'}</text></g>')
            clock, y = clock + 0.09 * len(INTERESTS) + 0.2, y + 10
        elif kind == "cursor":
            body.append(f'<g opacity="0">{appear(clock)}<text x="{X0}" y="{y}" fill="{t["prompt"]}">$</text>'
                        f'<rect x="{X0 + CW * 2}" y="{y - FS + 2}" width="{CW:.1f}" height="{FS + 2}" fill="{t["prompt"]}">'
                        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" '
                        f'repeatCount="indefinite"/></rect></g>')

    # 設計図風のグリッドと寸法線（nobunosuke.im の背景と同じ考え）
    grid = (f'<pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse">'
            f'<path d="M40 0H0V40" fill="none" stroke="{t["grid"]}" stroke-width="1"/></pattern>')
    dots = "".join(f'<circle cx="{24 + i * 18}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate(t["dot"]))
    ruler = (f'<g stroke="{t["line"]}" stroke-width="1"><path d="M{W - 28} 64V{H - 28}M{W - 33} 64H{W - 23}M{W - 33} {H - 28}H{W - 23}"/></g>'
             f'<text x="{W - 40}" y="{(64 + H - 28) / 2}" fill="{t["line"]}" font-size="10" text-anchor="middle" '
             f'transform="rotate(-90 {W - 40} {(64 + H - 28) / 2})">{H - 92}px</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="$ whoami nobunosuke">'
            f'<defs>{grid}{"".join(defs)}</defs>'
            f'<rect width="{W}" height="{H}" rx="14" fill="{t["bg"]}"/>'
            f'<rect width="{W}" height="{H}" rx="14" fill="url(#g)"/>'
            f'<path d="M14 0H{W - 14}A14 14 0 0 1 {W} 14V44H0V14A14 14 0 0 1 14 0Z" fill="{t["bar"]}"/>'
            f'<path d="M0 44H{W}" stroke="{t["line"]}"/>{dots}'
            f'<text x="{W / 2}" y="27" fill="{t["mute"]}" font-family="{FONT}" font-size="12" text-anchor="middle">nobunosuke — zsh</text>'
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" stroke="{t["line"]}"/>'
            f'{ruler}<g font-family="{FONT}" font-size="{FS}">{"".join(body)}</g></svg>\n')


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"header-{name}.svg").write_text(build(theme), encoding="utf-8")
        print("wrote", out / f"header-{name}.svg")
