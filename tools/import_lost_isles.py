#!/usr/bin/env python3
"""Import a new build of the Lost Isles campaign book into static/lost-isles/.

Usage (from the repo root):  python3 tools/import_lost_isles.py path/to/lost-isles-book.zip

What it does, in order:
  1. Replaces static/lost-isles/ with the zip's lost-isles-book/ folder.
     static/lost-isles/sealed/ (the password page) is kept.
  2. Swaps the old "Go to…" <select> in each page's top bar for the chapter menu
     (skipped if the book build already has it), and adds the menu style to assets/site.css.
  3. Puts the cover picture (COVER) under the title on the contents page,
     and the dedication (tools/lost-isles-dedication.html) after the last group.
     Adds the cross-links in LINKS (e.g. Gazetteer -> adventure) if the build lacks them.
  4. Seals the adventures named in LOCKED in functions/lost-isles/_middleware.js:
     hides their chapter lists on the contents page and marks them in the menus.
Run it again at any time: every step can be repeated safely.
"""
import html, os, re, shutil, sys, tempfile, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(REPO, 'static', 'lost-isles')
KEEP = ['sealed']  # our own folders, kept when a new build is imported
MIDDLEWARE = os.path.join(REPO, 'functions', 'lost-isles', '_middleware.js')
COVER = 'gazetteer/img/khuragzir.jpg'  # picture under the title on the contents page
COVER_ALT = 'Khuragzir in the mountains'
SITE_CSS_MARK = '/* ---------- site colours (grey-brown) ---------- */'
SITE_CSS = SITE_CSS_MARK + '''
:root{--desk:#3d3635;--li-desk:#3d3635}
body{background:#3d3635 radial-gradient(ellipse at 50% 0,#4e4645 0,#3d3635 70%)!important}
.li-bar{background:linear-gradient(180deg,#4a4241,#3d3635)}
'''
ROW_CSS_MARK = "/* ---------- contents rows: long notes wrap ---------- */"
ROW_CSS = ROW_CSS_MARK + '''
@media(min-width:601px){.li-row em{white-space:normal;flex:0 1 auto;max-width:55%;text-align:right}}
'''
HERO_CSS_MARK = "/* ---------- player book: Player / Race / Class columns line up ---------- */"
HERO_CSS = HERO_CSS_MARK + '''
@media(min-width:601px){:is(#pascual-maganti,#ezekiel-tarmikos,#ricven-waveharp,#elyorac-redollan,#korrick-ironblood,#nimlye-induith)>.tw>table.stack{table-layout:fixed}}
'''
# Cross-links the site adds to book pages: (page, text to find, text to put right after it).
LINKS = [
    ('gazetteer',  # The Serpent's Teeth: last line of its DM box, like the other "Adventure:" buttons
     '<p class="keep"><strong>Sea serpents.</strong> A young sea serpent uses the plesiosaurus stat block with a swim speed of 60 feet. An old one uses the dragon turtle stat block, without the steam breath.</p>',
     '\n<p class="keep"><a class="go" href="../teeth/index.html">Adventure: The Song of the Teeth</a></p>'),
]
CSS_MARK = '/* ---------- chapter menu (replaces the old <select>) ---------- */'

