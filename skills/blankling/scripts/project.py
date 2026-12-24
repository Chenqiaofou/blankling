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
# What an app says about itself, and the thing that fits. If two fit equally well, the one that stands first here wins.
THEMES = dict(
    pan='recipe recipes cookbook cookbooks cook cooking baking kitchen meal meals food foods dinner lunch dish dishes restaurant restaurants ingredient ingredients cuisine 菜谱 食谱 做饭 美食 点餐 外卖 餐厅',
    cup='coffee coffees espresso tea teas cafe cafes drink drinks beverage beverages brew 咖啡 奶茶 茶叶 饮品',
    plant='plant plants houseplant houseplants garden gardens gardening flower flowers habit habits routine routines streak streaks grow 植物 花园 种花 习惯 打卡',
    dumbbell='fitness workout workouts gym exercise exercises training yoga running marathon sport sports athlete athletes cycling swimming 健身 运动 锻炼 跑步 瑜伽',
    suitcase='travel travels traveler traveller traveling travelling trip trips flight flights hotel hotels hostel vacation vacations holiday holidays itinerary itineraries hike hikes hiker hikers hiking trail trails trek treks trekking backpacking camping campsite campsites outdoor outdoors mountain mountains tour tours tourism tourist packing passport 旅行 旅游 徒步 登山 露营 酒店 机票 出行 行程',
    bowl='pet pets dog dogs puppy puppies cat cats kitten kittens animal animals veterinary bird birds aquarium wildlife pokemon pokedex 宠物 猫咪 狗狗 动物',
    headphones='music musician musicians song songs lyrics playlist playlists podcast podcasts audio audiobook audiobooks album albums radio 音乐 歌曲 歌单 播客 听歌',
    film='movie movies film films video videos youtube tv series episode episodes cinema anime watchlist 电影 影视 视频 追剧 动漫',
    camera='photo photos photography photographer image images gallery picture pictures wallpaper wallpapers camera 照片 相册 图片 摄影 壁纸',
    gamepad='game games gaming puzzle puzzles chess sudoku trivia arcade esports 游戏 棋牌',
    book='book books bookshelf ebook ebooks novel novels reading library course courses lesson lessons lecture lectures classroom school education learning homework exam exams quiz quizzes textbook study studying dictionary vocabulary flashcard flashcards docs documentation wiki 图书 读书 书架 小说 课程 课表 学习 单词 作业 考试 题库 教育',
    pencil='note notes memo memos write writing writer blog blogs article articles essay essays poem poems post posts draft drafts editor journal journals diary diaries sketch 笔记 日记 博客 文章 写作 备忘录',
    bag='shop shops shopping store stores storefront boutique cart carts checkout ecommerce product products order orders marketplace seller sellers grocery groceries clothes clothing fashion shoes sneakers furniture wishlist 商城 购物 商店 网店 商品 订单 二手',
    coin='money budget budgets budgeting expense expenses spending finance finances financial savings bank banking wallet invoice invoices bill bills billing payment payments payroll salary tax taxes loan loans debt debts subscription subscriptions stocks trading currency currencies crypto bitcoin donation donations price prices 记账 账本 账单 预算 理财 支出 钱包 发票 工资 股票',
    heart='health healthcare medical medicine medicines medication medications clinic hospital doctor doctors patient patients symptom symptoms wellness meditation mindfulness therapy mood volunteer volunteers charity dating favorite favorites favourite favourites 健康 医院 医疗 药品 心情 冥想 公益',
    cloud='weather forecast forecasts climate temperature 天气 气温',
    pin='map maps place places nearby location locations address addresses city cities country countries parking transit commute apartment apartments rental rentals realtor estate housing 地图 地点 租房 房源 停车',
    calendar='calendar calendars event events schedule schedules scheduler scheduling booking bookings reservation reservations appointment appointments agenda planner timetable meeting meetings countdown birthday birthdays 日历 日程 预约 会议 排班 活动 倒计时',
    bubble='chat chats chatbot message messages messenger messaging comment comments forum forums conversation conversations discussion discussions feedback reddit 聊天 消息 论坛 评论 留言 社区',
    envelope='mail email emails mailbox inbox newsletter newsletters letter letters postcard postcards 邮件 邮箱 信件',
    folder='folder folders file files document documents drive storage archive archives backup backups upload uploads bookmark bookmarks 文件 网盘 文档 书签 收藏夹',
    terminal='developer developers terminal coding programming devops docker kubernetes repository repositories repos deploy deployment deployments logs server servers snippet snippets debugger 代码 编程 服务器 部署',
    bell='notification notifications reminder reminders alert alerts alarm alarms announcement announcements 提醒 通知 闹钟 公告',
    badge='team teams people employee employees staff recruiting hiring job jobs candidate candidates resume resumes career careers contact contacts member members directory student students attendance 员工 招聘 简历 通讯录 会员 学生 考勤',
    chart='dashboard analytics report reports chart charts statistics stats metrics survey surveys poll polls sales crm 数据分析 报表 统计 看板 问卷 投票',
    checklist='todo todos task tasks checklist checklists chores errands goal goals kanban backlog sprint productivity pomodoro issue issues 待办 任务 清单 番茄钟 目标',
    box='inventory warehouse warehouses parcel parcels shipment shipments delivery deliveries 库存 仓库 快递 包裹 失物')
