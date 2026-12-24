"""blankling: the empty screens of an app become small scenes that move.

    python3 blankling.py scan                         # where the empty screens are, and what the scenes will look like
    python3 blankling.py draw empty error --prop pan  # draws the scenes into the project
    python3 blankling.py check                        # looks at the result: the code, the words, the pictures

On Windows write python instead of python3. Every command ends with a suggested next step. Standard library only.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms  # noqa: E402
import hints  # noqa: E402
import places  # noqa: E402
import project  # noqa: E402
import scene  # noqa: E402

SAY = dict(empty='nothing here yet', search='nothing found', loading='loading', error='something broke', offline='no connection', notfound='page not found', done='all done')
NATURAL = dict(react='React', vue='Vue', svelte='Svelte')
ALSO = {'404': 'notfound', 'not-found': 'notfound', 'not_found': 'notfound', 'no-results': 'search', 'noresults': 'search', 'results': 'search', 'load': 'loading', 'failed': 'error', 'network': 'offline', 'finished': 'done', 'complete': 'done', 'nothing': 'empty'}


def stop(text):
    print(text)
    return 2


def folder(given):
    p = Path(given)
    return p if p.is_dir() else None


def look_line(f):
    look, (code, called, where), (radius, round_at) = f['look'], f['colour'], f['radius']
    if f['before']: return f'The scenes in {hints.quote(f["before"][0][0].parent.relative_to(f["root"]).as_posix())} already use {look["colour"]}, corners {look["radius"]:g}, prop "{look["prop"]}". New ones will match them.'
    return '\n'.join([f'colour   {code}, {called}   ({where})' if code else f'colour   none found, so {look["colour"]}. Better: --colour with the real one',
                      f'corners  {radius:g} px   ({round_at})' if radius is not None else 'corners  none found, so 8 px. Better: --radius with the real one'])


def scan(a):
    root = folder(a.project)
    if not root: return stop(f'There is no folder at {a.project} (looked from {Path.cwd().as_posix()}).')
    f = project.facts(root)
    if not f['data'] and not f['before'] and not any(p.suffix.lower() in project.MARKUP for p in f['files']):
        print(f'There is no app in {root.resolve().as_posix()}: no package.json, and no page.')
        hints.next_step('go to the folder of the app, the one with its package.json or its HTML, and run this again. Or name it', hints.command('scan', '--project', 'path/to/the/app'))
        return 2
    found, missing = places.scan(f)
    open_ = [p for p in found if not p['done']]
    want = [k for k in places.KINDS if any(p['kind'] == k and p['note'] not in (places.SKELETON, places.UNUSED) for p in open_) or any(k == m['kind'] or k in m.get('also', ()) for m in missing)]
    have = {m[1] for _, m in f['before']}
    if not want and not have: want = [k for k in places.KINDS if any(p['kind'] == k for p in found)]  # used, but the files are gone
    draw = hints.command('draw', *([k for k in want if k not in have] or ['empty']), *([] if f['before'] else ['--prop', f['look']['prop']]), *hints.at(f['root']))
    if a.json:
        keep = lambda p: {k: v for k, v in p.items() if k != 'end' and v not in ('', None, ())}
        print(json.dumps(dict(status='scanned', root=hints.shown(f['root']), framework=f['known'] or 'none', writes=f['kind'], look=f['look'], to=f['home'], fits=f['props'], places=[keep(p) for p in found], missing=[keep(m) for m in missing], next=[draw]), ensure_ascii=True, indent=1))
        return 0
    how = NATURAL.get(f['kind']) or {None: 'no framework', 'react-native': 'React Native'}.get(f['known'], f['known'])
    print(f'{hints.shown(f["root"])}: {how}{" (TypeScript)" if f["style"]["ts"] else ""}. Scenes will be {"components" if f["kind"] != "svg" else ".svg files"} in {f["home"]}')
    print(look_line(f))
    if not f['before']: print(f'prop     {", ".join(f["props"]) or "not sure, so box. Better: --prop with what this app is about"}   (all: {" ".join(scene.PROPS)})')
    if f['known'] == 'react-native': print('! React Native cannot play these pictures: it has no CSS. Tell the user, and stop here.')
    if f['others']: print('other apps in here: ' + ', '.join(hints.shown(o) for o in f['others'][:6]) + '   (scan them one by one with --project)')
    uses = places.uses(f)
    if open_:
        print(f'\n{len(open_)} empty {"screen" if len(open_) == 1 else "screens"}' + (f'. A scene is in {uses} {"place" if uses == 1 else "places"} already' if uses else '') + ':')
        wide = min(56, max(len(f'{p["file"]}:{p["line"]}') for p in open_))
        for kind in places.KINDS:
            for p in [p for p in open_ if p['kind'] == kind][:14]:
                note = f'   ({p["note"]})' if p['note'] else ''
                print(f'  {kind:<9} {p["file"]}:{p["line"]}'.ljust(wide + 14) + (hints.quote(p['words']) if p['words'] else 'open it to see the words') + note)
            if (more := sum(p['kind'] == kind for p in open_) - 14) > 0: print(f'  {kind:<9} and {more} more (--json lists them all)')
    elif found: print(f'\nEvery empty screen it found has a scene ({uses} {"place" if uses == 1 else "places"}).')
    else: print('\nNo empty screen found by its words or its conditions.')
    if missing:
        print('\nNot there at all, as far as the code says:')
        for m in missing: print(f'  {"+".join([m["kind"], *m.get("also", ())]):<13} {m["file"]}{":" + str(m["line"]) if m["line"] else ""}   {m["why"]}')
    if a.quiet: return 0
    if not want:
        if have: hints.next_step('look at the result', hints.command('check', *hints.at(f['root'])))
        else: hints.next_step('look yourself where this app shows a list, a search, or data from the network. What does it show when there is nothing? Then draw', draw)
        return 0
    hints.next_step('open these places. Leave out what is too small for a picture: a button, a form field, a line in a menu, a badge. '
                    + ('Then draw the scenes you need' if set(want) - have else 'The scenes are drawn already: put them in, then check')
                    + ('' if f['before'] else ', with the prop that fits this app'), draw if set(want) - have else hints.command('check', *hints.at(f['root'])))
    return 0


def draw(a):
    root = folder(a.project)
    if not root: return stop(f'There is no folder at {a.project} (looked from {Path.cwd().as_posix()}).')
    names = list(dict.fromkeys(ALSO.get(s.lower(), s.lower()) for s in a.scenes))
    if names == ['all']: names = list(places.KINDS)
    for s in names:
        if s not in scene.SCENES: return stop(f'There is no scene "{s}". The scenes: {", ".join(f"{k} ({v})" for k, v in SAY.items())}.' + near(s, scene.SCENES))
    if a.prop and a.prop not in scene.PROPS: return stop(f'There is no prop "{a.prop}". The props: {", ".join(scene.PROPS)}.' + near(a.prop, scene.PROPS))
    if a.colour and not project.as_hex(a.colour): return stop(f'"{a.colour}" is not a colour. Write it like this: --colour "#E5484D"')
    f = project.facts(root)
    look = dict(f['look'])
    if a.prop: look['prop'] = a.prop
    if a.colour: look['colour'] = project.as_hex(a.colour)
    if a.radius is not None: look['radius'] = a.radius
    kind = {'html': 'svg'}.get(a.as_, a.as_) or (f['kind'] if not f['before'] else 'svg' if f['before'][0][0].suffix == '.svg' else f['kind'])
    to = Path(a.to) if a.to else (f['before'][0][0].parent if f['before'] else f['root'] / (f['home'] if kind == f['kind'] else project.home(f['root'], f['files'], kind)))
    old = {m[1]: (p, m[2]) for p, m in f['before'] if p.parent.resolve() == to.resolve()}
    again = [k for k, (_, was) in old.items() if k not in names and was != look]           # the little one looks the same everywhere
    to.mkdir(parents=True, exist_ok=True)
    print(f'colour {look["colour"]}, corners {look["radius"]:g} px, prop "{look["prop"]}"')
    for k in names + again:
        p = to / forms.file_name(k, kind, f['style'])
        if p.exists() and not forms.read_mark(project.read(p)[:700]): return stop(f'{hints.shown(p)} is there already, and it is not from blankling. Nothing was changed. Choose another folder: --to')
        text = forms.write(k, look, kind, f['style'])
        p.write_text(text, encoding='utf-8', newline='\n') if sys.version_info >= (3, 10) else p.write_bytes(text.encode('utf-8'))
        print(f'  {hints.shown(p):<52} {len(text.encode()) / 1000:.1f} KB   {"drawn again, to match" if k in again else forms.ABOUT[k].format(prop=look["prop"])}')
    if a.quiet: return 0
    line, element = forms.usage(names[0], kind, f['style'], '..' if kind != 'svg' else to.relative_to(f['root']).as_posix() if f['root'] in to.resolve().parents else to.as_posix())
    guide = hints.shown(hints.HERE.parent / 'references' / 'screens.md')
    print('\nUse it like this:' + (f'\n  {line.replace("../", "./" + to.name + "/")}   (the path depends on the file)' if line else '') + f'\n  {element}' + ('   (the path depends on the page, and on the folder that is served)' if not line else ''))
    hints.next_step(f'put each scene where the bare line is now, with one short sentence and one button that really works. {guide} has the words and an example for every screen. Then check', hints.command('check', *hints.at(f['root'])))
    return 0


def near(said, names):
    close = difflib.get_close_matches(said, names, 1, .5)
    fits = project.ENGLISH.get(said.lower()) if 'box' in names else None
    return f' For "{said.lower()}" there is {fits}.' if fits else f' Did you mean {close[0]}?' if close else ''


def main(argv=None):
    hints.plain_output()
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(prog='blankling.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--version', action='version', version=f'blankling {forms.VERSION}')
    sub = parser.add_subparsers(dest='what')
    for name, about in (('scan', 'where the empty screens are'), ('draw', 'draws scenes into the project'), ('check', 'looks at the result')):
        s = sub.add_parser(name, help=about)
        s.add_argument('--project', default='.', help='the folder of the app, if it is not this one')
        s.add_argument('--quiet', action='store_true', help='facts only, no next step')
        if name == 'draw':
            s.add_argument('scenes', nargs='+', help=', '.join(scene.SCENES) + ', or all')
            s.add_argument('--prop', help='what the little one has with it: ' + ', '.join(scene.PROPS))
            s.add_argument('--colour', '--color', help='the accent colour, if the one that was found is wrong')
            s.add_argument('--radius', type=float, help='how round the corners are, in px')
            s.add_argument('--as', dest='as_', choices=('react', 'vue', 'svelte', 'svg', 'html'), help='what to write, if it is not the framework of the project')
            s.add_argument('--to', help='another folder')
        else: s.add_argument('--json', action='store_true', help='for programs')
        if name == 'check': s.add_argument('--sheet', help='where to save the picture (default: the temporary folder)')
    if argv and argv[0] not in ('scan', 'draw', 'check') and not argv[0].startswith('-'):
        guess = near(argv[0], ('scan', 'draw', 'check')) or (f' Did you mean draw {argv[0]}?' if ALSO.get(argv[0], argv[0]) in scene.SCENES else '')
        return stop(f'There is no command "{argv[0]}". The commands: scan, draw, check.{guess}')
    a = parser.parse_args(argv)
    if not a.what:
        print(__doc__.split('\n\n')[0].strip())
        hints.next_step('see where the empty screens are, in the folder of the app', hints.command('scan'))
        return 0
    if a.what == 'check':
        import check
        return check.run(a)
    return dict(scan=scan, draw=draw)[a.what](a)


if __name__ == '__main__': sys.exit(main())
