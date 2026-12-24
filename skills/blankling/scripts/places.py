"""Where a project has screens with nothing on them. It reads the code line by line and guesses kindly:
better one place too many, which a reader leaves out in a second, than one that nobody finds."""
import re
from collections import Counter

import forms
from project import MARKUP, NOT_UI, SCRIPT, read

KINDS = ('empty', 'search', 'loading', 'error', 'offline', 'notfound', 'done')
_THING = r'(?:data|items?|results?|records?|entries|content|tasks?|to-?dos?|notes?|messages?|posts?|comments?|products?|orders?|files?|users?|members?|events?|notifications?|projects?|articles?|images?|photos?|recipes?|books?|movies?|songs?|bookmarks?|favou?rites?|transactions?|categories|tags?|contacts?|customers?|history|activity|issues?|documents?|reviews?|invoices?|teams?)'
WORDS = [(k, re.compile(p, re.I)) for k, p in (
    ('notfound', r'\bpage (?:was |is |could |can)?(?:not|n[o\']t) (?:be )?found|\bpage (?:you|that|does)[^<"\']{0,60}(?:exist|moved|looking for)|^\W*404\b|\b404\b.{0,24}(?:found|page|error)|\b(?!no\b|results?\b|match)[\w-]+ (?:was |is |could )?not (?:be )?found\b(?! (?:in|for|or)\b|:)|\b(?:does ?n[\'’]?t|does not|no longer) exists?\b|页面不存在|找不到(?:该|此|这个)?页面|页面(?:走丢|丢失)|ページが見つかりません|página no encontrada|page introuvable|seite nicht gefunden'),
    ('offline', r'\byou(?:\'re|’re| are| seem to be| appear to be)? (?:currently )?offline|\bno (?:internet|network)\b|\b(?:lost|check your) (?:internet |network )?connection|\bnetwork error|^\W*offline\W*$|断网|离线|没有网络|无网络|网络(?:异常|错误|不可用|已断开|连接失败)|オフライン'),
    ('done', r'\ball (?:done|caught up|clear|finished|complete[d]?|set)\b|\ball (?:[\w-]+ ){1,3}(?:(?:have been|are|is|were) )(?:settled|paid|done|completed?|read|cleared|finished|sorted)\b|\b(?:have|\'ve) (?:read|seen|done|finished) (?:all|every)|\binbox zero|\bnothing left\b|\bno (?:more|remaining|pending|active) (?:tasks?|to-?dos?|items?)|\beverything(?:\'s| is) done|全部(?:完成|搞定|做完)|都(?:完成|做完|搞定)了|已全部'),
    ('search', r'\bno (?:\w+ )?(?:results?|match(?:es|ing)?)\b|\bnothing (?:found|match)|\bno [\w ]{2,24} (?:match(?:es|ing|ed)?|found)\b|\b(?:could ?n[\'’]?t|did ?n[\'’]?t|cannot|can[\'’]?t|could not|did not) find (?:any|what|that)|(?:没有?|未)(?:能)?(?:找到|搜到|搜索到|匹配)|无(?:搜索|匹配)?结果|没有(?:相关|匹配|符合)|見つかりません|sin resultados|aucun résultat|keine (?:ergebnisse|treffer)'),
    ('error', r'\b(?:something|things?) (?:went|has gone|is) wrong|\ban? (?:unexpected |unknown )?error (?:has )?(?:occurred|happened)|\b(?:failed|unable|could ?n[\'’]?t|could not|can ?not|can[\'’]t) (?:to )?(?:load|fetch|get|retrieve|connect|reach|display|show)\b|\b(?:did not|didn[\'’]t) (?:load|come through|arrive|go through)\b|\berror (?:loading|fetching|getting|while)|\bunexpected error|\boops\b|^\W*error\W*$|^\W*error: |出错|出了点问题|加载失败|获取失败|请求失败|载入失败|エラー|error al cargar|une erreur|fehler (?:beim|ist)'),
    ('loading', r'\bloading\b(?! (?:state|spinner|indicator))|\bplease wait\b|\bjust a (?:moment|second)|\bfetching\b|加载中|載入中|正在(?:加载|获取|载入)|请稍[候等]|読み込み中|cargando|chargement|wird geladen|lädt'),
    ('empty', rf'\bno (?:[\w-]+ ){{0,3}}(?:yet|available|here|added|created|saved|selected|to (?:show|display|see))\b|\bno (?:[\w-]+ ){{0,2}}{_THING}\b(?! (?:is|are) (?:required|needed))|\bnothing (?:here|yet|added|saved|to (?:see|show|display))|\b(?:is|are|looks|list|cart|basket|inbox|library|currently) (?:currently |still |so )?empty\b|\byou (?:have no|have ?n[\'’]?t|don[\'’]?t have|do not have)\b|\bto get started\b(?=\W*$)|\bget started by\b|暂无|还没有|空空如也|这里(?:什么都没有|是空的)|没有(?:数据|内容|任务|记录|消息|文件|订单|商品|笔记|待办)|まだ[^<"]{0,16}(?:ありません|ない)|aún no|keine (?:daten|einträge)|aucune? (?:donnée|élément)'))]

