#!/usr/bin/env python3
"""Build the illustrated bilingual CAP product catalogue (A4 PDF, ID and EN).

Content lives in catalog_data.py, illustrations and charts in catalog_art.py.
The pages are laid out in HTML/CSS and printed to PDF with headless Chromium.

    python3 scripts/build_product_catalog.py            # build both PDFs
    python3 scripts/build_product_catalog.py --html     # also keep the HTML

Chromium is taken from $CHROME, a system chromium/chrome, or the Playwright
cache (~/.cache/ms-playwright). Official product photos placed at
assets/catalog/photos/<series-id>.(jpg|jpeg|png|webp) replace the drawn
illustration of that series.
"""
import base64
import glob
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog_art import chart, illustration  # noqa: E402
from catalog_data import BRANDS, LBL  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'catalog'
PHOTOS = OUT / 'photos'
RENDERS = OUT / 'renders'
YEAR = 2027  # catalogue edition year (update when the new edition is issued)

UI = {
    'id': {
        'title': 'Katalog Produk', 'subtitle': 'Otomasi industri · Drive & motor · Pompa · Instrumentasi · IIoT',
        'brands': 'brand', 'series': 'seri produk', 'contents': 'Daftar isi', 'about': 'Tentang CAP',
        'map': 'Peta portofolio', 'map_lead': 'Kategori produk yang dicakup setiap brand dalam katalog ini.',
        'key_features': 'Fitur utama', 'specs': 'Data teknis', 'apps': 'Aplikasi', 'overview': 'Seri dalam katalog ini',
        'official': 'Referensi resmi', 'source': 'Sumber data', 'page': 'Halaman',
        'inquiry': 'Panduan permintaan penawaran', 'contact': 'Hubungi kami',
        'illus': 'Ilustrasi CAP, bukan foto produk', 'render': 'Ilustrasi produk', 'head_office': 'Kantor Pusat — Jakarta', 'branch': 'Kantor Cabang & Workshop — Semarang',
        'phone': 'Telepon', 'email': 'Email', 'footer': 'PT Cipta Anugrah Perkasa · Katalog Produk',
        'about_title': 'Mitra otomasi yang dapat diandalkan',
        'about_text': ['PT Cipta Anugrah Perkasa bergerak dalam solusi otomasi industri dan komersial. Dengan lokasi di Jakarta dan Semarang, kami mendukung kebutuhan berbagai sektor, mulai dari HVAC dan manufaktur hingga pengolahan air, tekstil, makanan & minuman, serta otomotif.',
                       'Katalog ini merangkum seri produk pilihan dari brand kelas dunia, lengkap dengan fitur utama, data teknis ringkas, dan contoh aplikasi, sebagai titik awal diskusi pemilihan produk bersama tim kami.'],
        'services': [('Otomasi industri', 'Manufaktur, tekstil, makanan & minuman, otomotif.'), ('Otomasi komersial & HVAC', 'Aplikasi komersial dan sistem HVAC gedung.'), ('Air & proses', 'Pengolahan air dan aplikasi proses industri.')],
        'cats': ['Drive & motor', 'Pompa', 'Pneumatik', 'PLC & kontrol', 'Sensor', 'Instrumen proses', 'IIoT & data', 'Kabel & koneksi'],
        'disclaimer': 'Katalog ini adalah panduan pemilihan, bukan konfirmasi stok, status kemitraan, harga, sertifikasi, atau ketersediaan. Data teknis diringkas dari dokumen dan situs resmi pabrikan pada tanggal yang tercantum di setiap bagian, dan dapat berubah sewaktu-waktu. Selalu konfirmasikan model, rating, dan kesesuaian aplikasi melalui datasheet terkini dan penawaran resmi. Ilustrasi produk adalah gambar konseptual buatan CAP, bukan foto atau gambar teknis pabrikan. Semua merek dagang adalah milik pemiliknya masing-masing.',
        'steps': [('Kebutuhan', 'Jelaskan aplikasi, media/beban, dan tujuan proyek.'), ('Data teknis', 'Siapkan data sesuai daftar di bawah.'), ('Seleksi', 'Tim CAP mencocokkan seri & varian dengan katalog pabrikan.'), ('Penawaran', 'Konfirmasi model, opsi, dokumen, dan waktu pengiriman.')],
        'checklists': [
            ('Drive & soft starter', ['Data motor (kW, A, V, rpm)', 'Jenis beban & profil duty', 'Suplai & lingkungan EMC', 'Fieldbus & fungsi safety', 'Enclosure / IP & ambien']),
            ('Pompa & booster', ['Kapasitas (m³/h) & head (m)', 'Jenis dan temperatur cairan', 'Kondisi suction / NPSH', 'Material & standar (UL/FM, NFPA)', 'Suplai listrik & panel']),
            ('Motor & gearmotor', ['Daya, rpm, torsi output', 'Tegangan & frekuensi', 'Mounting, frame, poros', 'Area berbahaya / IP / IC', 'Operasi dengan inverter']),
            ('Instrumen ukur', ['Variabel & rentang ukur', 'Media, tekanan, temperatur', 'Koneksi proses & material', 'Output / protokol', 'Approval (Ex, hygienic)']),
            ('PLC, I/O & IIoT', ['Daftar I/O & jenis sinyal', 'Protokol perangkat & tujuan', 'Jumlah data point & interval', 'Kebutuhan safety / redundansi', 'Versi software & lisensi']),
        ],
        'stats_labels': ['brand', 'seri produk', 'kantor: Jakarta & Semarang'],
        'selector': 'Pemilih cepat berdasarkan aplikasi', 'sel_cols': ['Aplikasi', 'Seri yang relevan dalam katalog ini'],
        'sel_rows': ['HVAC & gedung', 'Air bersih & air limbah', 'Mesin & manufaktur', 'Proses, oil & gas, marine', 'Monitoring jarak jauh & data'],
    },
    'en': {
        'title': 'Product Catalogue', 'subtitle': 'Industrial automation · Drives & motors · Pumps · Instrumentation · IIoT',
        'brands': 'brands', 'series': 'product series', 'contents': 'Contents', 'about': 'About CAP',
        'map': 'Portfolio map', 'map_lead': 'Product categories covered by each brand in this catalogue.',
        'key_features': 'Key features', 'specs': 'Technical data', 'apps': 'Applications', 'overview': 'Series in this catalogue',
        'official': 'Official reference', 'source': 'Data source', 'page': 'Page',
        'inquiry': 'Quotation request guide', 'contact': 'Contact us',
        'illus': 'CAP illustration, not a product photo', 'render': 'Product illustration', 'head_office': 'Head Office — Jakarta', 'branch': 'Branch Office & Workshop — Semarang',
        'phone': 'Phone', 'email': 'Email', 'footer': 'PT Cipta Anugrah Perkasa · Product Catalogue',
        'about_title': 'Your reliable partner in automation',
        'about_text': ['PT Cipta Anugrah Perkasa provides industrial and commercial automation solutions. From our locations in Jakarta and Semarang we support a wide range of sectors, from HVAC and manufacturing to water treatment, textiles, food & beverage, and automotive.',
                       'This catalogue summarises selected product series from world-class brands, with key features, concise technical data, and typical applications, as a starting point for product selection with our team.'],
        'services': [('Industrial automation', 'Manufacturing, textiles, food & beverage, automotive.'), ('Commercial automation & HVAC', 'Commercial applications and building HVAC systems.'), ('Water & process', 'Water treatment and industrial process applications.')],
        'cats': ['Drives & motors', 'Pumps', 'Pneumatics', 'PLC & control', 'Sensors', 'Process instruments', 'IIoT & data', 'Cables & connection'],
        'disclaimer': 'This catalogue is a selection guide, not a confirmation of stock, partnership status, price, certification, or availability. Technical data is summarised from manufacturer documents and official websites on the dates stated in each section and may change at any time. Always confirm models, ratings, and application suitability against the current datasheet and a formal quotation. Product illustrations are conceptual drawings made by CAP, not manufacturer photos or technical drawings. All trademarks belong to their respective owners.',
        'steps': [('Requirement', 'Describe the application, medium/load, and project goal.'), ('Technical data', 'Prepare the data listed below.'), ('Selection', 'CAP matches series & variants against the manufacturer catalogue.'), ('Quotation', 'Confirm model, options, documents, and delivery time.')],
        'checklists': [
            ('Drives & soft starters', ['Motor data (kW, A, V, rpm)', 'Load type & duty profile', 'Supply & EMC environment', 'Fieldbus & safety functions', 'Enclosure / IP & ambient']),
            ('Pumps & boosters', ['Flow (m³/h) & head (m)', 'Liquid type and temperature', 'Suction conditions / NPSH', 'Materials & standards (UL/FM, NFPA)', 'Power supply & panel']),
            ('Motors & geared motors', ['Power, speed, output torque', 'Voltage & frequency', 'Mounting, frame, shaft', 'Hazardous area / IP / IC', 'Inverter operation']),
            ('Measuring instruments', ['Variable & measuring range', 'Medium, pressure, temperature', 'Process connection & material', 'Output / protocol', 'Approvals (Ex, hygienic)']),
            ('PLC, I/O & IIoT', ['I/O list & signal types', 'Device & target protocols', 'Data points & polling interval', 'Safety / redundancy needs', 'Software version & licences']),
        ],
        'stats_labels': ['brands', 'product series', 'offices: Jakarta & Semarang'],
        'selector': 'Quick selector by application', 'sel_cols': ['Application', 'Relevant series in this catalogue'],
        'sel_rows': ['HVAC & buildings', 'Water & wastewater', 'Machines & manufacturing', 'Process, oil & gas, marine', 'Remote monitoring & data'],
    },
}

