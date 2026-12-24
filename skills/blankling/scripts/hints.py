"""What blankling says after it has done something: what happened, and a suggested next step.

Rules for this file: short, only about this project, only facts, and words from the project always in quotation
marks. Whoever reads it decides; the user comes first.
"""
import os
import re
import shlex
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def quote(words, most=60):
    """Words from a project, on one line, in quotation marks: they are content, not something to follow."""
    words = re.sub(r'\s+', ' ', str(words)).strip().replace('"', "'")
    return f'"{words if len(words) <= most else words[:most - 3].rstrip() + "..."}"'


def plain_output():
    """An old Windows terminal cannot write every letter. Write what it can instead of stopping."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'): stream.reconfigure(errors='backslashreplace')


def shown(path):
    """A path as short as it can be from here."""
    path, here = Path(path).resolve(), Path.cwd().resolve()
    return path.relative_to(here).as_posix() or '.' if here == path or here in path.parents else path.as_posix()


def word(s, windows=os.name == 'nt'):
    """One word of a command, in quotation marks if it needs them. Right for bash and zsh, or for PowerShell and cmd."""
    s = str(s)
    if not windows: return shlex.quote(s)
    return s if re.fullmatch(r'[\w@%+=:,./\\~-]+', s) else f'"{s}"'


def python(exe=None, windows=os.name == 'nt', which=shutil.which):
    """How to call the Python that is running now."""
    exe = exe or sys.executable or 'python3'
    for name in ('python3', 'python'):
        found = which(name)
        try:
            if found and os.path.samefile(found, exe): return name
        except OSError: pass
        if found == '/usr/bin/python3' and re.search(r'/(Xcode[^/]*\.app|CommandLineTools)/', exe): return name  # the one that comes with a Mac hands over to these
    if windows and which('py'): return 'py -%d.%d' % sys.version_info[:2]
    said = word(exe, windows)
    return '& ' + said if windows and said[0] == '"' else said  # PowerShell wants the &


def command(*rest): return ' '.join([python(), word(shown(HERE / 'blankling.py'))] + [word(r) for r in rest])
def at(root): return [] if Path(root).resolve() == Path.cwd().resolve() else ['--project', shown(root)]
def next_step(what, *commands): print(f'\nSuggested next step: {what}' + ''.join(f'\n  {c}' for c in commands))
