"""The drawings. Every scene is one small SVG that moves with CSS and needs nothing else.

Rules for this file:
- What stands there without any animation is a finished picture: that is what people see who turned motion off.
  So every keyframe only says where a thing goes in between, and it always comes back.
- One loop for the whole scene, so everybody in it knows what the others are doing.
- Slow and small. An empty screen is a supporting role. After a minute and a half it comes to rest; only `loading` goes on.
"""
import re

LOOP = 9    # seconds
REST = 90   # after this everybody sits still: nobody watches an empty page that long, and it saves the battery
W, H, GROUND = 240, 136, 122


def n(v):
    v = round(v, 1)
    return str(int(v)) if v == int(v) else str(v)
def pt(*v): return ' '.join(n(x) for x in v)


def path(d, fill='none', **more): return f'<path d="{d}" fill="{fill}"{attrs(more)}/>'
def rect(x, y, w, h, r, fill, **more): return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="{fill}"{attrs(more)}/>'
def oval(x, y, rx, ry, fill, **more): return (f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rx)}"' if rx == ry else f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}"') + f' fill="{fill}"{attrs(more)}/>'
def line(d, colour, width, **more): return path(d, 'none', stroke=colour, stroke_width=n(width), **more)
def attrs(more): return ''.join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in more.items() if v is not None)
def group(inside, at=None, turn=0, scale=1, cls=None, **more):
    t = ' '.join(filter(None, [f'translate({pt(*at)})' if at else '', f'rotate({n(turn)})' if turn else '', f'scale({scale:g})' if scale != 1 else '']))
    return f'<g{attrs(dict(class_=cls, transform=t or None, **more))}>{inside}</g>'


class Stage:
    """One scene while it is being drawn: its colours, the shape of the little one, and what moves."""

    def __init__(self, name, colours, radius=10, prop='box'):
        self.name, self.c, self.prop, self.css = name, colours, prop, []
        self.late_css = []
        self.radius = max(0, min(24, radius))
        self.w = 56 if radius <= 5 else 62 if radius <= 13 else 68          # a crisp app gets a slim one, a round app a chubby one
        self.h = 68 if radius <= 5 else 66 if radius <= 13 else 62
        self.r = 5 + self.radius * .75
        self.card = 2 + self.radius * .5                                    # corners of signs, cards, boxes
        self.moves = 0

    def move(self, steps, origin=None, seconds=LOOP, ease='ease-in-out', prop='transform'):
        """A class name for something that moves. steps: {'20 40': 'rotate(3deg)'}; whatever is not said is at rest."""
        self.moves += 1
        name = f'bl-{self.name}-{self.moves}'
        frames = ''.join(f'{",".join(p + "%" for p in at.split())}{{{prop}:{to}}}' for at, to in steps.items())
        times = 'infinite' if self.name == 'loading' else f'{round(REST / seconds)}{" forwards" if prop == "opacity" else ""}'
        self.css.append(f'@keyframes {name}{{{frames}}}.{name}{{animation:{name} {seconds:g}s {ease} {times}{";transform-origin:" + " ".join(n(o) + "px" for o in origin) if origin else ""}}}')
        return name

    def late(self, seconds):
        """A second class name: the same move, but this one is already some seconds further."""
        name = f'bl-{self.name}-late{n(seconds).replace(".", "-")}'
        rule = f'.{name}{{animation-delay:-{seconds:g}s}}'
        if rule not in self.late_css: self.late_css.append(rule)
        return ' ' + name

    # ------------------------------------------------ the little one

    def ear(self, up=1, cls=None, fold=21):
        """The corner of the page. 1: it stands up. -1: it is folded over, like the corner of a book."""
        h, e = fold * .707, fold * .92
        d = f'M{pt(-h, .6)}Q{pt(-h * .42, -e * .62)} {pt(-2.6, -e + 2)}Q{pt(0, -e - 1.4)} {pt(2.6, -e + 2)}Q{pt(h * .42, -e * .62)} {pt(h, .6)}Z'
        flap = path(d, self.c['shade'], class_=cls, transform=None if up == 1 else f'scale(1 {up:g})')
        return group(flap, at=(self.w / 2 - fold / 2, -self.h + fold / 2), turn=45)

    def body(self, fold=21):
        """A blank page with one corner missing: the corner is the ear."""
        w, h, r = self.w / 2, self.h, self.r
        return path(f'M{pt(-w + r, -h)}H{n(w - fold - 1)}Q{pt(w - fold + 1, -h)} {pt(w - fold + 2.4, -h + 1.4)}L{pt(w - 1.4, -h + fold - 2.4)}Q{pt(w, -h + fold - 1)} {pt(w, -h + fold + 1)}V{n(-r)}Q{pt(w, 0)} {pt(w - r, 0)}H{n(-w + r)}Q{pt(-w, 0)} {pt(-w, -r)}V{n(-h + r)}Q{pt(-w, -h)} {pt(-w + r, -h)}Z', self.c['body'])

    def eye(self, x, y, big=1, cls=None):
        return group(oval(0, 0, 3.7 * big, 4.8 * big, self.c['ink']) + oval(1.2 * big, -1.8 * big, 1.3 * big, 1.3 * big, '#FFF'), at=(x, y)) if not cls else group(group(oval(0, 0, 3.7 * big, 4.8 * big, self.c['ink']) + oval(1.2 * big, -1.8 * big, 1.3 * big, 1.3 * big, '#FFF'), cls=cls), at=(x, y))

    def face(self, mouth='smile', eyes='open', at=(-2, -31), left=True, right=True):
        x, y = at
        blink = self.move({'0 7 9.5 58 60.5 100': 'scaleY(1)', '8.2 59.2': 'scaleY(.08)'}, ease='linear') if eyes == 'open' else None
        out = ''.join(oval(x + s * 17, y + 7.5, 4.6, 3, self.c['blush'], opacity='.6') for s in (-1, 1))
        for s, on in ((-1, left), (1, right)):
            if not on: continue
            if eyes == 'open': out += self.eye(x + s * 10.5, y, cls=blink)
            elif eyes == 'shut': out += line(f'M{pt(x + s * 10.5 - 4, y - .5)}q4 4.6 8 0', self.c['ink'], 2.4, stroke_linecap='round')
            elif eyes == 'glad': out += line(f'M{pt(x + s * 10.5 - 4, y + 1.5)}q4 -5.4 8 0', self.c['ink'], 2.4, stroke_linecap='round')
        shape = dict(smile='q3.4 3.8 6.8 0', small='q2.2 2.4 4.4 0', sad='q3 -3.2 6 0', flat='h5', oh=None)[mouth]
        if mouth == 'oh': out += oval(x, y + 8.4, 2.2, 2.7, self.c['ink'])
        else:
            wide = dict(smile=6.8, small=4.4, sad=6, flat=5)[mouth]
            out += line(f'M{pt(x - wide / 2, y + (8.6 if mouth == "sad" else 6.4))}{shape}', self.c['ink'], 2.2, stroke_linecap='round')
        return out

    def limb(self, d, colour='shade', wide=6.4, cls=None): return line(d, self.c[colour], wide, stroke_linecap='round', stroke_linejoin='round', class_=cls)
    def legs(self, long=10): return ''.join(self.limb(f'M{pt(s * self.w * .2, -3)}v{n(long)}', wide=7.4) for s in (-1, 1))

    # ------------------------------------------------ the world around it

    def shadow(self, x, y, rx, ry=None, cls=None): return oval(x, y, rx, ry or rx * .13, '#7D7D87', opacity='.2', class_=cls)

    def thing(self): return PROPS[self.prop](self)
    def tall(self): return TALL.get(self.prop, 44)


