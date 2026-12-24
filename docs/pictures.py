"""The scenes on the README, drawn by the same script that draws them into an app.

    python3 docs/pictures.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'skills/blankling/scripts'))
import colour  # noqa: E402
import scene  # noqa: E402

GREEN = '#22A06B'
LOOKS = dict(music=('#7C5CFC', 22, 'headphones'), money=('#E08A00', 4, 'coin'), habits=('#0D9488', 12, 'plant'), photos=('#E5484D', 16, 'camera'), code=('#111111', 6, 'terminal'), chat=('#3B82F6', 20, 'bubble'))

(HERE / 'scenes').mkdir(exist_ok=True)
for name in scene.SCENES: (HERE / f'scenes/{name}.svg').write_text(scene.svg(name, colour.palette(GREEN), 10, 'pan') + '\n', encoding='utf-8')
for name, (code, radius, prop) in LOOKS.items(): (HERE / f'scenes/look-{name}.svg').write_text(scene.svg('empty', colour.palette(code), radius, prop) + '\n', encoding='utf-8')
print(len(list((HERE / 'scenes').iterdir())), 'pictures')
