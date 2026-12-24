"""Builds every animated SVG in assets/. Run: python scripts/build.py"""
from math import sin, cos, pi, sqrt
BG, LINE, INK, MUTE = "#0a0f1e", "#1e2a47", "#f4f7ff", "#93a1c0"
BLUE, MINT, AMBER, ROSE = "#5b8cff", "#3ee6b0", "#ffb648", "#ff5d73"
FONT = "font-family=\"Segoe UI,Helvetica,Arial,sans-serif\""

def anim(attr, vals, dur):
    return f'<animate attributeName="{attr}" values="{";".join(vals)}" dur="{dur}s" repeatCount="indefinite"/>'

def text(x, y, s, size, fill=INK, weight=400):
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>'

def save(name, w, h, body, label):
    open(f"assets/{name}.svg", "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{BG}" stroke="{LINE}" stroke-width="2"/>{body}</svg>')

def moving_dot(frames, fill, dur):
    """frames: list of (x, y, r, opacity)"""
    frames = frames + frames[:1]
    x, y, r, o = frames[0]
    out = f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" opacity="{o:.2f}" fill="{fill}">'
    for i, attr in enumerate(("cx", "cy", "r", "opacity")):
        fmt = "{:.0f}" if i < 2 else "{:.2f}"
        out += anim(attr, [fmt.format(f[i]) for f in frames], dur)
    return out + "</circle>"

def project(p, spin, cx, cy, R, tilt=.42):
    x, y, z = p
    x, z = x*cos(spin)+z*sin(spin), -x*sin(spin)+z*cos(spin)
    y, z = y*cos(tilt)-z*sin(tilt), y*sin(tilt)+z*cos(tilt)
    s = 3.4/(3.4-z)
    return cx+x*R*s, cy+y*R*s, z

def hero():
    N, F, dots = 230, 48, []
    for i in range(N):
        y = 1-2*(i+.5)/N; q = sqrt(1-y*y); a = i*2.39996
        fr = []
        for f in range(F):
            X, Y, z = project((q*cos(a), y, q*sin(a)), 2*pi*f/F, 930, 210, 140)
            fr.append((X, Y, 1.3+1.2*(z+1), .12+.44*(z+1)))
        col = ROSE if i == 120 else MINT if i % 37 == 0 else BLUE
        dots.append(moving_dot(fr, col, 24))
    rings = ""
    for k, (rx, ry, rot, col, dur) in enumerate(((205, 58, -18, MINT, 7), (190, 76, 34, AMBER, 11))):
        d = f"M{930-rx} 210a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0"
        rings += (f'<g transform="rotate({rot} 930 210)"><path d="{d}" fill="none" stroke="{col}" stroke-opacity=".28"/>'
                  f'<circle r="5" fill="{col}"><animateMotion path="{d}" dur="{dur}s" repeatCount="indefinite"/></circle></g>')
    body = (text(64, 176, "Shyam R S", 88, weight=700) + text(68, 232, "I build web apps that help people decide.", 28, MUTE)
            + f'<rect x="68" y="266" height="4" rx="2" width="420" fill="{BLUE}"><animate attributeName="width" from="0" to="420" dur="1.4s" fill="freeze"/></rect>'
            + text(68, 312, "Computer Science student in Chennai, class of 2028", 20, MUTE) + rings + "".join(dots))
    save("hero", 1200, 420, body, "Shyam R S. I build web apps that help people decide.")

def iso(x, y, w, h, col, extra=""):
    """isometric block standing on (x, y)"""
    d = w*.5
    return (f'<g>{extra}<path d="M{x-w} {y-h}L{x} {y-h+d}V{y+d}L{x-w} {y}Z" fill="{col}" opacity=".55"/>'
            f'<path d="M{x+w} {y-h}L{x} {y-h+d}V{y+d}L{x+w} {y}Z" fill="{col}" opacity=".8"/>'
            f'<path d="M{x} {y-h-d}L{x+w} {y-h}L{x} {y-h+d}L{x-w} {y-h}Z" fill="{col}"/></g>')

def bob(dy, dur, delay=0):
    return f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {dy};0 0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'

def card(name, title, l1, l2, tech, art):
    body = art + text(32, 278, title, 32, weight=700) + text(32, 314, l1, 19, MUTE) + text(32, 340, l2, 19, MUTE) + text(32, 378, tech, 17, MINT, 600)
    save(name, 580, 400, body, f"{title}. {l1} {l2}")

def cards():
    # meeting point: routes into one pin
    art = ""
    for x, y, h, p in ((130,190,46,"M130 190L290 150"), (450,190,70,"M450 190L290 150"), (290,70,34,"M290 70L290 150")):
        art += (f'<path d="{p}" stroke="{LINE}" stroke-width="3"/>' + iso(x, y, 34, h, BLUE)
                + f'<circle r="5" fill="{MINT}"><animateMotion path="{p}" dur="2.6s" repeatCount="indefinite"/></circle>')
    art += f'<g>{bob(-14,2)}<path d="M290 156C262 122 262 92 290 92S318 122 290 156Z" fill="{ROSE}"/><circle cx="290" cy="112" r="9" fill="{BG}"/></g>'
    card("meet", "SmartMeetPoint", "Picks a fair place for a group to meet", "by comparing real travel times.", "React, MapLibre, Geoapify", art)
    # rotating double helix
    F, strands = 24, ""
    for i in range(17):
        a, x, ends = i*.55, 90+i*25, []
        for off in (0, pi):
            fr = [(x, 120+70*sin(a+off+2*pi*f/F), 6+3*cos(a+off+2*pi*f/F), .65+.35*cos(a+off+2*pi*f/F)) for f in range(F)]
            ends.append(moving_dot(fr, MINT if off == 0 else BLUE, 5))
        ys = [f"{120+70*sin(a+2*pi*f/F):.0f}" for f in range(F+1)]
        y2 = [f"{120-70*sin(a+2*pi*f/F):.0f}" for f in range(F+1)]
        strands += f'<line x1="{x}" x2="{x}" y1="{ys[0]}" y2="{y2[0]}" stroke="{LINE}" stroke-width="3">{anim("y1",ys,5)}{anim("y2",y2,5)}</line>' + "".join(ends)
    card("credit", "CreditDNA", "Explains a small business’s credit score", "in terms its owner can check.", "React, FastAPI, Firebase, machine learning", strands)
    # shrinking cost towers
    art = ""
    for i, h in enumerate((130, 108, 88, 66, 46)):
        x, y = 140+i*76, 150+i*8
        art += iso(x, y, 30, h, MINT if i == 4 else BLUE, bob(-10, 3, i*.3))
    card("cloud", "CloudTrim", "Finds cloud cost savings and explains", "them with a local language model.", "TypeScript, React, Python", art)
    # transaction tiles, one flagged
    art = ""
    for r in range(3):
        for c in range(4):
            x, y = 290+(c-r)*52-26, 68+(c+r)*26
            bad = (r, c) == (1, 2)
            art += iso(x, y, 40, 34 if bad else 10, ROSE if bad else BLUE, bob(-16 if bad else -4, 2.4 if bad else 4, (r+c)*.2))
    card("fraud", "Fraud detection", "Compares three models that flag", "suspicious card transactions.", "Python, React", art)

def stack():
    body = text(48, 62, "What I work with", 30, weight=700)
    groups = (("Languages", "Java, Python, JavaScript, TypeScript, C", BLUE), ("Web", "React, Node.js, Express, FastAPI", MINT),
              ("Data", "MySQL, MongoDB, Firebase", AMBER), ("Tools", "Git, GitHub, Vercel, MapLibre", ROSE))
    for i, (g, items, col) in enumerate(groups):
        y = 122+i*76
        body += iso(82, y, 26, 24, col, bob(-9, 3, i*.4)) + text(140, y+8, g, 22, col, 700) + text(310, y+8, items, 24)
    save("stack", 1200, 400, body, "Skills: " + "; ".join(f"{g}: {i}" for g, i, _ in groups))

hero(); cards(); stack()
