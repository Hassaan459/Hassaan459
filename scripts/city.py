"""Draw the contribution calendar as a night city (assets/city.svg).
Data comes from the GitHub GraphQL API, or from a JSON file of [date, count] pairs."""
import datetime as dt, json, math, os, random, sys, urllib.request

WEEKS = 26
USER = os.environ.get('CITY_USER', 'Hassaan459')

def fetch():
    q = ('query($u:String!){user(login:$u){contributionsCollection{contributionCalendar'
         '{weeks{contributionDays{date contributionCount}}}}}}')
    req = urllib.request.Request('https://api.github.com/graphql',
        json.dumps({'query': q, 'variables': {'u': USER}}).encode(),
        {'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN']})
    cal = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
    return [(d['date'], d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays']]

days = dict(json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch())
last = dt.date.fromisoformat(max(days))
this_sunday = last - dt.timedelta(days=(last.weekday() + 1) % 7)
# only as much land as has been built on: 12 to 26 weeks
first = dt.date.fromisoformat(min([k for k, v in days.items() if v] or [max(days)]))
WEEKS = max(12, min(WEEKS, (this_sunday - first).days // 7 + 2))
start = this_sunday - dt.timedelta(days=7 * (WEEKS - 1))
TX = min(46, 940 // (WEEKS + 7))
TY = TX // 2
OX = 600 - (WEEKS - 7) * TX // 2
OY = 660 - (WEEKS + 7) * TY
W, H = 1200, 700

def pt(u, v, z=0):
    return (OX + (u - v) * TX, OY + (u + v) * TY - z)
def poly(points, fill, extra=''):
    return '<polygon points="%s" fill="%s"%s/>' % (' '.join('%.1f,%.1f' % p for p in points), fill, extra)

rng = random.Random(7)
o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="Segoe UI,Helvetica,Arial,sans-serif">' % (W, H),
     '<style>.t{animation:t 3s steps(1) infinite}@keyframes t{50%{opacity:.25}}'
     '.b{animation:t 1.2s steps(1) infinite}</style>',
     '<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b18"/>'
     '<stop offset="1" stop-color="#14213f"/></linearGradient></defs>',
     '<rect width="%d" height="%d" rx="20" fill="url(#s)"/>' % (W, H)]
for _ in range(110):
    o.append('<circle cx="%d" cy="%d" r="%.1f" fill="#cfd8ff" class="t" style="animation-delay:-%.1fs"/>'
             % (rng.randrange(20, W - 20), rng.randrange(14, 330), rng.choice([.7, 1, 1.4]), rng.random() * 3))
o.append('<circle cx="1110" cy="88" r="34" fill="#f4edc9"/><circle cx="1096" cy="78" r="31" fill="#0a1022"/>')
# ground slab
o.append(poly([pt(0, 7), pt(WEEKS, 7), pt(WEEKS, 7, -14), pt(0, 7, -14)], '#0b1120'))
o.append(poly([pt(WEEKS, 0), pt(WEEKS, 7), pt(WEEKS, 7, -14), pt(WEEKS, 0, -14)], '#080d19'))

top = max([c for c in days.values()] or [1]) or 1
crane = None
cells = sorted(((w, d) for w in range(WEEKS) for d in range(7)), key=lambda c: (c[0] + c[1], c[0]))
for w, d in cells:
    date = start + dt.timedelta(days=w * 7 + d)
    o.append(poly([pt(w, d), pt(w + 1, d), pt(w + 1, d + 1), pt(w, d + 1)], '#18223a', ' stroke="#26345a"'))
    if date > last:
        continue
    n = days.get(date.isoformat(), 0)
    cx, cy = pt(w + .5, d + .5)
    if not n:
        r = rng.random()
        if r < .34:   # tree
            o.append('<rect x="%.1f" y="%.1f" width="3" height="8" fill="#4a3b2c"/><circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>'
                     % (cx - 1.5, cy - 8, cx, cy - 12, rng.choice(['#1f6f54', '#2a8565', '#1b5c48'])))
        elif r < .44:  # street lamp
            o.append('<rect x="%.1f" y="%.1f" width="2" height="14" fill="#5b6785"/><circle cx="%.1f" cy="%.1f" r="7" fill="#ffd27a" opacity=".18"/>'
                     '<circle cx="%.1f" cy="%.1f" r="2.5" fill="#ffe2a3"/>' % (cx - 1, cy - 14, cx, cy - 15, cx, cy - 15))
        continue
    h = 26 + 150 * math.log1p(n) / math.log1p(top)
    face, side, roof = rng.choice([('#3d7be0', '#2a57a6', '#6ea8ff'), ('#d9b53f', '#a3862a', '#f4d873'),
                                   ('#2fa58a', '#207561', '#58d3b4'), ('#8a63d2', '#634599', '#b293f0')])
    a, b, c = w + .12, w + .88, d + .88
    e = d + .12
    o.append('<g><title>%s: %d contribution%s</title>' % (date, n, '' if n == 1 else 's'))
    o.append(poly([pt(a, c), pt(b, c), pt(b, c, h), pt(a, c, h)], face))
    o.append(poly([pt(b, c), pt(b, e), pt(b, e, h), pt(b, c, h)], side))
    o.append(poly([pt(a, e, h), pt(b, e, h), pt(b, c, h), pt(a, c, h)], roof))
    for z in range(10, int(h) - 8, 13):
        for k in (.18, .5):
            for wall in (lambda s, t: pt(a + s * (b - a), c, t), lambda s, t: pt(b, c - s * (c - e), t)):
                if rng.random() < .55:
                    o.append(poly([wall(k, z), wall(k + .2, z), wall(k + .2, z + 6), wall(k, z + 6)], '#fff1b8',
                                  ' class="t" style="animation-delay:-%.1fs;animation-duration:%.1fs"' % (rng.random() * 9, 4 + rng.random() * 7)
                                  if rng.random() < .3 else ''))
    o.append('</g>')
    if date == last:
        crane = pt(w + .5, d + .5, h)

if crane is None:
    crane = pt(WEEKS - .5, (last.weekday() + 1) % 7 + .5)
x, y = crane
o.append('<g stroke="#ffb547" stroke-width="3" fill="none"><path d="M%.1f %.1fv-56M%.1f %.1fh-78l78 -16l22 16z"/>'
         '<path d="M%.1f %.1fv24" stroke-width="1.5"><animate attributeName="d" dur="5s" repeatCount="indefinite" values="M%.1f %.1fv14;M%.1f %.1fv40;M%.1f %.1fv14"/></path></g>'
         '<circle class="b" cx="%.1f" cy="%.1f" r="3.5" fill="#ff5a4f"/>'
         % (x, y, x, y - 56, x - 62, y - 56, x - 62, y - 56, x - 62, y - 56, x - 62, y - 56, x, y - 74))

# cars on the road in front of the city
for colour, delay, dur in (('#ff5a4f', 0, 14), ('#58d3b4', 6, 19), ('#f4d873', 11, 16)):
    p0, p1 = pt(0, 7.5), pt(WEEKS, 7.5)
    o.append('<g><path d="M-13 -9l10 -2l18 9v7l-10 2l-18 -9z" fill="%s"/><circle cx="14" cy="3" r="2.5" fill="#fff6d0"/>'
             '<animateMotion dur="%ds" begin="-%ds" repeatCount="indefinite" path="M%.0f %.0fL%.0f %.0f"/></g>'
             % (colour, dur, delay, p0[0], p0[1], p1[0], p1[1]))
# a pixel cat strolling along the bottom left
cat = ['X.X.......', 'XXX......X', 'XoX......X', 'XXXXXXXXX.', '.XXXXXXXX.', '.X.X..X.X.']
px = ''.join('<rect x="%d" y="%d" width="5" height="5" fill="%s"/>' % (i * 5, j * 5, '#111' if ch == 'o' else '#f0953f')
             for j, row in enumerate(cat) for i, ch in enumerate(row) if ch != '.')
o.append('<g transform="translate(0 646)"><g><g transform="scale(-1 1) translate(-50 0)">%s</g>'
         '<animateTransform attributeName="transform" type="translate" values="40 0;330 0" dur="18s" repeatCount="indefinite"/></g></g>' % px)

recent = [(k, v) for k, v in days.items() if k >= start.isoformat()]
o.append('<text x="820" y="80" font-size="34" font-weight="800" fill="#eef1f6" text-anchor="middle">Commit City</text>'
         '<text x="820" y="110" font-size="17" fill="#9fb0d0" text-anchor="middle">Every day I ship, a building goes up. Still under construction.</text>'
         '<text x="820" y="140" font-size="16" font-weight="600" fill="#6ea8ff" text-anchor="middle">%d contributions · %d buildings · last %d weeks</text>'
         % (sum(v for _, v in recent), sum(1 for _, v in recent if v), WEEKS))
o.append('</svg>')
open('assets/city.svg', 'w').write(''.join(o))
