"""P6 visuals: hero, system architecture, support chart, Turkish report charts and the English dashboard.
Only reads values from the metrics dict (cikti/sayilar.json); writes PNG/HTML only."""
import html

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

import vitrin_stil as V

pct = lambda x: f'{100 * x:.1f}%'
pct_tr = lambda x: '%' + f'{100 * x:.1f}'.replace('.', ',')
CELLS = [('denetim', 'sonnet', 'Audit · Sonnet', 'Denetim · Sonnet'),
         ('web-arastirma', 'sol', 'Web research · Codex sol', 'Web araştırma · Codex sol'),
         ('sentez', 'sonnet', 'Synthesis · Sonnet', 'Sentez · Sonnet')]


def _cell(s, t, m):
    return next(x for x in s['adjusted']['cells'] if x['task'] == t and x['model'] == m)


def _providers(ax, t, s, lang='en'):
    before, after = s['shift']['periods']
    tr = lang == 'tr'
    names = {'claude': 'Claude', 'codex': 'Codex', 'gemini': 'Gemini'}
    colors = {'claude': V.CONTEXT, 'codex': t['main'], 'gemini': t['dark']}
    rows = [(f"{'Kural öncesi' if tr else 'Before rule'}\n{before['days']} {'gün' if tr else 'days'} · {before['n']} {'iş' if tr else 'jobs'}", before),
            (f"{'Kural sonrası' if tr else 'After rule'}\n{after['days']} {'gün' if tr else 'days'} · {after['n']} {'iş' if tr else 'jobs'}", after)]
    for i, (lab, p) in enumerate(rows):
        left = 0
        for k in ['codex', 'gemini', 'claude']:
            v = 100 * p['shares'][k]
            if v <= 0:
                continue
            ax.barh(i, v, left=left, color=colors[k], height=.56, linewidth=1.5, edgecolor='white')
            if v >= 8:
                txt = f"{names[k]} {v:.0f}%" if not tr else f"{names[k]} %{v:.0f}"
                ax.text(left + v / 2, i, txt if v > 12 else f'{v:.0f}%', ha='center', va='center', fontsize=7.6,
                        color=V.INK if k == 'claude' else 'white', weight='bold')
            else:
                ax.text(left + v / 2, i + .42, f"{names[k]} {v:.0f}%" if not tr else f"{names[k]} %{v:.0f}", ha='center', va='top',
                        fontsize=6.8, color=t['dark'], weight='bold')
            left += v
    ax.set_yticks([0, 1], [r[0] for r in rows])
    ax.set_xlim(0, 102); ax.set_ylim(1.55, -.75)
    ax.set_xticks([])
    V.clean_axes(ax, grid=None, baseline=False)
    ax.tick_params(axis='y', labelsize=7.6)


