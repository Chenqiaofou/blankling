"""Look at the scenes before anybody else does: the files, the words and buttons next to them, and one picture of it all."""
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import colour
import forms
import hints
import places
import project
import scene

LIMIT_KB = 10
WIDE = 320  # a small phone: what fits here fits everywhere
NEEDS_BUTTON = dict(empty='a button that adds the first one', search='a button that clears the search or the filters', error='a button that tries again', offline='a button that tries again', notfound='a link home')


class NotSeen(Exception): pass


def find_browser():
    names = ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'microsoft-edge', 'msedge')
    spots = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    for root in filter(None, (os.environ.get(k) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'))):
        spots += [root + r'\Google\Chrome\Application\chrome.exe', root + r'\Microsoft\Edge\Application\msedge.exe']
    for p in [os.environ.get('CHROME')] + [shutil.which(n) for n in names] + spots:
        if p and Path(p).exists(): return p


# ---------------------------------------------------------------- the words next to a scene, as the code has them

HOLE = '\u00a7'
PRESS = re.compile(r'^(?:a|button|\w*Link|\w*Button|\w*Btn|router-link|nuxt-link|\w+-button|\w+-btn)$', re.I)
ACTS = re.compile(r'\bon[A-Z]\w*|@[\w.:-]+=|\bon:\w+|\bon\w+=|\bv-on|\bhref|(?<![\w-]):?to=|\btype=|\bform|\baction|\bclass=|\bid=|\bdata-|\.\.\.')


def one(m):
    """What {...} shows: the first sentence in it, or a hole."""
    if m[1]: return HOLE
    alone = re.fullmatch(r'\s*(["\'`])([^"\'`]*)\1\s*', m[2])
    inside = alone or re.search(r'(["`]|(?<!\w)\')([^"`\'<>]*[^\W\d_]\s[^`<>]*?)\1', m[2])
    return inside[2] if inside and not re.search(r'=\u00bb|className|\bflex\b', m[2]) else HOLE


def without_code(text):
    """The markup only. {"words"} stays words, every other {...} becomes a hole."""
    text = text.replace('=>', '=\u00bb')
    for _ in range(12):
        new = re.sub(r'(\$?){([^{}]*)}', one, text)
        if new == text: break
        text = new
    return text


def beside(text, start):
    """[(tag, attributes, words)] of the things around a scene: first its neighbours, or, if it has none, those of its parent."""
    rest, deep, best = without_code(text[start:start + 6000]), 0, []
    stack = []
    for m in re.finditer(r'<(/?)([\w.-]*)((?:"[^"]*"|\'[^\']*\'|[^<>"\'])*?)(/?)>([^<>]*)', rest):
        closing, tag, attrs, alone, words = m[1], m[2], m[3], m[4], m[5]
        if closing:
            if stack: open_tag, open_attrs, parts = stack.pop()
            else:
                deep += 1
                if best or deep > 2: break
                continue
            said = re.sub(r'\s+', ' ', ' '.join(parts)).strip()
            if said and (PRESS.match(open_tag) or not stack or any(c.isalpha() for c in said.replace(HOLE, '')) or HOLE in said): best.append((open_tag, open_attrs, said))
            if stack and re.fullmatch(r'b|i|em|strong|span|code|mark|small', open_tag) and not PRESS.match(open_tag): stack[-1][2].append(said); best and best.pop()
            if stack: stack[-1][2].append(words)
        elif alone or tag.lower() in ('img', 'br', 'hr', 'input'):
            shown = ' '.join(a or b for k, a, b in re.findall(r'\b(title|text|message|label|description|heading|subtitle|action|cta\w*|button\w*)=(?:"([^"]*)"|\'([^\']*)\')', attrs))
            if shown: best.append((tag, attrs, shown))
            if stack: stack[-1][2].append(words)
        else: stack.append((tag, attrs, [words]))
    return best


def uses(facts, path, kind):
    """Where a scene is used: [(file, line, words, buttons)]."""
    title, out = forms.TITLES[kind] + 'Scene', []
    rule = re.compile(re.escape(f'{path.parent.name}/{path.name}') if path.suffix == '.svg' else rf'<{title}\b')
    other = re.compile(rf'(?:=\s*{{|:\w+="|[(,:]\s*){title}\b')
    for p in facts['files']:
        if p == path or p.suffix.lower() not in project.MARKUP | project.SCRIPT | project.STYLE: continue
        text = project.read(p)
        if forms.MARK in text[:700]: continue
        for m in list(rule.finditer(text)) or list(other.finditer(text))[:1]:
            if re.search(r'^\s*import\b', text[text.rfind('\n', 0, m.start()) + 1:m.start()]): continue
            begin = text.rfind('<', 0, m.start() + 1)
            things = beside(text, max(0, begin)) if begin >= 0 else []
            buttons = [t for t in things if PRESS.match(t[0].split('.')[-1])]
            out.append((p, text[:m.start()].count('\n') + 1, [t[2] for t in things if t not in buttons], buttons))
    return out


def width(words): return sum(2 if ord(c) > 0x2e80 else 1 for c in words)


def about_words(kind, words, buttons):
    """What is wrong with the words and the button: [(what, how to fix it)]."""
    bad, clear = [], [w for w in words if w.replace(HOLE, '').strip(' .,:!?…')]
    if not words: bad.append(('there are no words next to it', 'say in one short sentence what is going on'))
    elif clear:
        if width(clear[0]) > 60: bad.append((f'the first line is long: {hints.quote(clear[0])}', 'eight words or fewer, the rest goes into a second, smaller line'))
        jargon = next((w for w in clear if re.search(r'\b(?:null|undefined|exception|status code|fetch(?:ing)?|HTTP|server error|invalid|endpoint|API)\b|\b5\d\d\b', w)), None)
        if jargon: bad.append((f'{hints.quote(jargon)} is not how people talk', 'say what happened to them, and what they can do now'))
    if not buttons and kind in NEEDS_BUTTON: bad.append(('there is no button', f'add {NEEDS_BUTTON[kind]}, the way this app makes its buttons'))
    for tag, attrs, said in buttons:
        if not ACTS.search(attrs): bad.append((f'the button {hints.quote(said)} does nothing', 'connect it to what the app already does, or take it out'))
    return bad


# ---------------------------------------------------------------- the picture

PAGE = '''<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#E9E9EE;font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei",sans-serif}
main{display:grid;grid-template-columns:repeat(3,320px);gap:12px;padding:12px}
section{border-radius:14px;padding:14px 16px 20px;text-align:center;background:#FFF;color:#1D1D1F;min-width:0}
section.dark{background:#1C1C1E;color:#F5F5F7}
small{display:block;text-align:left;color:#8E8E93;font-size:11px;margin-bottom:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
h3{font-size:17px;margin:12px 0 4px;overflow-wrap:break-word}p{margin:0 auto 4px;max-width:270px;opacity:.68}
b{display:inline-block;margin-top:12px;padding:9px 16px;border-radius:RADIUSpx;background:ACCENT;color:INK;font-weight:600;white-space:nowrap}
svg{display:inline-block}</style><main>CARDS</main><script type="application/json" id="report"></script><script>
const bad=[];document.querySelectorAll('section').forEach(s=>{const id=+s.dataset.id;
s.getAnimations({subtree:true}).forEach(a=>{a.pause();a.currentTime=2600});
if(s.className!='light')return;
s.querySelectorAll('b').forEach(b=>{if(b.offsetWidth>288)bad.push([id,'button',b.textContent,b.offsetWidth])});
s.querySelectorAll('h3').forEach(h=>{const n=Math.round(h.offsetHeight/parseFloat(getComputedStyle(h).lineHeight));if(n>2||h.scrollWidth>h.clientWidth+1)bad.push([id,'title',h.textContent,n])});
s.querySelectorAll('p').forEach(p=>{const n=Math.round(p.offsetHeight/parseFloat(getComputedStyle(p).lineHeight));if(n>4)bad.push([id,'text',p.textContent,n])})});
document.getElementById('report').textContent=JSON.stringify({bad,tall:document.documentElement.scrollHeight})</script>'''


def moving(text): return re.sub(r'\(prefers-reduced-motion:\s*reduce\)', '(max-width:0)', text)
def still(text): return re.sub(r'\(prefers-reduced-motion:\s*reduce\)', '(min-width:0)', text)


def picture(cards, look, target):
    """One picture of every scene with its words: light, dark, and without motion. Returns what does not fit."""
    browser = find_browser()
    if not browser: raise NotSeen('there is no Chrome, Chromium or Edge here. Set CHROME to its path')
    out, e = [], lambda w: html.escape(w.replace(HOLE, '…'))
    for i, c in enumerate(cards):
        words = ''.join(f'<{tag}>{e(w)}</{tag}>' for tag, w in zip(['h3'] + ['p'] * 3, c['words'])) + ''.join(f'<b>{e(b[2])}</b> ' for b in c['buttons'][:2])
        for mode, how, said in (('light', moving, c['name']), ('dark', moving, 'in the dark'), ('light still', still, 'motion turned off')):
            svg = re.sub(r'\bbl-', f'bl{i}{mode[-1]}-', how(c['svg']))                 # three times on one page: every one keeps its own rules
            out.append(f'<section class="{mode}" data-id="{i}"><small>{e(said)}</small>{svg}{words}</section>')
    accent = look['colour']
    page = PAGE.replace('CARDS', ''.join(out)).replace('ACCENT', accent).replace('INK', '#FFF' if colour.contrast(accent, '#FFFFFF') >= 3 else '#1D1D1F').replace('RADIUS', f'{min(20, look["radius"]):g}')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'page.html').write_text(page, encoding='utf-8')
        cmd = [browser, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars', '--force-device-scale-factor=1', f'--user-data-dir={tmp}/profile', '--virtual-time-budget=1500',
               '--run-all-compositor-stages-before-draw', '--dump-dom', f'--window-size={3 * WIDE + 48},{len(cards) * 330 + 24}', f'--screenshot={Path(target).resolve()}', (Path(tmp) / 'page.html').as_uri()]
        try: done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
        except (OSError, subprocess.TimeoutExpired) as err: raise NotSeen(f'the browser could not start ({type(err).__name__}). In a sandbox, run this command outside it') from None
        found = re.search(r'<script type="application/json" id="report">(.+?)</script>', done.stdout.decode('utf-8', 'replace'), re.S)
    if not found or not Path(target).is_file(): raise NotSeen('the browser could not start. In a sandbox, run this command outside it')
    return json.loads(html.unescape(found[1]))['bad']


# ---------------------------------------------------------------- the whole check

def source(path, text, kind, look):
    """The picture inside a file, whatever the file is. (svg, was it changed by hand?)"""
    if path.suffix == '.svg': return text[text.index('<svg'):], False
    return scene.svg(kind, colour.palette(look['colour']), look['radius'], look['prop']), f'bl-{kind}' not in text


def about_file(path, text, kind, look):
    bad, kb, c = [], len(text.encode()) / 1000, colour.palette(look['colour'])
    if kb > LIMIT_KB: bad.append((f'{kb:.1f} KB: more than {LIMIT_KB}', 'draw it again'))
    if 'prefers-reduced-motion' not in text: bad.append(('it moves even for people who turned motion off', 'draw it again'))
    if colour.contrast(c['ink'], c['body']) < 4.5: bad.append(('the eyes are hard to see on this colour', 'draw it again with another --colour'))
    if min(colour.contrast(c['body'], '#FFFFFF'), colour.contrast(c['body'], '#1C1C1E')) < 1.2: bad.append(('it is hard to see on a white page', 'draw it again with a stronger --colour'))
    return bad


def run(a):
    root = Path(a.project)
    if not root.is_dir(): print(f'There is no folder at {a.project} (looked from {Path.cwd().as_posix()}).'); return 2
    f = project.facts(root)
    more = hints.at(f['root'])
    if not f['before']:
        print('There are no scenes in this project yet.')
        if not a.quiet: hints.next_step('see where the empty screens are', hints.command('scan', *more))
        return 2
    cards, problems, notes, report = [], [], [], []
    for path, (_, kind, look) in sorted(f['before'], key=lambda b: places.KINDS.index(b[1][1])):
        text, name = project.read(path), hints.shown(path)
        problems += [(name, *b) for b in about_file(path, text, kind, look)]
        svg, _ = source(path, text, kind, look)
        here = uses(f, path, kind)
        report.append(f'{kind:<9} {name}   {len(text.encode()) / 1000:.1f} KB')
        if not here: problems.append((name, 'it is drawn, but no screen uses it', 'put it where that screen is, or delete the file'))
        for file, line, words, buttons in here:
            at = f'{hints.shown(file)}:{line}'
            known = [w for w in words if w.replace(HOLE, '').strip(' .,:!?…')]
            readable = known or [b for b in buttons if b[2] != HOLE]
            report.append(f'            {at}   ' + (hints.quote(known[0].replace(HOLE, '…')) if known else 'words that the code puts in later' if words else 'no words') + ''.join(f'  [{b[2].replace(HOLE, "…")}]' for b in buttons[:2]))
            if words and not known and not buttons: notes.append(f'{at}: the words and the button come from somewhere else in the code. Make sure that both are there.')
            elif not words and not buttons and file.suffix in project.SCRIPT: notes.append(f'{at}: this code builds the screen step by step. Make sure that it has a sentence{" and a button" if kind in NEEDS_BUTTON else ""}.')
            else: problems += [(at, *b) for b in about_words(kind, words, buttons)]
            cards.append(dict(name=f'{kind}  {at}', at=at, svg=svg, words=known if readable else [], buttons=[b for b in buttons if b[2] != HOLE]))
        if not here: cards.append(dict(name=f'{kind}  not used', at=name, svg=svg, words=[], buttons=[]))
    looks = {tuple(m[2].values()) for _, m in f['before']}
    if len(looks) > 1: problems.append((f['before'][0][0].parent.name, 'the little one does not look the same everywhere', 'draw all scenes again in one command, with one --prop and one --colour'))
    found, missing = places.scan(f)
    open_ = [p for p in found if not p['done'] and not p['note']]
    target, unseen = a.sheet or str(Path(tempfile.gettempdir()) / f'blankling-{f["root"].name}-{hashlib.sha1(str(f["root"]).encode()).hexdigest()[:6]}.png'), None
    try:
        for i, what, words, much in picture(cards[:14], f['look'], target):
            fix = dict(button='two or three words on a button', title='two lines are the most: say less', text='four lines are the most: say less')[what]
            problems.append((cards[i]['at'], f'{hints.quote(words)} does not fit on a small phone ({much} {"px wide" if what == "button" else "lines"})', fix))
    except NotSeen as err: unseen = str(err)
    if a.json:
        print(json.dumps(dict(status='problems' if problems else 'not seen' if unseen else 'good', problems=[dict(where=w, what=x, fix=y) for w, x, y in problems], notes=notes, picture=None if unseen else Path(target).as_posix(),
                              left=[dict(file=p['file'], line=p['line'], kind=p['kind']) for p in open_]), ensure_ascii=True, indent=1))
        return 1 if problems else 3 if unseen else 0
    print('\n'.join(report))
    if problems: print(f'\n{len(problems)} {"problem" if len(problems) == 1 else "problems"}:')
    for where, what, fix in problems: print(f'  x {where}: {what}\n    fix: {fix}')
    for note in notes: print(f'  ? {note}')
    if open_:
        print(f'\nNo scene yet ({len(open_)}): ' + ', '.join(f'{p["file"]}:{p["line"]} ({p["kind"]})' for p in open_[:8]) + (' ...' if len(open_) > 8 else ''))
        print('  Fine, if it is too small for a picture or nobody can ever see it.')
    for p in [p for p in found if p['note'] == places.UNUSED][:4]: print(f'\nNot used by any other file: {p["file"]}. If that comes from your change, take it out or tell the user')
    if missing: print('\nMaybe missing, look once:' + ''.join(f'\n  {"+".join([m["kind"], *m.get("also", ())])} in {m["file"]}{":" + str(m["line"]) if m["line"] else ""}: {m["why"]}' for m in missing[:6]))
    print(f'\nNot seen: {unseen}.' if unseen else f'\nPicture: {Path(target).as_posix()}')
    if a.quiet: return 1 if problems else 3 if unseen else 0
    again = hints.command('check', *more)
    if problems: hints.next_step('fix these, then check again', again)
    elif unseen: hints.next_step('open the screens in the app itself. If you cannot, tell the user that nobody has looked at them yet')
    else:
        hints.next_step('open that picture and look at every row: light, dark, and standing still. Then start the app the way the project does, or at least build it, and open one of these screens. If that is not possible here, say so to the user')
        kinds = [m[1] for _, m in sorted(f['before'], key=lambda b: places.KINDS.index(b[1][1]))]
        print(f'When all is well, tell the user: which screens have a scene now ({", ".join(kinds)}), which places you left alone and why, and that one sentence changes it, for example "give it a {"cup" if f["look"]["prop"] != "cup" else "book"} instead".')
    return 1 if problems else 3 if unseen else 0