# ---------------------------------------------------------------- things to hold: feet at 0,0, about 50 wide and 46 high

def soft_line(d, colour, width): return line(d, colour, width, stroke_linecap='round', stroke_linejoin='round')
def solid(d, colour, width=1.5): return path(d, colour, stroke=colour, stroke_width=n(width), stroke_linejoin='round')


def box(s):
    c = s.c
    return (path('M-23 -27L-17 -35H17L23 -27Z', c['dark']) + solid('M-23 -27L-31 -35.5L-18 -38.5L-14 -35Z', c['soft']) + solid('M23 -27L31 -35.5L18 -38.5L14 -35Z', c['soft'])
            + path('M-23 -27H23V-5Q23 0 18 0H-18Q-23 0 -23 -5Z', c['mid']) + rect(-5, -27, 10, 13, 1.5, c['accent']))


def pan(s):
    c = s.c
    return (soft_line('M18 -14L41 -21', c['dark'], 5.6) + path('M-25 -17Q-24 0 -12 0H9Q21 0 22 -17Z', c['mid'])
            + oval(-1.5, -17, 23.5, 6.4, c['soft']) + oval(-1.5, -16.4, 19, 4.4, c['dark']) + soft_line('M-13 -15.4q5 -2.6 11 -2.6', c['mid'], 1.8))


def cup(s):
    c = s.c
    return (oval(14, -17, 8, 8, 'none', stroke=c['accent'], stroke_width=4.6) + path('M-20 -31H14V-12Q14 0 2 0H-8Q-20 0 -20 -12Z', c['accent'])
            + oval(-3, -31, 17, 4.6, c['soft']) + oval(-3, -30.6, 13.4, 3, c['dark']))


def checklist(s):
    c = s.c
    rows = ''.join(rect(-11, y, 6.4, 6.4, 2, 'none', stroke=c['accent'], stroke_width=1.8) + soft_line(f'M0 {n(y + 3.2)}H10', c['mid'], 2.6) for y in (-34.5, -23.5, -12.5))
    return rect(-19, -45, 38, 45, 5, c['mid']) + rect(-15.5, -41, 31, 37, 2.5, c['paper']) + rect(-8, -48, 16, 7.5, 3, c['dark']) + rows