THEMES = {thing: listed.split() for thing, listed in THEMES.items()}
ENGLISH = {w: thing for thing, listed in THEMES.items() for w in listed if w.isascii()}
# Words in nearly every README. There they say nothing about the app.
EVERYWHERE = set('address archive article articles backup coding comment comments contact contacts country deploy deployment deployments developer developers directory docker docs documentation document documents editor event events feedback file files folder folders forum game goal goals image images issue issues learning library location logs member members message messages people picture pictures place places post posts productivity programming reading report reports repository running schedule series server servers snippet snippets store stores student students study task tasks team teams terminal tour training upload uploads video write writing'.split())
# "Flashcards for doctors" is about flashcards.
FOR_WHOM = re.compile(r'\b(?:for|helps?|lets?|with) (?:\w+ ){0,2}?(?:people|teams?|students?|developers?|doctors?|patients?|employees|members|sellers|writers|musicians|athletes|hikers|travell?ers)\b', re.I)
# petshop, weatherapp, todolist: the first half is what it is about.
SECOND = set('app apps area base board book box buddy builder center central client corner db diary finder frontend genius guide home house hub io journal keeper land lib list lists log logs ly manager map maps mate me page pal place planner player portal shelf shop site space spot store system time tool tools tracker ui viewer watch web website wise world zone'.split())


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


def in_words(text):
    """English words, small. "MovieList" is two words, "to-do" is one."""
    text = re.sub(r'\b[Tt]o[- ][Dd]o\b(?=[- ]?(?:s\b|[Ll]ist|[Aa]pp)|\W*$)', 'todo', re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', text))
    text = re.sub(r'\bprojects? (?:management|manager|tracker|planner)\b', 'kanban', text, flags=re.I)
    return re.findall(r'[a-z]+', text.lower())


def halves(word):
    """weatherapp -> weather."""
    if word in ENGLISH or len(word) < 6: return word
    return next((word[:k] for k in range(len(word) - 2, 2, -1) if word[:k] in ENGLISH and word[k:] in SECOND), word)


def themes(root, all_files, data):
    """Things that fit what the project says about itself, best first. One word in one file name is not enough: then there is none."""
    names, readme, parts = [str((data or {}).get('name') or ''), str((data or {}).get('description') or '')], '', []
    names += [] if names[0] else [root.name]
    for p in all_files:
        if re.match(r'readme(\.[\w-]+)?\.(md|markdown|txt)$', p.name, re.I) and p.parent == root: readme += ' ' + ' '.join(re.sub(r'\]\([^)]*\)|https?://\S+|`[^`]*`', ' ', l) for l in read(p).splitlines() if len(l) > 30 and l[0] not in '|<![`-*#')[:400]
        if p.suffix.lower() == '.html' and (m := re.search(r'<title>([^<]+)', read(p))): names.append(m[1])
        if p.suffix.lower() in MARKUP and not (p.suffix.lower() == '.php' and not p.name.endswith('.blade.php') and (root / 'artisan').exists()): parts.append(p.stem)
    score = Counter()
    for source, text in (('name', ' . '.join(names)), ('readme', readme), ('files', ' . '.join(parts))):
        said = Counter(ENGLISH.get(halves(w) if source == 'name' else w) for w in in_words(FOR_WHOM.sub(' ', text)) if source != 'readme' or w not in EVERYWHERE)
        for thing, listed in THEMES.items():
            n = said[thing] + sum(text.count(w) for w in listed if not w.isascii())
            score[thing] += min(n, 3) * .9 if source == 'files' else n * 3 if source == 'name' else n     # twenty files about e-mail do not make it a mail app: the name wins
    order = list(THEMES)
    return [t for t in sorted(score, key=lambda t: (-score[t], order.index(t))) if score[t] > 1][:3]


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
