"""P4 visuals: hero, support chart, Turkish report charts and the English dashboard.
Headline numbers come from cikti/sayilar.json; the per-event and per-peak marks come from the
run's own outputs (matched-events.csv, spikes.csv) and are asserted against sayilar.json."""
import html

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import vitrin_stil as V

EVENT_EN = {
    'ChatGPT kesintisi': 'ChatGPT outage',
    'Apple ortaklığı': 'Apple partnership',
    'Nano Banana / uygulama mağazası zirvesi': 'Nano Banana app-store peak',
    'Musk satın alma teklifi': 'Musk takeover bid',
    'Claude 3 duyurusu': 'Claude 3 launch',
    'Sora duyurusu': 'Sora announcement',
    'GPT-4o duyurusu': 'GPT-4o announcement',
}


def _events(s, out):
    m = pd.read_csv(out / 'matched-events.csv', encoding='utf-8-sig')
    clean = m[~m.event.str.contains('Ghibli')].copy()
    assert len(clean) == s['event_aligned_n']
    assert float(clean.event_t70.median()) == s['event_t70']['50%']
    clean['article'] = clean.page.str[3:].str.replace('_', ' ').str.replace(' (chatbot)', '').str.replace(' (language model)', '')
    clean['lang'] = clean.page.str[:2].str.upper()
    return clean.sort_values(['event_t70', 'lag'])


def hero(s, out):
    t = V.theme('P4')
    ev = _events(s, out)
    d = s['recommend_days']
    fig, top = V.hero_canvas(
        t, f"Publish within {d} days of a dated AI event;\nstart production on the day it happens",
        f"Days from the news event until each article had collected 70% of its 28-day excess attention · "
        f"{s['event_aligned_n']} dated article-event matches",
        f"Source: Wikimedia daily user pageviews, {s['start']} to {s['end']} · {s['pages']} articles (EN + TR) · attention proxy, not social reach")
    ax = fig.add_axes([.255, .135, .45, top - .16])
    n = len(ev)
    y = np.arange(n)
    xmax = max(ev.event_t70.max(), 24) + 2
    ax.axvspan(0, d, color=t['tint'], lw=0, zorder=0)
    ax.text(.3, -1.45, f'publish window · first {d} days', ha='left', fontsize=7.2, color=t['dark'], weight='bold', va='center')
    med = s['event_t70']['50%']
    ax.plot([med, med], [-.85, n - .5], color=V.INK, lw=1, ls=(0, (2, 2)), zorder=1)
    ax.text(med + .35, -.75, f'median {med:g} days', fontsize=7.2, color=V.INK, va='center')
    for i, r in enumerate(ev.itertuples()):
        inside = r.event_t70 <= d
        c = t['main'] if inside else V.MUTED
        ax.plot([0, r.event_t70], [i, i], color=t['soft'] if inside else V.CONTEXT, lw=2.4, zorder=2, solid_capstyle='round')
        ax.scatter([r.event_t70], [i], s=60, color=c, zorder=3, edgecolor='white', linewidth=1.3)
        lab = ax.text(r.event_t70 + .7, i, f'{r.event_t70:g} d', va='center', fontsize=7.6, color=t['dark'] if inside else V.MUTED,
                      weight='bold' if inside else 'normal')
        ax.text(-.7, i - .13, EVENT_EN.get(r.event, r.event), ha='right', va='center', fontsize=7.8,
                color=V.INK if inside else V.MUTED, clip_on=False)
        ax.text(-.7, i + .3, f'{r.article} · {r.lang}', ha='right', va='center', fontsize=6.4, color=V.SUBTLE, clip_on=False)
    ax.set_yticks([])
    ax.set_ylim(n - .4, -1.9)
    ax.set_xlim(0, xmax)
    ax.set_xticks([0, 7, 14, 21, 28][: 1 + int(xmax // 7)])
    ax.tick_params(axis='y', labelsize=7.6, pad=6)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'day {v:.0f}' if v else '0'))
    V.clean_axes(ax, grid='x')
    # right column
    x = .76
    fig.text(x, top - .02, 'HOW FAST ATTENTION FADES', fontsize=7, weight='bold', color=V.MUTED, va='top')
    V.chip(fig, x, top - .12, f"{s['summary']['half_life']['median']:g} days", '', t, size=19)
    fig.text(x, top - .205, 'median half-life of the excess\nafter an article peak', fontsize=8.2, color=V.INK, va='top', linespacing=1.3)
    fig.text(x, top - .32, f"{s['summary']['share7']['median']:.0f}%", fontsize=16, weight='bold', color=V.INK, va='top')
    fig.text(x, top - .395, 'of 28-day excess attention arrives\nin the first 7 days (median)', fontsize=8.2, color=V.INK, va='top', linespacing=1.3)
    fig.text(x, top - .52, f"{s['spikes']} article peaks; a planning\nheuristic, not an optimal posting day.",
             fontsize=7.4, color=V.MUTED, va='top', linespacing=1.35)
    V.save(fig, out / 'hero.png')


def support(s, out):
    t = V.theme('P4')
    fig, y0 = V.support_figure(t, 'Attention arrives early: half of the excess lands in the first three days',
                               'Median share of 28-day excess attention, peak-inclusive · bar = interquartile range', size=(8, 3.4))
    ax = fig.add_axes([.24, .12, .68, y0 - .16])
    groups = [('All peaks', s['summary']), ('English', s['by_language']['en']), ('Turkish', s['by_language']['tr'])]
    rows = []
    for name, g in groups:
        for k, lab in [('share3', 'first 3 days'), ('share7', 'first 7 days')]:
            rows.append((f'{name} · {lab}', g[k], k))
    for i, (lab, g, k) in enumerate(rows):
        main = k == 'share7'
        c = t['main'] if main else t['soft']
        ax.plot([g['p25'], g['p75']], [i, i], color=c, lw=7, alpha=.35, solid_capstyle='round')
        ax.scatter([g['median']], [i], s=55, color=t['main'] if main else t['dark'], zorder=3, edgecolor='white', linewidth=1.2,
                   marker='o' if main else 'D')
        ax.text(g['median'], i - .38, f"{g['median']:.0f}%", ha='center', fontsize=7.4, color=V.INK, weight='bold')
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_ylim(len(rows) - .5, -.9); ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.0f}%'))
    V.clean_axes(ax, grid='x')
    V.save(fig, out / 'attention-share.png', dpi=200)