def plant(s):
    c = s.c
    leaf = lambda d: path(d, c['accent'])
    return (soft_line('M0 -20Q1 -32 0 -40', c['deep'], 2.6) + leaf('M0 -26Q-2 -39 -19 -38Q-18 -25 0 -26Z') + leaf('M0 -30Q1 -45 18 -46Q19 -31 0 -30Z')
            + path('M-14 -18H14L11 -3Q10.4 0 7.5 0H-7.5Q-10.4 0 -11 -3Z', c['mid']) + rect(-17, -22, 34, 7, 2.6, c['soft']))


def book(s):
    c = s.c
    lines = ''.join(soft_line(f'M{x} {n(y)}h{w}', c['mid'], 2.2) for x, y, w in ((-19, -27, 12), (-19, -20.5, 12), (-19, -14, 7), (7, -27, 12), (7, -20.5, 12)))
    return (path('M-27 -33Q-27 -36 -24 -36H24Q27 -36 27 -33V-3Q27 0 24 0H-24Q-27 0 -27 -3Z', c['accent'])
            + path('M0 -34Q-9 -41 -24 -38V-5Q-9 -8 0 -2Z', c['paper']) + path('M0 -34Q9 -41 24 -38V-5Q9 -8 0 -2Z', c['soft']) + lines)


def pencil(s):
    c = s.c
    return group(path('M-6.5 -14L0 0L6.5 -14Z', c['paper']) + path('M-2.4 -5L0 0L2.4 -5Z', c['dark']) + rect(-6.5, -40, 13, 26.4, 0, c['accent']) + rect(-2.2, -40, 4.4, 26.4, 0, c['deep'], opacity='.45')
                 + rect(-6.5, -44.5, 13, 5.4, 0, c['soft']) + path('M-6.5 -44V-47Q-6.5 -51 -2.5 -51H2.5Q6.5 -51 6.5 -47V-44Z', c['blush']), at=(-8, 0), turn=18)


def camera(s):
    c = s.c
    return (path('M-10 -32L-7 -38Q-6.4 -39 -5 -39H5Q6.4 -39 7 -38L10 -32Z', c['dark']) + rect(14, -36, 7, 5, 1.5, c['accent']) + rect(-25, -33, 50, 33, 7, c['mid']) + rect(-25, -24, 50, 9, 0, c['soft'])
            + oval(0, -16.5, 12.5, 12.5, c['dark']) + oval(0, -16.5, 8, 8, c['accent']) + oval(-2.6, -19, 2.6, 2.6, '#FFF', opacity='.85'))


def headphones(s):
    c = s.c
    return (line('M-19 -14V-22A19 19 0 0 1 19 -22V-14', c['dark'], 5) + ''.join(rect(k * 19 - 6.5, -22, 13, 22, 6, c['accent']) + rect(k * 13.5 - 2.2, -19, 4.4, 16, 2.2, c['deep']) for k in (-1, 1)))


def bag(s):
    c = s.c
    return (soft_line('M-8 -30V-36Q-8 -44 0 -44Q8 -44 8 -36V-30', c['dark'], 3.4) + path('M-19 -34H19L22 -4Q22.3 0 18.4 0H-18.4Q-22.3 0 -22 -4Z', c['accent'])
            + soft_line('M-8 -27V-33M8 -27V-33', c['dark'], 3.4) + soft_line('M-6 -15q6 5.5 12 0', c['paper'], 2.6))


def envelope(s):
    c = s.c
    return (rect(-25, -34, 50, 34, 5, c['soft']) + soft_line('M-22 -4L-6 -17M22 -4L6 -17', c['mid'], 2.4) + path('M-24 -31Q-23 -34 -20 -34H20Q23 -34 24 -31L4 -13.5Q0 -10.5 -4 -13.5Z', c['mid']) + oval(0, -18, 5, 5, c['accent']))


def suitcase(s):
    c = s.c
    return (soft_line('M-8 -34V-41Q-8 -43 -6 -43H6Q8 -43 8 -41V-34', c['dark'], 3.6) + oval(-14, -2, 3.4, 3.4, c['dark']) + oval(14, -2, 3.4, 3.4, c['dark']) + rect(-24, -35, 48, 33, 7, c['accent'])
            + ''.join(rect(x, -35, 6, 33, 0, c['deep'], opacity='.55') for x in (-17, 11)) + rect(-5, -23, 10, 7, 2, c['paper']))


def bubble(s):
    c = s.c
    return (path('M-14 -44H14Q26 -44 26 -32V-24Q26 -12 14 -12H-4L-13 -2Q-15 0 -15 -3V-12Q-26 -13 -26 -24V-32Q-26 -44 -14 -44Z', c['soft']) + ''.join(oval(x, -28, 3.4, 3.4, k) for x, k in ((-11, c['accent']), (0, c['mid']), (11, c['mid']))))


