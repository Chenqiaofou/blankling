"""Colours: from the one accent colour of a project to the few soft colours of the scenes."""
import math
import re


def rgb(code):
    h = code.lstrip('#')
    return tuple(int(h[n] * 2 if len(h) == 3 else h[2 * n:2 * n + 2], 16) / 255 for n in range(3))


def hexed(c): return '#' + ''.join(f'{round(min(1, max(0, v)) * 255):02X}' for v in c)


def oklch(code):
    """Lightness, colourfulness, hue: the way eyes see it."""
    r, g, b = (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb(code))
    l, m, s = (v ** (1 / 3) for v in (.4122214708 * r + .5363325363 * g + .0514459929 * b, .2119034982 * r + .6806995451 * g + .1073969566 * b, .0883024619 * r + .2817188376 * g + .6299787005 * b))
    light, a, bb = .2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s
    return light, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def from_oklch(light, much, hue):
    """The nearest colour a screen can show: less colourful until it fits."""
    while True:
        a, bb = much * math.cos(math.radians(hue)), much * math.sin(math.radians(hue))
        l, m, s = (v ** 3 for v in (light + .3963377774 * a + .2158037573 * bb, light - .1055613458 * a - .0638541728 * bb, light - .0894841775 * a - 1.291485548 * bb))
        c = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s)
        if much <= 0 or all(-.0005 <= v <= 1.0005 for v in c): break
        much = max(0, much - .004)
    return hexed([12.92 * v if v <= .0031308 else 1.055 * max(0, v) ** (1 / 2.4) - .055 for v in c])


def luminance(code):
    r, g, b = (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb(code))
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    a, b = sorted((luminance(a), luminance(b)))
    return (b + .05) / (a + .05)


def grey(code): return oklch(code)[1] < .04


def palette(accent):
    """Everything in between, on purpose: no colour here disappears on a white page or on a black one."""
    light, much, hue = oklch(accent)
    plain = much < .04
    if plain: hue, much = 275, .012
    c = min(much, .15)
    sunny = max(0, 1 - abs(hue - 100) / 45) * (not plain)  # yellow turns to mud when it is not light
    return dict(
        body=from_oklch(.80 + .06 * sunny if not plain else .87, c * .82, hue),
        shade=from_oklch(.68 + .08 * sunny if not plain else .73, c * .98, hue),
        deep=from_oklch(.55 + .08 * sunny, c, hue),
        glow=from_oklch(.93, c * .30, hue),
        ink=from_oklch(.27, min(c, .05), hue),
        accent=from_oklch(min(.76 + .06 * sunny, max(.60, light)) if not plain else .60, min(much, .2), hue),
        paper=from_oklch(.955, .006, hue),
        soft=from_oklch(.885, min(c, .022), hue),
        mid=from_oklch(.775, min(c, .032), hue),
        dark=from_oklch(.47, min(c, .035), hue),
        blush=from_oklch(.72, .15, 15 if not 330 < hue <= 360 and not hue < 40 else 20),
    )
