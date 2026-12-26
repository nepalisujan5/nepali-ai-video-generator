"""Original Himalayan landscapes and caption layout. No asset downloads."""
import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, features

PALETTES = {
    "dawn": ("#314079", "#ff9471", "#ffe4a0", "#fff1bd", "#ad676f", "#754964", "#452f50", "#211e39"),
    "mist": ("#205271", "#87baba", "#ffdbab", "#fff1cc", "#548497", "#346077", "#183c52", "#0a2033"),
    "night": ("#070e2c", "#274773", "#ba7593", "#fbedcb", "#455781", "#273858", "#182744", "#09142a"),
}


class ShapedFont:
    """HarfBuzz + FreeType fallback for left-to-right Nepali on systems without RAQM."""
    def __init__(self, path, size):
        import freetype
        import uharfbuzz as hb
        self.hb = hb
        self.text = hb.Font(hb.Face(Path(path).read_bytes()))
        self.text.scale = (size*64, size*64)
        self.raster = freetype.Face(str(path))
        self.raster.set_pixel_sizes(0, size)
        self.size = size

    def glyphs(self, line):
        buf = self.hb.Buffer()
        buf.add_str(line)
        buf.guess_segment_properties()
        self.hb.shape(self.text, buf)
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def getlength(self, line):
        return sum(pos.x_advance for _, pos in self.glyphs(line))/64

    def draw(self, layer, line, cx, cy):
        from freetype import FT_LOAD_RENDER
        x = cx - self.getlength(line)/2
        y = cy + self.size*.32
        for info, pos in self.glyphs(line):
            self.raster.load_glyph(info.codepoint, FT_LOAD_RENDER)
            glyph = self.raster.glyph
            bitmap = glyph.bitmap
            if bitmap.width and bitmap.rows:
                mask = Image.frombytes("L", (bitmap.width, bitmap.rows), bytes(bitmap.buffer),
                                       "raw", "L", bitmap.pitch)
                px = round(x + pos.x_offset/64 + glyph.bitmap_left)
                py = round(y - pos.y_offset/64 - glyph.bitmap_top)
                layer.paste("#fffaf0", (px,py,px+bitmap.width,py+bitmap.rows), mask)
            x += pos.x_advance/64


def font(size):
    candidates = [
        os.getenv("NEPALI_FONT"), "NotoSansDevanagari-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc",
        "/System/Library/Fonts/Kohinoor.ttc",
        "/System/Library/Fonts/Supplemental/Devanagari MT.ttc",
        "C:/Windows/Fonts/NirmalaB.ttf",
    ]
    for path in filter(None, candidates):
        try:
            face = ImageFont.truetype(path, size)
            return face if features.check("raqm") else ShapedFont(face.path, size)
        except OSError:
            pass
    raise RuntimeError("Install Noto Sans Devanagari Bold or set NEPALI_FONT to its path.")


def landscape(size, theme, seed):
    w, h = size
    sky, mid, light, sun, far, back, front, dark = PALETTES[theme]
    rand = random.Random(37 + seed)
    im = ImageOps.colorize(Image.linear_gradient("L").resize(size), sky, light, mid,
                           whitepoint=167, midpoint=101)
    d = ImageDraw.Draw(im, "RGBA")
    if theme == "night":
        for _ in range(240):
            x, y = rand.randrange(w), rand.randrange(max(1, int(h * .42)))
            r = rand.random() * w / 1300
            d.ellipse((x-r, y-r, x+r, y+r), (245, 240, 218, rand.randint(65, 225)))
    x = int(w * (.69 if seed % 2 == 0 else .30))
    y = int(h * (.25 + .042 * (seed % 3)))
    radius = min(size) * .079
    for i in range(16, 0, -1):
        a = radius * (1 + i * .12)
        d.ellipse((x-a, y-a, x+a, y+a), (255, 195, 120, 5))
    d.ellipse((x-radius, y-radius, x+radius, y+radius), sun)
    for _ in range(28):
        xx, yy = rand.randrange(w), rand.uniform(.25, .48)*h
        d.ellipse((xx-.12*w, yy, xx+.12*w, yy+rand.uniform(.001, .008)*h), (255, 225, 204, 21))
    # Layered ridges with independent jagged outlines.
    for layer, ink in enumerate((far, back, front, dark)):
        pts = []
        phase = rand.random() * 6
        for k in range(451):
            u = k / 450
            yy = .43 + layer*.125 + .055*math.sin(9*u+phase)
            yy += .026*math.cos(u*22+phase) + .008*math.sin(87*u) + rand.uniform(-.005, .005)
            if layer >= 2:
                yy -= .24 * abs(u-.50)
            pts.append((u*w, yy*h))
        d.polygon([(0,h), *pts, (w,h)], ink)
        if layer == 0:
            for i, (px, py) in enumerate(pts):
                if py < .417*h:
                    depth = (.418*h - py) * rand.uniform(.2, .85)
                    d.polygon([(px,py), (px+w/105, py+h*.011), (px-depth*.47,py+depth)],
                              (255, 231, 210, 115 if theme != "night" else 60))
        if layer == 2:
            for _ in range(62):
                px, py = rand.choice(pts[30:-30])
                a = rand.uniform(.002, .0045)*min(size)
                py += rand.uniform(.01, .042)*h
                d.rectangle((px,py,px+a,py+a), "#ffd68d")
        if layer == 3:
            for px, py in pts[::2]:
                a = rand.uniform(.03, .24)*h * (abs(px/w-.5)*2)**2
                for n in range(4):
                    base = py - a*.14*n
                    width = a*(.14-.022*n)
                    d.polygon([(px-width,base), (px,base-.5*a), (px+width,base)], ink)
    return im


def wrap(text, face, width):
    lines = []
    for word in text.split():
        trial = f"{lines[-1]} {word}" if lines else word
        if lines and face.getlength(trial) > width:
            lines.append(word)
        else:
            lines[-1:] = [trial]
    return lines


def captions(size, text):
    w, h = size
    layer = Image.new("RGBA", size)
    d = ImageDraw.Draw(layer)
    # Line breaking uses shaped text widths, never code points inside a word.
    for pts in range(round(min(size)*.067), 11, -2):
        face = font(pts)
        lines = wrap(text, face, .84*w)
        if len(lines) <= (4 if h > w else 3) and max(map(face.getlength, lines)) <= .86*w:
            break
    else:
        raise ValueError("एउटा शब्द धेरै लामो छ। कृपया छोटो बनाउनुहोस्।")
    gap = int(pts*1.52)
    y = int(h*.865) - len(lines)*gap
    for j in range(max(0, y-int(h*.22)), h):
        alpha = min(210, max(0, round(165*(j-y+h*.22)/(h*.28))))
        d.line((0,j,w,j), fill=(5, 11, 25, alpha))
    d.rounded_rectangle((w*.472, y-pts*.45, w*.528, y-pts*.37), radius=3, fill="#ffd68a")
    for line in lines:
        if isinstance(face, ShapedFont):
            face.draw(layer, line, w/2, y+gap*.56)
        else:
            d.text((w/2,y+gap*.56), line, font=face, anchor="mm", fill="#fffaf0",
                   stroke_width=max(1, pts//45), stroke_fill="#142035")
        y += gap
    return layer