def folder(s):
    c = s.c
    return (path('M-24 -34Q-24 -38 -20 -38H-9L-4 -33H19Q23 -33 23 -29V-4H-24Z', c['deep']) + rect(-19, -31, 37, 18, 2, c['paper']) + path('M-26 -23Q-26.4 -26 -23 -26H24Q27.4 -26 27 -23L24.6 -3Q24.2 0 21 0H-20Q-23.2 0 -23.6 -3Z', c['accent']))


def coin(s):
    c = s.c
    pile = ''.join(rect(-24 + x, y, 30, 7.6, 3.6, k) for x, y, k in ((0, -7.6, c['mid']), (2, -15.2, c['soft']), (-1, -22.8, c['mid'])))
    return pile + oval(12, -15, 15, 15, c['accent']) + oval(12, -15, 10.4, 10.4, 'none', stroke=c['paper'], stroke_width=2) + soft_line('M12 -20V-10', c['paper'], 2.8)


def dumbbell(s):
    c = s.c
    return rect(-14, -16.5, 28, 7, 2, c['dark']) + ''.join(rect(k * 25 - 3.5, -20, 7, 14, 3, c['mid']) + rect(k * 17 - 5, -26, 10, 26, 4, c['accent']) for k in (-1, 1))


def calendar(s):
    c = s.c
    days = ''.join(rect(-17.5 + 9.6 * i, -24 + 8.6 * j, 6, 5.4, 1.6, c['accent'] if (i, j) == (2, 1) else c['mid']) for j in range(3) for i in range(4) if (i, j) not in ((0, 0), (3, 2)))
    return rect(-23, -41, 46, 41, 6, c['paper']) + path('M-23 -29V-35Q-23 -41 -17 -41H17Q23 -41 23 -35V-29Z', c['accent']) + soft_line('M-11 -45V-37M11 -45V-37', c['dark'], 3.6) + days


def terminal(s):
    c = s.c
    return (rect(-27, -40, 54, 40, 6, c['ink'], stroke=c['mid'], stroke_width=1.6) + ''.join(oval(x, -33.5, 1.9, 1.9, c['mid']) for x in (-20.5, -14.5, -8.5)) + soft_line('M-18 -23L-12 -17.5L-18 -12', c['accent'], 3) + soft_line('M-6 -11.5H4', c['soft'], 3))


def heart(s):
    c = s.c
    return path('M0 -1Q-26 -17 -23 -31Q-20 -43 -9 -42Q-2 -41 0 -34Q2 -41 9 -42Q20 -43 23 -31Q26 -17 0 -1Z', c['accent']) + soft_line('M-13 -24H-7L-3 -31L3 -17L6.5 -24H13', c['paper'], 2.8)


def gamepad(s):
    c = s.c
    return (path('M-15 -30H15Q24 -30 26 -18L28 -8Q29 0 22 0Q17 0 12 -8H-12Q-17 0 -22 0Q-29 0 -28 -8L-26 -18Q-24 -30 -15 -30Z', c['mid']) + soft_line('M-13 -24V-14M-18 -19H-8', c['dark'], 4)
            + oval(10, -16.5, 3, 3, c['accent']) + oval(17, -21.5, 3, 3, c['accent']))


def cloud(s):
    c = s.c
    return (oval(12, -33, 11, 11, c['accent']) + path('M-15 0Q-27 0 -27 -11Q-27 -20 -18 -22Q-16 -34 -4 -34Q7 -34 10 -24Q24 -25 25 -12Q25 0 13 0Z', c['soft']))


def pin(s):
    c = s.c
    return (solid('M-25 -20L-9 -25L9 -20L25 -25V-5L9 0L-9 -5L-25 0Z', c['soft']) + path('M-9 -25L9 -20V0L-9 -5Z', c['mid']) + soft_line('M-19 -9L-13 -11M14 -10L20 -12', c['mid'], 2.2)
            + path('M0 -12Q-13 -26 -13 -35A13 13 0 0 1 13 -35Q13 -26 0 -12Z', c['accent']) + oval(0, -35, 4.6, 4.6, c['paper']))


def bowl(s):
    c = s.c
    bone = ''.join(oval(x, y, 3.4, 3.4, c['paper']) for x in (-7, 7) for y in (-9.6, -5.4)) + rect(-7, -9.6, 14, 4.4, 0, c['paper'])
    return oval(0, -20, 19, 5.6, c['soft']) + oval(0, -19.4, 15, 3.6, c['dark']) + path('M-19 -20Q0 -10.6 19 -20L25 -3Q26 0 22.6 0H-22.6Q-26 0 -25 -3Z', c['accent']) + bone


def film(s):
    c = s.c
    stripes = lambda y: ''.join(path(f'M{x} {y}h6l-4 7.6h-6Z', c['paper']) for x in (-15, -3, 9, 21))
    return rect(-24, -28, 48, 28, 4, c['dark']) + path('M-5 -19.5Q-5 -21.5 -3 -20.6L7 -14.8Q8.6 -13.8 7 -12.8L-3 -7Q-5 -6 -5 -8Z', c['accent']) + group(rect(-24, -36, 48, 7.6, 2, c['dark']) + stripes(-36), at=(-1, -3), turn=-9)