_LOAD, _ERR = r'(?:is|has)?_?(?:\w*[lL]oading|\w*[pP]ending|\w*[fF]etching|[lL]oad)\w*', r'(?:\w*[eE]rror(?!s\b)\w*|isErr|hasErr|err)(?:\.value)?'
_ZERO = r'(?:===?|<=|<)\s*[01]'
CODE = [(k, re.compile(p)) for k, p in (
    ('done', r'\.every\([^)]*(?:done|complete|checked|finished)|(?:remaining|left|active|pending|incomplete|unfinished|todo)\w*(?:\.length)?(?:\.value)?\s*===?\s*0\s*(?:\)|\?|&&|["\'}])'),
    ('notfound', r'path\s*[=:]\s*{?["\'`](?:\*|/\*|/404|404)["\'`]|pathMatch\(|\bnotFoundComponent|<NotFound\b'),
    ('offline', r'navigator\.onLine|addEventListener\(["\']offline|!\s*(?:is)?[oO]nline\b|\b(?:is)?[oO]ffline\s*(?:&&|\?)|v-if="(?:!\s*(?:is)?[oO]nline|(?:is)?[oO]ffline)'),
    ('error', rf'\bif\s*\(\s*{_ERR}\s*(?:\)|&&|\|\||!==?)|[{{(\s?:]!?!?{_ERR}\s*(?:&&\s*[(<]|\?\s*[(<])|v-(?:else-)?if="{_ERR}[^"]*"|{{[#:](?:else )?if {_ERR}\s*}}|{{:catch|errorElement|\bErrorBoundary\b(?=[^\n]*(?:fallback|>))|getDerivedStateFromError|\*ngIf="{_ERR}'),
    ('loading', rf'\bif\s*\(\s*!?{_LOAD}\s*(?:\)|&&|\|\|)|[{{(\s?:]{_LOAD}(?:\.value)?\s*(?:&&\s*[(<]|\?\s*[(<])|v-(?:else-)?if="{_LOAD}[^"]*"|{{[#:](?:else )?if {_LOAD}\s*}}|{{#await|<Suspense\b|\bfallback=|<(?:\w*Spinner|\w*Loader|Loading\w*|CircularProgress|\w*Skeleton)\b|\*ngIf="{_LOAD}|status\s*===\s*["\'](?:loading|pending)["\']'),
    ('empty', rf'\.(?:length|size)(?:\.value)?\s*{_ZERO}|!\s*[\w.?]+\.(?:length|size)\b|\.(?:length|size)\s*(?:>\s*0|!==?\s*0|>=\s*1)?\s*(?:\?|&&)\s*[(<\n]|\.(?:length|size)\s*(?:>\s*0|!==?\s*0|>=\s*1)?\s*(?:\?|&&)\s*$|v-if="[\w.]+\.length(?:\s*>\s*0)?"|{{#if [\w.$]+\.length(?:\s*>\s*0)?\s*}}|\bisEmpty\b|@empty\b|\bemptyText\b|\bempty=|#empty\b|slot="empty"'))]
NAMES = [('loading', r'Loading\w*|\w*Loader|\w*Spinner|\w*Skeleton'), ('notfound', r'NotFound\w*|Page404|Error404|\w*404\w*'), ('empty', r'Empty\w*|No(?:Data|Items|Content)\w*|\w*EmptyState'), ('search', r'No(?:Results?|Match\w*)'),
         ('error', r'Error(?:Message|Page|State|Boundary|Fallback|View|Screen|Display|Alert)?|\w+ErrorBoundary'), ('offline', r'Offline\w*|NoConnection|NoInternet'), ('done', r'All(?:Done|CaughtUp)')]
