"""The film at the top of the README, made with followshot (https://github.com/chen256843-arch/followshot).

    python3 path/to/followshot/scripts/followshot.py docs/film.py
"""
import re
import sys
from pathlib import Path

from followshot import Film

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'skills/blankling/scripts'))
import colour  # noqa: E402
import scene  # noqa: E402

ACCENT = '#22A06B'


def art(name, code=ACCENT, radius=10, prop='pan', again=''):
    """A real scene, exactly as the script draws it. Here it never rests, because the film starts over."""
    text = re.sub(r'(animation:bl-[\w-]+ [\d.]+s [\w-]+) \d+', r'\1 infinite', scene.svg(name, colour.palette(code), radius, prop))
    if again: text = text.replace(f'bl-{name}', f'bl{again}-{name}')
    return text


def film(lang='en'):
    t = (lambda en, zh: zh) if lang == 'zh' else (lambda en, zh: en)
    f = Film('blankling', t('Somebody lives in your empty screens.', '空白页面里，住着一个小家伙。'), accent=ACCENT, lang=lang)

    # the opening picture is also the last one: three apps, three little ones
    looks = [('#7C5CFC', 22, 'headphones', t('No songs yet', '还没有歌'), t('Find music', '去找歌')), ('#E08A00', 4, 'coin', t('No expenses yet', '还没有账'), t('Add one', '记一笔')), ('#E5484D', 12, 'heart', t('No favourites yet', '还没有收藏'), t('Look around', '去逛逛'))]
    apps = []
    for i, (code, r, prop, words, does) in enumerate(looks):
        card = f.card(i * 264, 44, 252, 292, 4 + r)
        card.add(18, 40, 216, 124, f'<g transform="scale(.9)">{art("empty", code, r, prop, str(i))}</g>')
        card.text(126, 200, words, 17, weight=650, align='center')
        wide = 124
        card.rect(126 - wide / 2, 224, wide, 38, min(19, r), code)
        card.text(126, 248, does, 15, 'on', 600, align='center')
        apps.append(card)

    # an agent on the left, an app with nothing in it on the right
    term = f.terminal(0, 20, 336, 352, t('your agent', '你的 AI'), size=14)
    win = f.window(364, 0, 416, 392, t('Recipes', '菜谱'))
    bare = win.text(208, 214, 'No data', 19, 'sub', align='center')

    f.page(t('Say one sentence.', '说一句话就行。'))
    for card in apps: card.hide()
    term.show('fade', delay=.2); win.show('fade', delay=.3)
    f.wait(.7)
    f.run(term, t('fill my empty screens', '把空白页面填上'), see=(0, 20, 336, 190))
    term.print([('  5 ', 'green'), t('empty screens found', '个空白页面，找到了')], delay=.3, skip=1)
    term.print([('  5 ', 'green'), t('scenes drawn, in your colours', '个小场景，用你的颜色画好了')], delay=.8)
    term.print([('  ✓ ', 'green'), t('wired in, buttons work', '接进代码，按钮真能点')], delay=1.3)
    f.wait(2)

    f.page(t('Nobody lands on “No data”.', '不再只有一行 No data。'))
    term.hide()
    win.to(dx=-182, time=.8)
    f.look((150, 20, 480, 380))
    f.wait(2.3)                                                                # the camera stands still, and people see how bare it is
    bare.hide()
    one = win.add(58, 66, 300, 170, f'<g transform="scale(1.25)">{art("empty")}</g>').show('pop', delay=.2)
    title = win.text(208, 268, t('No recipes yet', '还没有菜谱'), 20, weight=700, align='center').show('fade', delay=.5)
    sub = win.text(208, 292, t('The ones you save will be here.', '存下来的菜谱会出现在这里。'), 14, 'sub', align='center').show('fade', delay=.6)
    add = win.button(t(137, 143), 318, t('Add a recipe', '添加菜谱'), 'plus', size=16).show('rise', delay=.8)
    f.wait(2.6)
    f.click(add, see=(150, 20, 480, 380))
    for thing in (one, title, sub): thing.hide(delay=.15)
    add.to(dy=-6, opacity=0, delay=.15, time=.3)
    row = win.card(24, 64, 368, 76, 14).show('rise', delay=.4)
    row.add(14, 10, 60, 56, f'<g transform="translate(30 52) scale(.95)">{scene.PROPS["pan"](scene.Stage("film", colour.palette(ACCENT)))}</g>')
    row.text(92, 34, t('Pancakes', '松饼'), 17, weight=600)
    row.text(92, 56, t('20 minutes', '20 分钟'), 13, 'sub')
    f.wait(1.3)

    f.page(t('For every empty moment.', '每一种空白都有。'))
    f.home()
    win.hide()
    names = [('search', t('Nothing found', '没搜到')), ('loading', t('On its way', '加载中')), ('error', t('Something broke', '出错了')), ('offline', t('Offline', '断网了')), ('notfound', t('Wrong address', '找不到页面')), ('done', t('All done', '全部做完'))]
    cards = []
    for i, (name, words) in enumerate(names):
        card = f.card(i % 3 * 264, i // 3 * 200, 252, 188, 18)
        card.add(18, 12, 216, 124, f'<g transform="scale(.9)">{art(name)}</g>')
        card.text(126, 164, words, 17, weight=600, align='center')
        cards.append(card.show('pop', delay=.35 + i * .16))
    f.point(cards[2], at=(1.9, .8), still=True)                                # the mouse leaves the picture: nothing to click here
    f.wait(3.8)

    f.page(t('It fits your app.', '跟着你的应用走。'))
    for i, card in enumerate(cards): card.hide(delay=i * .04)
    for i, card in enumerate(apps): card.show('rise', delay=.3 + i * .22)
    f.wait(3.6)
    return f


if __name__ == '__main__':
    film().save(HERE / 'film')
    film('zh').save(HERE / 'film-zh')
