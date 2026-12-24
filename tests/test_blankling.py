"""python3 -m unittest discover tests"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / 'skills' / 'blankling'
TOOL = SKILL / 'scripts' / 'blankling.py'
sys.dont_write_bytecode = True
sys.path.insert(0, str(SKILL / 'scripts'))
import check  # noqa: E402
import colour  # noqa: E402
import forms  # noqa: E402
import hints  # noqa: E402
import places  # noqa: E402
import project  # noqa: E402
import scene  # noqa: E402

LOOK = dict(colour='#E5484D', radius=12, prop='pan')
MANY = ['#5B8DEF', '#22A06B', '#F5A524', '#EAB308', '#E5484D', '#8B5CF6', '#EC4899', '#06B6D4', '#84CC16', '#111111', '#FFFFFF', '#777777', '#00FF00', '#0000FF', '#FFFF00', '#3B1710']


class Folder(unittest.TestCase):
    """A small project in a folder with a space and letters that are not English."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve() / 'my app 空'
        self.root.mkdir()

    def tearDown(self): self.tmp.cleanup()

    def put(self, **files):
        for name, text in files.items(): self.file(name, text)

    def file(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')
        return p

    def react(self, app, **more):
        self.file('package.json', json.dumps(dict(name='recipe-box', dependencies=dict(react='19', **more))))
        return self.file('src/App.jsx', app)

    def run_tool(self, *args, code=0):
        done = subprocess.run([sys.executable, str(TOOL), *args], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=110, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
        out = done.stdout.decode('utf-8') + done.stderr.decode('utf-8')
        if code is not None: self.assertEqual(done.returncode, code, out)
        return out

    def scan(self):
        found, missing = places.scan(project.facts(self.root))
        return [(p['kind'], p['file'], p['line']) for p in found], [(m['kind'], m['file']) for m in missing], found


class Drawings(unittest.TestCase):
    def test_every_scene_with_every_prop(self):
        for prop in scene.PROPS:
            for name in scene.SCENES:
                text = scene.svg(name, colour.palette('#5B8DEF'), 10, prop)
                ET.fromstring(text)
                self.assertLess(len(text), 10_000, (name, prop))

    def test_every_form_is_small_and_remembers_what_it_was_drawn_from(self):
        for kind in ('react', 'vue', 'svelte', 'svg'):
            for name in scene.SCENES:
                text = forms.write(name, LOOK, kind, {})
                self.assertLess(len(text), 10_000)
                self.assertIn('prefers-reduced-motion', text)
                self.assertEqual(forms.read_mark(text), (forms.VERSION, name, LOOK))
                if kind == 'svg': ET.fromstring(text)

    def test_what_stands_still_is_the_first_and_the_last_moment(self):
        """Everything that moves comes back to where it stands without motion, or is invisible then."""
        for name in scene.SCENES:
            css = '\n'.join(scene.draw(name, colour.palette('#5B8DEF'))[0])
            for frames in re.findall(r'@keyframes [\w-]+\{(.*?\})\}', css):
                ends = re.search(r'(?:^|\})(?:0%(?:,[\d.%,]*)?100%)\{(\w+):([^}]*)\}', re.sub(r'0%,((?:[\d.]+%,)*)100%', lambda m: f'0%,{m[1]}100%', frames))
                if name == 'loading' or not ends: continue
                self.assertTrue(ends[2] in ('none', '0', 'scaleY(1)', 'scaleY(-.86)', 'translate(4px,0)'), (name, frames))

    def test_names_belong_to_their_scene(self):
        for name in scene.SCENES:
            text = scene.svg(name, colour.palette('#5B8DEF'))
            for c in re.findall(r'class="([^"]*)"|id="([^"]*)"|@keyframes ([\w-]+)', text):
                for part in ' '.join(c).split(): self.assertTrue(part.startswith(f'bl-{name}'), part)

    def test_only_loading_never_rests(self):
        for name in scene.SCENES: self.assertEqual('infinite' in scene.svg(name, colour.palette('#5B8DEF')), name == 'loading')

    def test_jsx_has_no_html_attributes(self):
        for name in scene.SCENES:
            text = forms.write(name, LOOK, 'react', dict(ts=True))
            self.assertNotRegex(text, r'\s(class|stroke-width|stroke-linecap|clip-path|style)="')
            self.assertEqual(text.count('{'), text.count('}'))

    def test_the_shape_follows_the_project(self):
        one = lambda r: scene.svg('empty', colour.palette('#5B8DEF'), r)
        self.assertEqual(len({one(0), one(8), one(20)}), 3)
        ET.fromstring(one(400)); ET.fromstring(one(-3))


class Colours(unittest.TestCase):
    def test_eyes_can_be_seen_on_every_colour(self):
        for c in MANY:
            p = colour.palette(c)
            self.assertGreater(colour.contrast(p['ink'], p['body']), 4.5, c)

    def test_nobody_disappears_on_white_or_black(self):
        for c in MANY:
            p = colour.palette(c)
            for page in ('#FFFFFF', '#1C1C1E', '#000000'): self.assertGreater(colour.contrast(p['body'], page), 1.2, (c, page))

    def test_the_hue_stays(self):
        for c in MANY[:9]:
            was, now = colour.oklch(c)[2], colour.oklch(colour.palette(c)['body'])[2]
            self.assertLess(min(abs(was - now), 360 - abs(was - now)), 12, c)

    def test_every_way_to_write_a_colour(self):
        for text, code in (('#E5484D', '#E5484D'), ('#fff', '#FFFFFF'), ('rgb(229, 72, 77)', '#E5484D'), ('oklch(0.6268 0.1330 159.56)', '#22A06B'), ('oklch(62.68% 0.1330 159.56)', '#22A06B'), ('0 0% 100%', '#FFFFFF'), ('hsl(0 100% 50%)', '#FF0000')):
            got = project.as_hex(text)
            self.assertTrue(all(abs(a - b) < .03 for a, b in zip(colour.rgb(got), colour.rgb(code))), (text, got))
        self.assertIsNone(project.as_hex('red-ish')); self.assertIsNone(project.as_hex('inherit'))


class Facts(Folder):
    def colour(self, **files):
        self.put(**files)
        return project.facts(self.root)['colour'][0]

    def test_shadcn(self): self.assertEqual(self.colour(**{'src/index.css': ':root{--accent: 210 40% 96%; --primary: 0 72% 51%; --primary-foreground: 0 0% 98%}'}), '#DC2828')
    def test_tailwind_config(self): self.assertEqual(self.colour(**{'tailwind.config.js': "module.exports={theme:{extend:{colors:{brand:{50:'#fdf3ef',500:'#d86a39',900:'#6e3124'}}}}}"}), '#D86A39')
    def test_tailwind_classes(self): self.assertEqual(self.colour(**{'src/A.jsx': '<a className="bg-indigo-600 text-white"/><b className="bg-indigo-600"/><i className="text-red-500 bg-red-500"/>'}), '#6366F1')
    def test_the_colour_of_the_buttons(self):
        """What the app calls primary is not always what its buttons look like."""
        self.file('tailwind.config.js', "colors:{primary:{500:'#22c55e',600:'#16a34a'}}"); self.file('src/style.css', '.btn-primary {\n  @apply bg-primary-600 hover:bg-primary-700;\n}')
        self.assertEqual(project.facts(self.root)['colour'], ('#16A34A', 'the colour of the buttons', 'src/style.css:1'))
        self.file('index.html', '<b class="text-teal-500 bg-teal-500 bg-teal-500"></b><button class="w-full bg-indigo-600">A</button><button class="bg-indigo-600">B</button><button class="bg-rose-600">Delete</button>')
        self.assertEqual(project.facts(self.root)['colour'][0], '#4F46E5')
    def test_variable_of_a_variable(self): self.assertEqual(self.colour(**{'a.css': ':root{--teal:#0f766e;--primary: var(--teal)}'}), '#0F766E')
    def test_most_used(self): self.assertEqual(self.colour(**{'a.css': '.b{background:#007bff}.c{background:#007bff}.d{color:#ff0000}'}), '#007BFF')
    def test_none(self):
        self.file('index.html', '<p>hi</p>')
        f = project.facts(self.root)
        self.assertIsNone(f['colour'][0]); self.assertEqual(f['look'], dict(colour=project.FALLBACK, radius=8, prop='box'))

    def test_corners(self):
        for css, r in (('--radius: 0.75rem', 12), ('border-radius: 6px', 6), ('border-radius: 50%', None)):
            self.file('a.css', f'.a{{{css}}}')
            self.assertEqual(project.facts(self.root)['radius'][0], r, css)

    def test_how_components_are_written(self):
        self.react('export default function App() {\n  const a = 1\n  return a\n}')
        self.file('src/components/user-card.tsx', "import x from 'y'\nexport function UserCard() {\n  const b = 2\n}")
        self.file('src/components/side-bar.tsx', "export function SideBar() {}")
        s = project.facts(self.root)['style']
        self.assertTrue(s['ts'] and s['kebab'] and not s['semi'] and not s['default'])
        self.assertEqual(forms.file_name('notfound', 'react', s), 'not-found-scene.tsx')

    def guess(self, name, said='', title='', readme='', files=('App',)):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d, name); (root / 'src').mkdir(parents=True)
            (root / 'package.json').write_text(json.dumps(dict(name=name, description=said, dependencies=dict(react='19'))), encoding='utf-8')
            if title: (root / 'index.html').write_text(f'<title>{title}</title>', encoding='utf-8')
            if readme: (root / 'README.md').write_text(readme, encoding='utf-8')
            for f in files: (root / 'src' / f'{f}.jsx').write_text('export default () => null', encoding='utf-8')
            f = project.facts(root)
            self.assertEqual(f['look']['prop'], (f['props'] or ['box'])[0])
            return f['look']['prop']

    def test_the_prop_fits(self):
        for name, said, prop in (('a', 'A recipe manager', 'pan'), ('a', 'habit tracker', 'plant'), ('a', 'todo list', 'checklist'), ('a', 'A simple to-do list', 'checklist'), ('a', 'expense tracker', 'coin'), ('a', 'chat for teams', 'bubble'),
                                 ('trailbook', 'Save the hikes you love', 'suitcase'), ('grocery-list', '', 'bag'), ('weatherapp', '', 'cloud'), ('todolist', '', 'checklist'), ('petshop', '', 'bowl'), ('campus', 'Pick your courses', 'book'), ('player', 'A video player', 'film'),
                                 ('salon', 'Booking for hair salons', 'calendar'), ('stay', 'Hotel booking', 'suitcase'), ('a', 'Issue tracker for developers', 'checklist'), ('a', 'Project management for teams', 'checklist')):
            self.assertEqual(self.guess(name, said), prop, (name, said))
        for title, prop in (('徒步记录', 'suitcase'), ('我的菜谱', 'pan'), ('宠物领养', 'bowl'), ('天气预报', 'cloud'), ('待办清单', 'checklist')): self.assertEqual(self.guess('a', title=title), prop, title)

    def test_not_sure_is_a_box(self):
        """The names and texts that come with a new project say nothing, and neither does one file."""
        start = 'This project was bootstrapped with [Create React App](https://github.com/facebook/create-react-app).\n\nIn the project directory, you can run the app in the development mode.\n\nYou can learn more in the [documentation](https://example.com/docs). Take a look at the following resources.\n'
        for name in ('vite-project', 'vue-project', 'my-project', 'my-app', 'frontend'): self.assertEqual(self.guess(name, title='Vite + React', readme=start), 'box', name)
        for files in (['ImageUpload'], ['Favorites', 'Login'], ['OrderForm', 'Users']): self.assertEqual(self.guess('acme', files=files), 'box', files)
        self.assertEqual(self.guess('sleepy', 'Helps people sleep better'), 'box')
        self.react('export default () => null'); self.file('package.json', '{"name":"my-app","dependencies":{"react":"19"}}')
        self.assertIn('not sure, so box', self.run_tool('scan'))

    def test_no_app_in_this_folder(self):
        """The wrong folder: say so, and do not suggest to draw something there."""
        for name, text in ((None, ''), ('notes.txt', 'hello'), ('tool.py', 'print(1)')):
            if name: self.file(name, text)
            out = self.run_tool('scan', code=2)
            self.assertIn('There is no app in', out); self.assertIn('--project', out); self.assertNotIn(' draw ', out)
        self.file('index.html', '<ul id="list"></ul>'); self.assertNotIn('There is no app', self.run_tool('scan'))
        (self.root / 'index.html').unlink(); self.file('package.json', '{"dependencies":{"lit":"3"}}'); self.assertNotIn('There is no app', self.run_tool('scan'))

    def test_a_word_for_a_prop(self):
        self.react('export default () => null')
        self.assertIn('For "dog" there is bowl', self.run_tool('draw', 'empty', '--prop', 'dog', code=2))

    def test_many_files_do_not_outvote_the_name(self):
        self.assertEqual(self.guess('bookmarks', files=['VerifyEmail', 'EmailForm', 'EmailCard', 'EmailList', 'MailIcon']), 'folder')
        self.assertEqual(self.guess('acme', files=['ProductList', 'ProductForm', 'Cart', 'Login']), 'bag')

    def test_app_in_a_subfolder(self):
        self.file('package.json', '{"name":"all"}'); self.file('web/package.json', '{"dependencies":{"svelte":"^4.2.0"}}'); self.file('web/src/App.svelte', '<p>x</p>')
        f = project.facts(self.root)
        self.assertEqual((f['root'].name, f['kind'], f['style']['svelte']), ('web', 'svelte', 4))


class Scan(Folder):
    def test_react(self):
        self.react('''import { useState } from 'react'
// No data here in a comment
export default function App({ user }) {
  const [items] = useState([])
  if (loading) {
    return <p>Loading recipes...</p>
  }
  if (error) return <p>Something went wrong</p>
  console.error('Failed to load')
  toast.error('Failed to load')
  return (
    <div>
      <button disabled={loading}>{loading ? 'Loading...' : 'Go'}</button>
      <Button
        onClick={go}
      >
        {isLoading ? <Spinner /> : 'Save'}
      </Button>
      {items.length > 0 ? (
        <ul>{items.map(i => <li>{i}</li>)}</ul>
      ) : (
        <p>No recipes.</p>
      )}
      {found.length === 0 && <p>No results found</p>}
    </div>
  )
}''')
        got, missing, _ = self.scan()
        self.assertEqual(got, [('loading', 'src/App.jsx', 5), ('error', 'src/App.jsx', 8), ('empty', 'src/App.jsx', 21), ('search', 'src/App.jsx', 24)])
        self.assertEqual(missing, [])

    def test_nothing_is_shown(self):
        self.react('export default function App({ notes }) {\n  return <ul>{notes.map(n => <li>{n}</li>)}</ul>\n}\nconst tabs = ["a"]\nconst T = () => <nav>{tabs.map(t => <a>{t}</a>)}</nav>')
        self.assertEqual(self.scan()[1], [('empty', 'src/App.jsx')])

    def test_no_page_for_a_wrong_address(self):
        self.react('export default () => <Routes>\n<Route path="/" element={<Home />} />\n</Routes>', **{'react-router-dom': '6'})
        self.assertEqual(self.scan()[1], [('notfound', 'src/App.jsx')])
        self.react('export default () => <Routes>\n<Route path="*" element={<Nope />} />\n</Routes>')
        got, missing, _ = self.scan()
        self.assertEqual((got, missing), ([('notfound', 'src/App.jsx', 2)], []))

    def test_vue(self):
        self.file('package.json', '{"dependencies":{"vue":"3"}}')
        self.file('src/List.vue', '''<script setup>
const error = ref(null)
const states = { error: { a: 1 } }
</script>
<template>
  <p v-if="loading">Please wait</p>
  <ul v-else-if="items.length > 0">
    <li v-for="i in items">{{ i }}</li>
  </ul>
  <p v-else>暂无数据</p>
</template>
<style>
.error { color: red }
.loading-enter { opacity: 0 }
</style>''')
        self.assertEqual(self.scan()[0], [('loading', 'src/List.vue', 6), ('empty', 'src/List.vue', 10)])

    def test_svelte(self):
        self.file('package.json', '{"dependencies":{"svelte":"5"}}')
        self.file('src/A.svelte', '{#await load()}\n  <p>Loading...</p>\n{:then all}\n  {#each all as one}<p>{one}</p>{:else}<p>Nothing here yet</p>{/each}\n{:catch e}\n  <p>Could not load the notes</p>\n{/await}')
        self.assertEqual([k for k, _, _ in self.scan()[0]], ['loading', 'empty', 'error'])

    def test_plain_javascript(self):
        self.file('index.html', '<title>404</title><ul id="list"></ul>\n<p id="none" hidden>No tasks yet</p>')
        self.file('app.js', "const list = document.querySelector('#list')\nif (!tasks.length) {\n  list.innerHTML = '<li>No tasks match your search</li>'\n}\nif (password.length === 0) return\nthrow new Error('Not found')")
        self.assertEqual(self.scan()[0], [('search', 'app.js', 2), ('empty', 'index.html', 2)])

    def test_other_languages(self):
        for words, kind in (('没有找到相关内容', 'search'), ('加载中…', 'loading'), ('网络异常，请重试', 'offline'), ('页面不存在', 'notfound'), ('全部完成', 'done'), ('暂无订单', 'empty'), ('加载失败', 'error'), ('Keine Ergebnisse', 'search')):
            self.file('index.html', f'<p>{words}</p>')
            self.assertEqual([k for k, _, _ in self.scan()[0]], [kind], words)

    def test_places_that_are_no_places(self):
        self.react('export default () => <main>\n<h1>Get started</h1>\n<p>No credit card needed</p>\n<p>An empty room is a start</p>\n<input placeholder="No results" />\n<p>{n.length === 1 ? "one" : "many"}</p>\n</main>')
        self.file('src/App.test.jsx', 'it("x", () => <p>No results</p>)'); self.file('node_modules/a/index.html', '<p>No results</p>')
        self.assertEqual(self.scan()[0], [])

    def test_a_screen_that_says_the_wrong_thing(self):
        self.react("export default () => {\n  try { setMeals(await load()) }\n  catch (e) {\n    console.log(e)\n    setMeals([])\n  }\n  return meals.length === 0 ? <p>No meals found</p> : <b />\n}")
        got, missing, _ = self.scan()
        self.assertEqual((got, missing), ([('search', 'src/App.jsx', 7)], [('error', 'src/App.jsx')]))

    HIKES = """import { useEffect, useState } from 'react'
export default function Hikes({ onAdd }) {
  const [hikes, setHikes] = useState(null)
  const [error, setError] = useState(null)
%s
  useEffect(() => { load() }, [])
%s
  if (!hikes) return <p>One moment</p>
  if (hikes.length === 0) return <div><p>No hikes yet.</p><button onClick={onAdd}>Add a hike</button></div>
  return <ul>{hikes.map(h => <li key={h.id}>{h.name}</li>)}</ul>
}"""
    CHAIN = "  const load = () => fetch('/api/hikes').then(r => r.json()).then(setHikes).catch(setError)"
    TRY = "  const load = async () => {\n    try {\n      setHikes(await (await fetch('/api/hikes')).json())\n    } catch (e) {\n      setError(e)\n    }\n  }"

    def missing(self, load, screen):
        self.react(self.HIKES % (load, screen))
        return [m for m in self.scan()[1] if m[0] == 'error']

    def test_a_failure_that_is_shown_is_not_missing(self):
        """However it is written: nobody should be told to build a second error screen."""
        again = '<button className="btn" onClick={() => { setError(null); load() }}>Try again</button>'
        for load in (self.CHAIN, self.TRY, self.CHAIN.replace('setError)', "e => setError('Could not load'))")):
            for screen in (f'  if (error) return <div><ErrorScene /><p>Your hikes did not load.</p>{again}</div>',
                           f'  if (error) return <div><p>Your hikes did not load.</p>{again}</div>',
                           f'  if (error) {{\n    return (\n      <div>\n        <p>Your hikes did not load.</p>\n        {again}\n      </div>\n    )\n  }}'):
                self.assertEqual(self.missing(load, screen), [], load + screen)
        self.assertEqual(self.missing(self.CHAIN.replace('setError', 'setFailed'), f'  const [failed, setFailed] = useState(null)\n  if (failed) return <div><p>Your hikes did not load.</p>{again}</div>'), [])

    def test_a_failure_that_nobody_sees_is_missing(self):
        """Not caught at all, caught and thrown away, or kept without ever being shown."""
        for load in (self.CHAIN.replace('.catch(setError)', ''), self.CHAIN.replace('setError)', '() => {})'), self.CHAIN.replace('setError)', 'console.error)'), self.CHAIN, self.TRY):
            self.assertEqual(self.missing(load, ''), [('error', 'src/App.jsx')], load)

    def test_the_same_in_vue(self):
        self.file('package.json', '{"dependencies":{"vue":"3"}}')
        page = """<script setup>
const hikes = ref(null), failed = ref(false)
async function load() {
  try { hikes.value = await (await fetch('/api/hikes')).json() } catch { %s }
}
</script>
<template>
%s
  <p v-if="hikes && !hikes.length">No hikes yet</p>
  <p v-if="loading">Loading</p>
</template>"""
        self.file('src/Hikes.vue', page % ('failed.value = true', '  <div v-if="failed"><p>Your hikes did not come.</p><button @click="load">Try again</button></div>'))
        self.assertEqual(self.scan()[1], [])
        for load, screen in (('failed.value = true', ''), ('console.log(1)', '')):
            self.file('src/Hikes.vue', page % (load, screen))
            self.assertEqual(self.scan()[1], [('error', 'src/Hikes.vue')])

    def test_words_of_a_failure_are_read(self):
        """The scan shows the words when there are some."""
        for words in ('Your hikes did not load.', "The list didn't load", 'Failed to load hikes'):
            self.react(f'export default () => {{\n  if (error) return <div><p>{words}</p><button onClick={{load}}>Try again</button></div>\n  return <main />\n}}')
            self.assertEqual(self.scan()[0], [('error', 'src/App.jsx', 2)])
            out = self.run_tool('scan')
            self.assertIn(f'"{words}"', out)
            self.assertNotIn('open it to see the words', out)

    DOGS = """import Spinner from './components/Spinner'
export default function Dogs() {
  const { dogs, loading } = useDogs()
  const [search, setSearch] = useState('')
  if (loading) return <Spinner />
%s
  const visible = dogs.filter(d => d.name.includes(search))
  return visible.length ? <ul>{visible.map(d => <li key={d.id}>{d.name}</li>)}</ul> : <p>No match</p>
}"""

    def test_nothing_at_all_is_not_no_match(self):
        """Nobody has typed anything, and the screen says "no match"."""
        self.file('src/components/Spinner.jsx', 'export default function Spinner() { return <div className="spinner" /> }')
        self.react(self.DOGS % ''); self.assertEqual(self.scan()[1], [('empty', 'src/App.jsx')])
        for looked in ('  if (!dogs.length) return <p>No dogs yet</p>', '  if (dogs.length === 0) return <EmptyScene />'):
            self.react(self.DOGS % looked); self.assertEqual(self.scan()[1], [], looked)
        self.react((self.DOGS % '').replace('Dogs() {', 'Dogs({ dogs, loading }) {').replace('  const { dogs, loading } = useDogs()\n', '')); self.assertEqual(self.scan()[1], [])
        self.file('package.json', '{"dependencies":{"vue":"3"}}'); (self.root / 'src/App.jsx').unlink()
        page = """<script setup>
const dogs = ref([]), search = ref('')
const visible = computed(() => dogs.value.filter(d => d.name.includes(search.value)))
</script>
<template>
%s  <ul v-if="visible.length"><li v-for="d in visible" :key="d.id">{{ d.name }}</li></ul>
  <p v-else>No match</p>
</template>"""
        self.file('src/Dogs.vue', page % ''); self.assertEqual(self.scan()[1], [('empty', 'src/Dogs.vue')])
        self.file('src/Dogs.vue', page % '  <p v-if="!dogs.length">No dogs yet</p>\n'); self.assertEqual(self.scan()[1], [])

    def test_a_thing_that_does_not_exist(self):
        """/dogs/99, and the page stays white."""
        page = "export default function Dog() {\n  const { id } = useParams()\n  const dog = find(id)\n  if (!dog) return %s\n  return <h1>{dog.name}</h1>\n}"
        self.react(page % 'null'); self.assertEqual(self.scan()[1], [('notfound', 'src/App.jsx')])
        self.react(page % '<p>This dog is not here</p>'); self.assertEqual(self.scan()[1], [])
        self.react((page % 'null').replace('useParams()', 'props')); self.assertEqual(self.scan()[1], [])

    def test_an_error_that_nobody_listens_to(self):
        self.file('src/hooks/useDogs.js', 'export function useDogs() {\n  const [error, setError] = useState(null)\n  useEffect(() => { fetch("/dogs").then(setDogs).catch(setError) }, [])\n  return { dogs, loading, error, reload }\n}')
        page = 'export default function Dog() {\n  const { %s } = useDogs()\n  if (loading) return <p>Loading</p>\n%s  return <h1>{dogs[0].name}</h1>\n}'
        self.react(page % ('dogs, loading', '')); self.assertEqual(self.scan()[1], [('error', 'src/App.jsx')])
        self.react(page % ('dogs, loading, error', '  if (error) return <p>It broke</p>\n')); self.assertEqual(self.scan()[1], [])
        self.react('export default function Count() {\n  const { dogs } = useDogs()\n  return <b>{dogs.length}</b>\n}'); self.assertEqual(self.scan()[1], [])

    def test_all_read_is_done(self):
        for words in ('You have read all your messages.', "You've seen every photo", 'All messages are read'):
            self.react(f'export default () => <div>{{!unread.length && <p>{words}</p>}}</div>')
            self.assertEqual([p[0] for p in self.scan()[0]], ['done'], words)

    TWO = '{hikes.length === 0 ? %s : found.length === 0 ? %s : <ul>{found.map(h => <li key={h.id}>{h.name}</li>)}</ul>}'

    def kinds(self, body):
        self.react(f'export default function Hikes() {{\n  return <main>\n    {body}\n  </main>\n}}')
        return [(p[0], p[2]) for p in self.scan()[0]]

    def test_two_screens_on_one_line(self):
        """`a ? <p>No data</p> : b ? <p>No results</p> : <ul>`: every kind once, the same as on lines of their own."""
        both = [('empty', 3), ('search', 3)]
        for one, two in (('<p>No data</p>', '<p>No results</p>'), ('<Blank />', '<NoMatch />'), ('<p>Get going</p>', '<p>No results</p>')): self.assertEqual(sorted(self.kinds(self.TWO % (one, two))), both, one)
        self.assertEqual(sorted(self.kinds("<p>{hikes.length === 0 ? 'No data' : 'No results'}</p>")), both)
        self.assertEqual(sorted(self.kinds('{!hikes.length && <p>No hikes yet</p>}{hikes.length > 0 && !found.length && <p>No results</p>}')), both)
        self.assertEqual(sorted(k for k, _ in self.kinds('{error ? <p>Something went wrong</p> : loading ? <p>Loading...</p> : ' + (self.TWO % ('<p>No data</p>', '<p>No results</p>'))[1:])), ['empty', 'error', 'loading', 'search'])
        self.assertEqual([k for k, _ in self.kinds((self.TWO % ('<p>No data</p>', '<p>No results</p>')).replace('? <p>', '? (\n<p>').replace('</p> :', '</p>\n) :'))], ['empty', 'search'])
        self.file('package.json', '{"dependencies":{"vue":"3"}}'); (self.root / 'src/App.jsx').unlink()
        self.file('src/Hikes.vue', '<template>\n  <p v-if="!hikes.length">No data</p><p v-else-if="!found.length">No results</p><ul v-else />\n</template>')
        self.assertEqual(sorted(p[0] for p in self.scan()[0]), ['empty', 'search'])

    def test_one_screen_on_one_line_stays_one(self):
        """The same kind twice, or a title and the line under it."""
        self.assertEqual(self.kinds('{hikes.length === 0 ? <p>No hikes yet</p> : trails.length === 0 ? <p>No trails yet</p> : <ul />}'), [('empty', 3)])
        self.assertEqual(self.kinds('{found.length === 0 && <div><h3>No results</h3><p>There is nothing here yet. Need help?</p></div>}'), [('search', 3)])
        self.assertEqual(self.kinds('{error && <div><h3>Something went wrong</h3><p>Check your connection and try again.</p></div>}'), [('error', 3)])
        self.assertEqual(self.kinds('{found.length === 0 ? <p>No hikes yet</p> : <ul />}'), [('empty', 3)])

    def test_a_scene_counts_only_for_its_own_screen(self):
        """"No data" has a scene now. The bare "No results" next to it has not."""
        scene_, bare = '<div><EmptyScene /><p>No data</p></div>', '<p>No results</p>'
        done = lambda: {p['kind']: p['done'] for p in self.scan()[2]}
        for body in (self.TWO % (scene_, bare), (self.TWO % (scene_, bare)).replace('? <', '? (\n<').replace('> :', '>\n) :')):
            self.kinds(body); self.assertEqual(done(), dict(empty=True, search=False), body)
        self.kinds(self.TWO % ('<p>No data</p>', '<div><SearchScene /><p>No results</p></div>')); self.assertEqual(done(), dict(empty=False, search=True))
        self.kinds(self.TWO % (scene_, '<div><SearchScene /><p>No results</p></div>')); self.assertEqual(done(), dict(empty=True, search=True))
        self.kinds(self.TWO % (scene_, bare)); self.run_tool('draw', 'empty')
        self.assertRegex(self.run_tool('check', code=None), r'No scene yet \(1\): src/App\.jsx:3 \(search\)')

    def test_a_spinner_that_nobody_uses(self):
        self.file('src/components/Spinner.jsx', 'export default function Spinner() { return <div className="spinner" /> }')
        self.react("import Spinner from './components/Spinner'\nexport default () => ready ? <main /> : <Spinner />")
        self.assertEqual([p['note'] for p in self.scan()[2] if 'Spinner' in p['file']], [''])
        self.react('export default () => <main />')
        self.assertEqual([p['note'] for p in self.scan()[2] if 'Spinner' in p['file']], [places.UNUSED])
        self.run_tool('draw', 'empty'); self.react("import EmptyScene from './components/blankling/EmptyScene'\nexport default () => items.length === 0 ? <div><EmptyScene /><p>No items yet</p><a href='/new'>Add one</a></div> : <main />")
        out = self.run_tool('check', code=None)      # not every machine has a browser
        self.assertIn('Not used by any other file: src/components/Spinner.jsx', out); self.assertNotIn('No scene yet', out)

    def test_check_your_connection_belongs_to_the_error(self):
        self.react("export default () => {\n  if (error) return (\n    <div>\n      <h2>We could not load the dogs</h2>\n      <p>Check your connection and try again.</p>\n    </div>\n  )\n  return <main />\n}")
        self.assertEqual([p[0] for p in self.scan()[0]], ['error'])

    def test_a_button_later_on_the_line(self):
        """The condition stands before the button, not inside it."""
        self.react('export default () => {\n  if (error) return <div><p>It broke</p><button onClick={load}>Try again</button></div>\n  return <button>{error ? <b>Failed to load</b> : "Go"}</button>\n}')
        self.assertEqual(self.scan()[0], [('error', 'src/App.jsx', 2)])

    def test_messages_that_go_away_are_no_screens(self):
        self.file('index.html', '<p id="a"></p>')
        self.file('app.js', "const box = document.body\nshowTemporaryMessage(`Item not found for deletion.`, 'error')\nbox.innerHTML = '<p>All debts have been settled.</p>'")
        self.assertEqual(self.scan()[0], [('done', 'app.js', 3)])

    def test_a_skeleton_stays(self):
        self.react('export default () => loading ? (\n  <div className="animate-pulse" />\n) : <p>Hi</p>')
        self.assertIn('keep it', self.scan()[2][0]['note'])


class Draw(Folder):
    def test_into_the_project(self):
        self.react('export default function App() {\n  if (!items.length) return <p>No recipes yet</p>;\n}')
        self.file('src/index.css', ':root{--primary:#22A06B;--radius:16px}')
        out = self.run_tool('draw', 'empty', '404', '--prop', 'pan')
        text = (self.root / 'src/components/blankling/EmptyScene.jsx').read_text(encoding='utf-8')
        self.assertEqual(forms.read_mark(text)[2], dict(prop='pan', colour='#22A06B', radius=16.0))
        self.assertTrue((self.root / 'src/components/blankling/NotFoundScene.jsx').is_file())
        self.assertIn('Suggested next step', out)

    def test_the_little_one_stays_the_same(self):
        self.react('export default function App() {}')
        self.run_tool('draw', 'empty', '--prop', 'cup', '--color', '#8B5CF6', '--radius', '4')
        self.run_tool('draw', 'error')
        read = lambda n: forms.read_mark((self.root / f'src/components/blankling/{n}Scene.jsx').read_text(encoding='utf-8'))[2]
        self.assertEqual(read('Error'), dict(prop='cup', colour='#8B5CF6', radius=4.0))
        self.assertIn('drawn again', self.run_tool('draw', 'error', '--prop', 'pan'))
        self.assertEqual(read('Empty')['prop'], 'pan')

    def test_nothing_of_the_user_is_overwritten(self):
        self.react('export default function App() {}')
        mine = self.file('src/components/blankling/EmptyScene.jsx', 'mine')
        self.assertIn('not from blankling', self.run_tool('draw', 'empty', code=2))
        self.assertEqual(mine.read_text(encoding='utf-8'), 'mine')

    def test_wrong_words_get_an_answer(self):
        self.assertIn('Did you mean loading', self.run_tool('draw', 'loadin', code=2))
        self.assertIn('Did you mean pencil', self.run_tool('draw', 'empty', '--prop', 'pencl', code=2))
        self.assertIn('is not a colour', self.run_tool('draw', 'empty', '--colour', 'nice', code=2))
        self.assertIn('Did you mean scan', self.run_tool('scann', code=2))
        self.assertIn('There is no folder', self.run_tool('scan', '--project', 'nowhere', code=2))

    def test_plain_files_without_a_framework(self):
        self.file('index.html', '<p>No tasks yet</p>'); (self.root / 'assets').mkdir()
        self.assertIn('<img src="assets/blankling/empty.svg"', self.run_tool('draw', 'empty'))
        ET.parse(str(self.root / 'assets/blankling/empty.svg'))


class Check(Folder):
    SCREEN = '''import EmptyScene from './components/blankling/EmptyScene'
export default function App() {
  if (!items.length) return (
    <div>
      <EmptyScene />
      <h2>%s</h2>
      %s
    </div>
  )
}'''

    def make(self, words, button):
        self.react(self.SCREEN % (words, button))
        self.run_tool('draw', 'empty')
        out = subprocess.run([sys.executable, str(TOOL), 'check', '--json'], cwd=self.root, stdout=subprocess.PIPE, timeout=110)
        return json.loads(out.stdout)

    @unittest.skipUnless(check.find_browser(), 'no browser')
    def test_good(self):
        r = self.make('No recipes yet', '<button onClick={() => add({ a: 1 })}>Add a recipe</button>')
        self.assertEqual((r['status'], r['problems'], r['left']), ('good', [], []))
        self.assertGreater(Path(r['picture']).stat().st_size, 8000)

    @unittest.skipUnless(check.find_browser(), 'no browser')
    def test_a_button_that_is_too_long(self):
        r = self.make('No recipes yet', '<button onClick={add}>Add the very first recipe to your collection</button>')
        self.assertIn('does not fit', r['problems'][0]['what'])

    def test_words(self):
        see = lambda words, buttons, kind='empty': [w for w, _ in check.about_words(kind, words, buttons)]
        good = ('button', ' onClick={§}', 'Add')
        self.assertEqual(see(['No recipes yet'], [good]), [])
        self.assertEqual(see(['Loading your recipes'], [], 'loading'), [])
        self.assertIn('no button', see(['No recipes yet'], [])[0])
        self.assertIn('does nothing', see(['No recipes yet'], [('button', '', 'Add')])[0])
        self.assertIn('not how people talk', see(['Error 500: server error'], [good], 'error')[0])
        self.assertIn('no words', see([], [good])[0])

    def test_reading_the_words_around_a_scene(self):
        read = lambda text: [(t[0], t[2]) for t in check.beside(text, text.index('<S'))]
        self.assertEqual(read('<div><S /><h2>Nothing for “{query}”</h2><button onClick={() => { a({b: 1}) }}>Clear</button></div><p>Not this</p>'), [('h2', 'Nothing for “§”'), ('button', 'Clear')])
        self.assertEqual(read('<div><div class="art"><S /></div><p>One <b>two</b> three</p><a href="/">Home</a></div><p>Not this</p>'), [('p', 'One two three'), ('a', 'Home')])
        self.assertEqual(read('<div><S />\n<p>{t("none")}</p></div>'), [('p', '§')])
        self.assertEqual(read('<div><S /><p>\n{q.get("q") ? `Nothing for "${q.get("q")}"` : "No match"}\n</p></div>')[0][1][:11], 'Nothing for')

    def test_a_scene_that_nobody_uses(self):
        self.react('export default function App() {}')
        self.run_tool('draw', 'empty')
        self.assertIn('no screen uses it', self.run_tool('check', code=1))

    def test_nothing_drawn_yet(self):
        self.react('export default function App() {}')
        self.assertIn('no scenes in this project yet', self.run_tool('check', code=2))


class Hints(Folder):
    def test_the_commands_that_it_prints_can_be_run(self):
        """Exactly as printed, in the shell of this machine, from a folder with a space in its name."""
        self.react('export default function App() {\n  if (!items.length) return <p>No recipes yet</p>;\n}')
        said = self.run_tool('scan')
        shell = ['powershell', '-NoProfile', '-Command'] if os.name == 'nt' else ['sh', '-c']
        for _ in range(2):
            line = [l.strip() for l in said.splitlines() if l.startswith('  ') and 'blankling.py' in l][-1]
            done = subprocess.run(shell + [line + ('; exit $LASTEXITCODE' if os.name == 'nt' else '')], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=110)
            said = done.stdout.decode('utf-8', 'replace')
            self.assertIn(done.returncode, (0, 1), line + '\n' + done.stderr.decode('utf-8', 'replace'))
        self.assertIn('no screen uses it', said)

    def test_words_for_windows(self):
        self.assertEqual(hints.word('C:/My Apps/x.py', windows=True), '"C:/My Apps/x.py"')
        self.assertEqual(hints.word('C:\\a\\x.py', windows=True), 'C:\\a\\x.py')
        self.assertEqual(hints.python('C:/P F/python.exe', True, lambda n: None), '& "C:/P F/python.exe"')

    def test_the_guide_names_what_exists(self):
        text = (SKILL / 'SKILL.md').read_text(encoding='utf-8') + (SKILL / 'references/screens.md').read_text(encoding='utf-8')
        for name in scene.SCENES: self.assertIn(f'`{name}`', text)
        self.assertIn(f'version: "{forms.VERSION}"', text)
        for prop in re.findall(r'--prop (\w+)', text): self.assertIn(prop, scene.PROPS)
        self.assertLess(len(re.search(r'description: (.*)', text)[1]), 1024)

    def test_it_runs_when_the_terminal_knows_only_ascii(self):
        self.file('index.html', '<p>暂无数据</p>')
        done = subprocess.run([sys.executable, str(TOOL), 'scan'], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, 'PYTHONIOENCODING': 'ascii', 'PYTHONUTF8': '0'}, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == '__main__': unittest.main()
