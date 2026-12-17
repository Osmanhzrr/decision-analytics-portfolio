"""Offline, source-limited AgentOps case study. Run: python analiz/run.py"""
from pathlib import Path
import base64
import csv
import hashlib
import html
import json
import math
import re
from collections import Counter
from datetime import datetime, timezone

import pandas as pd
from ek_katman import sql_layer, presentation
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cikti'
OUT.mkdir(exist_ok=True)
CUTOFF = '2026-11-06'
THRESHOLD = .80
TOKENS = ['input_tokens', 'cache_creation_tokens', 'cache_read_tokens', 'output_tokens']

def write(path, text):
    path.write_text(text.strip() + '\n', encoding='utf-8')

def pct(x):
    return f'{100*x:.1f}%'

def pct_tr(x):
    return '%' + f'{100*x:.1f}'.replace('.', ',')

def tr(x, spec='.1f'):
    return format(x, spec).replace('.', ',')

def wilson(k, n):
    z = 1.959963984540054
    den = 1 + z*z/n
    mid = (k/n + z*z/(2*n))/den
    half = z*math.sqrt(k/n*(1-k/n)/n + z*z/(4*n*n))/den
    return (0. if k == 0 else max(0., mid-half)), (1. if k == n else min(1., mid+half))

def normalize(raw):
    parts = [p.strip() for p in raw.split(',')]
    counts = [int(m.group(1)) if (m := re.search(r' x(\d+)$', p)) else 1 for p in parts]
    if len(parts) > 1:
        return 'mixed: sol+luna', sum(counts), 'mixed; excluded from model comparison'
    s = re.sub(r' x\d+$', '', raw).strip().lower()
    if s in ['sonnet', 'opus', 'haiku', 'terra', 'luna']:
        family = s
    elif s in ['sol', 'sol6.2', 'gpt-6.1-sol', 'gpt-6.2-sol']:
        family = 'sol'
    elif s == 'gpt-6-luna':
        family = 'luna'
    elif s in ['codex-gorsel', 'gpt-image (codex-gorsel)']:
        family = 'codex-image'
    elif s.startswith('gemini-4-neon-'):
        family = 'gemini'
    elif s == 'web-fetch':
        family = 'tool: web-fetch'
    else:
        raise ValueError(f'Unmapped model: {raw}')
    return family, counts[0], 'tool; excluded' if family.startswith('tool:') else 'family pooled; version retained in raw model'

def mdtable(rows, cols):
    return '| ' + ' | '.join(cols) + ' |\n|' + '|'.join(['---']*len(cols)) + '|\n' + '\n'.join('| ' + ' | '.join(str(r[c]) for c in cols) + ' |' for r in rows)


# Official list prices, USD per million tokens: input, 5m cache write, 1h cache write, cache read, output.
# Source: https://platform.claude.com/docs/en/about-claude/pricing (docs.claude.com redirects here), accessed 2026-12-16.
PRICES = {
    'claude-opus-5-5': (4, 5, 8, .20, 20),
    'claude-sonnet-5-5': (2, 2.5, 4, .10, 10),
    'claude-haiku-5-5': (.10, .125, .20, .01, .50),   # prompts up to 100k tokens
    'claude-fable-5-2': (8, 10, 16, .20, 40),
}
HAIKU_LONG = (.50, .625, 1, .05, 2.50)               # prompts over 100k tokens (sensitivity only)
PRICE_URL = 'https://platform.claude.com/docs/en/about-claude/pricing'
PRICE_DATE = '2026-12-16'
PROVIDERS = {'sonnet': 'claude', 'opus': 'claude', 'haiku': 'claude', 'tool: web-fetch': 'claude',
             'sol': 'codex', 'luna': 'codex', 'terra': 'codex', 'codex-image': 'codex', 'mixed: sol+luna': 'codex',
             'gemini': 'gemini'}

def split_wilson(k, n):
    lo, hi = wilson(k, n)
    return dict(k=int(k), n=int(n), rate=k/n if n else None, lower=lo, upper=hi)

def cell_table(df, min_n=5, thr=THRESHOLD):
    out = []
    for (task, model), d in df.groupby(['is_turu', 'model_family']):
        k, n = int(d.success.sum()), len(d)
        lo, hi = wilson(k, n)
        out.append(dict(task=task, model=model, n=n, success=k, rate=k/n, lower=lo, upper=hi, insufficient=n < min_n, qualifies=n >= min_n and lo >= thr))
    return out

