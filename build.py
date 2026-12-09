#!/usr/bin/env python3
"""Build Menu Studio into one self-contained HTML file.

    python3 build.py                      -> the main studio page (private name, see links.json),
                                             one page per shared menu (e.g. Lilia buffet tags) and a
                                             neutral index.html
    python3 build.py --new-link lilia-buffet   -> gives that page a new address (old link stops working);
                                             use "studio" to renew the main studio address
    python3 build.py --adobe-arabic DIR   -> dist/Menu_Studio_internal.html, with the licensed
                                             Adobe Arabic fonts (AdobeArabic-Regular/-Bold/-Italic
                                             .woff2 or .otf in DIR) built in. Never commit that file.

Only the Python standard library is needed.
"""
import base64, json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
p = lambda *a: os.path.join(SRC, *a)
read = lambda *a: open(p(*a), encoding='utf-8').read()
b64 = lambda path: base64.b64encode(open(path, 'rb').read()).decode()
font = lambda name: b64(p('fonts', name))

LAT = ('U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,'
       'U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD')
LATEXT = ('U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+2020,'
          'U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF')
ARAB = ('U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,'
        'U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC')
ff = lambda fam, data, extra='': (f"@font-face{{font-family:'{fam}';{extra}"
                                   f"src:url(data:font/woff2;base64,{data}) format('woff2');}}\n")


def diya_fonts(adobe_dir):
    css = ff('EB Garamond V', font('eb-garamond-latin-wght-normal.woff2'), 'font-style:normal;font-weight:400 800;')
    css += ff('EB Garamond V', font('eb-garamond-latin-wght-italic.woff2'), 'font-style:italic;font-weight:400 800;')
    if adobe_dir:  # licensed build (internal use only)
        for name, w, st in (('Regular', 400, 'normal'), ('Bold', 700, 'normal'), ('Italic', 400, 'italic')):
            f = next(os.path.join(adobe_dir, f'AdobeArabic-{name}.{e}') for e in ('woff2', 'otf')
                     if os.path.exists(os.path.join(adobe_dir, f'AdobeArabic-{name}.{e}')))
            fmt = 'woff2' if f.endswith('woff2') else 'opentype'
            css += (f"@font-face{{font-family:'AdobeArabicE';font-weight:{w};font-style:{st};"
                    f"src:url(data:font/{fmt};base64,{b64(f)}) format('{fmt}');}}\n")
    else:  # public build: Noto Naskh Arabic (OFL), scaled to Adobe Arabic's width
        for w in (400, 700):
            css += ff('AdobeArabicE', font(f'noto-naskh-arabic-arabic-{w}-normal.woff2'),
                      f'font-weight:{w};font-style:normal;size-adjust:72.5%;')
    return css


def tayo_fonts():
    css = ''
    # Alverata (Tayō brand font) — files supplied by the hotel, in src/fonts/licensed/
    for name, w, st in (('alverata-400', 400, 'normal'), ('alverata-400-italic', 400, 'italic'),
                        ('alverata-500', 500, 'normal'), ('alverata-700', 700, 'normal')):
        if os.path.exists(p('fonts', 'licensed', name + '.woff2')):
            css += ff('Alverata', font(os.path.join('licensed', name + '.woff2')), f'font-weight:{w};font-style:{st};')
    for w in (400, 500, 700):
        css += ff('Spectral T', font(f'spectral-latin-{w}-normal.woff2'), f'font-weight:{w};unicode-range:{LAT};')
        css += ff('Spectral T', font(f'spectral-latin-ext-{w}-normal.woff2'), f'font-weight:{w};unicode-range:{LATEXT};')
    css += ff('Spectral T', font('spectral-latin-400-italic.woff2'), f'font-weight:400;font-style:italic;unicode-range:{LAT};')
    css += ff('Spectral T', font('spectral-latin-ext-400-italic.woff2'), f'font-weight:400;font-style:italic;unicode-range:{LATEXT};')
    for sub, rng in (('arabic', ARAB), ('latin', LAT), ('latin-ext', LATEXT)):
        css += ff('Readex T', font(f'readex-pro-{sub}-wght-normal.woff2'), f'font-weight:160 700;unicode-range:{rng};')
    return css