MADE = [(k, re.compile(rf'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|const|class)\s+(?:{p})\b(?!\s*[:=]\s*(?:use|\[|{{|"|\'|\d|styled|lazy|React\.lazy|dynamic))', re.M)) for k, p in NAMES]
FILES = [('loading', r'loading\.(?:jsx?|tsx?)'), ('error', r'(?:global-)?error\.(?:jsx?|tsx?|vue)|\+error\.svelte|_error\.\w+'), ('notfound', r'not-found\.\w+|404\.\w+'), ('empty', r'empty(?:-?state)?\.\w+')]
FILES = [(k, re.compile(p, re.I)) for k, p in FILES]
SCENE = re.compile(r'<(?:' + '|'.join(forms.TITLES.values()) + r')Scene\b|blankling/\w+\.svg|(?:Empty|Search|Loading|Error|Offline|NotFound|Done)Scene\(')
NOT_SHOWN = re.compile(r'\b(?:console\.\w+|throw\s+new\s+\w+|throw|new\s+\w*Error|logger\.\w+|log\.\w+|reject|describe|it|test|expect|\w*(?:[tT]oast|[aA]lert|[nN]otif|[sS]nack[bB]ar|(?:show|flash|temporary|status)\w*[mM]essage|setStatus)\w*(?:\.\w+)?|message\.(?:error|success|warning|info)|invariant|assert)\s*\(.*')
ATTRS = re.compile(r'(?<![\w-])(?:class|className|:class|placeholder|alt|id|key|href|src|to|type|name|htmlFor|for|role|rel|content|data-[\w-]+|aria-[\w-]+|xmlns\w*|d|viewBox|on[A-Z]\w+)\s*=\s*(?:"[^"]*"|\'[^\']*\'|{`[^`]*`}|{"[^"]*"})')
kind_of = lambda scene: next((k for k, title in forms.TITLES.items() if re.search(rf'{title}Scene|blankling/{k}\.svg', scene)), '')
SKELETON = 'a skeleton is there already: usually better, keep it'
UNUSED = 'no other file uses it: leave it alone'
BUSY = re.compile(r'\b(?:sav|send|submitt|delet|upload|sign|logg|creat|updat|process|post|publish|connect|add|search)ing\b[^<"\']*(?:\.\.\.|…)', re.I)


def bare(text):
    """The same lines, without what nobody sees: comments and imports."""
    blank = lambda m: '\n' * m[0].count('\n')
    text = re.sub(r'<!--.*?-->|/\*.*?\*/', blank, text, flags=re.S)
    text = re.sub(r'<title>.*?</title>|<noscript>.*?</noscript>|<style\b.*?</style>|<svg\b.*?</svg>', blank, text, flags=re.S | re.I)
    text = re.sub(r'(?:(?<=\s)|^)//[^\n]*', '', text, flags=re.M)
    return re.sub(r'^\s*(?:import|export \*|from)\b[^\n]*', '', text, flags=re.M)


def said(line, markup):
    """What a visitor could read on this line."""
    line = ATTRS.sub(' ', NOT_SHOWN.sub(' ', line))
    parts = re.findall(r'>([^<>{}]*[^\W\d_][^<>{}]*)(?=<|{|$)', line) + [m[1] or m[2] or m[3] for m in re.finditer(r'"([^"<>]{3,})"|\'([^\'<>]{3,})\'|`([^`<>]{3,})`', line)]
    if markup and not re.search(r'[;=<>]|^\s*[{}(\[?:&|]|\w\(|[{,\[(]\s*$|^\s*(?:if|else|return|for|while|switch|case|const|let|var|function|async|type|interface|export)\b|^\s*[\w\'"]+\s*:', line) and re.search(r'[^\W\d_]{2}', line): parts.append(line)
    if markup: parts += re.findall(r'^\s*([^<>{}=;():]{4,})(?=<|{\w)', line)
    return [re.sub(r'\s+', ' ', p).strip() for p in parts if p.strip() and not re.fullmatch(r'[a-z0-9_./:#$-]+|[a-z]+(?:[A-Z]\w*)+|[A-Z_]+', p.strip())]


def in_button(rows, k, at):
    """Is this spot, line k and letter `at`, inside a button? Then it is too small for a picture. A button later on the same line does not count."""
    before = '\n'.join(rows[max(0, k - 8):k]) + '\n' + rows[k][:at]
    opened = [m.start() for m in re.finditer(r'<\w*[bB]utton\b', before)]
    return bool(opened) and not re.search(r'</\w*[bB]utton>|^<\w+[^<]*/>', before[opened[-1]:]) or bool(BUSY.match(rows[k][at:].lstrip('"\'`> ')) or BUSY.search(rows[k][at:at + 60]) and not re.search(r'<\w', rows[k][at:at + 60]))


def otherwise(rows, k, vue):
    """`items.length > 0 ? (...) : (...)` starts where the things are. The empty screen is the other half: (its line, is there one?)."""
    if vue:
        pad = re.match(r'\s*', rows[k])[0]
        for j in range(k + 1, len(rows)):
            if rows[j].startswith(pad + '<') and not rows[j].startswith(pad + '</'): return (j, True) if 'v-else' in ' '.join(rows[j:j + 3]).split('>')[0] else (k, False)
        return k, False
    text = '\n'.join(rows[k:])
    m = re.search(r'\.(?:length|size)[^?&\n]*(\?|&&)\s*(\()?', text)
    if not m or not m[2]: return (k, True) if m and m[1] == '?' else (k, False)
    deep = 0
    for i in range(m.end() - 1, len(text)):
        deep += (text[i] == '(') - (text[i] == ')')
        if not deep:
            rest = re.match(r'\)\s*:\s*(null|undefined|""|\'\')?', text[i:])
            if not rest or rest[1]: return k, False
            return k + text[:i].count('\n'), True
    return k, False