def hero(s, out):
    t = V.theme('P6')
    before, after = s['shift']['periods']
    cb, ca = s['cost']['periods']
    fig, top = V.hero_canvas(
        t, 'A measured multi-model AI system: pilot audit on Sonnet\nand web research on Codex sol, keep synthesis as is',
        f"My orchestrator–worker agent setup, logged run by run · {s['source_rows']['runs']:,} agent runs, "
        f"{s['source_rows']['quality']} graded outcomes · routing rule introduced {s['cutoff']}",
        f"Source: personal anonymised run and outcome ledgers, {s['period']['runs_start']} to {s['period']['runs_end']} · "
        'observational, not a causal model comparison')
    # left panel: provider shift
    fig.text(.055, top - .01, 'WHO DID THE LOGGED SUB-AGENT WORK', fontsize=7, weight='bold', color=V.MUTED, va='top')
    ax = fig.add_axes([.165, top - .33, .33, .26])
    _providers(ax, t, s)
    V.chip(fig, .055, top - .43, pct(after['non_claude_share']), f"outside Claude after the rule\n(from {pct(before['non_claude_share'])}); Opus share of\nsub-agent runs {pct(cb['sub_opus_run_share'])} → {pct(ca['sub_opus_run_share'])}", t, size=15)
    # right panel: quality evidence
    fig.text(.56, top - .01, 'SUCCESS RATE, ACCESS ERRORS EXCLUDED (WILSON 95%)', fontsize=7, weight='bold', color=V.MUTED, va='top')
    bx = fig.add_axes([.71, .17, .25, top - .23])
    thr = 100 * s['threshold']
    for i, (tk, m, en, _) in enumerate(CELLS):
        x = _cell(s, tk, m)
        pilot = i < 2
        c = t['main'] if pilot else V.MUTED
        bx.plot([100 * x['lower'], 100 * x['upper']], [i, i], color=t['soft'] if pilot else V.CONTEXT, lw=7, solid_capstyle='round')
        bx.scatter([100 * x['rate']], [i], s=60, color=c, zorder=3, edgecolor='white', linewidth=1.3)
        bx.text(-4, i - .1, en, ha='right', va='center', fontsize=7.8, color=V.INK, weight='bold' if pilot else 'normal', clip_on=False)
        bx.text(-4, i + .2, f"{x['success']}/{x['n']} · {'pilot' if pilot else 'keep routing'}", ha='right', va='center', fontsize=6.8,
                color=t['dark'] if pilot else V.MUTED, clip_on=False)
    bx.axvline(thr, color=V.INK, lw=1, ls=(0, (2, 2)))
    bx.text(thr - 1, len(CELLS) - .45, f'{thr:.0f}% gate', fontsize=6.8, color=V.INK, ha='right', va='bottom')
    bx.set_xlim(0, 104); bx.set_ylim(len(CELLS) - .4, -.6)
    bx.set_yticks([]); bx.set_xticks([0, 50, 100], ['0%', '50%', '100%'])
    V.clean_axes(bx, grid='x')
    V.save(fig, out / 'hero.png')


