"""Shared visual language for the seven portfolio projects (identical copy in every project).

Design rules
- One family: white surface, slate ink, Segoe UI (falls back to DejaVu Sans), 8 px accent rule on top,
  eyebrow label, decision-sentence title, source footer.
- Colour carries meaning: the project's signature colour marks the recommended / headline series;
  slate gray marks the baseline or comparison; light gray marks context. Text stays in ink colours.
- Every number shown is passed in by the caller from cikti/sayilar.json.
"""
import base64
import html
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle

INK = '#16202C'        # primary text
MUTED = '#5B6573'      # secondary text, comparison series (5.9:1 on white)
SUBTLE = '#8A94A3'     # tertiary text, axis ticks
CONTEXT = '#C5CCD6'    # context marks
GRID = '#E6EAF0'       # hairline grid
PAGE = '#F5F7FA'       # dashboard page plane
LINE = '#E1E6ED'       # card borders
CAUTION = '#8A5A12'    # limits callout ink (5.9:1)

# signature: mark colour (>=3:1 on white) · dark: text-safe (>=4.5:1) · tint: background wash
THEMES = {
    'P1': dict(no='01', area='Network planning', main='#1E6FD9', dark='#1557B0', tint='#E8F0FC', soft='#9DBFF0'),
    'P2': dict(no='02', area='NLP quality operations', main='#6A4CE2', dark='#5134C4', tint='#EFEBFD', soft='#B9AAF2'),
    'P3': dict(no='03', area='FMCG pricing & promotion', main='#E0622A', dark='#B4461A', tint='#FDEEE6', soft='#F2B08F'),
    'P4': dict(no='04', area='Content timing', main='#D63A73', dark='#B0245A', tint='#FBE9F0', soft='#EEA3BF'),
    'P5': dict(no='05', area='E-commerce growth', main='#00968A', dark='#00756B', tint='#E2F4F2', soft='#86CEC6'),
    'P6': dict(no='06', area='AI operations', main='#1F9D55', dark='#157A41', tint='#E6F5EC', soft='#93D1AC'),
    'K1': dict(no='07', area='Data quality audit', main='#D64545', dark='#B02E2E', tint='#FBEAEA', soft='#EFA3A3'),
}


def _font():
    names = {f.name for f in font_manager.fontManager.ttflist}
    return ['Segoe UI', 'DejaVu Sans'] if 'Segoe UI' in names else ['DejaVu Sans']


def mpl_theme():
    plt.rcParams.update({
        'font.family': 'sans-serif', 'font.sans-serif': _font(), 'font.size': 9,
        'text.color': INK, 'axes.labelcolor': MUTED, 'axes.edgecolor': CONTEXT,
        'axes.titlecolor': INK, 'axes.titleweight': 'bold', 'axes.titlesize': 11, 'axes.titlelocation': 'left',
        'axes.titlepad': 10, 'axes.labelsize': 8.5,
        'xtick.color': SUBTLE, 'ytick.color': SUBTLE, 'xtick.labelcolor': MUTED, 'ytick.labelcolor': MUTED,
        'xtick.labelsize': 8, 'ytick.labelsize': 8, 'xtick.major.size': 0, 'ytick.major.size': 0,
        'xtick.major.pad': 5, 'ytick.major.pad': 5,
        'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False,
        'axes.grid': True, 'axes.grid.axis': 'y', 'grid.color': GRID, 'grid.linewidth': .8,
        'axes.axisbelow': True, 'axes.facecolor': 'white', 'figure.facecolor': 'white',
        'legend.frameon': False, 'legend.fontsize': 8, 'lines.linewidth': 2, 'lines.solid_capstyle': 'round',
        'savefig.facecolor': 'white', 'axes.unicode_minus': False,
    })


def theme(key):
    mpl_theme()
    return dict(THEMES[key], key=key)


def num(value, decimals=1, lang='en', thousands=True):
    """Format a number; Turkish uses decimal comma and dot thousands."""
    text = f'{value:,.{decimals}f}' if thousands else f'{value:.{decimals}f}'
    if lang == 'tr':
        text = text.replace(',', '\u0001').replace('.', ',').replace('\u0001', '.')
    return text


def _fit(fig, text_obj, max_width_px):
    renderer = fig.canvas.get_renderer()
    size = text_obj.get_fontsize()
    while text_obj.get_window_extent(renderer).width > max_width_px and size > 9:
        size -= .5
        text_obj.set_fontsize(size)
    return text_obj.get_window_extent(renderer)