def chart(s):
    c = s.c
    return soft_line('M-24 -42V-2H24', c['mid'], 3.4) + ''.join(rect(x, -5 - h, 8.6, h, 2.6, k) for x, h, k in ((-17, 13, c['soft']), (-4.6, 22, c['mid']), (7.8, 33, c['accent'])))


def badge(s):
    c = s.c
    return (soft_line('M0 -42V-46', c['dark'], 4) + rect(-19, -43, 38, 43, 6, c['soft']) + rect(-6, -39, 12, 3.4, 1.7, c['mid']) + oval(0, -26, 5.8, 5.8, c['accent'])
            + path('M-10.5 -11Q-10 -19 0 -19Q10 -19 10.5 -11Z', c['accent']) + soft_line('M-7.5 -5.4H7.5', c['mid'], 2.4))


def bell(s):
    c = s.c
    return (oval(0, -4, 5.4, 4.6, c['dark']) + soft_line('M0 -38V-42', c['dark'], 5) + path('M-15 -11V-23Q-15 -39 0 -39Q15 -39 15 -23V-11Z', c['accent']) + rect(-21, -13, 42, 7, 3.5, c['deep']) + soft_line('M-8.4 -22Q-8 -30 -3 -32', '#FFF', 2.4))


# the thing, and the words that call for it
PROPS = dict(box=box, checklist=checklist, pan=pan, cup=cup, plant=plant, book=book, pencil=pencil, camera=camera, headphones=headphones, bag=bag, envelope=envelope, suitcase=suitcase,
             bubble=bubble, folder=folder, coin=coin, dumbbell=dumbbell, calendar=calendar, terminal=terminal, heart=heart, gamepad=gamepad, cloud=cloud, pin=pin, bowl=bowl, film=film,
             chart=chart, badge=badge, bell=bell)


TALL = dict(box=38, pan=24, cup=36, book=39, camera=39, envelope=34, coin=30, dumbbell=27, gamepad=30, bowl=26, folder=38, terminal=40, film=42, calendar=45, badge=46, checklist=48, bag=44, plant=46, pencil=48)


# ---------------------------------------------------------------- the scenes, 240 by 136, the ground at 122



def empty(s):
    """Nothing here yet. It looks into the empty thing, a moth comes out, it looks at you and waves."""
    c, w, h = s.c, s.w, s.h
    look = s.move({'0 12 46 100': 'none', '20 38': 'translate(5px,2px)'})
    ear = s.move({'0 14 50 100': 'none', '20 36': 'scaleY(.5)', '44': 'scaleY(1.14)'})
    lean = s.move({'0 12 46 100': 'none', '20 38': 'rotate(4deg)'}, origin=(0, 0))
    wave = s.move({'0 50 82 100': 'none', '57 67 77': 'rotate(-26deg)', '62 72': 'rotate(4deg)'}, origin=(-w / 2 + 3, -22))
    fly = s.move({'0 100': 'none', '25': 'translate(8px,-7px)', '50': 'translate(-2px,-15px)', '75': 'translate(-10px,-8px)'}, seconds=LOOP * 2 / 3)
    flap = s.move({'0 100': 'none', '50': 'scaleX(.35)'}, seconds=.7)
    moth = group(''.join(group(path('M0 0Q-1 -7 -6.5 -6Q-9 -2 -4.5 .6Q-7 4 -3.4 5Q0 4.4 0 0Z', c['mid']), scale=1) if side < 0 else path('M0 0Q1 -7 6.5 -6Q9 -2 4.5 .6Q7 4 3.4 5Q0 4.4 0 0Z', c['mid']) for side in (-1, 1)), cls=flap) + line('M0 -3.4V3.6', c['dark'], 2, stroke_linecap='round')
    one = (s.legs() + group(
        s.limb(f'M{pt(-w / 2 + 3, -22)}q-9 -3 -11 -14', cls=wave) + s.body() + s.ear(cls=ear)
        + group(s.face(), cls=look) + s.limb(f'M{pt(w / 2 - 3, -20)}q7 3 11 8'), cls=lean))
    return (s.shadow(94, GROUND, 38) + s.shadow(164, GROUND, 33)
            + group(s.thing(), at=(164, GROUND)) + group(group(moth, cls=fly), at=(166, GROUND - s.tall() - 13))
            + group(one, at=(94, GROUND - 7)))