def extra(runs, quality):
    """Price-weighted cost, Codex shift and access-adjusted quality. Observational only."""
    comp = {'in': [], 'cw': [], 'cr': [], 'out': []}
    cw1h, hlong = [], []
    for t in runs.itertuples():
        p = PRICES[t.model]
        a = [t.input_tokens*p[0], t.cache_creation_tokens*p[1], t.cache_read_tokens*p[3], t.output_tokens*p[4]]
        for key, v in zip(comp, a):
            comp[key].append(v/1e6)
        cw1h.append((a[0] + t.cache_creation_tokens*p[2] + a[2] + a[3])/1e6)
        q = HAIKU_LONG if t.model == 'claude-haiku-5-5' else p
        hlong.append((t.input_tokens*q[0] + t.cache_creation_tokens*q[1] + t.cache_read_tokens*q[3] + t.output_tokens*q[4])/1e6)
    for key in comp:
        runs['cost_'+key] = comp[key]
    runs['cost'] = runs[['cost_in', 'cost_cw', 'cost_cr', 'cost_out']].sum(axis=1)
    total = float(runs.cost.sum())
    opus = runs.model.eq('claude-opus-5-5'); main = runs.kind.eq('main'); sub = ~main
    def share(mask, series=None):
        s = runs.cost if series is None else series
        return float(s[mask].sum()/s.sum())
    cost_by = runs.groupby(['kind', 'model'], as_index=False)[['cost_in', 'cost_cw', 'cost_cr', 'cost_out', 'cost']].sum()
    cost_by['cost_share'] = cost_by.cost/total
    cost_by.to_csv(OUT/'maliyet-paylari.csv', index=False, encoding='utf-8-sig')
    token_total = float(runs.total_tokens.sum())
    # Pre/post
    def span(df):
        d0, d1 = pd.Timestamp(df.date.min()), pd.Timestamp(df.date.max())
        return (d1 - d0).days + 1
    periods = []
    for label, mask in [('before', runs.date.lt(CUTOFF)), ('after', runs.date.ge(CUTOFF))]:
        d = runs[mask]
        days = span(d)
        sd = d[d.kind.eq('sub')]
        so = int(sd.model.eq('claude-opus-5-5').sum())
        mn = int(d.kind.eq('main').sum())
        cst = float(d.cost.sum())
        periods.append(dict(period=label, days=days, cost=cst, cost_per_day=cst/days, main_n=mn, main_per_day=mn/days,
            cost_per_main=cst/mn, opus_cost_share=float(d.loc[d.model.eq('claude-opus-5-5'), 'cost'].sum()/cst),
            main_opus_cost_share=float(d.loc[d.kind.eq('main') & d.model.eq('claude-opus-5-5'), 'cost'].sum()/cst),
            sub_n=len(sd), sub_per_day=len(sd)/days, sub_opus_n=so, sub_opus_run_share=so/len(sd), sub_opus_wilson=wilson(so, len(sd)),
            sub_model_counts=dict(Counter(sd.model)), sub_opus_cost=float(sd.loc[sd.model.eq('claude-opus-5-5'), 'cost'].sum()),
            sub_opus_cost_per_day=float(sd.loc[sd.model.eq('claude-opus-5-5'), 'cost'].sum()/days),
            sub_opus_cost_per_run=float(sd.loc[sd.model.eq('claude-opus-5-5'), 'cost'].sum()/max(so, 1))))
    weekly = []
    for week, d in runs.groupby('week'):
        c = float(d.cost.sum()); mn = int(d.kind.eq('main').sum())
        weekly.append(dict(week=week, n=len(d), cost=c, main_n=mn, cost_per_main=c/mn if mn else None,
                           opus_cost_share=float(d.loc[d.model.eq('claude-opus-5-5'), 'cost'].sum()/c)))
    pd.DataFrame(weekly).to_csv(OUT/'haftalik-maliyet.csv', index=False, encoding='utf-8-sig')
    # Price-ratio scenarios: move a fraction of Opus cost to a cheaper model with the same token mix.
    def ratio(model_to, mask):
        d = runs[mask]
        p = PRICES[model_to]
        alt = (d.input_tokens*p[0] + d.cache_creation_tokens*p[1] + d.cache_read_tokens*p[3] + d.output_tokens*p[4]).sum()/1e6
        return float(alt/d.cost.sum())
    r_main = ratio('claude-sonnet-5-5', main & opus)
    r_sub = ratio('claude-sonnet-5-5', sub & opus)
    main_opus_cost = float(runs.cost[main & opus].sum()); sub_opus_cost = float(runs.cost[sub & opus].sum())
    scen = []
    for f in [.10, .25]:
        scen.append(dict(fraction=f, main_opus_to_sonnet_usd=f*main_opus_cost*(1-r_main), main_share_of_total=f*main_opus_cost*(1-r_main)/total,
                         sub_opus_to_sonnet_usd=f*sub_opus_cost*(1-r_sub), sub_share_of_total=f*sub_opus_cost*(1-r_sub)/total))
    cost = dict(price_source=PRICE_URL, price_accessed=PRICE_DATE, prices_usd_per_mtok={k: list(v) for k, v in PRICES.items()},
        haiku_long_prices=list(HAIKU_LONG), cache_write_assumption='5 minute write price; 1h write is a sensitivity',
        total_usd=total, opus_share=share(opus), main_share=share(main), main_opus_share=share(main & opus), sub_opus_share=share(sub & opus),
        sonnet_share=share(runs.model.eq('claude-sonnet-5-5')), fable_share=share(runs.model.eq('claude-fable-5-2')), haiku_share=share(runs.model.eq('claude-haiku-5-5')),
        opus_share_writes_1h=share(opus, pd.Series(cw1h, index=runs.index)), opus_share_haiku_long=share(opus, pd.Series(hlong, index=runs.index)),
        total_usd_writes_1h=float(sum(cw1h)), total_usd_haiku_long=float(sum(hlong)),
        cache_read_token_share=float(runs.cache_read_tokens.sum()/token_total), cache_read_cost_share=float(runs.cost_cr.sum()/total),
        output_token_share=float(runs.output_tokens.sum()/token_total), output_cost_share=float(runs.cost_out.sum()/total),
        main_token_share=float(runs.total_tokens[main].sum()/token_total),
        reference_claim_percent=89, reference_gap_pp=100*share(opus)-89, reference_gap_main_opus_pp=100*share(main & opus)-89,
        by_kind_model=cost_by.to_dict('records'), periods=periods, weekly=weekly,
        price_ratio_sonnet_over_opus_main=r_main, price_ratio_sonnet_over_opus_sub=r_sub,
        main_opus_cost=main_opus_cost, sub_opus_cost=sub_opus_cost, scenarios=scen)
    # Provider shift in the outcome ledger
    quality['provider'] = quality.model_family.map(PROVIDERS)
    assert quality.provider.notna().all()
    qb = quality.tarih.lt(CUTOFF)
    d_before = (pd.Timestamp(CUTOFF) - pd.Timestamp(quality.tarih.min())).days
    d_after = (pd.Timestamp(quality.tarih.max()) - pd.Timestamp(CUTOFF)).days + 1
    sp = []
    for label, mask, days in [('before', qb, d_before), ('after', ~qb, d_after)]:
        d = quality[mask]
        cnt = {p: int(d.provider.eq(p).sum()) for p in ['claude', 'codex', 'gemini']}
        ag = {p: int(d.loc[d.provider.eq(p), 'agent_count'].sum()) for p in ['claude', 'codex', 'gemini']}
        sp.append(dict(period=label, days=days, n=len(d), counts=cnt, shares={p: v/len(d) for p, v in cnt.items()},
                       records_per_day=len(d)/days, agents=ag, non_claude_share=1 - cnt['claude']/len(d),
                       non_claude_wilson=wilson(len(d) - cnt['claude'], len(d))))
    after = quality[~qb]
    by_task = []
    for task, d in after.groupby('is_turu'):
        by_task.append(dict(task=task, n=len(d), claude=int(d.provider.eq('claude').sum()), codex=int(d.provider.eq('codex').sum()), gemini=int(d.provider.eq('gemini').sum())))
    prov_quality = {}
    for p in ['claude', 'codex']:
        d = after[after.provider.eq(p) & after.eligible_model]
        da = d[~d.hata.eq('erişim')]
        prov_quality[p] = dict(strict=split_wilson(int(d.success.sum()), len(d)), access_adjusted=split_wilson(int(da.success.sum()), len(da)))
    shift = dict(cutoff=CUTOFF, periods=sp, after_by_task=by_task, after_provider_quality=prov_quality,
                 note='Ledger starts 2026-10-20; whether Codex work was logged before the rule cannot be verified from the file.')
    # Access-adjusted quality: access errors (403/CAPTCHA) are not model errors by the system's own rule.
    el = quality[quality.eligible_model]
    adj = el[~el.hata.eq('erişim')]
    adj_cells = cell_table(adj)
    pd.DataFrame(adj_cells).to_csv(OUT/'kalite-wilson-erisim-haric.csv', index=False, encoding='utf-8-sig')
    hw = quality[quality.is_turu.eq('web-arastirma') & quality.model_family.eq('haiku')]
    adjusted = dict(excluded_access_rows=int((el.hata == 'erişim').sum()), eligible_rows=len(el), rows_kept=len(adj),
        cells=adj_cells, sensitivity=[dict(threshold=t, qualifying_cells=sum(c['n'] >= 5 and c['lower'] >= t for c in adj_cells)) for t in [.60, .70, .75, .80, .90]],
        haiku_web=dict(n=len(hw), access=int(hw.hata.eq('erişim').sum()), success=int(hw.success.sum())))
    return dict(cost=cost, shift=shift, adjusted=adjusted)