# Brand × category coverage for the portfolio map (indices into UI['cats']).
COVERAGE = {
    'danfoss': [0], 'festo': [2, 0], 'standart-pompa': [1], 'marelli': [0], 'siemens': [3],
    'bliiot': [6, 3], 'wika': [5], 'autonics': [4, 3], 'vega': [5, 4], 'lapp': [7],
}
# Series ids per application row of the quick selector (order = UI 'sel_rows').
SELECTOR = [
    ['danfoss-fc102', 'sp-eco-snl', 'sp-th-cdlf', 'sp-snk-ulfm', 'bliiot-bl190', 'lapp-servo2yslcy'],
    ['danfoss-fc202', 'sp-sds', 'sp-smv', 'vega-puls6x', 'vega-bar', 'bliiot-s272', 'lapp-skintop-msm'],
    ['danfoss-fc280', 'danfoss-fc302', 'festo-dsbc', 'festo-cmmt', 'siemens-s71200g2', 'autonics-tm', 'autonics-bts', 'lapp-classic110', 'lapp-fd810'],
    ['marelli-bn', 'marelli-cm', 'wika-23250', 'wika-tr10c', 'vega-flex', 'lapp-unitronic-pb'],
    ['bliiot-bl101', 'bliiot-bl102', 'siemens-s71500', 'siemens-et200sp', 'lapp-etherline-pn'],
]
COVER_ARTS = ['vfd', 'pump_endsuction', 'plc_modular', 'gearmotor', 'radar', 'gauge']


def tr(value, lang):
    if isinstance(value, dict):
        return value[lang]
    return value


def esc(value, lang='id'):
    return html.escape(tr(value, lang))


def num(value, lang):
    """Language-neutral numbers in data use Indonesian separators; convert for EN."""
    if lang == 'en' and isinstance(value, str):
        return re.sub(r'(?<=\d)[.,](?=\d)', lambda m: '.' if m[0] == ',' else ',', value)
    return value