def script_lines(rows):
    """Which lines of a .vue, .svelte or .html file are script and not markup."""
    out, inside = set(), False
    for k, row in enumerate(rows):
        if re.search(r'<script\b', row, re.I): inside = True
        if inside: out.add(k)
        if re.search(r'</script>', row, re.I): inside = False
    return out


# Between two texts on one line: with one of these they are two screens, without it they are a title and the line under it.
FIELD = re.compile(r'(?:password|email|name|value|text|query|input|str|title|term|username|description|code|key|trim\(\))\w*$', re.I)
BRANCH = re.compile(r'\?\s*(?:[(\'"`]|<(?!/))|&&|\|\||:\s*[(<\'"`]|\bv-(?:if|else|show)|{[#:@]|\b(?:return|if|else|case)\b')
NONE_LEFT = re.compile(r'(!\s*)?([\w$][\w$.?]*?)(?:\.value)?\??\.(?:length|size)\b(\s*(?:===?\s*0|<\s*1)(?!\d))?(?=\s*(?:\?(?!\.)|&&|["}]|\)))')
NARROWED = re.compile(r'filter|search|result|match|found|hits|visible', re.I)


def others_here(row, first, code):
    """[(kind, words or None)]: the other screens on this line, for `a ? <p>No data</p> : b ? <p>No results</p> : ...`. One of each kind."""
    first_kind, first_words = first
    texts, start = [], {}
    for words in said(row, not code):
        kind = next((kd for kd, rule in WORDS if rule.search(words)), None)
        if not kind or len(words) > 160: continue
        at = row.find(words[:12], start.get(words, 0))
        if at >= 0: texts.append((at, at + len(words), kind, words)); start[words] = at + 1
    texts.sort()
    mine = next((x for x in texts if x[3] == first_words), None)
    out, taken = [], [mine] if mine else []
    for x in texts:
        if x[2] == first_kind or any(x[2] == k for k, _ in out) or in_button([row], 0, x[0]): continue
        if all(BRANCH.search(row[min(x[1], y[1]):max(x[0], y[0])]) for y in taken): out.append((x[2], x[3])); taken.append(x)
    tests = [m for m in NONE_LEFT.finditer(row) if (m[1] or m[3]) and not FIELD.search(m[2])]
    if len(tests) > 1:
        for kind in dict.fromkeys('search' if NARROWED.search(m[2]) else 'empty' for m in tests):
            if kind != first_kind and len(tests) > 1 + sum(k in ('empty', 'search', 'done') for k, _ in out) and all(kind != k for k, _ in out): out.append((kind, None))
    return out


