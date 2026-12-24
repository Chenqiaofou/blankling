"""What a project is made of, and where it has empty screens: facts and where they stand."""
import json
import os
import re
from collections import Counter
from pathlib import Path

import colour
import forms

SKIP = {'node_modules', 'dist', 'build', 'out', 'target', 'vendor', 'venv', 'env', '__pycache__', 'coverage', 'Pods', 'DerivedData', 'site-packages', 'blankling-skill', 'storybook-static',
        '__tests__', '__mocks__', 'tests', 'test', 'e2e', 'cypress', 'playwright', 'stories', 'migrations'}
MARKUP = {'.html', '.htm', '.vue', '.svelte', '.astro', '.jsx', '.tsx', '.ejs', '.hbs', '.erb', '.twig', '.njk', '.php', '.liquid', '.heex', '.jinja', '.j2'}
SCRIPT = {'.js', '.mjs', '.ts', '.cjs'}
STYLE = {'.css', '.scss', '.sass', '.less', '.pcss', '.styl'}
NOT_UI = re.compile(r'\.(test|spec|stories|story|config|d|min|bundle)\.\w+$|(^|/)(service-?worker|sw|gulpfile|webpack[\w.]*|vite[\w.]*|setupTests)\.\w+$', re.I)
TAILWIND = dict(red='#EF4444', orange='#F97316', amber='#F59E0B', yellow='#EAB308', lime='#84CC16', green='#22C55E', emerald='#10B981', teal='#14B8A6', cyan='#06B6D4', sky='#0EA5E9',
                blue='#3B82F6', indigo='#6366F1', violet='#8B5CF6', purple='#A855F7', fuchsia='#D946EF', pink='#EC4899', rose='#F43F5E')
DARKER = dict(red='#DC2626', orange='#EA580C', amber='#D97706', yellow='#CA8A04', lime='#65A30D', green='#16A34A', emerald='#059669', teal='#0D9488', cyan='#0891B2', sky='#0284C7',
              blue='#2563EB', indigo='#4F46E5', violet='#7C3AED', purple='#9333EA', fuchsia='#C026D3', pink='#DB2777', rose='#E11D48')
ROUNDED = {'-sm': 2, '': 4, '-md': 6, '-lg': 8, '-xl': 12, '-2xl': 16, '-3xl': 24}
FALLBACK = '#5B8DEF'
# what an app is about, and what the little one holds then
THEMES = dict(
    pan='recipe|recipes|cook|cooking|kitchen|meal|food|dish|restaurant|ingredient', cup='coffee|tea|cafe|drink|brew', plant='plant|plants|garden|habit|habits|grow',
    book='book|books|read|reading|library|course|courses|study|learn|docs|documentation|dictionary|flashcard|flashcards', pencil='note|notes|write|writing|blog|blogs|article|articles|post|posts|draft|editor|journal|diary',
    camera='photo|photos|image|images|gallery|picture|pictures|camera', headphones='music|song|songs|playlist|podcast|podcasts|audio|album|albums|radio',
    bag='shop|shopping|store|cart|product|products|checkout|ecommerce|order|orders|marketplace', envelope='mail|email|emails|inbox|newsletter|letter', suitcase='travel|trip|trips|flight|flights|hotel|vacation|booking',
    bubble='chat|message|messages|messenger|comment|comments|forum|conversation|conversations|reddit|discussion', folder='folder|folders|drive|documents|upload|uploads|bookmark|bookmarks',
    coin='money|budget|expense|expenses|finance|bank|wallet|invoice|invoices|payment|payments|crypto|price', dumbbell='fitness|workout|workouts|gym|exercise|exercises|training', calendar='calendar|event|events|schedule|appointment|appointments|meeting|meetings',
    terminal='developer|terminal|repository|repositories|repos|deploy|deployment|deployments|logs|server|servers|snippet|snippets', heart='health|medical|doctor|patient|patients|mood|favorite|favorites|dating',
    gamepad='game|games|gaming|player|players|puzzle', cloud='weather|forecast|climate', pin='map|maps|place|places|location|locations|address|city|cities|country|countries', bowl='pet|pets|dog|dogs|cat|cats|animal|animals|pokemon|pokedex',
    film='movie|movies|film|films|video|videos|tv|series|cinema|anime', chart='dashboard|analytics|report|reports|chart|charts|statistics|metrics|crm', badge='team|people|employee|employees|contact|contacts|member|members|directory|student|students',
    bell='notification|notifications|reminder|reminders|alert|alerts', checklist='todo|todos|task|tasks|checklist|kanban|project|projects|issue|issues')


