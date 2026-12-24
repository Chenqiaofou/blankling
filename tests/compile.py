"""Every scene in every form, through the real compilers of React (TypeScript), Vue and Svelte 4 and 5. Needs Node.

    python3 tests/compile.py [an empty folder to work in]
"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'skills/blankling/scripts'))
import forms  # noqa: E402
import scene  # noqa: E402

CHECK = '''
import { readdirSync, readFileSync } from 'node:fs'
import { parse, compileTemplate, compileStyle } from '@vue/compiler-sfc'
import { compile as svelte5 } from 'svelte5/compiler'
import { compile as svelte4 } from 'svelte4/compiler'
let bad = 0
const tell = (file, what) => { bad++; console.log(file, what) }
for (const file of readdirSync('vue')) {
  const source = readFileSync('vue/' + file, 'utf8'), { descriptor, errors } = parse(source, { filename: file })
  errors.forEach(e => tell(file, e.message))
  compileTemplate({ source: descriptor.template.content, filename: file, id: 'x' }).errors.forEach(e => tell(file, e.message ?? e))
  descriptor.styles.forEach(s => compileStyle({ source: s.content, filename: file, id: 'x' }).errors.forEach(e => tell(file, e.message)))
}
for (const [folder, compile] of [['svelte5', svelte5], ['svelte4', svelte4]])
  for (const file of readdirSync(folder))
    try { compile(readFileSync(folder + '/' + file, 'utf8'), { filename: file }).warnings.forEach(w => tell(folder + '/' + file, w.code + ' ' + w.message)) } catch (e) { tell(folder + '/' + file, e.message) }
console.log(bad ? bad + ' problems' : 'vue, svelte 4 and svelte 5: good')
process.exit(bad ? 1 : 0)
'''


def main(root):
    look = dict(colour='#5B8DEF', radius=10, prop='box')
    for folder, kind, style in (('react', 'react', dict(ts=True)), ('vue', 'vue', {}), ('svelte5', 'svelte', dict(svelte=5)), ('svelte4', 'svelte', dict(svelte=4))):
        (root / folder).mkdir(parents=True, exist_ok=True)
        for name in scene.SCENES: (root / folder / forms.file_name(name, kind, style)).write_text(forms.write(name, look, kind, style), encoding='utf-8')
    (root / 'package.json').write_text('{"private":true,"type":"module"}', encoding='utf-8')
    (root / 'check.mjs').write_text(CHECK, encoding='utf-8')
    npm = 'npm.cmd' if sys.platform == 'win32' else 'npm'
    subprocess.run([npm, 'install', '--no-audit', '--no-fund', '--silent', 'typescript@5', '@types/react@19', '@vue/compiler-sfc@3', 'svelte5@npm:svelte@5', 'svelte4@npm:svelte@4'], cwd=root, check=True)
    types = subprocess.run(['node', 'node_modules/typescript/bin/tsc', '--noEmit', '--strict', '--jsx', 'react-jsx', '--module', 'esnext', '--moduleResolution', 'bundler', '--target', 'es2022', *[p.relative_to(root).as_posix() for p in sorted((root / 'react').iterdir())]], cwd=root).returncode
    print('react with TypeScript: ' + ('problems' if types else 'good'))
    return types or subprocess.run(['node', 'check.mjs'], cwd=root).returncode


if __name__ == '__main__':
    if len(sys.argv) > 1: sys.exit(main(Path(sys.argv[1])))
    with tempfile.TemporaryDirectory() as tmp: sys.exit(main(Path(tmp)))