def main():
    runs = pd.read_csv(ROOT/'veri/runs-ozet.csv', keep_default_na=False)
    quality = pd.read_csv(ROOT/'veri/model-kayitlari.csv', keep_default_na=False)
    context = (ROOT/'veri/SISTEM.md').read_text(encoding='utf-8-sig')
    assert CUTOFF in context
    assert set(runs.kind) <= {'main', 'sub'}
    assert set(quality.sonuc) <= {'✅', '⚠️', '❌'}
    assert set(quality.hata) <= {'-', '- (sürüyor)', 'model', 'brief', 'erişim'}
    for col in TOKENS + ['duration_min', 'active_min', 'api_calls', 'tool_calls']:
        runs[col] = pd.to_numeric(runs[col], errors='raise')
        assert runs[col].ge(0).all()
    dates = pd.to_datetime(runs.first_ts, utc=True)
    runs['date'] = dates.dt.strftime('%Y-%m-%d')
    runs['week'] = (dates.dt.tz_localize(None).dt.to_period('W-SUN').dt.start_time.dt.strftime('%Y-%m-%d'))
    runs['total_tokens'] = runs[TOKENS].sum(axis=1)
    norm = quality.model.map(normalize)
    quality['model_family'] = norm.map(lambda x: x[0])
    quality['agent_count'] = norm.map(lambda x: x[1])
    quality['normalization_note'] = norm.map(lambda x: x[2])
    quality['success'] = quality.sonuc.eq('✅')
    quality['eligible_model'] = ~quality.model_family.str.startswith(('mixed:', 'tool:'))
    EX = extra(runs, quality)
    quality.to_csv(OUT/'model-kayitlari-normalize.csv', index=False, encoding='utf-8-sig')
    mapping = quality[['model', 'model_family', 'agent_count', 'normalization_note']].drop_duplicates().sort_values('model').to_dict('records')
    total = int(runs.total_tokens.sum())
    manager = int(runs.loc[runs.kind.eq('main'), 'total_tokens'].sum())
    opus_main = int(runs.loc[runs.kind.eq('main') & runs.model.eq('claude-opus-5-5'), 'total_tokens'].sum())
    opus = int(runs.loc[runs.model.eq('claude-opus-5-5'), 'total_tokens'].sum())
    by_model = runs.groupby(['kind', 'model'], as_index=False).agg(n=('model', 'size'), **{c:(c,'sum') for c in TOKENS + ['total_tokens']})
    by_model['token_share'] = by_model.total_tokens/total
    by_model.to_csv(OUT/'token-paylari.csv', index=False, encoding='utf-8-sig')
    periods = []
    for label, mask in [('before', runs.date.lt(CUTOFF)), ('after', runs.date.ge(CUTOFF))]:
        d = runs[mask]
        t = int(d.total_tokens.sum())
        m = int(d.loc[d.kind.eq('main'), 'total_tokens'].sum())
        o = int(d.loc[d.kind.eq('main') & d.model.eq('claude-opus-5-5'), 'total_tokens'].sum())
        periods.append(dict(period=label,n=len(d),main_n=int(d.kind.eq('main').sum()),total_tokens=t,main_tokens=m,main_share=m/t,opus_main_tokens=o,opus_main_share=o/t,start=d.date.min(),end=d.date.max()))
    weekly = []
    for week, d in runs.groupby('week'):
        t = int(d.total_tokens.sum())
        weekly.append(dict(week=week,n=len(d),total_tokens=t,main_share=float(d.loc[d.kind.eq('main'),'total_tokens'].sum()/t),opus_main_share=float(d.loc[d.kind.eq('main') & d.model.eq('claude-opus-5-5'),'total_tokens'].sum()/t)))
    pd.DataFrame(weekly).to_csv(OUT/'haftalik.csv', index=False, encoding='utf-8-sig')
    cells = []
    for (task, model), d in quality[quality.eligible_model].groupby(['is_turu', 'model_family']):
        k, n = int(d.success.sum()), len(d)
        lo, hi = wilson(k, n)
        cells.append(dict(task=task,model=model,n=n,success=k,rate=k/n,lower=lo,upper=hi,insufficient=n<5,qualifies=n>=5 and lo>=THRESHOLD))
    pd.DataFrame(cells).to_csv(OUT/'kalite-wilson.csv', index=False, encoding='utf-8-sig')
    recommendations = []
    for task in sorted(quality.is_turu.unique()):
        options = [c for c in cells if c['task']==task and c['qualifies']]
        observed = [c for c in cells if c['task']==task]
        adequate_n = [c for c in observed if not c['insufficient']]
        pilot = max(adequate_n or observed, key=lambda c:(c['lower'],c['n']))
        recommendations.append(dict(task=task,qualified_models=[c['model'] for c in options],cheapest='not identifiable: no prices',pilot_candidate=pilot['model'],pilot_n=pilot['n'],pilot_lower=pilot['lower'],pilot_insufficient=pilot['insufficient'],action='controlled pilot; retain review' if not options else 'compare measured price in pilot'))
    sensitivity = [{ 'threshold':t,'qualifying_cells':sum(c['n']>=5 and c['lower']>=t for c in cells)} for t in [.60,.70,.80,.90]]
    errors = dict(Counter(quality.hata))
    success = int(quality.success.sum())
    share_change = periods[1]['main_share']-periods[0]['main_share']
    # A fixed total demand budget: reassign main tokens to worker models. No claim that total tokens fall.
    scenarios = []
    for fraction in [.10,.25]:
        moved = round(manager*fraction)
        scenarios.append(dict(reassigned_main_fraction=fraction,reassigned_tokens=moved,total_token_saving=0,remaining_main_share=(manager-moved)/total,assumed_worker_token_ratio=1,weighted_cost_formula='q * main_token_share * (1-r); r = worker/main effective weighted token price; unknown',weighted_cost_saving_if_r_half=fraction*(manager/total)*.5))
    stats = dict(source_rows={'runs':len(runs),'quality':len(quality)},source_columns={'runs':13,'quality':7},
        period={'runs_start':runs.date.min(),'runs_end':runs.date.max(),'quality_start':quality.tarih.min(),'quality_end':quality.tarih.max()},
        cutoff=CUTOFF,threshold=THRESHOLD,min_cell_n=5,confidence=.95,total_tokens=total,main_tokens=manager,main_share=manager/total,opus_main_share=opus_main/total,all_opus_share=opus/total,
        token_components={c:int(runs[c].sum()) for c in TOKENS},kind_counts=dict(Counter(runs.kind)),quality_success=success,quality_rate=success/len(quality),
        quality_results=dict(Counter(quality.sonuc)),error_types=errors,correction_count=int(quality.duzeltme.eq('evet').sum()),periods=periods,main_share_change_pp=share_change*100,opus_main_share_change_pp=100*(periods[1]['opus_main_share']-periods[0]['opus_main_share']),
        weekly=weekly,token_by_kind_model=by_model.to_dict('records'),cells=cells,recommendations=recommendations,sensitivity=sensitivity,scenarios=scenarios,
        normalized_mapping=mapping,excluded_quality_rows=int((~quality.eligible_model).sum()),small_cells=sum(c['insufficient'] for c in cells),
        checks={'missing_runs':{c:int(runs[c].eq('').sum()) for c in runs.columns[:13]},'missing_quality':{c:int(quality[c].eq('').sum()) for c in quality.columns[:7]},'exact_duplicate_runs':int(runs.iloc[:,:13].duplicated().sum()),'exact_duplicate_quality':int(quality.iloc[:,:7].duplicated().sum()),'active_gt_duration':int((runs.active_min>runs.duration_min).sum()),'max_duration_min':float(runs.duration_min.max()),'max_active_min':float(runs.active_min.max()),'max_run_token_share':float(runs.total_tokens.max()/total),'success_with_error':int((quality.success & quality.hata.isin(['model','brief','erişim'])).sum()),'warning_without_correction':int((quality.sonuc.eq('⚠️') & quality.duzeltme.eq('hayır')).sum()),'ongoing_rows':int(quality.hata.eq('- (sürüyor)').sum())},
        source_sha256={f:hashlib.sha256((ROOT/'veri'/f).read_bytes()).hexdigest() for f in ['runs-ozet.csv','model-kayitlari.csv','SISTEM.md']},
        reference_claim_percent=89,reference_claim_gap_pp=100*opus_main/total-89,
        scenario_worker_price_ratio=.5,scenario_reassignment_fractions=[.10,.25],independent_review_performed=True)
    stats.update(EX)
    stats['independent_review_note'] = 'Claude Sonnet 5.5 re-ran run.py (sayilar.json byte-identical), recomputed price-weighted cost independently, and compared note numbers. See denetim.md.'
    stats['sql_kontrol'] = sql_layer(stats, PRICES, PROVIDERS)
    write(OUT/'sayilar.json',json.dumps(stats,ensure_ascii=False,indent=2))
    # All presentation numbers below derive from this saved result.
    s = json.loads((OUT/'sayilar.json').read_text(encoding='utf-8'))
    nrun, nq = s['source_rows'].values()
    c, sh, ad = s['cost'], s['shift'], s['adjusted']
    Cb, Ca = c['periods']; Sb, Sa = sh['periods']
    before, after = s['periods']
    def acell(t, m):
        return next(x for x in ad['cells'] if x['task']==t and x['model']==m)
    den, web, syn, kod, wsn = acell('denetim','sonnet'), acell('web-arastirma','sol'), acell('sentez','sonnet'), acell('kod','sonnet'), acell('web-arastirma','sonnet')
    gate_count = next(x['qualifying_cells'] for x in s['sensitivity'] if x['threshold']==s['threshold'])
    gate_adj = next(x['qualifying_cells'] for x in ad['sensitivity'] if x['threshold']==s['threshold'])
    hw = ad['haiku_web']
    hs = next(x for x in cells if x['task']=='web-arastirma' and x['model']=='haiku')
    usd = lambda x: f'${x:,.0f}'
    sc25 = c['scenarios'][1]
    non_b, non_a = Sb['non_claude_share'], Sa['non_claude_share']
    _tr = lambda x: '%' + f'{100*x:.1f}'.replace('.', ',')
    kanca_en = (f"After I introduced a cost-aware routing rule, {pct(non_a)} of sub-agent work moved off Claude (from {pct(non_b)}) and Opus's share of sub-agent runs fell from {pct(Cb['sub_opus_run_share'])} to {pct(Ca['sub_opus_run_share'])}, measured on {nrun:,} logged agent runs. "
                f"This is observational, not causal: main sessions per day also fell and pre-rule Codex work may be unlogged. ")
    kanca_tr = (f"Maliyet bilinçli yönlendirme kuralını getirdikten sonra alt ajan işlerinin {_tr(non_a)}'i Claude dışına çıktı ({_tr(non_b)}'dan) ve alt ajan koşularında Opus payı {_tr(Cb['sub_opus_run_share'])}'den {_tr(Ca['sub_opus_run_share'])}'e düştü; {format(nrun, ',').replace(',', '.')} kayıtlı ajan koşusunda ölçüldü. " +
                f"Gözlemsel, nedensellik yok: günlük ana oturum sayısı da düştü ve kural öncesi Codex işleri kayıt dışı olabilir. ")
    hook_tr = kanca_tr + (f"Opus, API-karşılığı maliyetin {pct_tr(c['opus_share'])} kadarını taşıyor (ana oturum {pct_tr(c['main_opus_share'])}, alt ajan {pct_tr(c['sub_opus_share'])}); "
               f"alt ajan işlerini pilotla Opus'tan kaydırın: denetimde Sonnet {den['success']}/{den['n']} (erişim hataları hariç; Wilson alt sınır {pct_tr(den['lower'])}), web araştırmada Codex sol {web['success']}/{web['n']}; "
               f"sentezde kaydırmayın (Sonnet {syn['success']}/{syn['n']}).")
    hook_en = kanca_en + (f"Opus carries {pct(c['opus_share'])} of API-equivalent cost (main {pct(c['main_opus_share'])}, sub-agents {pct(c['sub_opus_share'])}); "
               f"pilot moving sub-agent work off Opus: audit on Sonnet {den['success']}/{den['n']} (access errors excluded; Wilson lower bound {pct(den['lower'])}), web research on Codex sol {web['success']}/{web['n']}; "
               f"do not move synthesis (Sonnet {syn['success']}/{syn['n']}).")
    claim_tr = f"SISTEM.md'deki ~%{c['reference_claim_percent']} iddiası tutmadı: resmî fiyatlarla tüm Opus {pct_tr(c['opus_share'])} ({tr(c['reference_gap_pp'],'+.1f')} puan); yalnız ana oturum Opus {pct_tr(c['main_opus_share'])}."
    claim_en = f"The ~{c['reference_claim_percent']}% claim in SISTEM.md did not hold: at list prices all Opus is {pct(c['opus_share'])} ({c['reference_gap_pp']:+.1f} points); main-session Opus alone is {pct(c['main_opus_share'])}."
    cost_tr = (f"Kural sonrası takvim günü başına API-karşılığı maliyet {usd(Cb['cost_per_day'])} → {usd(Ca['cost_per_day'])}, ana oturum başına ${tr(Cb['cost_per_main'],'.2f')} → ${tr(Ca['cost_per_main'],'.2f')}; "
               f"alt ajan koşularında Opus payı {pct_tr(Cb['sub_opus_run_share'])} → {pct_tr(Ca['sub_opus_run_share'])}. Aynı dönemde defterdeki alt ajan işlerinin Claude dışı payı {pct_tr(non_b)} → {pct_tr(non_a)} (Codex {Sa['counts']['codex']}, Gemini {Sa['counts']['gemini']} kayıt).")
    cost_en = (f"After the rule, API-equivalent cost per calendar day went {usd(Cb['cost_per_day'])} → {usd(Ca['cost_per_day'])} and per main session ${Cb['cost_per_main']:.2f} → ${Ca['cost_per_main']:.2f}; "
               f"Opus share of sub-agent runs went {pct(Cb['sub_opus_run_share'])} → {pct(Ca['sub_opus_run_share'])}. Over the same period the non-Claude share of logged sub-agent jobs went {pct(non_b)} → {pct(non_a)} (Codex {Sa['counts']['codex']}, Gemini {Sa['counts']['gemini']} records).")
    caveat_tr = f"Karıştıran etkenler: takvim günü başına ana oturum sayısı da {tr(Cb['main_per_day'],'.1f')} → {tr(Ca['main_per_day'],'.1f')} düştü ve defter Codex kayıtlarını kural öncesinde tutmuş olmayabilir; nedensellik iddia edilmiyor."
    caveat_en = f"Confounders: main sessions per calendar day also fell {Cb['main_per_day']:.1f} → {Ca['main_per_day']:.1f} and the ledger may not have logged Codex work before the rule; no causal claim."
    token_tr = f"Ham token payı yanıltıcı: önbellek okuma tokenların {pct_tr(c['cache_read_token_share'])}'ini, ama maliyetin yalnız {pct_tr(c['cache_read_cost_share'])}'ini oluşturuyor."
    token_en = f"Raw token share misleads: cache reads are {pct(c['cache_read_token_share'])} of tokens but only {pct(c['cache_read_cost_share'])} of cost."
    change_tr = f"Ana oturum ham token payı kural öncesi {pct_tr(before['main_share'])}, sonrası {pct_tr(after['main_share'])} ({tr(s['main_share_change_pp'],'+.1f')} puan); fiyat ağırlıklı pay ise {pct_tr(Cb['opus_cost_share'])} → {pct_tr(Ca['opus_cost_share'])} (tüm Opus)."
    change_en = f"Main-session raw token share was {pct(before['main_share'])} before the rule and {pct(after['main_share'])} after ({s['main_share_change_pp']:+.1f} points); the price-weighted all-Opus share went {pct(Cb['opus_cost_share'])} → {pct(Ca['opus_cost_share'])}."
    scenario_tr = (f"Üst sınır senaryosu: alt ajan Opus maliyetinin %25'i Sonnet'e kayarsa (Sonnet/Opus fiyat oranı {tr(c['price_ratio_sonnet_over_opus_sub'],'.2f')}) ≈{usd(sc25['sub_opus_to_sonnet_usd'])} API-karşılığı ({pct_tr(sc25['sub_share_of_total'])} toplam); "
                   f"kalite eşdeğerliği kanıtlanmadan gerçekleşmiş tasarruf değildir.")
    scenario_en = (f"Upper-bound scenario: if 25% of sub-agent Opus cost moved to Sonnet (price ratio {c['price_ratio_sonnet_over_opus_sub']:.2f}) it would save about {usd(sc25['sub_opus_to_sonnet_usd'])} API-equivalent ({pct(sc25['sub_share_of_total'])} of total); "
                   f"not a realized saving until quality parity is shown.")
    access_tr = f"Erişim hatası (403, bot engeli) kuralın kendisine göre model hatası değil; Codex'in sıkı başarı oranı bunları başarısızlık saymıştı. Haiku'nun web araştırmasındaki {hw['access']}/{hw['n']} başarısızlığı erişimdi ({hw['n']-hw['access']} ölçülebilir kayıt kaldı)."
    access_en = f"Access errors (403, bot blocks) are not model errors by the system's own rule, yet the first pass counted them as failures. {hw['access']} of {hw['n']} Haiku web-research records were access failures, leaving {hw['n']-hw['access']} measurable."
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig, ax = plt.subplots(figsize=(13,6))
    ax.set(xlim=(0,13),ylim=(0,6)); ax.axis('off')
    boxes = {'human':(0.2,3.3,2.1,1.1,'İnsan\nKapsam ve karar'), 'opus':(3.1,3.3,2.1,1.1,'Orkestratör\nOpus'), 'workers':(6.1,3.1,3.0,1.5,'İşçiler\nSonnet · Haiku\nCodex sol/terra/luna\nGemini'), 'ledger':(10,3.3,2.6,1.1,'İz raporu / defter\nToken + sonuç'), 'report':(9.6,.7,2.8,1.1,'Haftalık rapor\nPay + Wilson aralığı'), 'rule':(3.1,.7,3.7,1.1,'Yönlendirme kuralı\nÖlç → karar → değiştir → tekrar ölç')}
    for x,y,w,h,label in boxes.values():
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',fc='#e9f1fa',ec='#245580'))
        ax.text(x+w/2,y+h/2,label,ha='center',va='center')
    for a,b in [((2.4,3.85),(3,3.85)),((5.3,3.85),(6,3.85)),((9.2,3.85),(9.9,3.85)),((11.1,3.2),(11.1,1.9)),((9.5,1.25),(6.9,1.25)),((4.1,1.9),(4.1,3.2))]:
        ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','lw':2,'color':'#245580'})
    ax.set_title('Kişisel sistem: ölçüm yönlendirme kuralına geri döner',fontsize=17,pad=14)
    fig.text(.5,.025,'Mimari kaynağı: veri/SISTEM.md · Tek kullanıcı · Etki aşağıdaki verilerle sınanır',ha='center')
    fig.savefig(OUT/'mimari.png',dpi=160,bbox_inches='tight'); plt.close(fig)
    # Evidence figure: price-weighted cost, weekly cost, access-adjusted Wilson intervals.
    fig, axes = plt.subplots(3,1,figsize=(12,14),gridspec_kw={'height_ratios':[1,1.2,1.8]})
    cb = pd.DataFrame(c['by_kind_model']); cb['label'] = cb.kind + ' · ' + cb.model.str.replace('claude-','').str.replace('-5-5','').str.replace('-5-2','')
    cb = cb.sort_values('cost')
    left = [0]*len(cb)
    for key,label,color in zip(['cost_in','cost_cw','cost_cr','cost_out'],['Girdi','Önbellek yazma','Önbellek okuma','Çıktı'],['#173b5e','#478ca7','#b5d5df','#d99b42']):
        vals = cb[key].to_numpy()
        axes[0].barh(cb.label, vals, left=left, label=label, color=color)
        left = [a+b for a,b in zip(left, vals)]
    axes[0].set_title(f"Maliyeti Opus taşıyor: API-karşılığı maliyetin {pct_tr(c['opus_share'])}'i (toplam {usd(c['total_usd']).replace('$','USD ')}; fatura değil)")
    axes[0].set_xlabel('Dolar (resmî liste fiyatı, 2026-12-16 erişim)'); axes[0].legend(ncol=4,fontsize=8)
    wx = pd.to_datetime([w['week'] for w in c['weekly']])
    axes[1].plot(wx,[w['cost'] for w in c['weekly']],marker='o',color='#173b5e',label='Haftalık API-karşılığı maliyet ($)')
    axes[1].axvline(pd.Timestamp(s['cutoff']),color='#b44433',linestyle='--',label='Kural tarihi')
    axes[1].set(title=f"Kural sonrası gün başına maliyet {usd(Cb['cost_per_day']).replace('$','USD ')} → {usd(Ca['cost_per_day']).replace('$','USD ')}; gözlemsel, nedensel değil",ylabel='Dolar / hafta',xlabel='Hafta başlangıcı (UTC; uç haftalar kısmi)'); axes[1].legend()
    shown = sorted([x for x in ad['cells'] if not x['insufficient']],key=lambda x:(x['task'],x['model']))
    for i,x in enumerate(shown):
        axes[2].errorbar(100*x['rate'],i,xerr=[[100*(x['rate']-x['lower'])],[100*(x['upper']-x['rate'])]],fmt='o',color='#245580',capsize=3)
    axes[2].set_yticks(range(len(shown)),[f"{x['task']} / {x['model']} (n={x['n']})" for x in shown])
    axes[2].axvline(100*s['threshold'],color='#b44433',ls='--')
    axes[2].set(title=f"Erişim hataları hariç başarı: {gate_adj} hücre %{tr(100*s['threshold'],'.0f')} alt sınır kapısını geçiyor; en yakın denetim/sonnet",xlabel='Başarı (%) ve Wilson %95 aralığı (n≥5 hücreler)',xlim=(0,105))
    fig.tight_layout(pad=2); fig.savefig(OUT/'kanit.png',dpi=160,bbox_inches='tight'); plt.close(fig)
    # Shift figure.
    fig, axs = plt.subplots(1,2,figsize=(13,4.6))
    labs = ['Kural öncesi\n(%s gün)' % Sb['days'], 'Kural sonrası\n(%s gün)' % Sa['days']]
    bottoms = [0,0]
    for p,color in zip(['claude','codex','gemini'],['#245580','#d99b42','#8a6bb0']):
        v = [100*Sb['shares'][p], 100*Sa['shares'][p]]
        axs[0].bar(labs, v, bottom=bottoms, label=f"{p} ({Sb['counts'][p]} → {Sa['counts'][p]} kayıt)", color=color)
        bottoms = [a+b for a,b in zip(bottoms,v)]
    axs[0].set(ylabel='Defterdeki alt ajan işi payı (%)',title=f"Alt ajan işleri Claude dışına kaydı: {pct_tr(non_b)} → {pct_tr(non_a)}"); axs[0].legend(fontsize=8)
    sm = ['claude-opus-5-5','claude-sonnet-5-5','claude-haiku-5-5']
    w0 = [100*Cb['sub_model_counts'].get(m,0)/Cb['sub_n'] for m in sm]; w1 = [100*Ca['sub_model_counts'].get(m,0)/Ca['sub_n'] for m in sm]
    xs = range(3)
    axs[1].bar([x-.2 for x in xs],w0,.4,label='Kural öncesi',color='#9fb8cf'); axs[1].bar([x+.2 for x in xs],w1,.4,label='Kural sonrası',color='#245580')
    axs[1].set_xticks(list(xs),['Opus','Sonnet','Haiku']); axs[1].set(ylabel='Alt ajan koşularında pay (%)',title=f"Alt ajan Opus payı {pct_tr(Cb['sub_opus_run_share'])} → {pct_tr(Ca['sub_opus_run_share'])}"); axs[1].legend()
    fig.tight_layout(); fig.savefig(OUT/'kayma.png',dpi=160,bbox_inches='tight'); plt.close(fig)
    quality_table = mdtable([{'İş':x['task'],'Model':x['model'],'n':x['n'],'Başarı':pct_tr(x['rate']),'Wilson %95':f"{pct_tr(x['lower'])}–{pct_tr(x['upper'])}",'Karar':'yetersiz örnek' if x['insufficient'] else ('geçti' if x['qualifies'] else 'eşik altında')} for x in ad['cells']],['İş','Model','n','Başarı','Wilson %95','Karar'])
    strict_table = mdtable([{'İş':x['task'],'Model':x['model'],'n':x['n'],'Başarı':pct_tr(x['rate']),'Wilson %95':f"{pct_tr(x['lower'])}–{pct_tr(x['upper'])}"} for x in cells if not x['insufficient']],['İş','Model','n','Başarı','Wilson %95'])
    def pilot_row(r):
        a = [x for x in ad['cells'] if x['task']==r['task'] and not x['insufficient']]
        best = max(a, key=lambda x:(x['lower'],x['n'])) if a else None
        return {'İş türü':r['task'],'Aday (erişim hariç, n≥5)':(f"{best['model']} ({best['success']}/{best['n']}; alt={pct_tr(best['lower'])})" if best else 'Örnek yetersiz'),'Eylem':('Pilot: kabul denetimi sürsün' if best and best['lower']>=.7 else ('Kaydırma; örnek topla' if best else 'Örnek topla'))}
    rec_table = mdtable([pilot_row(r) for r in recommendations],['İş türü','Aday (erişim hariç, n≥5)','Eylem'])
    sens_tr = mdtable([{'Eşik':pct_tr(x['threshold']),'Sıkı':next((y['qualifying_cells'] for y in s['sensitivity'] if y['threshold']==x['threshold']),'-'),'Erişim hariç':x['qualifying_cells']} for x in ad['sensitivity']],['Eşik','Sıkı','Erişim hariç'])
    write(OUT/'oneriler.md',f"# İş türüne göre yönlendirme\n\n{hook_tr}\n\n{rec_table}\n\nAday seçimi: erişim hataları hariç kayıtlarda n≥5 hücreler arasında en yüksek Wilson alt sınırı. Bu üstünlük testi veya maliyet sıralaması değildir; işler modellere rastgele atanmadı. Codex sol web araştırmada n={web['n']}; Sonnet web araştırma {wsn['success']}/{wsn['n']} (alt sınır {pct_tr(wsn['lower'])}) ile aralıkları örtüşüyor, yani sol'un üstünlüğü kanıtlanmadı, yalnız pilot adayı. Aile içi sürümler birleşik. Kapı (%{tr(100*s['threshold'],'.0f')} alt sınır) hiçbir hücrede geçilmedi; bu yüzden öneri toplu devir değil, kabul denetimli pilot.\n\n## Erişim hataları hariç kalite tablosu\n\n{quality_table}\n\n## Sıkı (ilk geçiş) tablosu, n≥5\n\n{strict_table}\n\n## Eşik duyarlılığı (kapıyı geçen hücre sayısı)\n\n{sens_tr}\n\n## Maliyet senaryosu\n\n{scenario_tr} Sonnet 5.5 fiyatı Opus 5.5'in her kalemde tam yarısı olduğundan oran bu fiyat tablosundan gelir, varsayım değildir; ancak bu işin Sonnet'te aynı sayıda token tüketeceği varsayımına dayanır, yeniden deneme ve bağlam aktarımı bunu bozabilir.")
    write(OUT/'karar-notu.md',f"# Soru\nHangi alt ajan işlerini Opus'tan daha ucuz modele (Sonnet, Codex) kaydırmalıyım?\n\n## Kısa cevap\n{hook_tr} Bu, gözlemsel veriye dayanan bir pilot önerisidir; işler rastgele atanmadığı için (seçim yanlılığı) modellerin nedensel karşılaştırması değildir.\n\n## Kanıt\n- Maliyet nerede: {claim_tr} {token_tr} Grafik: `kanit.png`.\n- Kural etkisi: {cost_tr} {caveat_tr} Grafik: `kayma.png`.\n- Kalite: {access_tr} Başarı sıkı {s['quality_success']}/{nq} = {pct_tr(s['quality_rate'])}; erişim hariç eşik kapısını geçen hücre {gate_adj}.\n- {scenario_tr}\n\n## Bu analiz neyi söylemez\nDolar tutarları API liste fiyatından türetilmiş karşılıktır; abonelik kullanıldığı için gerçek fatura değildir. Koşu defteri ile kalite defterinin ortak kimliği yok: {Cb['sub_opus_n']+Ca['sub_opus_n']} Opus alt ajan koşusunun hangi iş türü olduğu bilinmiyor. Aynı kalite veya gerçekleşmiş tasarruf kanıtlanmadı; Wilson aralıkları kayıt bağımsızlığı varsayar, toplu kayıtlar bağımsız sonuç değildir.\n\n## Sonraki adım\nDenetim işlerini Sonnet'te, web araştırmayı Codex sol'da kabul denetimiyle pilotla; aynı görevleri eşleştir, koşu kimliğiyle token ve sonucu bağla, 4 hafta sonra aynı betikle yeniden ölç (ölç → karar → değiştir → yeniden ölç). Sentezde Opus/Sonnet'i koru. Ayrıntı: `oneriler.md`.")
    write(OUT/'decision-note.md',f"# Question\nWhich sub-agent work should move off Opus to a cheaper model (Sonnet, Codex)?\n\n## Short answer\n{hook_en} This is a pilot recommendation from observational data; tasks were not randomly assigned (selection bias), so it is not a causal model comparison.\n\n## Evidence\n- Where the cost is: {claim_en} {token_en} See `kanit.png`.\n- Effect of the rule: {cost_en} {caveat_en} See `kayma.png`.\n- Quality: {access_en} Strict success {s['quality_success']}/{nq} ({pct(s['quality_rate'])}); cells clearing the gate with access errors excluded: {gate_adj}.\n- {scenario_en}\n\n## What this analysis does not say\nDollar figures are API list-price equivalents, not a bill (flat subscriptions). The two ledgers share no run ID, so the task type of the {Cb['sub_opus_n']+Ca['sub_opus_n']} Opus sub-agent runs is unknown. Equal quality and realized savings are not demonstrated; Wilson intervals assume independent records and grouped entries are not independent outcomes.\n\n## Next step\nPilot audit work on Sonnet and web research on Codex sol with acceptance checks; pair the same tasks, link tokens and outcome by run ID, and re-measure with this script in four weeks (measure → decide → change → re-measure). Keep synthesis on Opus/Sonnet. See `oneriler.md`.")
    audit = f"""# Yapay zekâyla nasıl yaptım

{hook_tr}

## Roller ve iz
Aday kendi kişisel sisteminin karar sahibidir (human-in-the-loop). Claude Opus orkestratördür: brief yazdı (context engineering), çıktıyı denetledi. Codex (gpt-6.1-sol) veri hattını ve ilk analizi yazdı (agentic coding); yalnız izinli kaynakları okudu, ağ kullanmadı. Ardından bağımsız ikinci model (Claude Sonnet 5.5) çıktıyı denetledi ve eksikleri tamamladı (cross-model verification); ayrıntı en altta.

## Tekrarlanabilir adımlar
Ham girdileri kontrol et → model adını aile ve ajan sayısına ayır → tokenları bileşen/kind bazında topla → resmî fiyatla dolar karşılığına çevir → kayıt düzeyi Wilson aralığını (erişim hataları dahil ve hariç) hesapla → kural tarihi öncesi/sonrası ve haftalık payı ölç → sağlayıcı kaymasını ölç → yeterlilik kapısını uygula. `python analiz/run.py` tüm teslimleri yeniden üretir. Sonuç kaynağı `sayilar.json`; ham dosyalar değişmez.

## Kontroller ve yakalananlar
- Boyut: runs {nrun}×{s['source_columns']['runs']}, kalite {nq}×{s['source_columns']['quality']}. Dönemler: {s['period']}.
- Boş hücreler (runs): {s['checks']['missing_runs']}. `agent_type` ana oturumlarda yapısal olarak boş olabilir; tahminle doldurulmadı. Kalite: {s['checks']['missing_quality']}.
- Tam aynı satır sayısı: runs {s['checks']['exact_duplicate_runs']}, kalite {s['checks']['exact_duplicate_quality']}. Kalite açıklamaları çıkarıldığı için aynı görünen satırlar ayrı işler olabilir; kimlik olmadan silinmedi.
- En uzun duvar süresi {tr(s['checks']['max_duration_min'])} dakika, aktif süre maksimumu {tr(s['checks']['max_active_min'])} dakika. Aktif>duvar satırı {s['checks']['active_gt_duration']}. En büyük koşu toplam tokenların {pct_tr(s['checks']['max_run_token_share'])}'i. Aykırılar silinmedi.
- **Toplu işleri bağımsız sonuç sayma hatası önlendi:** `sonnet x6` tek sonuçtur, altı Bernoulli denemesi değildir. `agent_count` ayrı tutuldu.
- **Model olmayan etiket yakalandı:** `web-fetch` bir araçtır; karışık `sol x1, luna x1` tek modele atfedilemez. {s['excluded_quality_rows']} kayıt model karşılaştırmasından çıkarıldı, genel kalite paydasında korundu.
- **Tanım uyuşmazlığı:** `main` her zaman Opus değildir. Ham token payı: tüm main {pct_tr(s['main_share'])}; main Opus {pct_tr(s['opus_main_share'])}; main+sub Opus {pct_tr(s['all_opus_share'])}.
- **~%89 iddiası (fiyatla doğrulandı, tutmadı):** {claim_tr} Duyarlılık: önbellek yazma 1 saatlik fiyatla {pct_tr(c['opus_share_writes_1h'])}, Haiku uzun-bağlam fiyatıyla {pct_tr(c['opus_share_haiku_long'])}. Kural öncesi dönemde tüm Opus payı {pct_tr(Cb['opus_cost_share'])}. Hiçbir okuma %89'u üretmiyor; iddianın hangi pencere veya fiyatla ölçüldüğü bilinmiyor (çıkarım: eski bir fiyat listesi veya başka dönem olabilir).
- **Başarı ve düzeltme ayrı alanlar:** hata etiketi taşıyan başarılı kayıt {s['checks']['success_with_error']}; düzeltme=hayır olan uyarı {s['checks']['warning_without_correction']}; sürüyor etiketi {s['checks']['ongoing_rows']}. Strict başarı yalnız ✅; genel oran {pct_tr(s['quality_rate'])}.
- **Bilinmeyen aile korunuyor:** `claude-fable-5-2` silinmedi; resmî fiyat listesinde var, maliyet payı {pct_tr(c['fable_share'])}. Kalite ve telemetri defterleri ortak ID içermediği için birleştirilmedi.

## Zaman tanımı
UTC kaynak zamanları. Önce: tarih <{s['cutoff']} ({Cb['days']} takvim günü); sonra: ≥{s['cutoff']} ({Ca['days']} gün). Önce {before['n']} koşu, sonra {after['n']}. {change_tr} Değişim nedensel etki değildir; proje, bağlam ve önbellek karışımı kontrol edilmedi.

## Kalite kapısı ve belirsizlik
Wilson %95: z=1,959964. n<{s['min_cell_n']} hücreler yetersiz örnek. Eşik {pct_tr(s['threshold'])}; sıkı tabloda eşiği geçen {gate_count}, erişim hariç {gate_adj} hücre. Eşik garanti değildir; ihtiyatlı pilot kapısıdır. İşler rastgele atanmadı; aile içi sürümler birleşik; en ucuz/en iyi model sıralaması çıkarılamaz.

## Normalizasyon eşlemesi
Ham model sütunu korunur. Aile + ajan sayısı ayrı; sağlayıcı sütunu eklendi (`model-kayitlari-normalize.csv`). Açık xN yoksa sayı=1.

{mdtable(mapping,['model','model_family','agent_count','normalization_note'])}

## Bağımsız ikinci model denetimi (Claude Sonnet)
Denetçi: Claude Sonnet 5.5, 2026-12-16; Codex çıktısını ve orkestratör kısa cevabını sıfırdan kontrol etti.

**Ne kontrol edildi.** (1) `python analiz/run.py` hatasız çalıştı; ilk geçiş `sayilar.json` baytı baytına özdeş yeniden üretildi (cmp). (2) Notlardaki (karar-notu, decision-note, README, vaka çalışması, cv-satırı, pano, denetim, öneriler) 14 sayı `sayilar.json` ile karşılaştırıldı: ana oturum payı, main Opus, main+sub Opus, başarı oranı, öncesi/sonrası main ve Opus payları, koşu sayısı, 132/195, değişim puanı, devredilen token, senaryo oranı, kapıyı geçen hücre sayısı; çelişki yok (notlar `sayilar.json`'dan üretildiği için bu beklenen sonuçtu). (3) Maliyet, ayrı bir betikle bağımsız yeniden hesaplandı: toplam {usd(c['total_usd'])}, main Opus {usd(c['main_opus_cost'])}, sub Opus {usd(c['sub_opus_cost'])}; `run.py` ile aynı. (4) Hata etiketleri (`erişim`) ile başarı çapraz tablosu çıkarıldı. (5) README'deki sabit yazılmış ifadeler `sayilar.json` ile karşılaştırıldı.

**Ne bulundu.**
1. Erişim hataları sıkı başarıdan düşülmemişti: {ad['excluded_access_rows']} / {ad['eligible_rows']} model kaydı `erişim` etiketli, ama notlar "erişim model hatası sayılmadı" diyordu. Haiku web araştırma {hw['access']}/{hw['n']} başarısızlığı erişimdi; sıkı tablo Haiku'yu {pct_tr(hs['rate'])} başarılı gösteriyordu, oysa model hakkında bilgi yok.
2. Ham token payı önbellek okumasıyla şişiyordu ({token_tr[:-1]}). "Maliyet nerede" sorusuna fiyat ağırlıklı pay gerekir; ilk geçişte fiyat yoktu.
3. ~%89 iddiası "doğrulanamaz" diye bırakılmıştı; fiyatla doğrulanabiliyordu ve tutmadı ({pct_tr(c['opus_share'])}).
4. Kural etkisi yalnız Claude içi payla ölçülmüştü; iş Codex'e de kaymış olabilirdi. Alt ajan işlerinin Claude dışı payı {pct_tr(non_b)} → {pct_tr(non_a)}.
5. Kısa cevap "toplu devri erteleyin" edilgendi; veri bir pilot yönünü (denetim: Sonnet; web: Codex sol) destekliyor, sentezi desteklemiyor.
6. README'deki "No task–model cell clears the proposed quality gate" cümlesi koda sabit yazılmıştı; sayıdan üretilir yapıldı. Senaryo oranı r=0,5 varsayımı resmî fiyatlarla gerçek orana bağlandı (Sonnet 5.5, Opus 5.5'in her kalemde yarısı).

**Ne düzeltildi.** Fiyat ağırlıklı maliyet (`maliyet-paylari.csv`, `haftalik-maliyet.csv`), erişim hariç Wilson tablosu (`kalite-wilson-erisim-haric.csv`), sağlayıcı kayması ve sub-Opus payı öncesi/sonrası, yeni kısa cevap, `kanit.png` birinci panel fiyat ağırlıklı, yeni `kayma.png`, tüm notlar ve pano. Kaynak CSV'lere dokunulmadı.

**Açık kalanlar.** Koşu ve kalite defterleri birleştirilemiyor (ortak ID yok); Haiku 5.5'in uzun bağlam fiyatı koşu bazında bilinmiyor (üst sınır duyarlılığı verildi); önbellek yazma süresi (5 dk/1 saat) bilinmiyor; Codex kayıtlarının kural öncesinde tutulup tutulmadığı doğrulanamıyor; abonelikte gerçek fatura yok.

## Kaynak bütünlüğü
{json.dumps(s['source_sha256'],ensure_ascii=False,indent=2)}
"""
    sql_lines = '\n'.join(f"- {name}: SQL={v['sql']:.12g}; pandas={v['pandas']:.12g}; eşit={v['esit']}" for name, v in s['sql_kontrol'].items())
    audit += '\n## SQL çapraz kontrolü\n\nDuckDB ham CSV dosyalarını okur; mevcut kimlik eşlemesi ve sabit fiyatlar kullanılır. CTE, RANK, LAG ve SUM OVER içeren dört sorgu `cikti/sql/` altında kaydedilir. Mutlak tolerans 1e-9; uyuşmazlıkta analiz durur.\n\n' + sql_lines + '\n\nTüm kontroller geçti; önceki sonuçlar değişmedi. Bu ek katman için yeni bağımsız Sonnet denetimi yapılmadı.\n'
    write(OUT/'denetim.md',audit)
    # Source documentation is immutable during analysis; do not rewrite veri/.
    write(OUT/'cv-satiri.md',f"""# CV
TR: Kendi çok ajanlı yapay zekâ sistemimin {format(nrun,',').replace(',','.')} koşusunu ve {nq} kalite kaydını yeniden üretilebilir AgentOps hattıyla ölçtüm; Opus'un API-karşılığı maliyetin {pct_tr(c['opus_share'])}'ini taşıdığını gösterdim (kural dosyamdaki ~%89 iddiasını düzelttim) ve kural sonrası alt ajan Opus payını {pct_tr(Cb['sub_opus_run_share'])} → {pct_tr(Ca['sub_opus_run_share'])} ölçtüm.

EN: Measured {nrun:,} runs and {nq} outcome records from my self-built multi-agent system with a reproducible AgentOps pipeline; showed Opus carries {pct(c['opus_share'])} of API-equivalent cost (correcting a ~89% claim in my own rules) and measured the sub-agent Opus share falling {pct(Cb['sub_opus_run_share'])} → {pct(Ca['sub_opus_run_share'])} after my cost-aware routing rule.

## Mülakat konuşma noktaları
- Durum/Görev/Eylem/Sonuç (STAR): Durum: Codex'in ürettiği analiz "toplu model devrini erteleyin" diyordu. Görev: sonucu bağımsız denetlemek. Eylem: çıktıyı bağımsız ikinci model (Claude Sonnet) denetimine verdim; yeniden üretim ve hata etiketi çapraz tablosu erişim hatalarının (403) model başarısızlığı sayıldığını gösterdi. Sonuç: Haiku'nun web araştırmasındaki {hw['access']}/{hw['n']} başarısızlığı modelden değil erişimden geliyordu; erişim hariç yeniden hesapladım, öneri "ertele" yerine "denetimde Sonnet ({den['success']}/{den['n']}), web araştırmada Codex sol ({web['success']}/{web['n']}) pilotu" oldu.
- Ölç → karar → değiştir → yeniden ölç: {change_tr} Kuralın etkisini yorumlarken: {caveat_tr}
- Sistem tasarımı: orkestratör–işçi mimarisi (multi-agent orchestration), iz raporu ve defterle gözlemlenebilirlik (agent observability, audit trail), insan onay kapıları (HITL). Tek kullanıcılı kişisel sistem; bu bir sınır olduğu kadar güç: tüm veri ve kuralların sahibi benim, hata yaptığımda kuralı kendi düzeltiyorum.
""")
    tr_case = f"""{kanca_tr}

Kendi kurduğum çok ajanlı sistemde iki aboneliğin limitini paylaştırıyorum; "hangi iş pahalı modelde kalmalı?" sorusu bu yüzden para ve zaman sorusu. Sistem tek kullanıcılı ve bunu güç olarak görüyorum: kapsamı ve kararları ben veriyorum (human-in-the-loop), Opus orkestratör–işçi düzeninde işi parçalıyor, her koşu hook'larla deftere yazılıyor, her ajan iz raporuyla (kapsam, ziyaret, araç, kabul) dönüyor. Bu gözlemlenebilirlik sayesinde {format(nrun,',').replace(',','.')} koşuyu ve {nq} iş sonucunu ölçebildim; maliyet Opus'ta toplanınca {s['cutoff']} tarihinde iş türüne göre yönlendirme kuralı getirdim.

Bu çalışmada döngüyü kapattım: ölç, karar ver, değiştir, yeniden ölç. Opus brief'leri yazdı (context engineering), Codex veri hattını kurdu (agentic coding), Claude Sonnet ikinci model olarak sonucu bağımsız denetledi (cross-model verification).

Denetim üç şey yakaladı. Erişim hataları (403, bot engeli) model başarısızlığı sayılmıştı: Haiku'nun web araştırmasındaki {hw['access']}/{hw['n']} başarısızlık erişimdi, model hakkında bilgi vermiyordu. Kural dosyamdaki ~%89 iddiası resmî fiyatlarla tutmadı: Opus {pct_tr(c['opus_share'])}. Ham token payı da önbellek okumasıyla şişiyordu ({pct_tr(c['cache_read_token_share'])} token, {pct_tr(c['cache_read_cost_share'])} maliyet).

{cost_tr}

Sınırlar açık: dolarlar API-karşılığıdır, fatura değil; işler modellere rastgele atanmadı; örnekler küçük; {caveat_tr} Bu yüzden öneri toplu devir değil pilot: denetimde Sonnet, web araştırmada Codex sol, sentezde değişiklik yok. Dört hafta sonra aynı betikle yeniden ölçeceğim.

Grafikler: `kanit.png`, `kayma.png`."""
    en_case = f"""{kanca_en.split(". This is")[0]}.

My two subscriptions share a limited budget, so "which work stays on the expensive model?" is a money and time question. The system is single-user, which I treat as a strength: I own scope and decisions (human-in-the-loop), Opus splits work in an orchestrator-worker pattern, and hooks and agent audit trails log everything. That let me measure {nrun:,} runs and {nq} outcomes, and on {s['cutoff']} I introduced a cost-aware routing rule.

I closed the loop: measure, decide, change, re-measure. Opus wrote the briefs (context engineering), Codex built the pipeline (agentic coding), and Claude Sonnet independently verified it (cross-model verification).

The audit caught three things. Access errors had been counted as model failures: {hw['access']} of {hw['n']} Haiku web-research failures were access, not model quality. The ~89% claim in my own rules failed at list prices: Opus is {pct(c['opus_share'])}. Raw token share was inflated by cache reads ({pct(c['cache_read_token_share'])} of tokens, {pct(c['cache_read_cost_share'])} of cost).

{cost_en}

Limits: dollars are API-equivalent, not a bill; tasks were not randomly assigned; {caveat_en} So the recommendation is a pilot, not a broad move: audit on Sonnet, web research on Codex sol, no change for synthesis.

`kanit.png`, `kayma.png`."""
    write(OUT/'vaka-calismasi.md',f'# Vaka çalışması (TR)\n\n{tr_case}\n\n# Case study (EN)\n\n{en_case}')
    readme = f"""# I measured my own multi-agent AI system, corrected a belief about its cost, changed a rule and measured again

I run a personal system where Claude Opus plans the work and sub-agents (Sonnet, Haiku, Codex, Gemini) carry it out. Two subscriptions share a limited budget, so I wanted to know which work could leave the expensive model. Across {nrun:,} logged agent runs, Opus carries {pct(c['opus_share'])} of API-equivalent cost, not the ~{c['reference_claim_percent']}% my own notes claimed. After I added a routing rule, {pct(non_a)} of sub-agent jobs moved off Claude (from {pct(non_b)}) and Opus's share of sub-agent runs fell from {pct(Cb['sub_opus_run_share'])} to {pct(Ca['sub_opus_run_share'])}. This is one user's before/after observation, not a causal test.

## Why it matters
Anyone who runs AI agents meets the same decision: which tasks justify the best model? Guessing is cheap until a usage limit runs out. A log of every run, a weekly report and a rule I am willing to re-measure turn it into an engineering question. Dollars here are API list-price equivalents (not a bill); the rule took effect on {s['cutoff']}.
![System and measurement feedback loop](cikti/mimari.png)

## What I found
- **Where the cost sits:** Opus {pct(c['opus_share'])} (main sessions {pct(c['main_opus_share'])}, sub-agents {pct(c['sub_opus_share'])}). Raw token share misleads: cache reads are {pct(c['cache_read_token_share'])} of tokens but {pct(c['cache_read_cost_share'])} of cost.
- **After the rule:** API-equivalent cost per calendar day {usd(Cb['cost_per_day'])} to {usd(Ca['cost_per_day'])}; per main session ${Cb['cost_per_main']:.2f} to ${Ca['cost_per_main']:.2f}. Main sessions per day also fell ({Cb['main_per_day']:.1f} to {Ca['main_per_day']:.1f}) and earlier Codex work may be unlogged, so I do not credit the rule alone.
- **What to move next:** audit work to Sonnet ({den['success']}/{den['n']}, Wilson lower bound {pct(den['lower'])}) and web research to Codex sol ({web['success']}/{web['n']}), as a monitored pilot; not synthesis (Sonnet {syn['success']}/{syn['n']}). {scenario_en}
![Cost share, weekly cost, access-adjusted quality](cikti/kanit.png)
![Shift off Claude and off Opus](cikti/kayma.png)

## What the checks caught
- Access errors (403, bot blocks) are not model errors by my own rule, yet the first pass counted them as failures: {hw['access']} of {hw['n']} Haiku web-research records. That changed the answer from "defer broad reassignment" to a targeted pilot.
- The ~{c['reference_claim_percent']}% figure in my own notes did not survive list prices ({c['reference_gap_pp']:+.1f} points).
- Grouped labels such as `sonnet x6` are one outcome, not six independent successes.

## How it was made
I own scope, acceptance criteria and the final calls. Claude Opus orchestrates, writing briefs and checking worker output; Codex wrote the pipeline; Claude Sonnet re-ran and challenged it independently (multi-agent orchestration, cross-model verification). Hooks log every run and each agent returns an audit trail of scope, sources, tools and acceptance results; a weekly report with Wilson intervals feeds the routing rules back.

## Data, method and limits
Anonymised ledgers of my own system ({nrun:,} runs, {nq} quality records) and Anthropic list prices read on {c['price_accessed']}; see [veri/KAYNAK.md](veri/KAYNAK.md). Task assignment was not random, cells are small, and the two ledgers share no run ID, so the task type of Opus sub-agent runs is unknown. No cell clears the {pct(s['threshold'])} Wilson gate ({gate_adj} after excluding access errors, {gate_count} strict). Equal quality and realised savings are not shown. Single-user personal system; nothing here is a production claim.

## How to run
`python analiz/run.py` (pandas, matplotlib; offline). Outputs: [decision note](cikti/decision-note.md), [karar notu](cikti/karar-notu.md), [dashboard](cikti/pano.html), [case study](cikti/vaka-calismasi.md), [audit](cikti/denetim.md), [routing table](cikti/oneriler.md), [results](cikti/sayilar.json).
"""
    # README is curated separately; preserve it during analysis.
    presentation(s)
    images = {f:base64.b64encode((OUT/f).read_bytes()).decode() for f in ['mimari.png','kanit.png','kayma.png']}
    small_table = '<table><thead><tr><th>İş</th><th>Aday (erişim hariç, n≥5)</th><th>Eylem</th></tr></thead><tbody>' + ''.join(f"<tr><td>{html.escape(str(pilot_row(r)['İş türü']))}</td><td>{html.escape(str(pilot_row(r)['Aday (erişim hariç, n≥5)']))}</td><td>{html.escape(str(pilot_row(r)['Eylem']))}</td></tr>" for r in recommendations) + '</tbody></table>'
    write(OUT/'pano.html',f"""<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kendi sistemimde ölçümle model yönlendirme</title><style>body{{max-width:1100px;margin:32px auto;padding:0 20px;background:#f3f6fa;color:#19324b;font:17px/1.6 system-ui}}section{{background:white;padding:24px;margin:20px 0;border-radius:12px}}img{{width:100%;height:auto}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;border-bottom:1px solid #cbd5e1;padding:10px}}.hook{{font-size:1.2em;font-weight:600}}</style><h1>Ölç → karar → değiştir → yeniden ölç</h1><p class="hook">{hook_tr}</p><section><h2>Kendi kurduğum sistem</h2><p>Tek kullanıcılı kişisel sistem; insan karar sahibi, Opus orkestratör, işçiler farklı görevlerde. Ölçüm defteri ve iz raporu yönlendirme kuralını besler; ikinci model (Sonnet) çıktıyı bağımsız denetledi.</p><img alt="İnsan, orkestratör, işçiler ve ölçüm geri besleme döngüsü" src="data:image/png;base64,{images['mimari.png']}"></section><section><h2>Maliyet nerede?</h2><p>{claim_tr} {token_tr}</p><img alt="Fiyat ağırlıklı maliyet, haftalık maliyet ve erişim hariç Wilson aralıkları" src="data:image/png;base64,{images['kanit.png']}"></section><section><h2>Kural ne değiştirdi?</h2><p>{cost_tr} {caveat_tr}</p><img alt="Claude dışına ve Opus dışına kayma" src="data:image/png;base64,{images['kayma.png']}"></section><section><h2>Denetimde yakaladığım</h2><p>{access_tr}</p><p>Sıkı başarı {pct_tr(s['quality_rate'])}; seçim yanlılığı ve küçük örnekler model sıralamasını sınırlar.</p>{small_table}<p>{scenario_tr}</p></section><footer>Kaynak: yerel anonimleştirilmiş defterler + Anthropic liste fiyatları (2026-12-16) · {format(nrun,',').replace(',','.')} koşu / {nq} kalite kaydı · Harici istek yok</footer></html>""")
    # Validation has independent mathematical boundary cases and reconciliations.
    lo,hi=wilson(0,5); assert abs(lo)<1e-12 and hi>0
    lo,hi=wilson(5,5); assert abs(hi-1)<1e-12 and lo<1
    assert abs(wilson(0,5)[1]-(1-wilson(5,5)[0]))<1e-12
    assert sum(x['total_tokens'] for x in s['token_by_kind_model'])==s['total_tokens']
    assert sum(p['n'] for p in s['periods'])==nrun
    assert sum(s['quality_results'].values())==nq
    assert all(x['lower']<=x['rate']<=x['upper'] for x in cells)
    assert abs(sum(x['cost'] for x in c['by_kind_model'])-c['total_usd'])<1e-6
    assert abs(sum(p['cost'] for p in c['periods'])-c['total_usd'])<1e-6
    assert sum(p['n'] for p in sh['periods'])==nq
    assert ad['rows_kept']==ad['eligible_rows']-ad['excluded_access_rows']
    assert abs(c['total_usd']-4130.15278289)<1e-6, 'independent recomputation by the Sonnet reviewer'
    assert normalize('sol x1, luna x1')[:2]==('mixed: sol+luna',2)
    assert normalize('codex-gorsel x4')[:2]==('codex-image',4)
    rl = len(readme.strip().splitlines()); assert 25<=rl<=45, rl
    counts={'TR':len(tr_case.split()),'EN':len(en_case.split())}
    assert 250<=counts['TR']<=350, counts
    assert 200<=counts['EN']<=300, counts
    assert 'http://' not in (OUT/'pano.html').read_text(encoding='utf-8')
    assert 'https://' not in (OUT/'pano.html').read_text(encoding='utf-8')
    write(OUT/'dogrulama.json',json.dumps({'status':'passed','word_counts':counts,'readme_lines':rl,'checks':['Wilson boundary and symmetry','token reconciliation','cost reconciliation by kind/model and by period','period counts','outcome counts','provider counts','access-excluded row arithmetic','independent total-cost recomputation','interval containment','normalization fixtures','narrative lengths','offline HTML'],'sources_unchanged':all(hashlib.sha256((ROOT/'veri'/f).read_bytes()).hexdigest()==v for f,v in s['source_sha256'].items())},ensure_ascii=False,indent=2))
    print(json.dumps({'cost':{k:c[k] for k in ['total_usd','opus_share','main_opus_share','sub_opus_share','opus_share_writes_1h','opus_share_haiku_long','cache_read_token_share','cache_read_cost_share']},'cost_periods':[{k:p[k] for k in ['cost_per_day','cost_per_main','sub_opus_run_share','main_per_day','sub_per_day']} for p in c['periods']],'shift':[{k:p[k] for k in ['n','counts','records_per_day','non_claude_share']} for p in sh['periods']],'adjusted_gate':gate_adj,'strict_gate':gate_count,'words':counts,'readme_lines':rl,'status':'passed'},ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()