def files(root, most=6000):
    """Every file worth a look, the nearest ones first."""
    found = []
    for here, folders, names in os.walk(root):
        folders[:] = sorted(d for d in folders if d not in SKIP and d[0] != '.' and not (Path(here, d) / 'SKILL.md').is_file())
        found += [Path(here, n) for n in sorted(names) if n[0] != '.']
        if len(found) >= most: break
    return sorted(found[:most], key=lambda p: (len(p.parts), str(p)))


def read(p):
    try: return p.read_text(encoding='utf-8', errors='replace') if p.stat().st_size < 400_000 else ''
    except OSError: return ''


def packages(root):
    """The apps in here: [(folder, dependencies, data)]. The nearest first; the parts of a workspace come after it."""
    out = []
    for here, folders, names in os.walk(root):
        deep = len(Path(here).relative_to(root).parts)
        folders[:] = sorted(d for d in folders if d not in SKIP and d[0] != '.') if deep < 3 else []
        if 'package.json' in names:
            try: data = json.loads(read(Path(here, 'package.json')))
            except ValueError: continue
            if isinstance(data, dict): out.append((Path(here), {**(data.get('devDependencies') or {}), **(data.get('dependencies') or {})}, data))
    return sorted(out, key=lambda a: len(a[0].parts))


def framework(deps):
    if 'react-native' in deps or 'expo' in deps: return 'react-native'
    for kind, names in (('svelte', ('svelte',)), ('vue', ('vue', 'nuxt')), ('react', ('react', 'preact', 'next'))):
        if any(n in deps for n in names): return kind
    return next((n for n in ('@angular/core', 'solid-js', 'astro', 'lit', 'ember-source') if n in deps), None)


def as_hex(value):
    """#5B8DEF from any way CSS writes a colour, or None."""
    value = value.strip().strip('"\'').lower()
    if m := re.fullmatch(r'#([0-9a-f]{3}|[0-9a-f]{6})(?:[0-9a-f]{2})?', value): return '#' + (m[1] if len(m[1]) == 6 else ''.join(c * 2 for c in m[1])).upper()
    nums = [float(x) for x in re.findall(r'-?\d*\.?\d+', value)]
    if len(nums) < 3: return None
    if value.startswith('rgb'): return colour.hexed([v / 255 for v in nums[:3]])
    if value.startswith('oklch'): return colour.from_oklch(nums[0] / (100 if '%' in value.split()[0] else 1), nums[1], nums[2])
    if value.startswith('hsl') or re.fullmatch(r'[\d.]+(deg)?,?\s+[\d.]+%,?\s+[\d.]+%', value):
        import colorsys
        return colour.hexed(colorsys.hls_to_rgb(nums[0] % 360 / 360, min(1, nums[2] / 100), min(1, nums[1] / 100)))


NAMED = re.compile(r'(--[\w-]*(?:accent|primary|brand|theme|main)[\w-]*|\$[\w-]*(?:accent|primary|brand|theme|main)[\w-]*|["\']?(?:primary|accent|brand|main|themeColor|colorPrimary)["\']?)\s*:\s*([^;,}\n{]+(?:\([^)]*\))?)', re.I)
HEX = re.compile(r'(?<![\w&/])#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b(?![\w-])')