def architecture(s, out, lang='en'):
    """System diagram: human -> orchestrator -> workers -> ledgers -> weekly report -> routing rule -> orchestrator."""
    t = V.theme('P6')
    tr = lang == 'tr'
    T = (lambda a, b: b) if tr else (lambda a, b: a)
    fig = plt.figure(figsize=(8, 4.5), dpi=200)
    fig.patches.append(plt.Rectangle((0, .985), 1, .015, transform=fig.transFigure, color=t['main'], zorder=5))
    fig.text(.055, .925, T('SYSTEM ARCHITECTURE', 'SİSTEM MİMARİSİ'), fontsize=7.5, weight='bold', color=t['dark'], va='top')
    fig.text(.055, .885, T('Orchestrator–worker agents with a measurement loop', 'Orkestratör–işçi ajanlar ve ölçüm döngüsü'),
             fontsize=15, weight='bold', color=V.INK, va='top')
    fig.text(.055, .8, T('Every run is logged; the weekly report feeds a routing rule the orchestrator follows: measure → decide → change → re-measure.',
                         'Her koşu kaydedilir; haftalık rapor orkestratörün uyduğu yönlendirme kuralını besler: ölç → karar → değiştir → yeniden ölç.'),
             fontsize=8, color=V.MUTED, va='top')
    ax = fig.add_axes([.03, .08, .94, .66]); ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis('off')

    def box(x, y, w, h, head, body, kind='plain'):
        fc = {'human': t['main'], 'orch': V.INK, 'plain': 'white', 'tint': t['tint']}[kind]
        ec = {'human': t['main'], 'orch': V.INK, 'plain': V.LINE, 'tint': t['soft']}[kind]
        tc = 'white' if kind in ('human', 'orch') else V.INK
        sc = '#E6F5EC' if kind == 'human' else ('#C5CCD6' if kind == 'orch' else V.MUTED)
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=2.2', fc=fc, ec=ec, lw=1.2))
        ax.text(x + 2.2, y + h - 3, head, fontsize=8.4, weight='bold', color=tc, va='top')
        ax.text(x + 2.2, y + h - 8.2, body, fontsize=6.9, color=sc, va='top', linespacing=1.4)

    def arrow(a, b, rad=0, label=None, lxy=None):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>,head_length=4,head_width=2.5', mutation_scale=1, lw=1.4,
                                     color=t['dark'], connectionstyle=f'arc3,rad={rad}', shrinkA=2, shrinkB=2))
        if label:
            ax.text(*lxy, label, fontsize=6.6, color=t['dark'], ha='center', va='center', style='italic')

    box(1, 36, 19, 20, T('Human', 'İnsan'), T('scope, acceptance,\napproval gates for\nirreversible / money /\npublishing decisions', 'kapsam, kabul,\ngeri alınamaz / para /\nyayın kararlarında\nonay kapısı'), 'human')
    box(27, 36, 21, 20, T('Orchestrator', 'Orkestratör'), T('Claude Opus · plans,\nsplits work, picks model\nand agent count (≤4\nparallel), verifies output', 'Claude Opus · planlar,\nişi böler, model ve ajan\nsayısını seçer (≤4\nparalel), çıktıyı doğrular'), 'orch')
    box(55, 31, 22, 25, T('Worker agents', 'İşçi ajanlar'), T('Claude Sonnet · build, audit\nClaude Haiku · read-only scan\nCodex sol / terra / luna\n  · code, mechanical, web\nGemini · images, video', 'Claude Sonnet · uygulama, denetim\nClaude Haiku · salt okuma tarama\nCodex sol / terra / luna\n  · kod, mekanik iş, web\nGemini · görsel, video'), 'plain')
    box(81, 31, 18, 25, T('Trace + ledgers', 'İz + defterler'), T('scope, URLs visited,\ntools, acceptance pass/fail\nper agent; hook logs\ntokens, model, time', 'kapsam, ziyaret,\naraç, kabul geçti/kaldı\nher ajan için; hook\ntoken, model, süre'), 'plain')
    box(70, 3, 29, 19, T('Weekly report', 'Haftalık rapor'), T('price-weighted cost share,\nsuccess by task × model\nwith Wilson 95% intervals', 'fiyat ağırlıklı maliyet payı,\niş × model başarısı,\nWilson %95 aralığı'), 'tint')
    box(27, 3, 33, 19, T('Routing rule (cost-aware)', 'Yönlendirme kuralı (maliyet bilinçli)'), T(f"task type → model table, since {s['cutoff']};\nuser corrections become dated rules", f"iş türü → model tablosu, {s['cutoff']}'dan beri;\nkullanıcı düzeltmeleri tarihli kurala döner"), 'tint')
    arrow((20, 46), (27, 46), label=T('brief', 'brief'), lxy=(23.5, 49))
    arrow((48, 46), (55, 46), label=T('tasks', 'işler'), lxy=(51.5, 49))
    arrow((77, 43.5), (81, 43.5))
    arrow((90, 31), (88, 22))
    arrow((70, 12.5), (60, 12.5))
    arrow((40, 22), (40, 36), label=T('routing', 'yönlendirme'), lxy=(45, 29))
    ax.text(1, 27, T('Guardrails', 'Korkuluklar'), fontsize=7.6, weight='bold', color=V.INK, va='top')
    ax.text(1, 22.5, T('private data never sent\nto outside models · no\nCAPTCHA bypass · access\nerrors ≠ model errors', 'özel veri dış modele\ngitmez · CAPTCHA\naşılmaz · erişim hatası\n≠ model hatası'),
            fontsize=6.6, color=V.MUTED, va='top', linespacing=1.4)
    fig.text(.055, .04, T('Source: system rule files (veri/SISTEM.md) · single-user personal system', 'Kaynak: sistem kural dosyaları (veri/SISTEM.md) · tek kullanıcılı kişisel sistem'),
             fontsize=6.8, color=V.SUBTLE, va='center')
    V.save(fig, out / ('mimari.png' if tr else 'system-architecture.png'))


