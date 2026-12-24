"""One scene, written the way a project writes its components."""
import re
import xml.etree.ElementTree as ET

import colour
import scene

VERSION = '0.1.1'
HOME = 'https://github.com/chen256843-arch/blankling'
MARK = 'Drawn by blankling'
TITLES = dict(empty='Empty', search='Search', loading='Loading', error='Error', offline='Offline', notfound='NotFound', done='Done')
ABOUT = dict(empty='nothing here yet: it looks into the empty {prop}, and waves',
             search='nothing found: it looks left and right through a magnifying glass',
             loading='on its way: it walks along with the {prop} on its head',
             error='something broke: the {prop} is smoking, and its ear hangs down',
             offline='no connection: the cable is a little too short for the socket',
             notfound='404: there is a hole where the page was, and it looks out',
             done='all done: a cup of tea next to the {prop}')
SVG_NAMES = {'stroke-width': 'strokeWidth', 'stroke-linecap': 'strokeLinecap', 'stroke-linejoin': 'strokeLinejoin', 'stroke-dasharray': 'strokeDasharray', 'clip-path': 'clipPath', 'class': 'className'}


def lines(xml, jsx=False, depth=0):
    """One element per line, so that a person can read it and a diff stays small."""
    def write(el, deep):
        tag = el.tag.split('}')[-1]
        attrs = ''.join(f' {SVG_NAMES.get(k, k) if jsx else k}="{v}"' for k, v in el.attrib.items())
        pad = '  ' * deep
        if not len(el): return [f'{pad}<{tag}{attrs} />']
        return [f'{pad}<{tag}{attrs}>'] + [l for child in el for l in write(child, deep + 1)] + [f'{pad}</{tag}>']
    return [l for el in ET.fromstring(f'<x>{xml}</x>') for l in write(el, depth)]


def mark(name, look):
    """What it was drawn from. A later scene reads this, so that the little one stays the same everywhere."""
    return f'{MARK} {VERSION}: {name}, {look["prop"]}, {look["colour"]}, corners {look["radius"]:g}'


def file_name(name, kind, style):
    title = TITLES[name] + 'Scene'
    if kind == 'svg': return name + '.svg'
    if style.get('kebab'): title = re.sub(r'(?<!^)([A-Z])', r'-\1', title).lower()
    return title + dict(react='.tsx' if style.get('ts') else '.jsx', vue='.vue', svelte='.svelte')[kind]


def write(name, look, kind, style):
    """The whole file. look: colour, radius, prop. style: what the project does (ts, semi, default, kebab, svelte)."""
    colours = colour.palette(look['colour'])
    said = mark(name, look)
    if kind == 'svg':
        return f'<!-- {said} -->\n' + scene.svg(name, colours, look['radius'], look['prop']) + '\n'
    css, inside = scene.draw(name, colours, look['radius'], look['prop'])
    title, w, h, root = TITLES[name] + 'Scene', scene.W, scene.H, f'bl-{name}'
    about = ABOUT[name].format(prop=look['prop'])
    size = f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" aria-hidden="true"'
    if kind == 'react':
        end, types = ';' if style.get('semi', True) else '', style.get('ts')
        q = '"' if style.get('double') else "'"
        out = [f'// {about[0].upper() + about[1:]}.', f'// {said}', f'// {HOME}']
        if types: out += [f'import type {{ SVGProps }} from {q}react{q}{end}']
        out += ['', 'const css = `'] + ['  ' + l for l in css] + ['`' + end, '']
        out += [f'export {"default " if style.get("default") else ""}function {title}({{ className = {q}{q}, ...props }}{": SVGProps<SVGSVGElement>" if types else ""}) {{', '  return (',
                f'    <svg className={{`{root} ${{className}}`}} {size} {{...props}}>', '      <style>{css}</style>'] + lines(inside, True, 3) + ['    </svg>', f'  ){end}', '}']
        return '\n'.join(out) + '\n'
    head = f'<!-- {about[0].upper() + about[1:]}.\n     {said} -->'
    head += f'\n<!-- {HOME} -->'
    if kind == 'vue':
        return '\n'.join([head, '<template>', f'  <svg class="{root}" {size}>'] + lines(inside, False, 2) + ['  </svg>', '</template>', '', '<style>'] + css + ['</style>']) + '\n'
    new = style.get('svelte', 5) >= 5
    end = ';' if style.get('semi', True) else ''
    out = [head] + (['<script>', f"  let {{ class: extra = '', ...rest }} = $props(){end}", '</script>', ''] if new else [])
    out += [f'<svg class="{root} {{{"extra" if new else "$$props.class ?? " + chr(39) * 2}}}" {size} {{...{"rest" if new else "$$restProps"}}}>' if new else f'<svg {{...$$restProps}} class="{root} {{$$props.class ?? {chr(39) * 2}}}" {size}>']
    return '\n'.join(out + lines(inside, False, 1) + ['</svg>', '', '<style>'] + ['  ' + l for l in css] + ['</style>']) + '\n'


def usage(name, kind, style, folder):
    """How to bring it into the code: (import line or None, the element)."""
    title = TITLES[name] + 'Scene'
    file = file_name(name, kind, style)
    if kind == 'svg': return None, f'<img src="{folder}/{file}" width="240" height="136" alt="">'
    stem = file if kind != 'react' else file.rsplit('.', 1)[0]
    what = title if kind != 'react' or style.get('default') else f'{{ {title} }}'
    return f'import {what} from "{folder}/{stem}"', f'<{title} />'


def read_mark(text):
    """From a file that blankling drew: (version, scene, look), or None."""
    m = re.search(MARK + r' ([\d.]+): (\w+), (\w+), (#\w+), corners ([\d.]+)', text)
    return m and (m[1], m[2], dict(prop=m[3], colour=m[4], radius=float(m[5])))