def on_buttons(root, all_files):
    """The colour that most buttons have: (colour, what it is called, where), or None. That is what people take for the colour of an app."""
    own, used, seen = {}, Counter(), {}
    for p in all_files:
        if not re.search(r'tailwind|theme|\.css$', p.name): continue
        text = read(p)
        for m in re.finditer(r'["\']?\b([a-z]\w*)["\']?\s*:\s*{([^{}]*)}', text):
            for shade, value in re.findall(r'["\']?\b(500|600|700)["\']?\s*:\s*["\']([^"\']+)["\']', m[2]): own[m[1], shade] = as_hex(value)
        for name, shade, value in re.findall(r'--color-(\w+)-(500|600|700)\s*:\s*([^;]+);', text): own[name, shade] = as_hex(value)
    for p in all_files:
        kind = p.suffix.lower()
        if kind not in STYLE | MARKUP | SCRIPT or p.name.endswith('.min.css') or forms.MARK in (text := read(p))[:600]: continue
        spots = [(m.start(), m[0]) for m in re.finditer(r'<(?:\w*[bB]utton\b|input[^>]*type="submit")(?:[^<>]|=>){0,700}', text)] if kind not in STYLE else []
        spots += [(m.start(), m[0]) for m in re.finditer(r'[^{}\n]*(?:\bbtn|button|submit|\bcta)[^{}\n]*{[^{}]*}', text)] if kind in STYLE | {'.vue', '.svelte', '.html'} else []
        for start, spot in spots:
            code = None
            if m := re.search(r'(?<![:\w-])(?:bg|from)-(\w+)-(500|600|700)\b', spot):
                code = own.get((m[1], m[2])) or (TAILWIND if m[2] == '500' else DARKER).get(m[1])
            elif m := re.search(r'background(?:-color)?\s*:\s*(#\w{3,8}\b|(?:rgb|hsl|oklch)\([^)]*\))', spot): code = as_hex(m[1])
            if not code or colour.oklch(code)[1] < .08: continue
            used[code] += .4 if re.search(r'delete|remove|danger|\bred\b|rose', spot, re.I) else 1
            seen.setdefault(code, f'{p.relative_to(root).as_posix()}:{text[:start].count(chr(10)) + 1}')
    if used:
        code = used.most_common(1)[0][0]
        return code, 'the colour of the buttons', seen[code]


