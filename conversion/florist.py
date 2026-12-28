"""Reusable drawings for the florist's counter and the content calendar."""
from html import escape

NOTE = '''<div class="envelope" aria-hidden="true"><div class="letter-paper">
<svg viewBox="0 0 186 66" fill="none" stroke="#245466" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.4">
<g transform="translate(12 2) skewX(-9)">
<path d="M4 5Q5 41 13 11Q18 32 24 4M28 3L27 22Q36 3 36 20Q36 24 40 21M43 12Q42 32 52 12Q52 39 44 32Q39 28 55 22
M78 15C68 5 64 26 72 22L78 14M80 3L78 21Q80 24 83 21M91 12C80 12 84 29 92 21Q98 10 90 12
M111 12V22Q117 3 118 21Q124 4 126 22L130 20M132 12Q133 33 142 12Q143 39 134 32Q130 28 146 21"/>
<path transform="translate(24 28)" d="M5 33Q4 1 12 7Q18 11 1 17L15 15M16 22Q27 2 20 3Q15 6 16 22Q18 28 24 19
M32 13C22 12 25 31 34 21Q39 12 31 13M40 14Q40 34 47 15Q50 32 56 13M59 19Q73 14 65 13Q58 12 59 21Q62 28 72 20M74 13L75 23Q76 13 83 13M94 13Q82 12 91 19Q98 24 85 23M103 23h1M112 23h1M121 23h1"/>
</g></svg></div></div>'''


def definitions():
    petals = ''.join(f'<ellipse cy="-16" rx="7" ry="13" fill="url(#honey)" transform="rotate({a})"/>' for a in range(0,360,36))
    return f'''<svg aria-hidden="true" class="flower-defs" width="0" height="0"><defs>
    <linearGradient id="honey" x2=".3" y2="1"><stop stop-color="#fff18f"/><stop offset=".55" stop-color="#ffbb24"/><stop offset="1" stop-color="#dc6711"/></linearGradient>
    <linearGradient id="glaze"><stop stop-color="#183f51" stop-opacity=".35"/><stop offset=".22" stop-color="white" stop-opacity=".34"/><stop offset=".6" stop-color="white" stop-opacity=".06"/><stop offset="1" stop-color="#143548" stop-opacity=".42"/></linearGradient>
    <radialGradient id="pollen" cx=".34" cy=".28" r=".75"><stop stop-color="#fff6a1"/><stop offset="1" stop-color="#e78b0f"/></radialGradient>
    <g id="bloom">{petals}<circle r="11" fill="url(#pollen)"/></g>
    <g id="stem"><path d="M0 0Q-3 -35 0 -93" fill="none" stroke="#477857" stroke-width="5"/>
    <path fill="#619267" d="M0 -29Q-33 -28 -34 -59Q-5 -57 0 -29M0 -47Q1 -74 26 -73Q25 -52 0 -47"/>
    <use href="#bloom" y="-95"/></g>
    <g id="cup"><path d="M25 -70C90 -88 78 4 20 -16" fill="none" stroke="#db895b" stroke-width="14"/><path fill="#f4a875" d="M-38 -77H38V-18Q38 0 18 0H-18Q-38 0 -38 -18Z"/><ellipse cy="-77" rx="38" ry="6" fill="#994a31"/></g>
    </defs></svg>'''


def vase(kind, x, y=287, size=1, angles=()):
    shape, color, neck, height = {
        'tall':('M-14 -154V-110C-14 -87 -39 -91 -39 -67V-12Q-39 0 -28 0H28Q39 0 39 -12V-67C39 -91 14 -87 14 -110V-154Z','#28759b',18,154),
        'wide':('M-68 -72Q-85 -1 -33 0H33Q85 -1 68 -72Z','#fa9976',70,72),
        'jar':('M-32 -80V-66Q-43 -61 -43 -50V-14Q-43 0 -29 0H29Q43 0 43 -14V-50Q43 -61 32 -66V-80Z','#4dc6bd',36,80)
    }[kind]
    flowers = ''.join(f'<use href="#stem" transform="translate({a*neck/95} {-height+2}) rotate({a}) scale(1 {1 if i%2 else 1.13})"/>' for i,a in enumerate(angles))
    return f'''<g transform="translate({x} {y}) scale({size})"><ellipse cx="9" rx="{neck+27}" ry="9" fill="#584436" opacity=".18"/>
    <path d="{shape}" fill="{color}"/><path d="{shape}" fill="url(#glaze)"/>
    <ellipse cy="{-height}" rx="{neck}" ry="8" fill="#244652" stroke="{color}" stroke-width="5"/>
    {flowers}<path d="M{-neck} {-height}q{neck} 14 {2*neck} 0" stroke="{color}" stroke-width="8" stroke-linecap="round" fill="none"/></g>'''


def drawing(key):
    trio = ''.join(vase(k,x,size=.88,angles=(-16,18)) for k,x in zip(('tall','wide','jar'),(100,259,420)))
    scenes = {
      'before':('Six stems leaning out of a wide vase',vase('wide',260,size=1.36,angles=(-70,-47,-18,15,47,70))),
      'after':('Six stems divided between three jam jars',''.join(vase('jar',x,size=1.09,angles=(-21,19)) for x in (92,260,428))),
      'photo':('A snapshot of the vase', '<g transform="rotate(-8 260 174)"><rect x="130" y="29" width="260" height="285" rx="7" fill="#fffdf7"/><rect x="146" y="45" width="228" height="217" fill="#b7e5e2"/>'+vase('tall',260,238,1.05)+'</g>'),
      'neck':('Narrow and wide openings',vase('tall',150,size=1.33)+vase('wide',342,size=1.2)),
      'scale':('A mug for scale',vase('tall',190,size=1.35)+'<use href="#cup" transform="translate(315 287) scale(1.3)"/>'),
      'shop':('Three flower arrangements in the shop window',trio),
      'poll':('Tall bottle, wide bowl and tiny jar',''.join(f'<g class="option-art">{vase(k,x,size=.97)}</g>' for k,x in zip(('tall','wide','jar'),(90,260,430))))
    }
    alt, objects = scenes[key]
    return f'<svg class="still {key}" role="img" aria-label="{escape(alt)}" viewBox="0 0 520 340">{objects}</svg>'