def build(adobe_dir=None, standalone=None, share_links=None):
    """standalone: a menu id -> a page with only that menu (no outlet or menu screens)."""
    outlet = standalone.split('-')[0] if standalone else None
    fonts_diya = diya_fonts(adobe_dir) if outlet in (None, 'diya') else ''
    fonts_tayo = tayo_fonts() if outlet in (None, 'tayo') else ''
    head = (read('app_head.html').replace('/*FONTS*/', read('fonts', 'base-fonts.css'))
            .replace('/*DIYAFONTS*/', fonts_diya).replace('/*TAYOFONTS*/', fonts_tayo))
    diya = (read('diya_seed.js').replace('__AT_TEAS__', read('data', 'at_teas.json'))
            .replace('__DR_TEAS__', read('data', 'dr_teas.json'))
            .replace('__DIYA_LOBBY_DRINKS__', read('data', 'diya_lobby_drinks.json'))
            .replace('__DIYA_DRINKS__', read('data', 'diya_drinks.json'))
            .replace('__DIYA_LOGO__', 'data:image/png;base64,' + b64(p('assets', 'diya_logo.png'))))
    tayo = (read('tayo_seed.js').replace('__TAYO_DATA__', read('data', 'tayo_seed_data.json'))
            .replace('__TAYO_LOGO__', 'data:image/png;base64,' + b64(p('assets', 'tayo_logo.png'))))
    if standalone:
        pre = ('const STANDALONE=' + json.dumps({'menu': standalone}) + ';\n'
               'const LOGOS=' + read('data', 'logos.json') + ';\n'
               'const TAYO_ART=' + (read('data', 'tayo_art.json') if outlet == 'tayo' else '{}') + ';\n'
               'const DIYA_ILLUS=' + ('"data:image/jpeg;base64,' + b64(p('assets', 'diya_illustration.jpg')) + '"' if outlet == 'diya' else '""') + ';\n')
        trim = f'for(const k in SEED_MENUS)if(k!=={json.dumps(standalone)})delete SEED_MENUS[k];\n'
    else:
        pre = ('const STANDALONE=null;\nconst SHARE_LINKS=' + json.dumps(share_links or {}) + ';\n'
               'const LOGOS=' + read('data', 'logos.json') + ';\n'
               'const TAYO_ART=' + read('data', 'tayo_art.json') + ';\n'
               'const DIYA_ILLUS="data:image/jpeg;base64,' + b64(p('assets', 'diya_illustration.jpg')) + '";\n')
        trim = ''
    js = pre + '\n'.join([read('seed.js'), diya, tayo, trim, read('engine.js'), read('diya_engine.js'),
                           read('tayo_engine.js'), read('buffet_engine.js'), read('sync.js'), read('app.js')])
    return head + '<script>\n' + js + '\n</script>\n</body>\n</html>\n'


LANDING = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>The Mangroves Abu Dhabi</title>
<style>html,body{height:100%;margin:0}body{display:grid;place-items:center;background:#ECE6DA;color:#324F47;font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;text-align:center}
b{display:block;font-size:17px;margin-bottom:6px}</style></head>
<body><div><b>The Mangroves Abu Dhabi</b>Please use the link you were given.</div></body></html>
"""

# Which single-menu pages to publish (menu id -> file name prefix). Add more here later.
STANDALONE_PAGES = {'lilia-buffet': 'buffet-lilia'}


def links(renew=()):
    """links.json holds the private page names. Delete an entry (or use --new-link) to make a new one;
    the old address then stops working."""
    import secrets
    path = os.path.join(ROOT, 'links.json')
    L = json.load(open(path)) if os.path.exists(path) else {}
    if 'studio' not in L or 'studio' in renew:
        L['studio'] = 'studio-' + secrets.token_urlsafe(9).replace('_', 'x').replace('-', 'z')
    pages = L.setdefault('pages', {})
    for mid, prefix in STANDALONE_PAGES.items():
        if mid not in pages or mid in renew:
            pages[mid] = prefix + '-' + secrets.token_urlsafe(9).replace('_', 'x').replace('-', 'z')
    json.dump(L, open(path, 'w'), indent=2)
    return L


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--adobe-arabic'] and len(args) > 1:
        os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
        out = os.path.join(ROOT, 'dist', 'Menu_Studio_internal.html')
        html = build(args[1])
        open(out, 'w', encoding='utf-8').write(html)
        print(f'Wrote {os.path.relpath(out, ROOT)} ({len(html) / 1e6:.1f} MB)')
        sys.exit()
    renew = args[args.index('--new-link') + 1:] if '--new-link' in args else []
    L = links(renew)
    keep = {'index.html', L['studio'] + '.html'} | {v + '.html' for v in L['pages'].values()}
    for f in os.listdir(ROOT):   # remove pages whose address was renewed
        if f.endswith('.html') and f not in keep and (f.startswith('studio-') or any(f.startswith(x + '-') for x in STANDALONE_PAGES.values())):
            os.remove(os.path.join(ROOT, f)); print('Removed old page', f)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(LANDING)
    share = {mid: name + '.html' for mid, name in L['pages'].items()}
    html = build(share_links=share)
    open(os.path.join(ROOT, L['studio'] + '.html'), 'w', encoding='utf-8').write(html)
    print(f"Main studio:   {L['studio']}.html ({len(html) / 1e6:.1f} MB)")
    for mid, name in L['pages'].items():
        h = build(standalone=mid)
        open(os.path.join(ROOT, name + '.html'), 'w', encoding='utf-8').write(h)
        print(f'{mid:14s} {name}.html ({len(h) / 1e6:.1f} MB)')
