"""Draws log.svg: 26 weeks of contributions as a 3D star field. Runs in GitHub Actions."""
import json, os, sys, datetime, urllib.request

def fetch(user, token):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql',
        data=json.dumps({'query': q, 'variables': {'u': user}}).encode(),
        headers={'Authorization': 'bearer ' + token})
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)['data']['user']['contributionsCollection']['contributionCalendar']
    return cal['totalContributions'], [[d['contributionCount'] for d in w['contributionDays']] for w in cal['weeks']]

def streaks(days):
    best = run = 0
    for c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    tail = days[:-1] if days and not days[-1] else days  # today may still be empty
    cur = 0
    for c in reversed(tail):
        if not c: break
        cur += 1
    return cur, best

def draw(total, weeks, note=''):
    cur, best = streaks([c for w in weeks for c in w])
    recent = weeks[-26:]
    top = max([c for w in recent for c in w] + [1])
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="900" height="395" viewBox="0 0 900 395" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
         '<defs><radialGradient id="bg" cx=".5" cy=".6" r=".7"><stop offset="0" stop-color="#1b1650"/><stop offset="1" stop-color="#05060f"/></radialGradient></defs>'
         '<rect width="900" height="395" rx="14" fill="url(#bg)" stroke="#2b3160"/>'
         '<text x="36" y="46" font-size="12.5" letter-spacing="3" fill="#9aa6ff">FLIGHT LOG: LAST 26 WEEKS</text>')
    for i, (v, label) in enumerate([(total, 'contributions in the last year'), (cur, 'day current streak'), (best, 'day longest streak')]):
        x = 36 + i * 200
        s += f'<text x="{x}" y="92" font-size="34" font-weight="700" fill="#fff">{v if not note else "-"}</text><text x="{x}" y="114" font-size="13" fill="#aeb8d8">{label}</text>'
    cells = sorted(((w, d, c) for w, wk in enumerate(recent) for d, c in enumerate(wk)), key=lambda z: (z[1], z[0]))
    for w, d, c in cells:
        x = 70 + w * 27 + d * 13
        y = 205 + d * 22
        h = 4 + (c / top) ** .5 * 52 if c else 3
        col = ('#232a55', '#3a47a8', '#2a3380') if not c else ('#ffd27a', '#b8862f', '#e0a94a') if c > top * .6 else ('#b98cff', '#6b49b0', '#9068d8') if c > top * .25 else ('#5aa9ff', '#2f64a8', '#4688d4')
        face = (f'<polygon points="{x},{y-h} {x+10},{y-6-h} {x+28},{y-h} {x+18},{y+6-h}" fill="{col[0]}"/>'
                f'<polygon points="{x},{y-h} {x+18},{y+6-h} {x+18},{y+6} {x},{y}" fill="{col[1]}"/>'
                f'<polygon points="{x+18},{y+6-h} {x+28},{y-h} {x+28},{y} {x+18},{y+6}" fill="{col[2]}"/>')
        delay = (w + d) * .09
        s += f'<g>{face}<animate attributeName="opacity" values="1;.55;1" dur="4s" begin="-{delay:.2f}s" repeatCount="indefinite"/></g>'
        if c > top * .6:
            s += f'<circle cx="{x+14}" cy="{y-h-8:.0f}" r="2.5" fill="#fff"><animate attributeName="r" values="1;4;1" dur="2s" begin="-{delay:.2f}s" repeatCount="indefinite"/></circle>'
    if note:
        s += f'<text x="864" y="46" font-size="13" fill="#ffd27a" text-anchor="end">{note}</text>'
    return s + '</svg>'

if __name__ == '__main__':
    total, weeks = fetch(os.environ['GH_USER'], os.environ['GH_TOKEN'])
    open('log.svg', 'w').write(draw(total, weeks))
