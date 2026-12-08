#!/usr/bin/env python3
"""Build static English pages and refresh language links on Indonesian pages."""
import html
import json
import posixpath
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
TRANSLATIONS = json.loads((ROOT / 'translations/en.json').read_text())
PAGES = [ROOT / 'index.html', *sorted((ROOT / 'produk').glob('*.html'))]
MENU = '<button class="menu-toggle" aria-label="Buka menu" aria-expanded="false" aria-controls="main-nav"><span></span><span></span></button>'

# English versions of blocks that the generic translation cannot produce (links to the other
# language's file, download file names). In the Indonesian page each block sits between
# <!-- NAME:start --> and <!-- NAME:end -->; the English page gets the text below instead.
# Pages under en/ are generated: change these blocks here, never in en/.
EN_BLOCKS = {
    'produk/portofolio.html': ('catalog-download', '''      <aside class="catalog-download" aria-labelledby="catalog-download-title">
        <div class="catalog-download-icon" aria-hidden="true">PDF</div>
        <div class="catalog-download-text">
          <h2 id="catalog-download-title">Product Catalogue 2027</h2>
          <p>All world-class brands in one document · 41 pages · PDF, about 15 MB</p>
        </div>
        <div class="catalog-download-actions">
          <a class="catalog-download-button" href="../../assets/catalog/cap-product-catalog-en.pdf" download="CAP-Product-Catalogue-2027-EN.pdf">Download catalogue <span aria-hidden="true">↓</span></a>
          <a class="catalog-download-alt" href="../../assets/catalog/cap-product-catalog-id.pdf" download="CAP-Katalog-Produk-2027-ID.pdf" hreflang="id">Indonesian version (ID)</a>
        </div>
      </aside>
'''),
}


def translate(value):
    if value in TRANSLATIONS:
        return TRANSLATIONS[value]
    if ' | Produk PT Cipta Anugrah Perkasa' in value:
        return value.replace(' | Produk PT Cipta Anugrah Perkasa', ' | PT Cipta Anugrah Perkasa Products')
    if value.startswith('PT Cipta Anugrah Perkasa — Your reliable partner in automation.'):
        return 'PT Cipta Anugrah Perkasa — Your reliable partner in automation. Industrial and commercial automation solutions in Jakarta and Semarang.'
    match = re.fullmatch(r'(.+) Jelajahi range (.+), aplikasi, dan panduan pemilihan bersama PT Cipta Anugrah Perkasa\.', value)
    if match:
        return f'{translate(match[1])} Explore the {match[2]} product range, applications, and selection guide with PT Cipta Anugrah Perkasa.'
    return value


def relative(target, page):
    return posixpath.relpath(target.relative_to(ROOT).as_posix(), page.parent.relative_to(ROOT).as_posix() or '.')


def add_controls(text, source, output, lang):
    id_page = source
    en_page = ROOT / 'en' / source.relative_to(ROOT)
    id_href, en_href = relative(id_page, output), relative(en_page, output)
    label = 'Pilih bahasa' if lang == 'id' else 'Choose language'
    menu = MENU if lang == 'id' else MENU.replace('Buka menu', 'Open menu')
    controls = f'''<!-- language-controls:start -->
    <div class="header-tools">
      <nav class="language-switch" aria-label="{label}">
        <a href="{id_href}" data-language="id" lang="id" hreflang="id" aria-label="Bahasa Indonesia"{(' aria-current="true"' if lang == 'id' else '')}>ID</a>
        <a href="{en_href}" data-language="en" lang="en" hreflang="en" aria-label="English"{(' aria-current="true"' if lang == 'en' else '')}>EN</a>
      </nav>
      {menu}
    </div>
    <!-- language-controls:end -->'''
    text = text.replace('  </header>', f'    {controls}\n  </header>', 1)
    alternates = f'''  <!-- language-alternates:start -->
  <link rel="alternate" hreflang="id" href="{id_href}">
  <link rel="alternate" hreflang="en" href="{en_href}">
  <!-- language-alternates:end -->
'''
    return text.replace('</head>', alternates + '</head>')


def english(text, source, output):
    chunks = re.split(r'(<[^>]+>)', text)
    for i, chunk in enumerate(chunks):
        if chunk.startswith('<'):
            def attribute(match):
                key, quote, raw = match.groups()
                value = html.unescape(raw)
                if key in ('href', 'src'):
                    url = urlsplit(value)
                    if not url.scheme and not url.netloc and url.path:
                        target = (source.parent / unquote(url.path)).resolve()
                        if target.name == 'cap-product-catalog-id.pdf':
                            target = target.with_name('cap-product-catalog-en.pdf')
                        if target in PAGES:
                            target = ROOT / 'en' / target.relative_to(ROOT)
                        value = relative(target, output)
                        if url.query:
                            value += '?' + url.query
                        if url.fragment:
                            value += '#' + url.fragment
                elif key in ('alt', 'aria-label', 'title', 'content'):
                    value = translate(value)
                elif key == 'lang':
                    value = 'en'
                return f'{key}={quote}{html.escape(value, quote=True)}{quote}'
            chunks[i] = re.sub(r'\b(href|src|alt|aria-label|title|content|lang)=("|\')(.*?)\2', attribute, chunk)
        else:
            trimmed = chunk.strip()
            if trimmed:
                leading = chunk[:len(chunk)-len(chunk.lstrip())]
                trailing = chunk[len(chunk.rstrip()):]
                chunks[i] = leading + html.escape(translate(html.unescape(trimmed)), quote=False) + trailing
    return ''.join(chunks)


for source in PAGES:
    original = source.read_text()
    clean = re.sub(r'\s*<!-- language-controls:start -->.*?<!-- language-controls:end -->', '', original, flags=re.S)
    clean = re.sub(r'\s*<!-- language-alternates:start -->.*?<!-- language-alternates:end -->\s*', '\n', clean, flags=re.S)
    clean = clean.replace(MENU, '')
    output = ROOT / 'en' / source.relative_to(ROOT)
    translated = english(clean, source, output)
    extra = EN_BLOCKS.get(source.relative_to(ROOT).as_posix())
    if extra:
        name, block = extra
        region = re.compile(rf'[ \t]*<!-- {name}:start -->.*?<!-- {name}:end -->\n', re.S)
        if len(region.findall(translated)) != 1:
            raise SystemExit(f'Marked block "{name}" not found exactly once in {source.name}')
        translated = region.sub(lambda _: block, translated)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(add_controls(translated, source, output, 'en'))
    source.write_text(add_controls(clean, source, source, 'id'))
print(f'Built {len(PAGES)} English pages and updated {len(PAGES)} Indonesian language switches.')