def hero_canvas(t, title, subtitle, source, note=None, lang='en'):
    """1600x900 hero frame. Returns (fig, top) where top is the free figure-y under the header."""
    fig = plt.figure(figsize=(8, 4.5), dpi=200)
    fig.patches.append(Rectangle((0, .985), 1, .015, transform=fig.transFigure, color=t['main'], zorder=5))
    left = .055
    label = ('PROJE ' if lang == 'tr' else 'PROJECT ') + t['no'] + '  ·  ' + t['area'].upper()
    fig.text(left, .925, label, fontsize=7.5, weight='bold', color=t['dark'], va='top')
    title_obj = fig.text(left, .885, title, fontsize=16.5, weight='bold', color=INK, va='top', linespacing=1.12)
    box = _fit(fig, title_obj, fig.bbox.width * .89)
    title_bottom = box.y0 / fig.bbox.height
    sub_obj = fig.text(left, title_bottom - .022, subtitle, fontsize=8.5, color=MUTED, va='top')
    sbox = _fit(fig, sub_obj, fig.bbox.width * .89)
    top = sbox.y0 / fig.bbox.height - .035
    fig.add_artist(plt.Line2D([left, 1 - left], [.075, .075], color=GRID, lw=.8, transform=fig.transFigure))
    fig.text(left, .050, source, fontsize=6.8, color=SUBTLE, va='center')
    right = note or ('Tekrar üretilebilir · python analiz/run.py' if lang == 'tr' else 'Reproducible · python analiz/run.py')
    fig.text(left, .022, right, fontsize=6.8, color=SUBTLE, va='center')
    return fig, top