def hits(text, name, vanilla):
    """[(line, kind, words or None)], in order. A fourth value: this one shares its line with another screen, and is a place of its own."""
    rows, out = bare(text).split('\n'), []
    gone = []
    script, parts = script_lines(rows), name.endswith(('.vue', '.svelte', '.astro'))
    for kind, rule in FILES:
        if rule.fullmatch(name): out.append((1, kind, None))
    def add_others(k, row, code):
        here = [h for h in out if h[0] == k + 1]
        if first := next((h for h in here if h[2]), None) or next((h for h in here if h[1] in ('empty', 'search')), None):
            out.extend((k + 1, kind, words, True) for kind, words in others_here(row, first[1:3], code) if all(kind != h[1] for h in here))

    for k, row in enumerate(rows):
        if len(row) > 2000 or not row.strip(): continue
        near = '\n'.join(rows[k:k + 5])
        found, code = False, vanilla or k in script
        if code and parts and not re.search(r'innerHTML|textContent|\.(?:value|error|message)\s*=', row): continue
        for words in said(row, not code):
            kind = next((kd for kd, rule in WORDS if rule.search(words)), None)
            if not kind or len(words) > 160 or (kind in ('loading', 'error') and in_button(rows, k, max(0, row.find(words[:12])))): continue
            out.append((k + 1, kind, words)); found = True
            break
        if code and not re.search(r'innerHTML|textContent|innerText|append|classList|\.hidden|\.display|insertAdjacent|render', near): continue
        for kind, rule in MADE:
            if rule.search(row): out.append((k + 1, kind, None)); found = True
        if found and any(h[0] == k + 1 and h[2] for h in out): 
            kinds = {h[1] for h in out if h[0] == k + 1}
            more = [kd for kd, rule in CODE if (m := rule.search(row)) and kd not in kinds and kd in ('loading', 'error') and not in_button(rows, k, m.start())]
            out += [(k + 1, kd, None) for kd in more]
            add_others(k, row, code)
            continue
        for kind, rule in CODE:
            m = rule.search(row)
            if not m or (kind in ('loading', 'error') and in_button(rows, k, m.start())): continue
            if kind == 'error' and re.search(r'errors\b|\.message\s*===|instanceof', row): continue
            if kind == 'empty':
                if re.search(r'\.(?:length|size)', m[0]) and re.search(r'(?:password|email|name|value|text|query|input|str|title|term|username|description|code|key|trim\(\))\w*\??\.length', row, re.I): continue
                if re.search(r'[<>]=?\s*[\w.?]+\.(?:length|size)|\.(?:length|size)\s*(?:===?|>=?|<=?|!==?)\s*(?:[2-9]|\d\d|1\s*\?|[a-zA-Z])', row): continue
                if not code and re.search(r'\bif\s*\(', row) and not re.search(r'<|return\s*\(?\s*$|return null|return;', near) : continue
                if re.search(r'(?:filter|search|result|match|found|hits|visible)\w*(?:\.value)?\??\.(?:length|size)', row, re.I): kind = 'search'
            line, there = k, True
            if m and kind in ('empty', 'search') and not code and re.search(r'(?<!!)\b[\w.?]+\.(?:length|size)\s*(?:>\s*0|!==?\s*0|>=\s*1)?\s*(?:\?(?!\.)|&&)|v-if="[\w.]+\.length(?:\s*>\s*0)?"', row) and not re.search(r'!\s*[\w.?]+\.(?:length|size)|===?\s*0|<\s*1', row):
                line, there = otherwise(rows, k, 'v-if' in row)
                if not there: gone.append((k + 1, kind)); continue
            out.append((line + 1, kind, None))
            if kind in ('done', 'notfound', 'offline'): break
        add_others(k, row, code)
    return sorted(out, key=lambda h: h[0]), rows, gone


def together(found):
    """Hits that are about the same spot become one place: a condition, and the words under it."""
    places, family = [], {'empty', 'search', 'done'}
    for line, kind, words, *own in found:
        for p in reversed([] if own else places[-4:]):
            close = line - p['end'] <= (7 if not p['words'] else 6 if kind == p['kind'] else 3)
            same = kind == p['kind'] or (kind in family and p['kind'] in family and not (p['words'] and words)) or (p['kind'] == 'error' and kind in ('offline', 'notfound') and words and not p['words'])
            if close and p['kind'] == 'error' and kind == 'offline' and re.search(r'\bcheck (?:your|the) .{0,20}connection|检查.{0,4}网络', words or '', re.I): break       # the second line of an error, not a screen of its own
            if close and same:
                p['end'] = line
                if words and not p['words']: p.update(words=words, kind=kind)
                break
        else: places.append(dict(line=line, end=line, kind=kind, words=words))
    return places


def has_scene(h, here, raw):
    """Is there a scene at this place? One that stands next to it and belongs to another kind of screen does not count."""
    around = lambda q: Counter(kind_of(m[0]) for m in SCENE.finditer('\n'.join(raw[max(0, q['line'] - 7):q['end'] + 14])))
    near = around(h)
    return any(k == h['kind'] or n > sum(q['kind'] == k and k in around(q) for q in here if q is not h) for k, n in near.items())