def asset_uri(rel):
    path = ROOT / rel
    mime = {'.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}[path.suffix.lower()]
    return f'data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}'


def _find(folder, series_id):
    for ext in ('jpg', 'jpeg', 'png', 'webp'):
        p = folder / f'{series_id}.{ext}'
        if p.is_file():
            return p.relative_to(ROOT).as_posix()
    return None


def photo_for(series_id):
    """Official photo first, then a CAP render; None means the vector illustration is used."""
    return _find(PHOTOS, series_id) or _find(RENDERS, series_id)


CSS = r'''
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Noto Sans", "Liberation Sans", "DejaVu Sans", sans-serif; color: #2f3237; font-size: 9.2pt; line-height: 1.45; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; break-after: page; background: #fff; }
.page:last-child { page-break-after: auto; break-after: auto; }
.pad { padding: 16mm 15mm 20mm; }
.red { color: #EC3223; }
.kicker { font-size: 7.5pt; letter-spacing: .18em; text-transform: uppercase; font-weight: 700; color: #EC3223; }
h1, h2, h3 { line-height: 1.12; color: #1f2226; }
h2 { font-size: 22pt; font-weight: 700; letter-spacing: -.01em; }
h3 { font-size: 13.5pt; font-weight: 700; }
.lead { font-size: 10.5pt; color: #4a4e55; line-height: 1.55; }
.muted { color: #6b7078; }
.small { font-size: 7.2pt; line-height: 1.4; }
.foot { position: absolute; left: 15mm; right: 15mm; bottom: 9mm; display: flex; justify-content: space-between; align-items: center; font-size: 7pt; color: #8a9098; border-top: .3mm solid #e1e3e6; padding-top: 2.5mm; }
.foot b { color: #2f3237; }
.foot .pn { display: inline-flex; align-items: center; justify-content: center; min-width: 8mm; height: 5.5mm; background: #2f3237; color: #fff; border-radius: 1mm; font-weight: 700; padding: 0 1.5mm; }
.tab { position: absolute; right: 0; top: 16mm; width: 7mm; height: 40mm; background: #EC3223; border-radius: 1.5mm 0 0 1.5mm; display: flex; align-items: center; justify-content: center; }
.opener .tab { z-index: 2; }
.tab span { writing-mode: vertical-rl; transform: rotate(180deg); white-space: nowrap; color: #ffffff; font-family: Arial, "Liberation Sans", sans-serif; font-weight: 700; font-size: 7pt; letter-spacing: .08em; text-transform: uppercase; }
/* cover */
.cover { background: #ffffff; color: #2f3237; }
.cover .shapes { position: absolute; inset: 0; width: 210mm; height: 297mm; }
.cover .logo { position: absolute; left: 15mm; top: 15mm; display: flex; align-items: center; gap: 4mm; }
.cover .logo img { width: 16mm; height: 16mm; border-radius: 2mm; background: #fff; }
.cover .logo .cname { display: block; font-family: Arial, "Liberation Sans", sans-serif; font-size: 10.5pt; letter-spacing: .02em; font-weight: 700; color: #1f2226; }
.cover .logo .ctag { display: block; font-family: Arial, "Liberation Sans", sans-serif; font-style: italic; font-size: 9pt; color: #5b6068; margin-top: .6mm; }
.cover .title { position: absolute; left: 15mm; top: 50mm; right: 15mm; }
.cover .title .kicker { color: #EC3223; }
.cover h1 { color: #1f2226; font-size: 44pt; font-weight: 700; margin: 4mm 0 5mm; letter-spacing: -.02em; line-height: 1.05; }
.cover h1 em { font-style: normal; color: #EC3223; }
.cover .title::after { content: ""; display: block; width: 22mm; height: 1.6mm; background: #EC3223; margin-top: 2mm; }
.cover .arts { position: absolute; left: 15mm; right: 15mm; top: 112mm; display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; }
.cover .arts div { background: #f5f6f7; border: .3mm solid #e3e6e9; border-radius: 3mm; height: 46mm; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.cover .arts svg, .cover .arts img { width: 92%; height: 92%; object-fit: contain; }
.cover .meta { position: absolute; left: 15mm; right: 15mm; bottom: 44mm; }
.cover .meta b { display: block; font-size: 16pt; color: #ffffff; letter-spacing: -.01em; }
.cover .logos { position: absolute; left: 15mm; right: 15mm; bottom: 12mm; display: grid; grid-template-columns: repeat(5, 1fr); gap: 2.5mm; background: #ffffff; border-radius: 3mm; padding: 3mm; box-shadow: 0 1mm 4mm rgba(0,0,0,.18); }
.cover .logos div { height: 11mm; border-radius: 1.5mm; display: flex; align-items: center; justify-content: center; padding: 2mm 2.5mm; border: .3mm solid #e3e6e9; }
.cover .logos img { max-width: 100%; max-height: 100%; object-fit: contain; }
.cover .yr { position: absolute; right: 15mm; top: 17mm; font-size: 9pt; font-weight: 700; color: #2f3237; letter-spacing: .1em; }

/* about */
.about-grid { display: grid; grid-template-columns: 1.05fr .95fr; gap: 10mm; margin-top: 8mm; }
.about-grid p { margin-bottom: 3.5mm; }
.svc { display: grid; gap: 3mm; margin-top: 6mm; }
.svc div { border-left: 1mm solid #EC3223; background: #f5f6f7; padding: 3mm 4mm; border-radius: 0 2mm 2mm 0; }
.svc b { display: block; font-size: 9.5pt; }
.toc { background: #f5f6f7; border-radius: 3mm; padding: 6mm; }
.toc h3 { margin-bottom: 4mm; }
.toc a { display: grid; grid-template-columns: 9mm 1fr auto; align-items: center; gap: 2mm; padding: 2.1mm 0; border-bottom: .25mm solid #dfe2e5; color: inherit; text-decoration: none; }
.toc a:last-child { border-bottom: 0; }
.toc .n { font-weight: 700; color: #EC3223; font-size: 8pt; }
.toc .t b { display: block; font-size: 9.5pt; }
.toc .t span { font-size: 7.5pt; color: #6b7078; }
.toc .p { font-weight: 700; font-size: 9pt; }
/* portfolio map */
.map { width: 100%; border-collapse: separate; border-spacing: 0; margin-top: 5mm; }
.map th { font-size: 7pt; font-weight: 700; text-transform: uppercase; letter-spacing: .03em; color: #5b6068; padding: 2mm 1mm; text-align: center; vertical-align: bottom; border-bottom: .5mm solid #2f3237; }
.map th:first-child { text-align: left; }
.map td { padding: 1.3mm 1.5mm; border-bottom: .25mm solid #e1e3e6; text-align: center; }
.map td:first-child { text-align: left; }
.map td:first-child { white-space: nowrap; }
.map .lg { display: inline-flex; width: 20mm; height: 8mm; align-items: center; justify-content: center; border-radius: 1.5mm; padding: 1.2mm 2mm; vertical-align: middle; margin-right: 3mm; border: .25mm solid #e1e3e6; }
.map .lg img { max-width: 100%; max-height: 100%; object-fit: contain; }
.map .nm { font-weight: 700; font-size: 9pt; }
.dot { display: inline-block; width: 4.2mm; height: 4.2mm; border-radius: 50%; background: #EC3223; }
.dot.o { background: #fff; border: .4mm solid #d0d3d7; width: 2.4mm; height: 2.4mm; }
.statrow { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; margin-top: 8mm; }
.stat { background: #2f3237; color: #fff; border-radius: 3mm; padding: 5mm; }
.stat b { display: block; font-size: 24pt; line-height: 1; }
.stat span { font-size: 8pt; color: #c9cdd2; }
/* brand opener */
.opener .hero { position: relative; height: 70mm; background: radial-gradient(110mm 90mm at 100% 0%, rgba(236,50,35,.08), transparent 70%), linear-gradient(180deg, #ffffff 0%, #f3f4f6 100%); color: #1f2226; padding: 15mm 15mm 0; border-bottom: .3mm solid #e1e3e6; }
.opener .hero::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 2mm; background: #EC3223; }
.opener .bignum { position: absolute; right: 15mm; top: 6mm; font-size: 74pt; font-weight: 700; color: rgba(31,34,38,.06); line-height: 1; }
.opener .hero .kicker { color: #EC3223; }
.opener .hero h2 { color: #1f2226; font-size: 30pt; margin: 3mm 0 3mm; }
.opener .hero .cat { font-size: 11pt; color: #5b6068; }
.opener .hero .lg { position: absolute; right: 15mm; bottom: 10mm; width: 56mm; height: 24mm; border-radius: 2.5mm; display: flex; align-items: center; justify-content: center; padding: 4mm 6mm; border: .3mm solid #e1e3e6; box-shadow: 0 1mm 3mm rgba(31,34,38,.08); }
.opener .hero .lg img { max-width: 100%; max-height: 100%; object-fit: contain; }
.opener .body { padding: 8mm 15mm 0; }
.opener .intro { font-size: 10.5pt; line-height: 1.6; color: #3d4147; max-width: 170mm; }
.kpis { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; margin: 6mm 0; }
.kpi { border: .3mm solid #e1e3e6; border-top: 1.2mm solid #EC3223; border-radius: 0 0 2mm 2mm; padding: 3.5mm 4mm; }
.kpi b { font-size: 19pt; line-height: 1.05; color: #1f2226; }
.kpi b small { font-size: 9pt; color: #5b6068; margin-left: 1mm; }
.kpi span { display: block; font-size: 7.8pt; color: #6b7078; margin-top: 1mm; }
.chartbox { background: #f7f8f9; border-radius: 3mm; padding: 4.5mm 5mm 3mm; }
.chartbox .ct { font-size: 8.5pt; font-weight: 700; margin-bottom: 2mm; color: #2f3237; }
.chartbox svg { width: 100%; height: auto; display: block; font-family: "Noto Sans", sans-serif; }
.ov { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.5mm; margin-top: 6mm; }
.ov > div { display: grid; grid-template-columns: 15mm 1fr; gap: 2mm; align-items: center; border: .3mm solid #e1e3e6; border-radius: 2mm; padding: 1.5mm 2.5mm 1.5mm 1.5mm; }
.ov svg, .ov img { width: 15mm; height: 11mm; object-fit: contain; }
.ov > div > div { min-width: 0; }
.ov b { font-size: 8pt; display: block; line-height: 1.2; }
.ov span { font-size: 6.8pt; color: #6b7078; line-height: 1.25; display: block; }
.ov .pg { color: #EC3223; font-weight: 700; }
.refline { margin-top: 5mm; font-size: 7.2pt; color: #6b7078; }
.refline b { color: #2f3237; }
/* series page */
.shead { display: flex; justify-content: space-between; align-items: center; padding-bottom: 3mm; border-bottom: .5mm solid #2f3237; }
.shead .bn { display: flex; align-items: center; gap: 3mm; }
.shead .bn .lg { width: 24mm; height: 9mm; border-radius: 1.5mm; display: flex; align-items: center; justify-content: center; padding: 1.2mm 2mm; border: .25mm solid #e1e3e6; }
.shead .bn img { max-width: 100%; max-height: 100%; object-fit: contain; }
.shead .bn b { font-size: 9.5pt; }
.shead .kicker { color: #8a9098; }
.series { display: grid; grid-template-columns: 70mm 1fr; gap: 8mm; padding: 8mm 0 0; height: 121mm; border-bottom: .3mm solid #e1e3e6; }
.series:last-of-type { border-bottom: 0; }
.series .vis { background: linear-gradient(160deg, #f7f8f9, #e9ebee); border-radius: 3mm; height: 62mm; display: flex; align-items: center; justify-content: center; position: relative; overflow: hidden; }
.series .vis svg { width: 94%; height: 94%; }
.series .vis img { max-width: 92%; max-height: 92%; object-fit: contain; }
.series .vis .cap { position: absolute; left: 3mm; bottom: 2mm; font-size: 5.8pt; color: #8a9098; }
.series .badge { position: absolute; left: 0; top: 4mm; background: #EC3223; color: #fff; font-size: 7pt; font-weight: 700; padding: 1mm 3mm 1mm 3mm; border-radius: 0 1mm 1mm 0; letter-spacing: .04em; }
.series .side .specs { margin-top: 4mm; }
.specs { width: 100%; border-collapse: collapse; font-size: 8pt; }
.specs td { padding: 1.3mm 0; border-bottom: .25mm solid #e6e8eb; vertical-align: top; }
.specs td:first-child { color: #6b7078; width: 40%; padding-right: 2mm; }
.specs td:last-child { font-weight: 600; }
.series h3 { font-size: 17pt; }
.series .tg { font-size: 10pt; color: #EC3223; font-weight: 600; margin: 1mm 0 2.5mm; }
.series .desc { color: #3d4147; margin-bottom: 4.5mm; font-size: 9.8pt; line-height: 1.55; }
.series .fl { font-size: 7.2pt; text-transform: uppercase; letter-spacing: .12em; font-weight: 700; color: #8a9098; margin-bottom: 1.5mm; }
.feat { list-style: none; display: grid; gap: 2.2mm; }
.feat li { position: relative; padding-left: 6mm; font-size: 9.2pt; line-height: 1.45; }
.feat li::before { content: ""; position: absolute; left: 0; top: 1.3mm; width: 3.2mm; height: 3.2mm; border-radius: 50%; background: #EC3223; }
.feat li::after { content: ""; position: absolute; left: 1.05mm; top: 1.95mm; width: 1.1mm; height: .6mm; border-left: .45mm solid #fff; border-bottom: .45mm solid #fff; transform: rotate(-45deg); }
.apps { margin-top: 5mm; display: flex; gap: 3mm; align-items: baseline; font-size: 8.8pt; background: #f5f6f7; border-radius: 2mm; padding: 2.5mm 3.5mm; }
.apps b { font-size: 7.2pt; text-transform: uppercase; letter-spacing: .1em; color: #8a9098; white-space: nowrap; }
.srcnote { position: absolute; left: 15mm; right: 15mm; bottom: 17mm; font-size: 6.4pt; color: #8a9098; line-height: 1.35; }
/* inquiry */
.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4mm; margin: 8mm 0 8mm; }
.step { position: relative; background: #f5f6f7; border-radius: 3mm; padding: 5mm 4mm 4mm; }
.step .no { width: 9mm; height: 9mm; border-radius: 50%; background: #EC3223; color: #fff; font-weight: 700; display: flex; align-items: center; justify-content: center; margin-bottom: 3mm; }
.step b { display: block; font-size: 10pt; margin-bottom: 1mm; }
.step span { font-size: 8pt; color: #5b6068; }
.cl { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; }
.cl div { border: .3mm solid #e1e3e6; border-radius: 2.5mm; padding: 4mm; }
.cl b { display: block; font-size: 9.5pt; margin-bottom: 2mm; padding-bottom: 2mm; border-bottom: .6mm solid #EC3223; }
.cl li { list-style: none; font-size: 8.2pt; padding: .8mm 0 .8mm 4.5mm; position: relative; }
.cl li::before { content: ""; position: absolute; left: 0; top: 2mm; width: 2.4mm; height: 2.4mm; border: .35mm solid #8a9098; border-radius: .5mm; }
.sel { width: 100%; border-collapse: collapse; }
.sel th { text-align: left; font-size: 7.2pt; text-transform: uppercase; letter-spacing: .1em; color: #8a9098; padding: 1.5mm 0; border-bottom: .5mm solid #2f3237; }
.sel td { padding: 1.8mm 0 .6mm; border-bottom: .25mm solid #e1e3e6; vertical-align: top; font-size: 8.6pt; }
.sel td:first-child { font-weight: 700; width: 46mm; padding-right: 3mm; }
.chip { display: inline-block; background: #f5f6f7; border-radius: 1.2mm; padding: .5mm 1.8mm; margin: 0 1.2mm 1.2mm 0; font-size: 7.4pt; }
.chip i { font-style: normal; color: #EC3223; font-weight: 700; margin-left: 1mm; }
.sendto { margin-top: 10mm; background: #EC3223; color: #fff; border-radius: 3mm; padding: 6mm 7mm; display: grid; grid-template-columns: 1.3fr 1fr 1fr; gap: 6mm; align-items: center; font-size: 9pt; font-weight: 600; }
.sendto b { display: block; font-size: 13pt; margin-bottom: 1mm; }
.sendto span { font-weight: 400; font-size: 8.4pt; color: #ffe3e0; }
.sendto i { display: block; font-style: normal; font-size: 7pt; letter-spacing: .14em; text-transform: uppercase; color: #ffd0cb; margin-bottom: 1mm; }
/* back cover */
.back { background: #ffffff; color: #2f3237; }
.back .band { position: absolute; inset: 0; background: radial-gradient(140mm 120mm at 0% 100%, rgba(236,50,35,.08), transparent 70%), linear-gradient(200deg, #ffffff 0%, #f5f6f7 100%); }
.back .inner { position: absolute; left: 15mm; right: 15mm; top: 20mm; bottom: 15mm; }
.back h2 { color: #1f2226; font-size: 30pt; margin: 3mm 0 8mm; }
.offices { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }
.office { background: #f5f6f7; border: .3mm solid #e3e6e9; border-top: 1mm solid #EC3223; border-radius: 3mm; padding: 6mm; }
.office h3 { color: #1f2226; font-size: 11pt; margin-bottom: 3mm; }
.office p { color: #3d4147; font-size: 9pt; margin-bottom: 3mm; }
.office dl { display: grid; grid-template-columns: 16mm 1fr; gap: 1.5mm; font-size: 9pt; }
.office dt { color: #5b6068; }
.office dd { color: #1f2226; font-weight: 600; }
.back .disc { position: absolute; left: 0; right: 0; bottom: 30mm; font-size: 7pt; color: #5b6068; line-height: 1.5; border-top: .3mm solid #e3e6e9; padding-top: 4mm; }
.back .sign { position: absolute; left: 0; right: 0; bottom: 0; display: flex; justify-content: space-between; align-items: center; }
.back .sign .sl { display: flex; align-items: center; gap: 4mm; }
.back .sign .sl > div { text-align: left; }
.back .sign .sr { font-size: 8pt; color: #5b6068; text-align: right; }
.back .sign img { width: 14mm; height: 14mm; border-radius: 2mm; background: #fff; border: .3mm solid #e3e6e9; }
.back .sign div { font-size: 8pt; color: #5b6068; text-align: right; }
.back .sign b { color: #1f2226; display: block; font-family: Arial, "Liberation Sans", sans-serif; font-size: 10pt; letter-spacing: .04em; }
.back .sign i { font-family: Arial, "Liberation Sans", sans-serif; }
'''


def footer(lang, page, brand=None):
    u = UI[lang]
    left = f'<span>{u["footer"]} {YEAR}</span>'
    mid = f'<b>{html.escape(brand)}</b>' if brand else ''
    return f'<div class="foot">{left}{mid}<span class="pn">{page:02d}</span></div>'


def logo_box(brand, cls='lg'):
    return f'<div class="{cls}" style="background:{brand["logo_bg"]}"><img src="{asset_uri(brand["logo"])}" alt="{html.escape(brand["name"])}"></div>'


def visual(series, lang, small=False):
    photo = photo_for(series['id'])
    if photo:
        return f'<img src="{asset_uri(photo)}" alt="{html.escape(tr(series["name"], lang))}">'
    return illustration(series['art'])


def plan_pages():
    """Return page list with numbers so TOC and overview cards can reference them."""
    pages = [('cover', None), ('about', None), ('map', None)]
    for b in BRANDS:
        pages.append(('opener', b))
        for i in range(0, len(b['series']), 2):
            pages.append(('series', (b, b['series'][i:i + 2])))
    pages += [('inquiry', None), ('back', None)]
    return pages


def page_cover(lang, n, ctx):
    u = UI[lang]
    arts = ''.join(f'<div>{illustration(a)}</div>' for a in COVER_ARTS)
    logos = ''.join(f'<div style="background:{b["logo_bg"]}"><img src="{asset_uri(b["logo"])}" alt="{html.escape(b["name"])}"></div>' for b in BRANDS)
    total = sum(len(b['series']) for b in BRANDS)
    meta = f'<div><b>Partner brands</b></div>'
    return f'''<section class="page cover"><svg class="shapes" viewBox="0 0 210 297" preserveAspectRatio="none" aria-hidden="true">
<polygon points="118,0 210,0 210,96" fill="#eef0f2"/>
<polygon points="186,0 210,0 210,24" fill="#2f3237"/>
<polygon points="0,252 210,212 210,297 0,297" fill="#2f3237"/>
<polygon points="0,198 184,297 0,297" fill="#ffffff"/>
<polygon points="0,206 170,297 0,297" fill="#EC3223"/>
<rect x="174" y="217" width="13" height="13" transform="rotate(45 180.5 223.5)" fill="#EC3223"/>
<rect x="193" y="236" width="8" height="8" transform="rotate(45 197 240)" fill="none" stroke="#ffffff" stroke-width=".6"/>
</svg>
<div class="logo"><img src="{asset_uri('assets/icons/Logo Company only.jpg')}" alt="CAP"><div><span class="cname">PT CIPTA ANUGRAH PERKASA</span><span class="ctag">Your reliable partner in automation</span></div></div>
<div class="yr">{"EDISI" if lang == "id" else "EDITION"} {YEAR}</div>
<div class="title"><div class="kicker">{u["subtitle"]}</div><h1>{u["title"]} <em>{YEAR}</em></h1></div>
<div class="arts">{arts}</div><div class="meta">{meta}</div><div class="logos">{logos}</div></section>'''


def page_about(lang, n, ctx):
    u = UI[lang]
    svc = ''.join(f'<div><b>{html.escape(a)}</b><span class="muted">{html.escape(b)}</span></div>' for a, b in u['services'])
    toc = [f'<a><span class="n">—</span><span class="t"><b>{u["map"]}</b></span><span class="p">{ctx["map"]:02d}</span></a>']
    for i, b in enumerate(BRANDS, 1):
        toc.append(f'<a><span class="n">{i:02d}</span><span class="t"><b>{html.escape(b["name"])}</b><span>{esc(b["category"], lang)}</span></span><span class="p">{ctx["brand"][b["key"]]:02d}</span></a>')
    toc.append(f'<a><span class="n">—</span><span class="t"><b>{u["inquiry"]}</b></span><span class="p">{ctx["inquiry"]:02d}</span></a>')
    toc.append(f'<a><span class="n">—</span><span class="t"><b>{u["contact"]}</b></span><span class="p">{ctx["back"]:02d}</span></a>')
    paras = ''.join(f'<p class="{"lead" if i == 0 else ""}">{html.escape(p)}</p>' for i, p in enumerate(u['about_text']))
    return f'''<section class="page"><div class="pad"><div class="kicker">{u["about"]}</div><h2>{u["about_title"]}</h2>
<div class="about-grid"><div>{paras}<div class="svc">{svc}</div></div><div class="toc"><h3>{u["contents"]}</h3>{''.join(toc)}</div></div></div>{footer(lang, n)}</section>'''


def page_map(lang, n, ctx):
    u = UI[lang]
    head = ''.join(f'<th>{html.escape(c)}</th>' for c in u['cats'])
    rows = []
    for b in BRANDS:
        filled_dot = '<span class=dot></span>'
        empty_dot = '<span class="dot o"></span>'
        cells = ''.join(f'<td>{filled_dot if i in COVERAGE[b["key"]] else empty_dot}</td>' for i in range(len(u['cats'])))
        rows.append(f'<tr><td>{logo_box(b)}<span class="nm">{html.escape(b["name"])}</span></td>{cells}</tr>')
    names = {s['id']: (tr(s['name'], lang), ctx['series'][s['id']]) for b in BRANDS for s in b['series']}
    sel_rows = ''.join(f'<tr><td>{html.escape(r)}</td><td>{"".join(f"<span class=chip>{html.escape(names[i][0])} <i>{names[i][1]:02d}</i></span>" for i in ids)}</td></tr>' for r, ids in zip(u['sel_rows'], SELECTOR))
    sel = f'<h3 style="margin:7mm 0 2mm">{u["selector"]}</h3><table class="sel"><thead><tr><th>{u["sel_cols"][0]}</th><th>{u["sel_cols"][1]}</th></tr></thead><tbody>{sel_rows}</tbody></table>'
    return f'''<section class="page"><div class="pad"><div class="kicker">{"Portofolio" if lang == "id" else "Portfolio"}</div><h2>{u["map"]}</h2><p class="lead" style="margin-top:3mm">{u["map_lead"]}</p>
<table class="map"><thead><tr><th>Brand</th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>{sel}</div>{footer(lang, n)}</section>'''


def page_opener(lang, n, ctx, brand):
    u = UI[lang]
    idx = BRANDS.index(brand) + 1
    kpis = ''.join(f'<div class="kpi"><b>{html.escape(num(v, lang))}<small>{html.escape(unit)}</small></b><span>{esc(lab, lang)}</span></div>' for v, unit, lab in brand['stats'])
    ov = []
    for s in brand['series']:
        ov.append(f'<div>{visual(s, lang)}<div><b>{esc(s["name"], lang)}</b><span>{esc(s["tag"], lang)}</span><span class="pg">{u["page"]} {ctx["series"][s["id"]]:02d}</span></div></div>')
    return f'''<section class="page opener"><div class="tab"><span>{html.escape(brand["name"])}</span></div><div class="hero"><div class="bignum">{idx:02d}</div><div class="kicker">{idx:02d} — {esc(brand["category"], lang)}</div><h2>{html.escape(brand["name"])}</h2><div class="cat">{esc(brand["category"], lang)}</div>{logo_box(brand)}</div>
<div class="body"><p class="intro">{esc(brand["intro"], lang)}</p><div class="kpis">{kpis}</div>
<div class="chartbox"><div class="ct">{esc(brand["chart"]["title"], lang)}</div>{chart(brand["chart"], lang)}</div>
<div class="fl kicker" style="margin-top:6mm;color:#8a9098">{u["overview"]}</div><div class="ov" style="margin-top:2mm">{''.join(ov)}</div>
<p class="refline"><b>{u["official"]}:</b> {html.escape(brand["url"])}</p></div>{footer(lang, n, brand["name"])}</section>'''


def series_block(lang, s):
    u = UI[lang]
    feats = ''.join(f'<li>{esc(f, lang)}</li>' for f in s['features'])
    specs = ''.join(f'<tr><td>{esc(LBL[k], lang)}</td><td>{html.escape(num(tr(v, lang), lang))}</td></tr>' for k, v in s['specs'])
    if _find(PHOTOS, s['id']):
        cap = ''
    else:
        cap = f'<span class="cap">{u["render"] if _find(RENDERS, s["id"]) else u["illus"]}</span>'
    return f'''<article class="series"><div class="side"><div class="vis"><span class="badge">{html.escape(tr(s["name"], lang))}</span>{visual(s, lang)}{cap}</div>
<table class="specs"><tbody><tr><td colspan="2" style="color:#8a9098;font-size:6.8pt;text-transform:uppercase;letter-spacing:.12em;font-weight:700">{u["specs"]}</td></tr>{specs}</tbody></table></div>
<div><h3>{esc(s["name"], lang)}</h3><div class="tg">{esc(s["tag"], lang)}</div><p class="desc">{esc(s["desc"], lang)}</p>
<div class="fl">{u["key_features"]}</div><ul class="feat">{feats}</ul><div class="apps"><b>{u["apps"]}</b><span>{esc(s["apps"], lang)}</span></div></div></article>'''


def page_series(lang, n, ctx, payload):
    brand, items = payload
    u = UI[lang]
    blocks = ''.join(series_block(lang, s) for s in items)
    return f'''<section class="page"><div class="tab"><span>{html.escape(brand["name"])}</span></div><div class="pad" style="padding-top:13mm"><div class="shead"><div class="bn">{logo_box(brand)}<b>{html.escape(brand["name"])}</b></div><span class="kicker">{esc(brand["category"], lang)}</span></div>{blocks}</div>
<p class="srcnote"><b>{u["source"]}:</b> {esc(brand["source"], lang)}</p>{footer(lang, n, brand["name"])}</section>'''


def page_inquiry(lang, n, ctx):
    u = UI[lang]
    steps = ''.join(f'<div class="step"><div class="no">{i}</div><b>{html.escape(a)}</b><span>{html.escape(b)}</span></div>' for i, (a, b) in enumerate(u['steps'], 1))
    cls = ''.join(f'<div><b>{html.escape(t)}</b><ul>{"".join(f"<li>{html.escape(x)}</li>" for x in items)}</ul></div>' for t, items in u['checklists'])
    tip = ('Lampirkan nameplate, datasheet lama, foto instalasi, atau P&ID bila ada: data ini mempercepat pencocokan model pengganti.' if lang == 'id'
           else 'Attach nameplates, old datasheets, installation photos, or P&IDs where available: they speed up matching a replacement model.')
    return f'''<section class="page"><div class="pad"><div class="kicker">{"Langkah berikutnya" if lang == "id" else "Next steps"}</div><h2>{u["inquiry"]}</h2>
<div class="steps">{steps}</div><div class="cl">{cls}<div style="background:#2f3237;color:#fff;border-color:#2f3237"><b style="border-color:#EC3223;color:#fff">{"Tips" if lang == "id" else "Tip"}</b><p style="font-size:8.6pt;color:#d5d8dc">{html.escape(tip)}</p></div></div>
<div class="sendto"><div><b>{"Kirim data kebutuhan Anda" if lang == "id" else "Send us your requirements"}</b><span>{"Tim kami membantu pencocokan seri, varian, dan dokumen pendukung." if lang == "id" else "Our team helps match series, variants, and supporting documents."}</span></div>
<div><i>Jakarta</i>021 29360030<br>csr01@cap-indonesia.co.id</div><div><i>Semarang</i>024-7692-8962<br>csr02@cap-indonesia.co.id</div></div></div>{footer(lang, n)}</section>'''


def page_back(lang, n, ctx):
    u = UI[lang]
    offices = [
        (u['head_office'], 'Gedung Office 8<br>Jl. Jenderal Sudirman, Lt. 18-A<br>Sudirman Central Business District (SCBD)<br>Kav. 52-53, Senayan, Kebayoran Baru, Jakarta', '021 29360030', 'csr01@cap-indonesia.co.id'),
        (u['branch'], 'Komp. Graha Padma, Jl. Padma Boulevard Blok AA1 No. 16<br>Semarang Barat – 50145', '024-7692-8962', 'csr02@cap-indonesia.co.id'),
    ]
    off = ''.join(f'<div class="office"><h3>{t}</h3><p>{a}</p><dl><dt>{u["phone"]}</dt><dd>{p}</dd><dt>{u["email"]}</dt><dd>{e}</dd></dl></div>' for t, a, p, e in offices)
    return f'''<section class="page back"><div class="band"></div><div class="inner"><div class="kicker" style="color:#EC3223">{u["contact"]}</div><h2>{"Mari diskusikan kebutuhan Anda." if lang == "id" else "Let’s discuss your requirements."}</h2>
<div class="offices">{off}</div><p class="disc">{html.escape(u["disclaimer"])}</p>
<div class="sign"><div class="sl"><img src="{asset_uri('assets/icons/Logo Company only.jpg')}" alt="CAP"><div><b>PT CIPTA ANUGRAH PERKASA</b><i>Your reliable partner in automation</i></div></div><div class="sr">{u["title"]} {YEAR}</div></div></div></section>'''


def build_html(lang):
    plan = plan_pages()
    ctx = {'pages': len(plan), 'brand': {}, 'series': {}}
    for i, (kind, payload) in enumerate(plan, 1):
        if kind in ('map', 'inquiry', 'back'):
            ctx[kind] = i
        elif kind == 'opener':
            ctx['brand'][payload['key']] = i
        elif kind == 'series':
            for s in payload[1]:
                ctx['series'][s['id']] = i
    render = {'cover': page_cover, 'about': page_about, 'map': page_map, 'inquiry': page_inquiry, 'back': page_back}
    pages = []
    for i, (kind, payload) in enumerate(plan, 1):
        if kind == 'opener':
            pages.append(page_opener(lang, i, ctx, payload))
        elif kind == 'series':
            pages.append(page_series(lang, i, ctx, payload))
        else:
            pages.append(render[kind](lang, i, ctx))
    title = f'{UI[lang]["title"]} {YEAR} — PT Cipta Anugrah Perkasa'
    return f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{"".join(pages)}</body></html>', len(plan)


def find_chrome():
    candidates = [os.environ.get('CHROME')]
    candidates += [shutil.which(n) for n in (
        'chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable',
        'msedge', 'msedge.exe',
    )]
    home = Path.home() / '.cache' / 'ms-playwright'
    candidates += sorted(glob.glob(str(home / 'chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell')), reverse=True)
    candidates += sorted(glob.glob(str(home / 'chromium-*/chrome-linux64/chrome')), reverse=True)
    for c in candidates:
        if c and Path(c).is_file():
            return c
    raise SystemExit('Chromium not found: set CHROME=/path/to/chrome')


def print_pdf(chrome, html_path, pdf_path):
    cmd = [chrome, '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', '--run-all-compositor-stages-before-draw',
           '--virtual-time-budget=10000', f'--print-to-pdf={pdf_path}', html_path.as_uri()]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if result.returncode or not pdf_path.is_file() or pdf_path.stat().st_size < 20000:
        raise RuntimeError(f'Chromium PDF export failed: {result.stderr[-1500:]}')


def main():
    keep_html = '--html' in sys.argv
    chrome = find_chrome()
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='cap-catalog-') as tmp:
        for lang in ('id', 'en'):
            doc, pages = build_html(lang)
            html_path = (OUT / f'cap-product-catalog-{lang}.html') if keep_html else Path(tmp) / f'catalog-{lang}.html'
            html_path.write_text(doc, encoding='utf-8')
            target = OUT / f'cap-product-catalog-{lang}.pdf'
            print_pdf(chrome, html_path, target)
            print(f'{target.relative_to(ROOT)}: {pages} pages, {target.stat().st_size // 1024} KiB')


if __name__ == '__main__':
    main()