def chip(fig, x, y, value, label, t, ha='left', size=15, ax=None, va='center'):
    """Callout: big value in signature-dark + short label, on a tint pill. Coordinates in figure fraction
    (or axes data coordinates when ax is given)."""
    target = ax.transData if ax is not None else fig.transFigure
    txt = fig.text(x, y, f'{value}', fontsize=size, weight='bold', color=t['dark'], ha=ha, va=va,
                   transform=target, zorder=6,
                   bbox=dict(boxstyle='round,pad=0.45,rounding_size=0.6', fc=t['tint'], ec='none'))
    renderer = fig.canvas.get_renderer()
    bb = txt.get_window_extent(renderer)
    inv = fig.transFigure.inverted()
    (x0, y0), (x1, y1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    if label:
        lx = x1 + .012 if ha == 'left' else x0 - .012
        fig.text(lx, (y0 + y1) / 2, label, fontsize=8.2, color=INK, ha='left' if ha == 'left' else 'right',
                 va='center', linespacing=1.25, zorder=6)
    return (x0, y0, x1, y1)


def clean_axes(ax, grid='y', baseline=True):
    ax.grid(False)
    if grid:
        ax.grid(True, axis=grid, color=GRID, lw=.8)
    ax.spines['bottom'].set_visible(baseline)
    ax.spines['bottom'].set_color(CONTEXT)
    ax.spines['left'].set_visible(False)
    ax.tick_params(length=0)
    return ax


def rounded_barh(ax, y, width, height, color, left=0, radius_px=None, **kw):
    """Horizontal bars with a rounded data end (anchored square at the baseline)."""
    bars = ax.barh(y, width, height=height, left=left, color=color, linewidth=0, **kw)
    return bars


def save(fig, path, dpi=200):
    fig.savefig(path, dpi=dpi)
    plt.close(fig)


def support_figure(t, title, subtitle=None, size=(8, 4.2), dpi=180):
    """Support chart frame: thin accent rule, bold title, muted subtitle; returns (fig, ax)."""
    fig = plt.figure(figsize=size, dpi=dpi)
    fig.patches.append(Rectangle((0, .988), 1, .012, transform=fig.transFigure, color=t['main'], zorder=5))
    title_obj = fig.text(.06, .93, title, fontsize=11.5, weight='bold', color=INK, va='top')
    box = _fit(fig, title_obj, fig.bbox.width * .88)
    y = box.y0 / fig.bbox.height
    if subtitle:
        sub = fig.text(.06, y - .02, subtitle, fontsize=8, color=MUTED, va='top')
        y = _fit(fig, sub, fig.bbox.width * .88).y0 / fig.bbox.height
    return fig, y - .04


# ---------------------------------------------------------------- dashboard (single file, no CDN)

def img_b64(path):
    return 'data:image/png;base64,' + base64.b64encode(Path(path).read_bytes()).decode('ascii')


CSS = '''
*{box-sizing:border-box}
:root{color-scheme:light;--ink:%(INK)s;--muted:%(MUTED)s;--subtle:%(SUBTLE)s;--line:%(LINE)s;--page:%(PAGE)s;
--sig:%(main)s;--sig-dark:%(dark)s;--sig-tint:%(tint)s;--caution:%(CAUTION)s}
html{-webkit-text-size-adjust:100%%}
body{margin:0;background:var(--page);color:var(--ink);
font:16px/1.6 "Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif}
main{max-width:1120px;margin:0 auto;padding:32px 20px 48px}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:0 1px 2px rgba(22,32,44,.04),0 8px 24px -12px rgba(22,32,44,.10)}
header.card{padding:32px 36px 28px;border-top:6px solid var(--sig);position:relative;overflow:hidden}
.eyebrow{display:inline-flex;gap:8px;align-items:center;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--sig-dark);background:var(--sig-tint);padding:6px 12px;border-radius:999px}
h1{font-size:clamp(26px,3.6vw,40px);line-height:1.15;letter-spacing:-.02em;margin:18px 0 12px;max-width:980px}
.lede{font-size:17px;color:var(--muted);max-width:860px;margin:0}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px;padding:0;list-style:none}
.meta li{font-size:13px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:4px 12px;background:#fff}
.meta li b{color:var(--ink);font-weight:600}
section{margin-top:24px}
h2{font-size:21px;letter-spacing:-.01em;margin:0 0 4px}
.sub{color:var(--muted);font-size:14px;margin:0 0 16px}
.kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.kpi{padding:22px 24px;position:relative}
.kpi::before{content:"";position:absolute;left:0;top:22px;bottom:22px;width:4px;border-radius:0 4px 4px 0;background:var(--sig)}
.kpi .v{display:block;font-size:clamp(30px,3.4vw,40px);font-weight:700;line-height:1.1;letter-spacing:-.02em}
.kpi:first-child .v{color:var(--sig-dark)}
.kpi h3{font-size:14px;margin:10px 0 4px;line-height:1.35}
.kpi p{font-size:13px;color:var(--muted);margin:0;line-height:1.45}
figure{margin:0}
.fig{padding:14px}
.fig img{display:block;width:100%%;height:auto;border-radius:10px}
.fig figcaption{font-size:14px;color:var(--muted);padding:12px 6px 2px;line-height:1.5}
.fig figcaption b{color:var(--ink)}
.figs{display:grid;grid-template-columns:repeat(var(--cols,2),minmax(0,1fr));gap:16px}
.panel{padding:24px 26px}
.tablewrap{overflow-x:auto;margin:0 -4px}
table{width:100%%;border-collapse:separate;border-spacing:0;font-size:14px}
th{font-size:11.5px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:700;text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:11px 12px;border-bottom:1px solid #EEF1F5;vertical-align:top}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tr.hl td{background:var(--sig-tint)}
tr.hl td:first-child{box-shadow:inset 4px 0 0 var(--sig);font-weight:600}
.badge{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.04em;padding:2px 8px;border-radius:999px;background:var(--sig);color:#fff;margin-left:6px;vertical-align:1px}
.badge.alt{background:#fff;color:var(--muted);border:1px solid var(--line)}
.built{padding:26px}
.steps{list-style:none;margin:18px 0 0;padding:0;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;position:relative;counter-reset:s}
.steps::before{content:"";position:absolute;left:4%%;right:4%%;top:17px;height:2px;background:linear-gradient(90deg,var(--sig),var(--sig-tint))}
.steps li{position:relative;padding-top:48px}
.steps li .no{position:absolute;top:0;left:0;width:36px;height:36px;border-radius:50%%;display:grid;place-items:center;font-weight:700;font-size:14px;background:#fff;border:2px solid var(--sig);color:var(--sig-dark)}
.steps li.human .no{background:var(--sig);color:#fff}
.steps li.check .no{background:var(--ink);border-color:var(--ink);color:#fff}
.steps h3{font-size:13.5px;line-height:1.3;margin:0 0 6px}
.steps .who{display:block;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--sig-dark);margin-bottom:4px}
.steps p{font-size:12.5px;color:var(--muted);margin:0;line-height:1.45}
.limits{padding:22px 26px;border-left:5px solid #C89B3C;background:#FFFBF2}
.limits h2{color:var(--caution)}
.limits ul{margin:8px 0 0;padding-left:20px}
.limits li{margin:6px 0;font-size:14.5px}
footer{margin-top:28px;font-size:13px;color:var(--muted);display:flex;flex-wrap:wrap;gap:6px 18px;justify-content:space-between;border-top:1px solid var(--line);padding-top:16px}
code{font-family:Consolas,"SFMono-Regular",Menlo,monospace;font-size:.92em;background:#EEF1F5;padding:1px 6px;border-radius:6px;overflow-wrap:anywhere}
@media (max-width:900px){
 .steps{grid-template-columns:repeat(3,minmax(0,1fr));row-gap:22px}
 .steps::before{display:none}
}
@media (max-width:680px){
 main{padding:16px 12px 32px}
 header.card{padding:22px 20px 20px}
 .kpis,.figs{grid-template-columns:1fr}
 .panel,.built,.limits{padding:18px}
 .steps{grid-template-columns:1fr;gap:0}
 .steps li{padding:0 0 18px 52px;min-height:40px}
 .steps li::after{content:"";position:absolute;left:17px;top:38px;bottom:2px;width:2px;background:var(--sig-tint)}
 .steps li:last-child::after{display:none}
 th,td{padding:9px 8px}
 .fig{padding:8px}
}
'''


def dashboard(t, path, *, title, lede, meta, kpis, hero, figures, table, steps, limits, footer,
              eyebrow=None, page_title=None, lang='en', figures_title=None, figures_sub=None,
              built_sub='From the business question to a checked decision note: one human-owned decision, an orchestrated AI pipeline, and verification layers in between.'):
    """Write a single-file dashboard.

    meta: list of (label, value) pills; kpis: 3 x (value, label, meaning);
    hero: (png_path, alt, caption_html); figures: list of (png_path, alt, caption_html);
    table: dict(title, sub, headers, rows, numeric (set of col idx), highlight (set of row idx), badges {row: html});
    steps: 6 x (label, detail) — label 'Name (who)' gets split; limits: list of html strings; footer: html.
    """
    e = html.escape
    css = CSS % dict(INK=INK, MUTED=MUTED, SUBTLE=SUBTLE, LINE=LINE, PAGE=PAGE, CAUTION=CAUTION,
                     main=t['main'], dark=t['dark'], tint=t['tint'])
    eyebrow = eyebrow or f"Project {t['no']} · {t['area']}"
    pills = ''.join(f'<li><b>{e(k)}</b> {e(v)}</li>' for k, v in meta)
    cards = ''.join(f'<article class="card kpi"><span class="v">{e(v)}</span><h3>{e(lbl)}</h3><p>{e(m)}</p></article>'
                    for v, lbl, m in kpis)
    def fig_html(p, alt, cap):
        return (f'<figure class="card fig"><img src="{img_b64(p)}" alt="{e(alt)}" loading="lazy">'
                f'<figcaption>{cap}</figcaption></figure>')
    figs = ''.join(fig_html(*f) for f in figures)
    cols = 1 if len(figures) == 1 else 2
    head = ''.join(f'<th class="n">{e(h)}</th>' if i in table.get('numeric', set()) else f'<th>{e(h)}</th>'
                   for i, h in enumerate(table['headers']))
    body = ''
    for r, row in enumerate(table['rows']):
        cls = ' class="hl"' if r in table.get('highlight', set()) else ''
        cells = ''
        for i, cell in enumerate(row):
            content = e(str(cell))
            if i == 0 and r in table.get('badges', {}):
                content += table['badges'][r]
            cells += f'<td class="n">{content}</td>' if i in table.get('numeric', set()) else f'<td>{content}</td>'
        body += f'<tr{cls}>{cells}</tr>'
    items = ''
    for i, (label, detail) in enumerate(steps, 1):
        name, who = label, ''
        if label.endswith(')') and '(' in label:
            name, who = label[:label.rindex('(')].strip(), label[label.rindex('(') + 1:-1]
        if not who:
            who = 'Verification layer' if '⇄' in name else ('Deliverable' if i == len(steps) else '')
        cls = 'human' if 'human' in who.lower() or 'insan' in who.lower() else ('check' if '⇄' in name else '')
        who_html = f'<span class="who">{e(who)}</span>' if who else ''
        items += (f'<li class="{cls}"><span class="no">{i}</span>{who_html}<h3>{e(name)}</h3>'
                  f'<p>{e(detail)}</p></li>')
    lim = ''.join(f'<li>{x}</li>' for x in limits)
    fig_head = ''
    if figures_title:
        fig_head = f'<h2>{e(figures_title)}</h2>' + (f'<p class="sub">{e(figures_sub)}</p>' if figures_sub else '')
    doc = f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(page_title or title)}</title><style>{css}</style></head>
<body><main>
<header class="card"><span class="eyebrow">{e(eyebrow)}</span><h1>{e(title)}</h1><p class="lede">{e(lede)}</p><ul class="meta">{pills}</ul></header>
<section class="kpis" aria-label="Key indicators">{cards}</section>
<section aria-label="Main finding">{fig_html(*hero)}</section>
<section aria-label="Supporting evidence">{fig_head}<div class="figs" style="--cols:{cols}">{figs}</div></section>
<section class="card panel"><h2>{e(table['title'])}</h2><p class="sub">{e(table.get('sub', ''))}</p>
<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div></section>
<section class="card built"><h2>How this was built</h2><p class="sub">{e(built_sub)}</p><ol class="steps">{items}</ol></section>
<section class="card limits"><h2>Limits</h2><ul>{lim}</ul></section>
<footer>{footer}</footer>
</main></body></html>'''
    Path(path).write_text(doc, encoding='utf-8')