def scan(facts):
    """(the places, what is not there at all)."""
    root, places, missing, holders = facts['root'], [], [], set()
    ui = []
    for p in facts['files']:
        kind = p.suffix.lower()
        at = p.relative_to(root).as_posix()
        if kind not in MARKUP | SCRIPT or NOT_UI.search(at) or re.search(r'(^|/)(components/ui|locales?|i18n|lang|translations)(/|\.)', at): continue
        text = read(p)
        if not text or forms.MARK in text[:700]: continue
        jsx = kind in SCRIPT and re.search(r'(?:return|=>|\()\s*\(?\s*<[A-Za-z>]', text) and 'innerHTML' not in text
        vanilla = kind in SCRIPT and not jsx
        if vanilla and not re.search(r'\bdocument\b|innerHTML|textContent', text): continue
        ui.append((p, at, text, vanilla))
        if SCENE.search(text):
            holders |= set(re.findall(r'(?:function|const|class)\s+([A-Z]\w*)', text)) | ({p.stem} if kind in ('.vue', '.svelte') else set())
    use = re.compile(r'<(?:' + '|'.join(sorted(holders)) + r')\b') if holders else None
    for p, at, text, vanilla in ui:
        found, rows, gone = hits(text, p.name, vanilla)
        raw = text.split('\n')
        form = bool(re.search(r'<form\b|type="password"', text, re.I))
        here = together(found)
        for h in here:
            around = '\n'.join(raw[max(0, h['line'] - 7):h['end'] + 14])
            tight = '\n'.join(raw[max(0, h['line'] - 2):h['end'] + 10])
            note = 'maybe only a message in a form' if h['kind'] == 'error' and form else SKELETON if h['kind'] == 'loading' and re.search(r'skeleton|animate-pulse|shimmer|placeholder-glow', tight, re.I) else 'the screen itself may be in the HTML' if vanilla and not h['words'] else ''
            if not note and h['kind'] in ('loading', 'error') and nobody_uses(p, at, ui): note = UNUSED
            places.append(dict(file=at, line=h['line'], end=h['end'], kind=h['kind'], words=h['words'], note=note, done=has_scene(h, here, raw) or bool(use and use.search(tight)) or note == SKELETON and bool(SCENE.search(around))))      # a skeleton next to a scene has been looked at
        if not vanilla: missing += lists(at, text, rows) + [dict(file=at, line=k, kind=kind, why='nothing is shown when this is empty') for k, kind in gone if not SCENE.search(text)][:3]
    missing += no_404(facts, ui, places) + told_wrong(ui, places) + no_fetch_states(ui, places) + never_had_any(ui, places) + gone_from_here(ui, places) + not_listened(facts, ui, places)
    return places, missing


def uses(facts):
    """How often a scene is really put on a screen."""
    return sum(len(SCENE.findall(text)) for p in facts['files'] if p.suffix.lower() in MARKUP | SCRIPT and not NOT_UI.search(p.relative_to(facts['root']).as_posix()) and forms.MARK not in (text := read(p))[:700])


def nobody_uses(p, at, ui):
    """An old spinner that no screen shows any more."""
    if '/components/' not in '/' + at or p.stem in ('index', 'loading', 'error'): return False
    kebab = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '-', p.stem).lower()
    use = re.compile(rf'[/"\']{re.escape(p.stem)}(?:\.\w+)?["\']|<(?:{re.escape(p.stem)}|{re.escape(kebab)})\b|\b{re.escape(p.stem)}\b(?=[^\n]*\bfrom\b)')
    return not any(use.search(text) for other, _, text, _ in ui if other != p)


def never_had_any(ui, places):
    """The list goes through a filter, and only the filtered one is looked at. With nothing in the app at all, the screen says "no match"."""
    out = []
    for p, at, text, vanilla in ui:
        text = bare(text)
        if vanilla or not any(q['file'] == at and q['kind'] == 'search' for q in places): continue
        for m in re.finditer(r'\b(\w+)\s*=\s*(?:(?:React\.)?useMemo\(|computed(?:<[^=]*?>)?\(|\$derived(?:\.by)?\()?\s*(?:\(\)\s*=>\s*)?(?:{\s*return\s+)?\(*\s*(\w+)(?:\.value)?(?:\s*(?:\|\||\?\?)\s*\[\s*\]\s*\))?\s*\??\.filter\(', text):
            shown, all_ = m[1], re.escape(m[2])
            if not re.search(rf'\b{re.escape(shown)}(?:\.value)?\??\.length\b', text) or not re.search(r'search|query|filter|includes\(|match', text[m.end():m.end() + 220], re.I): continue
            if re.search(rf'\b{all_}(?:\.value)?\??\.length\b|!\s*{all_}\b', text): continue
            if re.search(rf'function\s+\w+\s*\(\s*{{[^}}]*\b{all_}\b|=\s*\(\s*{{[^}}]*\b{all_}\b[^}}]*}}[^)]*\)\s*=>|\bprops\b|defineProps|\$props\(|export let {all_}\b', text): continue      # the screen around it knows
            out.append(dict(file=at, line=text[:m.start()].count('\n') + 1, kind='empty', why=f'"{m[2]}" is filtered here, and only the result is looked at. When there are none at all, this screen talks about a search or a filter that nobody used'))
            break
    return out[:3]


def not_listened(facts, ui, places):
    """useDogs() gives back { dogs, loading, error }, and this screen takes only the first two."""
    tells = set()
    for p in facts['files']:
        if p.suffix.lower() in SCRIPT and 'error' in (text := bare(read(p))) and re.search(r'\breturn\s*\(?\s*{[^{}]*\berror\b', text): tells |= set(re.findall(r'\b(?:function|const)\s+(use[A-Z]\w*)', text))
    out = []
    for p, at, text, _ in ui:
        if any(q['file'] == at and q['kind'] in ('error', 'offline') for q in places): continue
        for m in re.finditer(r'\b(?:const|let)\s*{([^{}]*)}\s*=\s*(use[A-Z]\w*)\(', bare(text)):
            if m[2] not in tells or not re.search(r'loading|pending|fetching', m[1], re.I) or re.search(r'err|fail|\.\.\.', m[1], re.I): continue
            out.append(dict(file=at, line=bare(text)[:m.start()].count('\n') + 1, kind='error', why=f'"{m[2]}" also gives back "error", and it is not used here. When the request fails, this screen says something that is not true, or nothing'))
            break
    return out[:3]