def support(s, out):
    t = V.theme('P6')
    c = s['cost']
    cb, ca = c['periods']
    fig, y0 = V.support_figure(t, f"After the rule, API-equivalent cost per day fell \\${cb['cost_per_day']:,.0f} → \\${ca['cost_per_day']:,.0f}",
                               'Weekly API-equivalent cost at list prices (not a bill; edge weeks partial) · Opus share of sub-agent runs', size=(8, 3.6))
    ax = fig.add_axes([.08, .14, .55, y0 - .2])
    w = pd.DataFrame(c['weekly']); w['week'] = pd.to_datetime(w.week)
    cut = pd.Timestamp(s['cutoff'])
    ax.bar(w.week, w.cost, width=5.2, color=[V.CONTEXT if d < cut else t['main'] for d in w.week], linewidth=0)
    ax.axvline(cut - pd.Timedelta(days=1), color=V.INK, lw=1, ls=(0, (2, 2)))
    ax.text(cut, w.cost.max() * .98, ' routing rule', fontsize=7.2, color=V.INK, va='top')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'${v:,.0f}'))
    ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d %b'))
    ax.tick_params(axis='x', labelsize=7)
    V.clean_axes(ax)
    bx = fig.add_axes([.72, .14, .22, y0 - .2])
    v = [100 * cb['sub_opus_run_share'], 100 * ca['sub_opus_run_share']]
    bx.bar([0, 1], v, color=[V.CONTEXT, t['main']], width=.6, linewidth=0)
    for i, val in enumerate(v):
        bx.text(i, val + 1, f'{val:.1f}%', ha='center', fontsize=8.5, weight='bold', color=V.INK)
    bx.set_xticks([0, 1], ['Before', 'After']); bx.set_yticks([]); bx.set_ylim(0, max(v) * 1.3)
    bx.set_title('Opus share of\nsub-agent runs', fontsize=8.5, pad=4)
    V.clean_axes(bx, grid=None)
    V.save(fig, out / 'dashboard-support.png', dpi=200)


