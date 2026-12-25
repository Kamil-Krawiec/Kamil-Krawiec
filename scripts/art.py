"""Generate the static illustrations with python3 scripts/art.py."""
from math import sin, exp
from pathlib import Path

MINT = '#60f5cd'
GOLD = '#ffbd71'


def svg(w, h, content):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
<linearGradient id="bg" x2="1" y2=".3"><stop stop-color="#081820"/><stop offset="1" stop-color="#10333b"/></linearGradient>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#abecec" opacity=".14"/></pattern>
</defs>
<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>
<rect width="{w}" height="{h}" rx="16" fill="url(#grid)"/>
{content}
</svg>
'''


def label(x, y, value, size, color='#f3fcff', mono=False):
    font = 'Courier New,monospace' if mono else 'Arial,Helvetica,sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="bold" fill="{color}">{value}</text>\n'


def cover():
    s = label(48, 57, 'K O D　Z E R O', 18, MINT, True)
    s += label(46, 135, 'Kamil Krawiec', 65)
    s += label(49, 184, 'Data engineering  ·  Local AI', 28, '#c6e4e6')
    s += label(49, 246, 'WROCŁAW, PL   /   KODZERO.DEV', 16, GOLD, True)
    s += f'<circle cx="850" cy="100" r="65" fill="{GOLD}"/>'
    for i in range(32):
        points = []
        for x in range(485, 1011, 5):
            t = (x - 490) / 520
            y = 206 + 108*exp(-((x-485)/98)**2) + i * 3.8 - 117 * exp(-((x - 764 - i * 3) / 97)**2)
            y += (27*sin(x/31+i*.16) + 10*sin(x/16-i*.14))*sin(t*3.14)
            points.append(f'{x},{y:.1f}')
        s += f'<polyline points="{" ".join(points)} 1010,350 480,350" fill="#0b242e" stroke="{MINT}" stroke-opacity="{.94-i*.022:.2f}" stroke-width="1.6"/>\n'
    return svg(1000, 290, s)


def tile(title, tag, color, bars):
    s = label(24, 34, tag, 14, color, True) + label(23, 76, title, 30)
    for i, (x, y, w, h) in enumerate(bars):
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{color}" opacity="{1-i%4*.13}"/>'
    return svg(440, 104, s)


if __name__ == '__main__':
    Path('profile/cover.svg').write_text(cover())
    designs = {
        'wilga': ('Wilga TTS', '01 / SPEECH', MINT,
                  [(312+i*8, 52-h, 5, h*2) for i, h in enumerate([5,12,23,11,31,20,8,15,28,21,11,19,9,4])]),
        'piper': ('Piper HTTP Server', '02 / API', GOLD,
                  [(335+i*14, 30+int(13*sin(i)), 10, 44) for i in range(6)]),
        'data': ('Data Filler', '03 / SYNTHETIC DATA', GOLD,
                 [(318+i*18, 21+j*17, 13, 13) for i in range(6) for j in range(4) if j>=i-3 or i==5]),
        'schedule': ('MS-RCPSP', '04 / OPTIMIZATION', MINT,
                     [(312,22,44,10), (340,39,49,10), (321,56,38,10), (367,73,55,10)])
    }
    for key, args in designs.items():
        Path(f'profile/{key}.svg').write_text(tile(*args))