MENU_CSS = r'''/* ---------- chapter menu (replaces the old <select>) ---------- */
.li-menu{position:relative;flex:none}
.li-menu>summary{list-style:none;display:inline-flex;align-items:center;gap:8px;padding:6px 12px 6px 10px;cursor:pointer;user-select:none;
 border:1px solid rgba(197,155,39,.6);border-radius:6px;color:var(--li-p1);background:rgba(255,240,200,.04);
 font:600 12px Cinzel,serif;letter-spacing:.08em;transition:background .15s,border-color .15s}
.li-menu>summary::-webkit-details-marker{display:none}
.li-menu>summary:hover,.li-menu[open]>summary{background:rgba(197,155,39,.16);border-color:var(--li-gold)}
.li-menu>summary:focus-visible{outline:2px solid #e9c766;outline-offset:2px}
.li-burger{display:grid;gap:3px;width:14px}
.li-burger i{display:block;height:2px;border-radius:2px;background:#e9c766;transition:transform .2s,opacity .2s}
.li-menu[open] .li-burger i:nth-child(1){transform:translateY(5px) rotate(45deg)}
.li-menu[open] .li-burger i:nth-child(2){opacity:0}
.li-menu[open] .li-burger i:nth-child(3){transform:translateY(-5px) rotate(-45deg)}
.li-panel{position:absolute;right:0;top:calc(100% + 12px);width:min(900px,calc(100vw - 24px));max-height:min(76vh,640px);overflow:auto;
 display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px 22px;padding:20px 22px 16px;
 background:linear-gradient(170deg,var(--li-p1),var(--li-p2));color:var(--li-ink);
 border:1px solid var(--li-gold);border-radius:6px;box-shadow:inset 0 0 30px rgba(120,75,25,.22),0 18px 40px rgba(0,0,0,.55);
 font:400 14px/1.35 "Libre Baskerville",Georgia,serif;letter-spacing:0;text-align:left;
 animation:li-drop .18s ease-out}
.li-panel::before{content:"";position:absolute;top:-7px;right:28px;width:12px;height:12px;transform:rotate(45deg);
 background:var(--li-p1);border-left:1px solid var(--li-gold);border-top:1px solid var(--li-gold)}
@keyframes li-drop{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
.li-col h3{margin:0;font:700 14px Cinzel,serif;letter-spacing:.08em;color:var(--li-red)}
.li-col h3+p{margin:1px 0 8px;font-size:11.5px;font-style:italic;color:#6b5a3e}
.li-col h3+p::after{content:"";display:block;height:3px;margin-top:6px;background:linear-gradient(90deg,var(--li-red),rgba(122,28,28,0))}
.li-col ol{list-style:none;margin:0 0 12px;padding:0}
.li-col a{display:block;padding:5px 8px;margin:0 -8px;border-radius:4px;color:var(--li-ink)!important;text-decoration:none}
.li-col a:hover,.li-col a:focus-visible{background:rgba(122,28,28,.1);color:var(--li-red)!important;outline:none}
.li-col a[aria-current="page"]{background:var(--li-red);color:var(--li-p1)!important;font-weight:700}
.li-panel-foot{grid-column:1/-1;display:flex;justify-content:space-between;align-items:center;gap:12px;
 margin-top:4px;padding-top:10px;border-top:1px dotted rgba(122,28,28,.4);font:600 12px Cinzel,serif;letter-spacing:.06em}
.li-panel-foot a{color:var(--li-red)!important;text-decoration:none}
.li-panel-foot a:hover{text-decoration:underline}
@media(max-width:900px){.li-panel{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){.li-menu{margin-left:auto}.li-menu+.li-step{margin-left:0}.li-menu-label{display:none}
 .li-panel{position:fixed;left:10px;right:10px;top:58px;width:auto;max-height:calc(100vh - 72px);grid-template-columns:1fr}
 .li-panel::before{display:none}}
@media (prefers-reduced-motion:reduce){.li-panel{animation:none}.li-burger i{transition:none}}
'''

MENU_JS = ('<script>(function(){var d=document.querySelector(".li-menu");if(!d)return;'
           'document.addEventListener("click",function(e){if(d.open&&!d.contains(e.target))d.open=false});'
           'document.addEventListener("keydown",function(e){if(e.key==="Escape"&&d.open){d.open=false;d.querySelector("summary").focus()}})})();</script>')

SELECT = re.compile(r'<select class="li-sel".*?</select>', re.S)


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    open(p, 'w', encoding='utf-8', newline='').write(s)


def unpack(zip_path):
    tmp = tempfile.mkdtemp()
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(tmp)
    src = os.path.join(tmp, 'lost-isles-book')
    if not os.path.isfile(os.path.join(src, 'index.html')):
        sys.exit('zip has no lost-isles-book/index.html')
    saved = {}
    for k in KEEP:
        p = os.path.join(BOOK, k)
        if os.path.isdir(p):
            saved[k] = os.path.join(tmp, '_keep_' + k)
            shutil.copytree(p, saved[k])
    if os.path.isdir(BOOK):
        shutil.rmtree(BOOK)
    shutil.copytree(src, BOOK)
    for k, p in saved.items():
        shutil.copytree(p, os.path.join(BOOK, k))
    shutil.rmtree(tmp)


def book_groups():
    """Groups and pages, read from the contents page: [(name, note, [(id, title), ...]), ...]"""
    s = read(os.path.join(BOOK, 'index.html'))
    out = []
    for sec in re.findall(r'<section class="li-group">(.*?)</section>', s, re.S):
        name = re.search(r'<h2>(.*?)</h2>', sec).group(1)
        note = (re.search(r'<p>(.*?)</p>', sec) or [None, ''])[1]
        pages = re.findall(r'<a class="li-row" href="([^"/]+)/index.html"><b>(.*?)</b>', sec)
        out.append((name, note, pages))
    return out


def menu(groups, cur):
    cols = []
    for name, note, pages in groups:
        cur_attr = lambda pid: ' aria-current="page"' if pid == cur else ''
        lis = ''.join(f'<li><a href="../{pid}/index.html" data-page="{pid}"{cur_attr(pid)}>{title}</a></li>'
                      for pid, title in pages)
        cols.append(f'<div class="li-col"><h3>{name}</h3><p>{note}</p><ol>{lis}</ol></div>')
    return ('<details class="li-menu"><summary aria-label="Chapters">'
            '<span class="li-burger" aria-hidden="true"><i></i><i></i><i></i></span>'
            '<span class="li-menu-label">Chapters</span></summary>'
            f'<div class="li-panel">{"".join(cols)}'
            '<div class="li-panel-foot"><a href="../index.html">Full contents</a>'
            '<a href="#start">Back to top</a></div></div></details>')