def turkce(s, out):
    t = V.theme('P4')
    peaks = pd.read_csv(out / 'spikes.csv', encoding='utf-8-sig')
    nt = lambda x: f'{x:.1f}'.rstrip('0').rstrip('.').replace('.', ',')
    x = s['recommend_days']
    fig, y0 = V.support_figure(t, f'İlk {x} günde yayını hedefle; dil bazında pencere değişiyor',
                               'Her nokta bir sayfa tepesi: tepe dahil %70 ek ilgiye ulaşılan gün (28 günlük pencere)', size=(8, 3.6))
    ax = fig.add_axes([.17, .17, .76, y0 - .22])
    rng = np.random.default_rng(7)
    for i, (l, name) in enumerate([('en', 'İngilizce'), ('tr', 'Türkçe')]):
        v = peaks[peaks.language == l].t70.to_numpy()
        jit = rng.uniform(-.16, .16, len(v))
        ax.scatter(v, i + jit, s=46, color=[t['main'] if a <= x else V.CONTEXT for a in v], edgecolor='white', linewidth=1, zorder=3)
        med = s['by_language'][l]['t70']['median']
        ax.plot([med, med], [i - .3, i + .3], color=V.INK, lw=1.6, zorder=4)
        ax.text(med, i - .36, f'medyan {nt(med)} gün', ha='center', fontsize=7.4, color=V.INK, va='bottom')
    ax.axvspan(0, x, color=t['tint'], lw=0, zorder=0)
    ax.set_yticks([0, 1], ['İngilizce', 'Türkçe']); ax.set_ylim(1.6, -.75)
    ax.set_xlim(0, 28.5); ax.set_xticks([0, 7, 14, 21, 28])
    ax.set_xlabel('Gün')
    V.clean_axes(ax, grid='x')
    V.save(fig, out / 'pencere.png', dpi=200)

    h = s['summary']['half_life']
    fig, y0 = V.support_figure(t, f"Üretime hemen başla: ek ilgi yarı ömrü medyan {nt(h['median'])} gün",
                               'Sayfa-tepe sayısı · tepeden sonra ek ilginin ilk kez yarıya indiği gün', size=(8, 3.6))
    ax = fig.add_axes([.08, .15, .86, y0 - .2])
    hl = peaks.half_life.dropna().astype(int)
    counts = hl.value_counts().reindex(range(1, int(hl.max()) + 1), fill_value=0)
    ax.bar(counts.index, counts.values, width=.8, color=[t['main'] if d <= h['median'] else t['soft'] for d in counts.index], linewidth=0)
    for d, c in counts.items():
        if c: ax.text(d, c + .15, str(c), ha='center', fontsize=7.6, color=V.INK)
    ax.set_xticks(counts.index); ax.set_xlabel('Gün')
    V.clean_axes(ax)
    V.save(fig, out / 'yari-omur.png', dpi=200)