def search(s):
    """Nothing found. It looks through its glass, to the left and to the right."""
    c, w = s.c, s.w
    lean = s.move({'0 10 90 100': 'none', '24 40': 'rotate(-6deg) translate(-3px,0)', '58 76': 'rotate(6deg) translate(3px,0)'}, origin=(0, 0))
    look = s.move({'0 10 90 100': 'none', '24 40': 'translate(-3px,1px)', '58 76': 'translate(2px,1px)'})
    ear = s.move({'0 40 54 100': 'none', '47': 'scaleY(.45)'})
    glass = s.move({'0 10 90 100': 'none', '24 40': 'translate(-3px,1px)', '58 76': 'translate(3px,1px)'})
    gx, gy = 9, -32
    lens = (line(f'M{pt(gx + 11.5, gy + 12.5)}l10 12', c['dark'], 6.4, stroke_linecap='round') + oval(gx, gy, 17, 17, c['glow'])
            + group(s.eye(gx - .5, gy, big=1.75), cls=look) + oval(gx, gy, 17, 17, 'none', stroke=c['dark'], stroke_width=4.2)
            + line(f'M{pt(gx - 10.5, gy - 4)}q2 -6 8 -7.4', '#FFF', 2.4, stroke_linecap='round', opacity='.9'))
    one = (s.legs() + group(s.limb(f'M{pt(-w / 2 + 3, -20)}q-8 4 -9 12') + s.body() + s.ear(cls=ear) + group(s.face('flat', right=False), cls=look)
           + group(lens + s.limb(f'M{pt(w / 2 - 2, -12)}q3 3 0 4', wide=7), cls=glass), cls=lean))
    slot = lambda x, w_, h_, o: rect(x, GROUND - h_, w_, h_, s.card + 1, 'none', stroke=c['mid'], stroke_width=2, stroke_dasharray='4 5', stroke_linecap='round', opacity=o)
    return (slot(28, 40, 40, '.75') + slot(172, 40, 40, '.75') + s.shadow(120, GROUND, 40) + group(one, at=(120, GROUND - 7)))


def notfound(s):
    """This page does not exist: there is a hole where it was, and somebody in it."""
    c, w = s.c, s.w
    up = s.move({'0 44 66 100': 'none', '50 58': 'translate(0,34px)'})
    look = s.move({'0 6 42 68 100': 'none', '12 20': 'translate(-6px,0)', '28 36': 'translate(6px,0)'})
    ear = s.move({'0 20 28 66 78 100': 'none', '24': 'scaleY(.5)', '72': 'scaleY(1.15)'})
    sway = s.move({'0 100': 'none', '50': 'rotate(1.6deg)'}, origin=(180, GROUND))
    def four(x, y): return f'M{pt(x, y)}l-6 9.4h9.4M{pt(x + .6, y + 5)}v8.6'
    sign = group(line('M0 0V-60', c['mid'], 6, stroke_linecap='round') + path('M-27 -80Q-27 -84 -23 -84H18Q20 -84 21.5 -82.4L30 -73.6Q32 -71.5 30 -69.4L21.5 -60.6Q20 -59 18 -59H-23Q-27 -59 -27 -63Z', c['soft'], stroke=c['soft'], stroke_width=2, stroke_linejoin='round')
            + line(four(-11, -78) + four(13, -78), c['dark'], 2.8, stroke_linecap='round', stroke_linejoin='round') + rect(-3.6, -78, 8, 13.4, 4, 'none', stroke=c['dark'], stroke_width=2.8), at=(181, GROUND))
    clip = f'bl-{s.name}-hole'
    one = s.body() + s.ear(cls=ear) + group(s.face('small', at=(-2, -38)), cls=look)
    hx = 100
    return (f'<clipPath id="{clip}"><path d="M0 0H240V{GROUND - 5}H{hx + 46}A46 11 0 0 1 {hx - 46} {GROUND - 5}H0Z"/></clipPath>'
            + s.shadow(181, GROUND, 18) + group(sign, cls=sway)
            + oval(hx, GROUND - 5, 52, 14, c['mid'], opacity='.45') + oval(hx, GROUND - 5, 46, 11, c['ink'])
            + group(group(group(one, at=(hx, GROUND + 14)), cls=up), clip_path=f'url(#{clip})')
            + group(''.join(s.limb(f'M{pt(k * (w / 2 - 4), -1)}q{pt(k * 5, -4.5)} {pt(k * 8, 3)}', wide=6.6) for k in (-1, 1)), at=(hx, GROUND + 2)))