def accent(root, all_files):
    """(colour, what it is called, where)."""
    if found := on_buttons(root, all_files): return found
    best, used, seen, classes = [], Counter(), {}, Counter()
    for p in all_files:
        kind = p.suffix.lower()
        if kind not in STYLE | MARKUP | SCRIPT or p.name.endswith('.min.css') or forms.MARK in (text := read(p))[:600]: continue
        at = p.relative_to(root).as_posix()
        raw = dict(re.findall(r'(--[\w-]+)\s*:\s*([^;}\n]+)', text)) if kind in STYLE | {'.vue', '.svelte', '.html', '.astro'} else {}
        for m in re.finditer(r'["\']?\b(primary|brand|accent|main)["\']?\s*:\s*{([^{}]*)}', text):  # tailwind.config, theme files
            for shade in ('DEFAULT', '500', '600', 'main'):
                if (v := re.search(rf'["\']?\b{shade}["\']?\s*:\s*["\']([^"\']+)["\']', m[2])) and (code := as_hex(v[1])):
                    best.append((6 if m[1] != 'accent' else 5, 0, code, f'{m[1]}', f'{at}:{text[:m.start() + m[0].index(v[0])].count(chr(10)) + 1}'))
                    break
        for k, line in enumerate(text.splitlines(), 1):
            if len(line) > 3000: continue
            for m in NAMED.finditer(line):
                name, value = m[1].strip('"\''), m[2].strip()
                for _ in range(3):
                    if v := re.search(r'var\((--[\w-]+)', value): value = raw.get(v[1], '')
                code = as_hex(value)
                if not code: continue
                plain = re.sub(r'^(--|\$)|["\']', '', name.lower())
                score = 6 if re.fullmatch(r'(color-)?(primary|brand)(-color|-?500|-?600)?|colorprimary', plain) else 5 if re.fullmatch(r'(color-)?(accent|theme)(-color)?|themecolor', plain) else 3 if plain != 'main' else 2
                if re.search(r'foreground|hover|dark|light|text|bg|background|content|muted|contrast|soft|border|active|on-|secondary|sidebar|chart', plain): score -= 3
                best.append((score - (4 if colour.grey(code) and score < 6 else 0), -k / 1e5, code, name, f'{at}:{k}'))
            for m in re.finditer(r'\b(?:bg|text|border|ring|from|to|fill|stroke)-(\w+)-(?:400|500|600|700)\b', line):
                if m[1] in TAILWIND: classes[m[1]] += 1 + (m[0][:2] == 'bg'); seen.setdefault(m[1], f'{at}:{k}')
            if kind in STYLE | {'.vue', '.svelte', '.html', '.jsx', '.tsx'}:
                for code in HEX.findall(line):
                    code = as_hex(code)
                    light, much, _ = colour.oklch(code)
                    if much > .08 and .4 < light < .9: used[code] += 1 + 2 * ('background' in line); seen.setdefault(code, f'{at}:{k}')
            if m := re.search(r'<meta[^>]*name="theme-color"[^>]*content="(#\w{6})"', line): best.append((2.5 if not colour.grey(m[1]) else -1, 0, m[1].upper(), 'theme-color', f'{at}:{k}'))
    best = [b for b in sorted(best, key=lambda b: (-b[0], -b[1])) if b[0] > 0]
    if best and not colour.grey(best[0][2]): return best[0][2], f'called "{best[0][3]}"', best[0][4]
    for alarm in ('red', 'rose'):
        if len(classes) > 1: classes[alarm] *= .4                       # that is for mistakes and for deleting
    if classes and max(classes.values()) >= 2:
        name = max(classes, key=classes.get)
        return TAILWIND[name], f'the {name} of Tailwind', seen[name]
    if best: return best[0][2], f'called "{best[0][3]}"', best[0][4]
    if used:
        code = used.most_common(1)[0][0]
        return code, 'the one used most', seen[code]
    return None, '', ''


def corners(root, all_files):
    """(pixels, where): how round the cards and buttons are."""
    named, used, seen = None, Counter(), {}
    for p in all_files:
        kind = p.suffix.lower()
        if kind not in STYLE | MARKUP or p.name.endswith('.min.css'): continue
        at, text = p.relative_to(root).as_posix(), read(p)
        if forms.MARK in text[:600]: continue
        for k, line in enumerate(text.splitlines(), 1):
            if len(line) > 3000: continue
            if (m := re.search(r'--(?:border-)?radius(?:-md|-lg|-card)?\s*:\s*([\d.]+)(px|rem)', line)) and not named: named = (float(m[1]) * (16 if m[2] == 'rem' else 1), f'{at}:{k}')
            for m in re.finditer(r'(?:border-radius\s*:|borderRadius["\']?\s*[:=]\s*{?["\']?)\s*([\d.]+)(px|rem|em)?(?![\d%.])', line):
                v = float(m[1]) * (16 if m[2] in ('rem', 'em') else 1)
                if v <= 28: used[v] += 2; seen.setdefault(v, f'{at}:{k}')
            for m in re.finditer(r'\brounded(-sm|-md|-lg|-xl|-2xl|-3xl)?(?=[\s"\'`])', line): v = ROUNDED[m[1] or '']; used[v] += 1; seen.setdefault(v, f'{at}:{k}')
    if named: return named
    if used: v = max(used, key=lambda v: (used[v], v)); return v, seen[v]
    return None, ''


