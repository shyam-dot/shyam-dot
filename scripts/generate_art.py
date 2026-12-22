"""Generate the animated GitHub profile artwork. Requires Pillow.

Run with python scripts/generate_art.py from any directory.
"""
from pathlib import Path
from math import sin, cos, pi, sqrt
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
TAU = 2 * pi
FRAMES = 48
S = 2


def font(size, bold=False):
    names = (["C:/Windows/Fonts/segoeuib.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"])
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def background(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for x in range(w):
        d.line((x, 0, x, h), fill=mix((10, 18, 35), (13, 37, 49), x / w))
    for x in range(0, w, 32):
        d.line((x, 0, x, h), fill=(24, 40, 55))
    for y in range(0, h, 32):
        d.line((0, y, w, y), fill=(24, 40, 55))
    return im


class Art:
    def __init__(self, w, h):
        self.size = (w, h)
        self.im = Image.new("RGBA", (w * S, h * S))
        self.d = ImageDraw.Draw(self.im)

    def line(self, pts, color, width=1):
        self.d.line([(round(x * S), round(y * S)) for x, y in pts],
                    fill=color, width=max(1, round(width * S)), joint="curve")

    def dot(self, x, y, r, color):
        self.d.ellipse(((x-r)*S, (y-r)*S, (x+r)*S, (y+r)*S), fill=color)

    def poly(self, pts, color, outline=None):
        points = [(round(x*S), round(y*S)) for x, y in pts]
        self.d.polygon(points, fill=color, outline=outline, width=S)

    def finish(self, glow=False):
        im = self.im
        if glow:
            halo = im.filter(ImageFilter.GaussianBlur(5*S))
            im = Image.alpha_composite(halo, im)
        return im.resize(self.size, Image.Resampling.LANCZOS)


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(a):
    n = sqrt(sum(x*x for x in a))
    return tuple(x/n for x in a)


def knot(t):
    r = 1.65 + .56*cos(3*t)
    return (r*cos(2*t), r*sin(2*t), .56*sin(3*t))


def rotate(p, phase):
    x, y, z = p
    a, b, c = .36 + .22*sin(phase), phase, .22*cos(phase)
    y, z = y*cos(a)-z*sin(a), y*sin(a)+z*cos(a)
    x, z = x*cos(b)+z*sin(b), -x*sin(b)+z*cos(b)
    return (x*cos(c)-y*sin(c), x*sin(c)+y*cos(c), z)


def hero_mesh(phase):
    art = Art(490, 340)
    rings = []
    count, sides = 160, 16
    for i in range(count):
        t = TAU*i/count
        p = knot(t)
        tangent = unit(sub(knot(t+.001), knot(t-.001)))
        normal = unit(cross(tangent, (0, 0, 1)))
        binormal = cross(tangent, normal)
        ring = []
        for j in range(sides):
            v = TAU*j/sides
            q = tuple(p[k]+.18*(normal[k]*cos(v)+binormal[k]*sin(v)) for k in range(3))
            ring.append(rotate(q, phase))
        rings.append(ring)

    def project(p):
        x, y, z = p
        f = 7.5/(7.5+z)
        return (245 + 53*x*f, 170 + 53*y*f)

    # A quiet orbital guide gives the sculpture a sense of scale.
    orbit = [(245 + 187*cos(TAU*i/160), 170 + 125*sin(TAU*i/160)) for i in range(161)]
    art.line(orbit, (50, 91, 112, 180), .8)
    faces = []
    for i in range(count):
        center = rotate(knot(TAU*i/count), phase)
        for j in range(sides):
            a, b = rings[i][j], rings[(i+1)%count][j]
            c, d = rings[(i+1)%count][(j+1)%sides], rings[i][(j+1)%sides]
            normal = unit(sub(tuple((a[k]+d[k])/2 for k in range(3)), center))
            light = max(0, sum(normal[k]*(-.35, -.55, -.76)[k] for k in range(3)))
            faces.append((sum(p[2] for p in (a,b,c,d))/4, i, light, (a,b,c,d)))
    for depth, i, light, face in sorted(faces, key=lambda e: -e[0]):
        color = mix((65, 218, 174), (101, 145, 255), (sin(TAU*i/count + .7)+1)/2)
        shade = mix((13, 35, 57), color, .20 + .78*light)
        shade = mix(shade, (202, 245, 255), .48 * light**12)
        art.poly([project(p) for p in face], shade + (255,))
    for i in range(5):
        t = phase*2 + i*TAU/5
        x, y = 245 + 173*cos(t), 170 + 112*sin(t)
        art.dot(x, y, 3, (135, 241, 215, 255))
    return art.finish(True)


def make_hero(phase, bg):
    im = bg.copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((45, 37, 285, 69), 16, fill=(20, 53, 57), outline=(56, 116, 106))
    d.ellipse((59, 48, 69, 58), fill=(91, 231, 177))
    d.text((79, 43), "ENGINEERING PORTFOLIO", font=font(14, True), fill=(133, 239, 202))
    d.text((42, 82), "Shyam R S", font=font(76, True), fill=(244, 248, 255))
    d.text((47, 184), "Building tools for real problems.", font=font(25), fill=(187, 206, 225))
    d.line((47, 246, 560, 246), fill=(50, 72, 88), width=1)
    d.text((47, 262), "CSE ’28     /     CHENNAI     /     SOFTWARE DEVELOPMENT",
           font=font(14, True), fill=(120, 162, 187))
    im.alpha_composite(hero_mesh(phase), (610, 0))
    return im.convert("RGB")


def iso(x, y, z=0):
    return (165 + (x-y)*62, 96 + (x+y)*25 - z*45)


def map_art(phase):
    a = Art(330, 180)
    for i in range(-4, 5):
        t = i/4
        a.line([iso(t,-1), iso(t,1)], (47, 90, 104, 255))
        a.line([iso(-1,t), iso(1,t)], (47, 90, 104, 255))
    route = [(-.85,.5),(-.4,.1),(-.1,.22),(.25,-.35),(.8,-.5)]
    points = [iso(x,y,.05) for x,y in route]
    a.line(points, (83, 225, 182, 255), 3)
    u = min(3.99999, (1-cos(phase))*2)
    n, f = int(u), u-int(u)
    x, y = (route[n][k]*(1-f)+route[n+1][k]*f for k in (0,1))
    px, py = iso(x,y,.12)
    a.dot(px, py, 5, (225, 255, 243, 255))
    for x,y in (route[0], route[-1]):
        px, py = iso(x,y)
        a.line([(px,py),(px,py-19)], (108, 197, 255, 255), 2)
        a.dot(px,py-21,5+sin(phase)*.7,(108, 197, 255, 255))
    return a.finish(True)


def dna_art(phase):
    a = Art(330, 180)
    strands = [[], []]
    for i in range(25):
        t = i*.32 + phase
        y = 12 + i*6.2
        for s in (0,1):
            v = t+s*pi
            strands[s].append((165+49*sin(v), y+8*cos(v), cos(v)))
    for i in range(0, 25, 2):
        a.line([strands[0][i][:2], strands[1][i][:2]], (81, 111, 154, 255), 2)
    for s, color in enumerate(((94, 225, 180, 255), (108, 158, 255, 255))):
        a.line([p[:2] for p in strands[s]], color, 2.5)
        for x,y,z in strands[s][::2]:
            a.dot(x,y,3.2+z*.9,color)
    return a.finish(True)


def bars_art(phase):
    a = Art(330, 180)
    for i in range(-3,4):
        a.line([iso(i/3,-1),iso(i/3,1)], (47,90,104,255))
        a.line([iso(-1,i/3),iso(1,i/3)], (47,90,104,255))
    for i in range(5):
        x, y = -.82+i*.38, .40-i*.18
        h = .45 + i*.19 + .12*sin(phase-i*.65)
        p = lambda dx,dy,z: iso(x+dx,y+dy,z)
        top = [p(0,0,h),p(.24,0,h),p(.24,.24,h),p(0,.24,h)]
        a.poly([p(0,0,0),p(.24,0,0),p(.24,0,h),p(0,0,h)], (46,121,156,255))
        a.poly([p(.24,0,0),p(.24,.24,0),p(.24,.24,h),p(.24,0,h)], (44,90,142,255))
        a.poly(top, (91,218,181,255), (148,242,213,255))
    return a.finish(True)


def make_showcase(phase, bg):
    im = bg.copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    scenes = [("01 / SMARTMEETPOINT", "Geospatial routing", map_art),
              ("02 / CREDITDNA", "Explainable finance", dna_art),
              ("03 / CLOUDTRIM", "Cloud cost insights", bars_art)]
    for i, (title, subtitle, scene) in enumerate(scenes):
        x = 12+i*362
        d.rounded_rectangle((x, 10, x+350, 274), 15, fill=(15, 29, 45), outline=(40, 72, 85), width=1)
        im.alpha_composite(scene(phase), (x+10, 20))
        d.text((x+18, 207), title, font=font(17, True), fill=(116, 234, 193))
        d.text((x+18, 233), subtitle, font=font(19), fill=(206, 220, 237))
    return im.convert("RGB")


def make_terminal(phase, bg):
    im = bg.copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 10, 888, 200), 14, fill=(14, 28, 44), outline=(44, 76, 89))
    for i, color in enumerate(((255, 108, 108), (244, 192, 91), (92, 220, 170))):
        d.ellipse((29+i*17, 25, 38+i*17, 34), fill=color)
    try:
        mono = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 18)
    except OSError:
        mono = ImageFont.load_default(size=18)
    d.text((95, 20), "current-focus.json", font=mono, fill=(143, 169, 191))
    d.line((28, 48, 870, 48), fill=(43, 67, 83))
    lines = ['{', '  "learning": ["Java", "Data structures"],',
             '  "open_to": "Software development internships"', '}']
    remaining = int(min(1, phase/TAU/.72) * sum(len(line)+1 for line in lines))
    for i, line in enumerate(lines):
        part = line[:max(0, remaining)]
        if part:
            d.text((35, 57+i*31), part, font=mono, fill=(120, 231, 193) if i in (1,2) else (202, 219, 235))
        remaining -= len(line)+1

    a = Art(165, 140)
    verts = [(x,y,z) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
    verts = [rotate(v, phase) for v in verts]
    faces = [(0,1,3,2), (4,6,7,5), (0,4,5,1), (2,3,7,6), (0,2,6,4), (1,5,7,3)]
    colors = [(45,104,140), (74,158,180), (54,134,160), (62,116,183), (54,143,154), (83,196,170)]
    def proj(v):
        x,y,z = v
        f = 5/(5+z)
        return (82+34*x*f, 70+34*y*f)
    for face, color in sorted(zip(faces, colors), key=lambda fc: -sum(verts[i][2] for i in fc[0])):
        a.poly([proj(verts[i]) for i in face], color+(255,), (119, 222, 203, 255))
    im.alpha_composite(a.finish(True), (710, 53))
    return im.convert("RGB")


def save_gif(frames, path, duration):
    w,h = frames[0].size
    sample = Image.new("RGB", (w,h*3))
    for j,i in enumerate((0, len(frames)//3, 2*len(frames)//3)):
        sample.paste(frames[i], (0,j*h))
    palette = sample.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=duration,
                    loop=0, optimize=True, disposal=1)


if __name__ == "__main__":
    hero_bg = background(1100, 340)
    hero = [make_hero(TAU*i/FRAMES, hero_bg) for i in range(FRAMES)]
    hero[0].save(OUT/"hero-still.png", optimize=True)
    save_gif(hero, OUT/"hero-3d.gif", 80)
    card_bg = background(1100, 284)
    save_gif([make_showcase(TAU*i/FRAMES, card_bg) for i in range(FRAMES)], OUT/"showcase-3d.gif", 80)
    terminal_bg = background(900, 210)
    save_gif([make_terminal(TAU*i/FRAMES, terminal_bg) for i in range(FRAMES)], OUT/"focus-terminal.gif", 80)
