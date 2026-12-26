#!/usr/bin/env python3
"""Generate assets/clock.svg showing the current Asia/Shanghai time and date."""

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SEG = {
    'a': 'M8 3H22',
    'b': 'M27 8V22',
    'c': 'M27 32V48',
    'd': 'M8 51H22',
    'e': 'M3 32V48',
    'f': 'M3 8V22',
    'g': 'M8 27H22',
}

DIGITS = {
    '0': 'abcdef',
    '1': 'bc',
    '2': 'abged',
    '3': 'abgcd',
    '4': 'fgbc',
    '5': 'afgcd',
    '6': 'afgecd',
    '7': 'abc',
    '8': 'abcdefg',
    '9': 'abcdfg',
}


def glyph(ch, dx, dy):
    return f'<g transform="translate({dx} {dy})">' + ''.join(
        f'<path d="{SEG[s]}"/>' for s in DIGITS[ch]
    ) + '</g>'


def strip(chars, dx, dy, pitch=64, cls=''):
    items = ''.join(glyph(c, dx, dy + i * pitch) for i, c in enumerate(chars))
    return f'<g class="{cls}">{items}</g>'


def build(hhmm, date):
    W, H = 380, 148
    y0 = 30
    h1, h2, m1, m2 = hhmm[0], hhmm[1], hhmm[3], hhmm[4]

    main = [
        glyph(h1, 57, y0),
        glyph(h2, 95, y0),
        glyph(m1, 155, y0),
        glyph(m2, 193, y0),
    ]

    clip_tens = '<clipPath id="clipTens"><rect x="245" y="26" width="46" height="62"/></clipPath>'
    clip_ones = '<clipPath id="clipOnes"><rect x="283" y="26" width="46" height="62"/></clipPath>'
    sec = (
        f'<g clip-path="url(#clipTens)">{strip("0123450", 255, y0, 64, "roll-tens")}</g>'
        f'<g clip-path="url(#clipOnes)">{strip("01234567890", 293, y0, 64, "roll-ones")}</g>'
    )

    colon = (
        '<circle cx="141" cy="48" r="3.2" class="colon"/>'
        '<circle cx="141" cy="70" r="3.2" class="colon"/>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    {clip_tens}
    {clip_ones}
    <style>
      .led {{ fill:none; stroke:#ff5a3c; stroke-width:4.2; stroke-linecap:round; stroke-linejoin:round; filter:url(#glow); }}
      .colon {{ fill:#ff5a3c; filter:url(#glow); animation:blink 1s steps(2,start) infinite; }}
      .roll-tens {{ animation:rollTens 60s steps(6,end) infinite; }}
      .roll-ones {{ animation:rollOnes 10s steps(10,end) infinite; }}
      .date {{ fill:#8b949e; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; letter-spacing:2.4px; }}
      @keyframes blink {{ 0%,49% {{ opacity:1; }} 50%,100% {{ opacity:0.18; }} }}
      @keyframes rollTens {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-384px); }} }}
      @keyframes rollOnes {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-640px); }} }}
    </style>
  </defs>

  <!-- dashed frame, transparent background -->
  <rect x="6" y="6" width="{W - 12}" height="{H - 12}" rx="14" fill="none" stroke="#8b949e" stroke-width="1.6" stroke-dasharray="7 6"/>

  <!-- time -->
  <g class="led">
    {''.join(main)}
    {colon}
    {sec}
  </g>

  <!-- date -->
  <text class="date" x="{W / 2}" y="116" text-anchor="middle">{date}</text>
</svg>
'''


if __name__ == '__main__':
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    out = Path(__file__).resolve().parent.parent / 'assets' / 'clock.svg'
    out.write_text(build(now.strftime('%H:%M'), now.strftime('%Y-%m-%d')))
    print(f'clock updated: {now:%Y-%m-%d %H:%M}')