def themes(root, all_files, data):
    """Things that fit what the project says about itself, best first."""
    said = [str((data or {}).get(k) or '') for k in ('name', 'description')] * 3 + [root.name]
    for p in all_files:
        if re.match(r'readme(\.[\w-]+)?\.(md|markdown|txt)$', p.name, re.I) and p.parent == root: said += [' '.join(l for l in read(p).splitlines() if len(l) > 30 and l[0] not in '|<![`-*#')[:400]]
        if p.suffix.lower() == '.html' and (m := re.search(r'<title>([^<]+)', read(p))): said += [m[1]] * 3
        if p.suffix.lower() in MARKUP: said.append(re.sub(r'(?<!^)([A-Z])', r' \1', p.stem))
    words = Counter(re.findall(r'[a-z]+', ' '.join(said).lower()))
    score = {thing: sum(words[w] for w in listed.split('|')) for thing, listed in THEMES.items()}
    return [t for t in sorted(score, key=score.get, reverse=True) if score[t] > 0][:3]


def style(root, all_files, kind, deps):
    """How the components in here are written."""
    end = dict(react=('.tsx', '.jsx'), vue=('.vue',), svelte=('.svelte',)).get(kind, ())
    parts = [p for p in all_files if p.suffix.lower() in end and not NOT_UI.search(p.name) and forms.MARK not in read(p)[:600]]
    text = '\n'.join(read(p) for p in parts[:40])
    code = [l.rstrip() for l in text.splitlines() if re.match(r'\s*(import|const|let|return)\b', l) and not l.rstrip().endswith(('{', '(', ',', '['))]
    ours = [p for p in parts if p.stem.lower() not in ('index', 'main', 'app', 'page', 'layout') and p.stem[0] not in '+_[']
    version = re.search(r'\d+', str(deps.get('svelte', '5')))
    return dict(ts=any(p.suffix == '.tsx' for p in parts), semi=sum(l.endswith(';') for l in code) * 2 >= len(code), double=text.count(' from "') > text.count(" from '"),
                default=len(re.findall(r'^export default', text, re.M)) > len(re.findall(r'^export (?:function|const) [A-Z]', text, re.M)),
                kebab=bool(ours) and sum('-' in p.stem or p.stem.islower() for p in ours) * 2 > len(ours), svelte=int(version[0]) if version else 5)


def home(root, all_files, kind):
    """The folder for the scenes."""
    if kind == 'svg':
        for f in ('public', 'static', 'assets', 'images', 'img', 'src/assets'):
            if (root / f).is_dir(): return f + '/blankling'
        return 'blankling'
    for f in ('src/components', 'components', 'app/components', 'src/lib/components', 'src/app/components', 'resources/js/components', 'src/lib'):
        if (root / f).is_dir(): return f + '/blankling'
    return ('src/' if (root / 'src').is_dir() else '') + 'components/blankling'


def drawn(all_files):
    """The scenes that are here already: [(path, (version, scene, look))]."""
    return [(p, m) for p in all_files if p.suffix.lower() in ('.svg', '.tsx', '.jsx', '.vue', '.svelte') and (m := forms.read_mark(read(p)[:700]))]


def facts(root):
    """Everything about a project that decides how the scenes look and how they are written."""
    root = Path(root).resolve()
    apps = [(f, d, data) for f, d, data in packages(root) if framework(d)]
    here = next((a for a in apps if a[0] == root), apps[0] if apps else (root, {}, {}))
    folder, deps, data = here
    all_files = files(folder)
    known = framework(deps)
    kind = known if known in ('react', 'vue', 'svelte') else 'svg'
    code, called, where = accent(folder, all_files)
    radius, round_at = corners(folder, all_files)
    before = drawn(all_files)
    look = dict(colour=code or FALLBACK, radius=8 if radius is None else radius, prop=(themes(folder, all_files, data) or ['box'])[0])
    if before: look = dict(before[0][1][2])
    return dict(root=folder, others=[a[0] for a in apps if a[0] != folder], files=all_files, known=known, kind=kind, style=style(folder, all_files, kind, deps), look=look, before=before,
                colour=(code, called, where), radius=(radius, round_at), props=themes(folder, all_files, data), home=home(folder, all_files, kind), deps=deps, data=data)