def gone_from_here(ui, places):
    """/dogs/99, and there is no dog 99: a white page."""
    out = []
    for p, at, text, _ in ui:
        text = bare(text)
        if not re.search(r'\buseParams\b|\bparams\b', text) or any(q['file'] == at and q['kind'] == 'notfound' for q in places): continue
        if m := re.search(r'\bif\s*\(\s*!\s*(\w+)\s*\)\s*(?:{\s*)?return\s+(?:null|undefined|<>\s*</>)', text):
            out.append(dict(file=at, line=text[:m.start()].count('\n') + 1, kind='notfound', why=f'when "{m[1]}" does not exist, the page stays white'))
    return out[:3]


def lists(at, text, rows):
    """A list that shows nothing at all when it is empty."""
    out, seen = [], set()
    if SCENE.search(text): return out
    for k, row in enumerate(rows):
        m = re.search(r'[{(\s>]([A-Za-z_$][\w$]*(?:\??\.[\w$]+)*)\??\.map\(', row) if at.endswith(('x', 'js', 'ts')) else re.search(r'v-for="[^"]*?\s(?:in|of)\s+([\w.]+)"|{#each\s+([\w.$]+)\s+as', row)
        if not m: continue
        name = m[1] or m[2]
        last = name.replace('?', '').split('.')[-1]
        if last in seen or name.isdigit() or last.isupper(): continue
        if at.endswith(('x', 'js', 'ts')) and not re.search(r'<|\(\s*$|=>\s*$|{\s*$', '\n'.join(rows[k:k + 2])): continue
        seen.add(last)
        if re.search(rf'\b{re.escape(last)}(?:\.value)?\??\.(?:length|size)\b|isEmpty\({re.escape(last)}|{{:else}}', text): continue
        if re.search(rf'\b(?:const|let|var)\s+{re.escape(last)}\s*(?::[^=]+)?=\s*(?:\[\s*[^\]\s]|Array|Object\.|\[\.\.\.Array)', text) or re.search(r'(?:options|tabs|links|menu|nav|columns|colou?rs|steps|features|headers|sizes|icons|buttons|days|months|filters|keys|routes)$', last, re.I): continue
        if re.search(r'<(?:input|option|select|textarea|NavLink|SelectItem|MenuItem|Tab)\b', '\n'.join(rows[k:k + 9])): continue
        out.append(dict(file=at, line=k + 1, kind='search' if re.search(r'filter|search|result|match|found|visible', last, re.I) else 'empty', why=f'"{last}" is shown as a list, and nothing is shown when it is empty'))
    return out[:3]


def no_404(facts, ui, places):
    rule = dict(CODE)['notfound']
    if any(p['kind'] == 'notfound' and (not p['words'] or re.search(r'404|\bpage\b|页', p['words'], re.I)) for p in places) or any(rule.search(text) for _, _, text, _ in ui): return []
    for p, at, text, _ in ui:
        if m := re.search(r'<Routes?\b|createBrowserRouter\(|createRouter\(|useRoutes\(', text):
            return [dict(file=at, line=text[:m.start()].count('\n') + 1, kind='notfound', why='there are routes, but no page for an address that does not exist')]
    root = facts['root']
    for folder, name in (('app', 'not-found'), ('src/app', 'not-found'), ('pages', '404'), ('src/pages', '404'), ('src/routes', '+error')):
        if (root / folder).is_dir() and ('next' in facts['deps'] or '@sveltejs/kit' in facts['deps']): return [dict(file=f'{folder}/{name}', line=0, kind='notfound', why='this file does not exist yet, so people see the plain page of the framework')]
    pages = [p for p in facts['files'] if p.suffix.lower() == '.html' and len(p.relative_to(root).parts) <= 2]
    if not facts['known'] and len(pages) >= 3: return [dict(file='404.html', line=0, kind='notfound', why='this file does not exist yet. GitHub Pages, Netlify and Cloudflare Pages show it for a wrong address')]
    return []


def is_shown(text, name):
    """Does the screen look at this value: if (name), {name && ...}, v-if="name", {#if name}, {name.message}?"""
    x = rf'!?!?{re.escape(name)}(?:\.\w+|\?\.\w+)*'
    return bool(re.search(rf'\bif\s*\(\s*{x}\s*(?:\)|&&|\|\||[!=]==?)|[{{(:?]\s*{x}\s*(?:&&|\?(?!\.)|\|\||[!=]==?)|v-(?:else-)?(?:if|show)="[^"]*\b{re.escape(name)}\b|{{[#:](?:else )?if [^}}]*\b{re.escape(name)}\b|>[^<>]*{{+\s*{x}\s*}}', text))