def loading(s):
    """On its way. It carries the thing on its head, one step after the other."""
    c, w, h = s.c, s.w, s.h
    step = 1.2
    far = s.move({'0 100': 'rotate(24deg)', '50': 'rotate(-24deg)'}, origin=(-w * .2, -5), seconds=step)
    near = s.move({'0 100': 'rotate(-24deg)', '50': 'rotate(24deg)'}, origin=(w * .2, -5), seconds=step)
    bob = s.move({'0 50 100': 'none', '25 75': 'translate(0,-2.4px)'}, seconds=step)
    sway = s.move({'0 100': 'rotate(-3deg)', '50': 'rotate(3deg)'}, origin=(-7, -h), seconds=step * 2)
    flop = s.move({'0 50 100': 'none', '30 80': 'scaleY(.8)'}, seconds=step)
    arm = s.move({'0 100': 'rotate(14deg)', '50': 'rotate(-14deg)'}, origin=(w / 2 - 3, -22), seconds=step)
    road = s.move({'0': 'translate(84px,0)', '100': 'translate(-84px,0)'}, seconds=4.2, ease='linear')
    dim = s.move({'0 100': '0', '20 80': '1'}, seconds=4.2, ease='linear', prop='opacity')
    marks = ''.join(group(group(soft_line(f'M{118 - wide / 2:g} {GROUND + y}h{wide}', c['mid'], 3), cls=dim + s.late(k)), cls=road + s.late(k), at=(at, 0)) for at, y, wide, k in ((-72, 4, 12, .4), (62, 7, 7, 1.8), (80, 3, 11, 3.2)))
    legs = s.limb(f'M{pt(-w * .2, -5)}v11', wide=7.4, cls=far) + s.limb(f'M{pt(w * .2, -5)}v11', wide=7.4, cls=near)
    one = (legs + group(group(s.thing(), at=(-7, -h + 1), scale=.8), cls=sway) + s.limb(f'M{pt(-w / 2 + 3, -22)}q-8 -8 -5 -18') + s.body() + s.ear(cls=flop) + s.face('small', at=(2, -31))
           + s.limb(f'M{pt(w / 2 - 3, -22)}q8 5 9 12', cls=arm))
    return s.shadow(118, GROUND, 34) + marks + group(group(one, cls=bob), at=(118, GROUND - 7))


def error(s):
    """Something broke. It is smoking a little. It is sorry, and it has a plaster on."""
    c, w, h = s.c, s.w, s.h
    look = s.move({'0 14 52 100': 'none', '22 44': 'translate(6px,1px)'})
    ear = s.move({'0 56 72 100': f'scaleY(-.86)', '64': 'scaleY(-.6)'})
    scratch = s.move({'0 58 82 100': 'none', '62 70 78': 'rotate(-9deg)', '66 74': 'rotate(5deg)'}, origin=(-w / 2 + 3, -20))
    rock = s.move({'0 30 100': 'none', '16': 'rotate(-3deg)', '23': 'rotate(1.4deg)'}, origin=(18, 0))
    puff = s.move({'0': 'translate(-2px,12px) scale(.3)', '100': 'translate(5px,-15px) scale(1.25)'}, origin=(0, 0), seconds=LOOP / 2, ease='ease-out')
    fade = s.move({'0 100': '0', '25': '.75', '60': '.5'}, seconds=LOOP / 2, ease='linear', prop='opacity')
    top = GROUND - s.tall()
    smoke = ''.join(group(group(group(oval(0, 0, r, r, c['mid']), cls=puff + s.late(k)), cls=fade + s.late(k), opacity='.55'), at=(x, y)) for x, y, r, k in ((160, top - 11, 5.4, 0), (170, top - 22, 7, 1.5), (163, top - 35, 4.4, 3)))
    plaster = group(rect(-8.5, -3.6, 17, 7.2, 3.6, c['paper']) + rect(-3.2, -3.6, 6.4, 7.2, 0, c['soft']) + ''.join(oval(x, y, .7, .7, c['mid']) for x in (-1.2, 1.2) for y in (-1.2, 1.2)), at=(-w / 2 + 14, -h + 12), turn=-34)
    one = (s.body() + s.ear(-.86, cls=ear) + plaster + group(s.face('sad', at=(-1, -30)), cls=look) + s.limb(f'M{pt(-w / 2 + 3, -20)}q-12 -8 -8 -22', cls=scratch) + s.limb(f'M{pt(w / 2 - 3, -18)}q7 4 7 11')
           + ''.join(s.limb(f'M{pt(k * w * .2, -1)}h{k * 3}', wide=9.4) for k in (-1, 1)))
    return s.shadow(90, GROUND, 38) + s.shadow(166, GROUND, 32) + smoke + group(group(group(s.thing(), at=(0, -4), turn=13), cls=rock), at=(165, GROUND)) + group(one, at=(90, GROUND - 3))