def add_menus():
    groups = book_groups()
    n = 0
    for d in sorted(os.listdir(BOOK)):
        p = os.path.join(BOOK, d, 'index.html')
        if d in KEEP or not os.path.isfile(p):
            continue
        s = read(p)
        if 'class="li-menu"' in s or not SELECT.search(s):
            continue
        s = SELECT.sub(lambda m: menu(groups, d), s, count=1)
        s = s.replace('</nav>', '</nav>' + MENU_JS, 1)
        write(p, s)
        n += 1
    css = os.path.join(BOOK, 'assets', 'site.css')
    c = read(css)
    if CSS_MARK not in c:
        c = c.rstrip('\n') + '\n' + MENU_CSS
    if ROW_CSS_MARK not in c:
        c = c.rstrip('\n') + '\n' + ROW_CSS
    if HERO_CSS_MARK not in c:
        c = c.rstrip('\n') + '\n' + HERO_CSS
    if SITE_CSS_MARK not in c:
        c = c.rstrip('\n') + '\n' + SITE_CSS
    write(css, c)
    print(f'menu added to {n} pages')


def add_cover():
    idx = os.path.join(BOOK, 'index.html')
    s = read(idx)
    has_cover = 'class="li-cover"' in s or not os.path.isfile(os.path.join(BOOK, COVER))
    fig = (f'<figure class="li-cover"><img src="{COVER}" alt="{COVER_ALT}" width="800" height="500"></figure>\n'
           '<style>.li-cover{margin:22px auto 6px;max-width:800px;padding:6px;background:linear-gradient(170deg,#f4e8d1,#e8d8b5);'
           'border:1px solid #c59b27;box-shadow:0 0 0 3px #f4e8d1,0 0 0 4px #7a1c1c,0 8px 22px rgba(43,29,18,.35)}'
           '.li-cover img{display:block;width:100%;height:auto}</style>\n')
    if not has_cover:
        s = re.sub(r'(<p class="by">.*?</p>\n)', lambda m: m.group(1) + fig, s, count=1, flags=re.S)
    write(idx, s)
    print('cover done')


def add_dedication():
    """Dedication to James Hardacre at the bottom of the contents page, after the last group."""
    idx = os.path.join(BOOK, 'index.html')
    s = read(idx)
    if 'class="li-dedication"' in s:
        return
    ded = read(os.path.join(REPO, 'tools', 'lost-isles-dedication.html')).strip()
    i = s.rindex('</section>') + len('</section>')
    write(idx, s[:i] + ded + s[i:])
    print('dedication added')


def add_links():
    for page, find, add in LINKS:
        p = os.path.join(BOOK, page, 'index.html')
        s = read(p)
        if add.strip() in s:
            continue
        if find not in s:
            print('link NOT added (text not found):', page, add.strip())
            continue
        write(p, s.replace(find, find + add, 1))
        print('link added:', page, '->', add.strip())


def seal():
    locked = re.search(r'const LOCKED = \[(.*?)\]', read(MIDDLEWARE)).group(1)
    locked = re.findall(r'"([^"]+)"', locked)
    idx = os.path.join(BOOK, 'index.html')
    s = read(idx)
    for slug in locked:
        pat = re.compile(r'(<li class="li-entry"><a class="li-row" href="' + re.escape(slug) +
                         r'/index.html">.*?<em>)(.*?)(</em></a>)(?:<details>.*?</details>)?(</li>)', re.S)
        s = pat.sub(lambda m: m.group(1) + (m.group(2) if 'li-lock' in m.group(2) else
                    m.group(2) + ' · <span class="li-lock">sealed: password needed</span>') + m.group(3) + m.group(4), s, count=1)
    if '.li-lock{' not in s:
        s = s.replace('</head>', '<style>.li-lock{color:#7a1c1c;font-weight:bold}</style>\n</head>', 1)
    write(idx, s)
    css = os.path.join(BOOK, 'assets', 'site.css')
    c = re.sub(r'\n/\* sealed adventures \*/\n[^\n]*\n?', '\n', read(css))
    sel = ','.join(f'.li-col a[data-page="{x}"]::after' for x in locked)
    c += ('\n/* sealed adventures */\n' + sel +
          '{content:"sealed";margin-left:6px;padding:0 5px;border:1px solid currentColor;border-radius:3px;'
          'font:700 9px/14px Cinzel,serif;letter-spacing:.08em;text-transform:uppercase;opacity:.7;vertical-align:1px}\n')
    write(css, c)
    print('sealed:', ', '.join(locked))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        unpack(sys.argv[1])
    add_menus()
    add_cover()
    add_dedication()
    add_links()
    seal()