def failure_is_shown(text, loud=True):
    """A request that fails ends in a value, and the screen shows that value. Keeping the error is not enough: somebody has to see it."""
    if re.search(r'<(?:Error|Offline)Scene\b|blankling/(?:error|offline)\.svg', text): return True
    names = set()
    for m in re.finditer(r'\.catch\(|\bcatch\b\s*(?:\([^)]*\))?\s*{', text):
        after = text[m.end():m.end() + 400]
        if m[0][0] == '.':
            if direct := re.match(r'\s*set([A-Z]\w*)\s*\)', after): names.add(direct[1][0].lower() + direct[1][1:])
            after = after.split('\n\n')[0]
        else: after = re.split(r'\n?\s*}\s*(?:finally|\n)', after)[0]
        if loud and re.search(r'\b\w*(?:[tT]oast|[aA]lert|[nN]otif|[sS]nack[bB]ar|[mM]essage)\w*(?:\.\w+)?\(|innerHTML|textContent|innerText|showBoundary\(', after): return True
        for name, value in re.findall(r'\bset([A-Z]\w*)\(\s*([^)\n]*)', after): 
            if not re.match(r'(?:\[\s*\]|{\s*}|null|undefined|false|0|\'\'|"")\s*$', value): names.add(name[0].lower() + name[1:])
        for name, value in re.findall(r'(?<![\w.])(\w+)(?:\.value)?\s*=(?![=>])\s*([^;\n]+)', after):
            if not re.match(r'(?:\[\s*\]|{\s*}|null|undefined|false|0|\'\'|"")\s*[;})]*\s*$', value): names.add(name)
    return any(is_shown(text, n) for n in names)


def waiting_is_shown(text):
    """`if (!recipes) return <p>One moment</p>`: the value is still missing, and the screen says so."""
    if re.search(r'<LoadingScene\b|blankling/loading\.svg', text): return True
    empty = re.findall(r'\[\s*(\w+)\s*,\s*set\w+\s*\]\s*=\s*(?:\w+\.)?useState(?:<[^=]*>)?\(\s*(?:null|undefined)?\s*\)|\b(?:const|let)\s+(\w+)\s*=\s*(?:ref|shallowRef|\$state)(?:<[^=]*>)?\(\s*(?:null|undefined)?\s*\)', text)
    return any(re.search(rf'\bif\s*\(\s*(?:!\s*{n}|{n}\s*===?\s*(?:null|undefined))\s*\)\s*{{?\s*return\s*\(?\s*<|[{{(:?]\s*!\s*{n}\s*(?:&&|\?)\s*\(?\s*<|v-(?:else-)?if="!\s*{n}"|{{#if !\s*{n}\s*}}', text) for pair in empty for n in pair if n)


def no_fetch_states(ui, places):
    out = []
    for p, at, text, _ in ui:
        text = bare(text)
        m = re.search(r'\bfetch\(|\baxios\b[.(]|\buseQuery\(|\buseSWR\(|\buseFetch\(', text)
        if not m or 'method:' in text: continue
        here = {q['kind'] for q in places if q['file'] == at}
        gone = [k for k, shown in (('loading', 'loading' in here or waiting_is_shown(text)), ('error', here & {'error', 'offline'} or failure_is_shown(text))) if not shown]
        if gone: out.append(dict(file=at, line=text[:m.start()].count('\n') + 1, kind=gone[0], also=gone[1:], why='data comes from the network here, and nothing is shown while it is on its way or when it fails' if len(gone) == 2 else 'data comes from the network here, and nothing is shown ' + ('while it is on its way' if gone[0] == 'loading' else 'when it fails')))
    return out[:6]


def told_wrong(ui, places):
    """A request fails, and the screen says that there is nothing. That is not true, and nobody can try again."""
    out = []
    for p, at, text, _ in ui:
        text = bare(text)
        if any(q['file'] == at and q['kind'] in ('error', 'offline') for q in places) or failure_is_shown(text, loud=False): continue
        if m := re.search(r'\bcatch\b[^{]{0,20}{[^{}]{0,200}?(?:\bset\w+\(\s*(?:\[\s*\]|null)\s*\)|\w+\.value\s*=\s*(?:\[\s*\]|null))', text):
            out.append(dict(file=at, line=text[:m.start()].count('\n') + 1, kind='error', why='when this request fails, the screen says that there is nothing. Show the error there, with a button that tries again'))
    return out[:4]