def offline(s):
    """No connection. The cable is a little too short."""
    c, w = s.c, s.w
    reach = s.move({'0 12 64 100': 'none', '26 30 34 38 42': 'rotate(7deg) translate(6px,0)', '28 32 36 40': 'rotate(8deg) translate(7px,0)'}, origin=(0, 0))
    look = s.move({'0 8 72 100': 'translate(4px,0)', '80 92': 'none'})
    ear = s.move({'0 14 60 100': 'none', '28 40': 'scaleY(1.12)', '68 90': 'scaleY(.3)'})
    gape = s.move({'0 100': 'none', '34': 'scale(1.18)'}, origin=(0, -21.5))
    plug = (soft_line('M-8 0H-26', c['dark'], 3.6) + path('M-9 -5.4Q-9 -8 -6 -8H3Q6 -8 6 -5V5Q6 8 3 8H-6Q-9 8 -9 5.4Z', c['accent']) + soft_line('M7 -3.6H12.4M7 3.6H12.4', c['dark'], 3))
    one = (s.legs() + group(group(plug, at=(w / 2 + 19, -23)) + s.limb(f'M{pt(-w / 2 + 3, -22)}q-9 2 -12 11') + s.body() + s.ear(cls=ear) + group(s.face('flat', at=(-1, -31)), cls=look)
           + s.limb(f'M{pt(w / 2 - 3, -17)}q6 1 14 -4', wide=6.8), cls=reach))
    wall = (line('M0 0V-12', c['mid'], 6) + rect(-15, -38, 30, 33, s.card + 3, c['soft']) + soft_line('M-5.6 -29.5v5.6M5.6 -29.5v5.6', c['dark'], 3.4) + oval(0, -15, 3.4, 3.8, c['dark'], class_=gape))
    x = 92
    return (s.shadow(x, GROUND, 38) + s.shadow(186, GROUND, 18) + soft_line(f'M12 {GROUND}Q34 {GROUND + 4} 44 {GROUND - 8}T{x - 18} {GROUND - 26}', c['dark'], 3.6)
            + soft_line(f'M200 {GROUND - 18}Q212 {GROUND - 18} 212 {GROUND - 8}T228 {GROUND}', c['mid'], 3.6) + group(wall, at=(186, GROUND)) + group(one, at=(x, GROUND - 7)))


def done(s):
    """All done. Tea."""
    c, w = s.c, s.w
    sway = s.move({'0 50 100': 'none', '25': 'rotate(-2.2deg)', '75': 'rotate(2.2deg)'}, origin=(0, 0))
    ear = s.move({'0 30 44 100': 'none', '34 40': 'scaleY(1.16)', '37': 'scaleY(.8)'})
    tap = s.move({'0 52 80 100': 'none', '56 64 72': 'rotate(-16deg)', '60 68 76': 'none'}, origin=(w * .2, 0))
    rise = s.move({'0': 'translate(0,5px)', '100': 'translate(0,-6px)'}, seconds=LOOP / 3, ease='linear')
    fade = s.move({'0 100': '0', '30 65': '.8'}, seconds=LOOP / 3, ease='linear', prop='opacity')
    steam = ''.join(group(group(soft_line(f'M{x} -15q-2.4 -3 0 -6t0 -6', c['mid'], 2.2), cls=rise + s.late(k)), cls=fade + s.late(k), opacity='.8') for x, k in ((-3.4, 0), (3.4, 1.4)))
    mug = oval(8.5, -5.5, 4, 4, 'none', stroke=c['dark'], stroke_width=2.6) + path('M-8 -12H8V-4Q8 1.6 2.4 1.6H-2.4Q-8 1.6 -8 -4Z', c['dark']) + steam
    one = (group(s.limb(f'M{pt(-w / 2 + 3, -19)}q-7 5 -6 13') + s.body() + s.ear(cls=ear) + s.face('smile', eyes='glad', at=(-3, -33)) + group(mug, at=(w / 2 + 6, -15)) + s.limb(f'M{pt(w / 2 - 4, -12)}q4 2.4 8 -.6', wide=6.8), cls=sway)
           + s.limb(f'M{pt(-w * .2, -1)}h-3', wide=9.4) + s.limb(f'M{pt(w * .2, -1)}h3', wide=9.4, cls=tap))
    tick = oval(0, 0, 10, 10, c['deep']) + soft_line('M-4.4 .4L-1.4 3.6L4.6 -3.2', '#FFF', 2.8)
    return s.shadow(82, GROUND, 40) + s.shadow(172, GROUND, 32) + group(s.thing(), at=(172, GROUND)) + group(tick, at=(193, GROUND - s.tall() - 1)) + group(one, at=(82, GROUND - 3))


SCENES = dict(empty=empty, search=search, loading=loading, error=error, offline=offline, notfound=notfound, done=done)



def draw(name, colours, radius=10, prop='box'):
    """One scene: (its CSS, one rule per line; what is inside the SVG)."""
    s = Stage(name, colours, radius, prop)
    inside, root = SCENES[name](s), f'bl-{name}'
    css = [part + '}' if not part.endswith('}') else part for rule in s.css for part in re.sub(r'\}\.', '}\n.', rule).split('\n')] + s.late_css
    if name == 'loading': css += [f'@keyframes {root}-in{{from{{opacity:0}}}}', f'.{root}{{animation:{root}-in .3s .4s both}}']  # what loads quickly never shows it
    return [f'.{root}{{max-width:100%;height:auto}}'] + css + [f'@media (prefers-reduced-motion:reduce){{.{root},.{root} *{{animation:none!important}}}}'], inside


def svg(name, colours, radius=10, prop='box'):
    """One scene as a file of its own."""
    css, inside = draw(name, colours, radius, prop)
    return f'<svg xmlns="http://www.w3.org/2000/svg" class="bl-{name}" viewBox="0 0 {W} {H}" width="{W}" height="{H}" fill="none" aria-hidden="true"><style>{"".join(css)}</style>{inside}</svg>'