def turkce(s, out):
    t = V.theme('P6')
    c, sh, ad = s['cost'], s['shift'], s['adjusted']
    Cb, Ca = c['periods']; Sb, Sa = sh['periods']
    usd = lambda x: f'USD {x:,.0f}'.replace(',', '.')
    gate_adj = next(x['qualifying_cells'] for x in ad['sensitivity'] if x['threshold'] == s['threshold'])
    architecture(s, out, 'tr')
    # kanit.png: cost components, weekly cost, access-adjusted Wilson intervals
    fig = plt.figure(figsize=(8, 9.4), dpi=200)
    fig.patches.append(plt.Rectangle((0, .993), 1, .007, transform=fig.transFigure, color=t['main'], zorder=5))
    cbm = pd.DataFrame(c['by_kind_model'])
    cbm['label'] = cbm.kind.map({'main': 'ana', 'sub': 'alt ajan'}) + ' · ' + cbm.model.str.replace('claude-', '').str.replace('-5-5', '').str.replace('-5-2', '')
    cbm = cbm.sort_values('cost')
    ax = fig.add_axes([.2, .70, .74, .22])
    fig.text(.06, .975, f"Maliyeti Opus taşıyor: API-karşılığı maliyetin {pct_tr(c['opus_share'])}'i", fontsize=11, weight='bold', va='top')
    fig.text(.06, .955, f"Toplam {usd(c['total_usd'])} (liste fiyatı, fatura değil) · bileşenlere göre", fontsize=7.8, color=V.MUTED, va='top')
    left = np.zeros(len(cbm))
    comps = [('cost_in', 'Girdi', V.INK), ('cost_cw', 'Önbellek yazma', t['main']), ('cost_cr', 'Önbellek okuma', t['soft']), ('cost_out', 'Çıktı', '#C98A1B')]
    for key, lab, col in comps:
        vals = cbm[key].to_numpy()
        ax.barh(cbm.label, vals, left=left, color=col, height=.62, linewidth=0, label=lab)
        left += vals
    for i, v in enumerate(left):
        ax.text(v + left.max() * .01, i, f'{v:,.0f} $'.replace(',', '.'), va='center', fontsize=7, color=V.INK)
    ax.set_xlim(0, left.max() * 1.15); ax.set_xticks([])
    ax.legend(ncol=4, loc='lower right', fontsize=7, bbox_to_anchor=(1, -.16))
    V.clean_axes(ax, grid=None, baseline=False)
    ax.tick_params(axis='y', labelsize=7)
    bx = fig.add_axes([.1, .41, .84, .17])
    fig.text(.06, .635, f"Kural sonrası gün başına maliyet {usd(Cb['cost_per_day'])} → {usd(Ca['cost_per_day'])}; gözlemsel, nedensel değil",
             fontsize=11, weight='bold', va='top')
    fig.text(.06, .615, 'Haftalık API-karşılığı maliyet (USD) · hafta başlangıcı, UTC; uç haftalar kısmi', fontsize=7.8, color=V.MUTED, va='top')
    w = pd.DataFrame(c['weekly']); w['week'] = pd.to_datetime(w.week)
    cut = pd.Timestamp(s['cutoff'])
    bx.bar(w.week, w.cost, width=5.2, color=[V.CONTEXT if d < cut else t['main'] for d in w.week], linewidth=0)
    bx.axvline(cut - pd.Timedelta(days=1), color=V.INK, lw=1, ls=(0, (2, 2)))
    bx.text(cut, w.cost.max() * .98, ' kural tarihi', fontsize=7.2, color=V.INK, va='top')
    bx.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d.%m'))
    bx.tick_params(axis='x', labelsize=7)
    V.clean_axes(bx)
    cx = fig.add_axes([.32, .05, .62, .27])
    fig.text(.06, .375, f"Erişim hataları hariç başarı: {gate_adj} hücre %{100 * s['threshold']:.0f} alt sınır kapısını geçiyor",
             fontsize=11, weight='bold', va='top')
    fig.text(.06, .355, 'Başarı (%) ve Wilson %95 aralığı · yalnız n≥5 hücreler', fontsize=7.8, color=V.MUTED, va='top')
    shown = sorted([x for x in ad['cells'] if not x['insufficient']], key=lambda x: (x['task'], x['model']))
    for i, x in enumerate(shown):
        cx.plot([100 * x['lower'], 100 * x['upper']], [i, i], color=t['soft'], lw=6, solid_capstyle='round')
        cx.scatter([100 * x['rate']], [i], s=40, color=t['main'], zorder=3, edgecolor='white', linewidth=1)
    cx.set_yticks(range(len(shown)), [f"{x['task']} / {x['model']} (n={x['n']})" for x in shown])
    cx.axvline(100 * s['threshold'], color=V.INK, lw=1, ls=(0, (2, 2)))
    cx.set_xlim(0, 102); cx.invert_yaxis()
    cx.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'%{v:.0f}'))
    cx.tick_params(axis='y', labelsize=7)
    V.clean_axes(cx, grid='x')
    V.save(fig, out / 'kanit.png', dpi=170)
    # kayma.png: provider shift and Opus share of sub-agent runs
    fig, y0 = V.support_figure(t, f"Alt ajan işleri Claude dışına kaydı: {pct_tr(Sb['non_claude_share'])} → {pct_tr(Sa['non_claude_share'])}; Opus payı {pct_tr(Cb['sub_opus_run_share'])} → {pct_tr(Ca['sub_opus_run_share'])}",
                               'Defterdeki alt ajan işlerinin sağlayıcıya göre dağılımı · telemetride alt ajan koşularının modele göre payı', size=(8, 3.6))
    ax = fig.add_axes([.2, .12, .4, y0 - .17])
    _providers(ax, t, s, 'tr')
    bx = fig.add_axes([.68, .12, .28, y0 - .17])
    sm = [('claude-opus-5-5', 'Opus'), ('claude-sonnet-5-5', 'Sonnet'), ('claude-haiku-5-5', 'Haiku')]
    w0 = [100 * Cb['sub_model_counts'].get(m, 0) / Cb['sub_n'] for m, _ in sm]
    w1 = [100 * Ca['sub_model_counts'].get(m, 0) / Ca['sub_n'] for m, _ in sm]
    xs = np.arange(3)
    bx.bar(xs - .2, w0, .38, color=V.CONTEXT, linewidth=0, label='Öncesi')
    bx.bar(xs + .2, w1, .38, color=t['main'], linewidth=0, label='Sonrası')
    for x, a, b in zip(xs, w0, w1):
        bx.text(x - .2, a + 1.5, f'{a:.0f}', ha='center', fontsize=6.8, color=V.MUTED)
        bx.text(x + .2, b + 1.5, f'{b:.0f}', ha='center', fontsize=6.8, color=t['dark'], weight='bold')
    bx.set_xticks(xs, [n for _, n in sm]); bx.set_yticks([]); bx.set_ylim(0, max(w0 + w1) * 1.2)
    bx.legend(loc='upper right', fontsize=7)
    V.clean_axes(bx, grid=None)
    V.save(fig, out / 'kayma.png', dpi=200)