def dashboard(s, out, language=('en', 'tr')):
    t = V.theme('P4')
    d = s['recommend_days']
    title = f"Publish within {d} days of a dated event; start production immediately."
    steps = [('Question & decision framing (human)', 'Content team: allocate limited AI coverage.'),
             ('Brief & orchestration (Claude Opus)', 'Separate event-aligned deadlines from peak metrics.'),
             ('Pipeline build (OpenAI Codex)', 'Audit raw daily series and preserve unexplained peaks.'),
             ('SQL ⇄ pandas cross-check', 'Recompute baselines and verify four key metrics.'),
             ('Independent review (Claude Sonnet)', 'Earlier review caught the Musk source-date mismatch.'),
             ('Decision note', 'Start immediately; test the provisional deadline prospectively.')]
    langs = list(language)
    V.dashboard(
        t, out / 'dashboard.html', title=title, page_title='AI attention timing',
        lede='The content lead decides when to publish limited AI coverage, using a provisional deadline.',
        meta=[('Data', 'Wikimedia pageviews API'), ('Period', f"{s['start']} – {s['end']}"), ('Sample', f"{s['pages']} articles · {s['spikes']} peaks"),
              ('Stack', 'Python · pandas · DuckDB SQL')],
        kpis=[(f"{d} days", 'Provisional deadline after a dated event', f"Median time to 70% of excess attention: {s['event_t70']['50%']:g} days."),
              (f"{s['summary']['half_life']['median']:g} days", 'Median excess half-life', 'Across all article peaks.'),
              (f"{s['summary']['share7']['median']:.1f}%", 'Captured in the first seven days', 'Median share of 28-day excess, peak-inclusive.')],
        hero=(out / 'hero.png', title, f"Each line is one dated article-event match ({s['event_aligned_n']} in total); cross-language matches overlap. "
              'A planning heuristic, not an optimal posting day or measured reach uplift.'),
        figures_title='Attention arrives early',
        figures=[(out / 'attention-share.png', 'Median excess attention shares in the first three and seven days',
                  'Peak-inclusive excess is concentrated early; this is not measured social reach.')],
        table=dict(title='Planning by language sample', sub='Shorter windows rank first for planning; editions contain different article mixes, not national audiences.',
                   headers=['Edition', 'Article peaks', 'Median peak-inclusive 70% window'],
                   rows=[[l.upper(), s['by_language'][l]['n'], f"{s['by_language'][l]['t70']['median']:g} days"] for l in langs],
                   numeric={1, 2}, highlight={0}),
        steps=steps,
        limits=['Wikipedia is a proxy for attention; no commercial uplift or optimal posting day is established.',
                f"The dated sample contains {s['event_aligned_n']} article-event matches; attribution is interpretive and cross-language matches overlap. Ghibli report dates are excluded from event timing.",
                'Peaks require hindsight; positive fixed-baseline excess is not causal lift. Validate using publication delays and reach in a prospective pilot.'],
        footer='<span>Open data · reproducible: <code>python analiz/run.py</code></span><span>Source: Wikimedia REST pageviews (user agent, daily)</span>')


def gorseller(s, out, language=('en', 'tr')):
    hero(s, out)
    support(s, out)
    dashboard(s, out, language)