def dashboard(s, out):
    t = V.theme('P6')
    title = 'Pilot audit on Sonnet and web research on Codex sol'
    cells = [_cell(s, tk, m) for tk, m, _, _ in CELLS]
    audit = cells[0]
    after = s['shift']['periods'][1]
    steps = [('Question & decision framing (human)', 'Which sub-agent tasks can leave Opus?'),
             ('Brief & orchestration (Claude Opus)', 'Scope: personal telemetry and outcome ledgers.'),
             ('Pipeline build (OpenAI Codex)', 'Fixed prices, provider shift and Wilson intervals.'),
             ('SQL ⇄ pandas cross-check', f"{len(s['sql_kontrol'])} reconciliations pass at absolute tolerance 1e-9."),
             ('Independent review (Claude Sonnet)', 'Prior review caught access errors counted as failures; new layer not yet independently reviewed.'),
             ('Decision note', 'Pilot audit and web research; retain synthesis routing.')]
    V.dashboard(
        t, out / 'dashboard.html', title=title, eyebrow='Project 06 · MentatOS · measured model routing',
        lede='Osman decides task routing and acceptance; the orchestrator assigns work and models return auditable outputs.',
        meta=[('Data', 'personal anonymised ledgers'), ('Runs', f"{s['source_rows']['runs']:,} agent runs"),
              ('Outcomes', f"{s['source_rows']['quality']} graded jobs"), ('Stack', 'Python · pandas · DuckDB SQL')],
        kpis=[(pct(after['non_claude_share']), 'Outside Claude', 'Post-rule share of logged outcome-ledger jobs.'),
              (pct(s['cost']['opus_share']), 'Opus cost share', 'All Opus runs at fixed API list prices; not a bill.'),
              (f"{audit['success']}/{audit['n']}", 'Audit on Sonnet', 'Observed successes, excluding access errors; pilot only.')],
        hero=(out / 'hero.png', 'Observed share of logged jobs outside Claude before and after the routing rule, and quality intervals',
              'Observed shift, not a causal effect: earlier Codex work may be unlogged and main sessions per day also fell.'),
        figures_title='The system and the evidence behind the pilot',
        figures=[(out / 'system-architecture.png', 'Orchestrator–worker agent system with measurement feedback loop',
                  'The human owns scope and approvals; Opus orchestrates; workers return traces that feed the ledgers, the weekly report and the routing rule.'),
                 (out / 'dashboard-support.png', 'Weekly API-equivalent cost and Opus share of telemetry sub-agent runs',
                  "Quality intervals remain uncertain and Opus's telemetry share declined; neither comparison establishes a causal effect or model superiority.")],
        table=dict(title='Routing recommendation', sub='Access errors (403, bot blocks) are excluded: by the system’s own rule they are not model errors.',
                   headers=['Task / model', 'Successes / records', 'Wilson lower bound', 'Action'],
                   rows=[[en, f"{x['success']}/{x['n']}", pct(x['lower']), a] for (_, _, en, _), x, a in
                         zip(CELLS, cells, ['Monitored pilot', 'Monitored pilot; no superiority claim', 'Keep current routing'])],
                   numeric={1, 2}, highlight={0, 1}),
        steps=steps,
        limits=['Observational, single-user records; task assignment was not random and earlier Codex work may be unlogged.',
                f"Telemetry and outcomes have no shared run ID; grouped entries are not independent outcomes. No cell clears the {pct(s['threshold'])} Wilson lower-bound gate.",
                'Costs are fixed API list-price equivalents, not subscription bills or realized savings; quality parity remains unproven.'],
        footer=f"<span>Personal anonymised ledgers · reproducible: <code>python analiz/run.py</code></span>"
               f"<span>Run ledger {s['period']['runs_start']}–{s['period']['runs_end']}; quality ledger {s['period']['quality_start']}–{s['period']['quality_end']}. No external assets.</span>")


def gorseller(s, out):
    hero(s, out)
    architecture(s, out, 'en')
    support(s, out)
    dashboard(s, out)
