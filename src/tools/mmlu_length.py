"""
Table 5.8 and the within-subject split of Section 5.6.3: MMLU by prompt length
-> python3 tools/mmlu_length.py <results dir with teacher/mmlu and stage2/mmlu write_out_info files>
"""
import json, glob, sys, math, statistics as st, collections
root = sys.argv[1]
def load(model):
    q = {}
    for f in glob.glob(f'{root}/{model}/mmlu/hendrycksTest-*_write_out_info.json'):
        subj = f.split('hendrycksTest-')[1].replace('_write_out_info.json', '')
        for r in json.load(open(f)):
            q[(subj, r['doc_id'])] = dict(subj=subj, acc=float(r['acc']), chars=len(r['prompt_0']))
    return q
T, S = load('teacher'), load('stage2'); keys = sorted(T); n = len(keys)
chars = sorted(T[k]['chars'] for k in keys); qs = [chars[int(n*x)] for x in (0.25, 0.5, 0.75)]
edges = [0] + qs + [10**9]
def stats(ks):
    t = 100*st.mean(T[k]['acc'] for k in ks); s = 100*st.mean(S[k]['acc'] for k in ks)
    tr = [k for k in ks if T[k]['acc'] == 1]
    cond = 100*st.mean(S[k]['acc'] for k in tr)
    tw = [k for k in ks if T[k]['acc'] == 0]
    condw = 100*st.mean(S[k]['acc'] for k in tw)
    ret = (s-25)/(t-25) if t > 25 else float('nan')
    return len(ks), t, s, t-s, ret, cond, condw
print('edges', qs)
for lo, hi in zip(edges, edges[1:]):
    ks = [k for k in keys if lo <= T[k]['chars'] < hi]
    print('all  [%d,%d) n %d T %.1f S %.1f gap %.1f ret %.2f P(S|T right) %.1f P(S|T wrong) %.1f' % ((lo, hi) + stats(ks)))
# Subjects with teacher >= 35%
by = collections.defaultdict(list)
for k in keys: by[k[0]].append(k)
good = {s for s, ks in by.items() if st.mean(T[k]['acc'] for k in ks) >= 0.35}
gk = [k for k in keys if k[0] in good]
print('subjects teacher>=35%:', len(good), 'questions', len(gk))
for lo, hi in zip(edges, edges[1:]):
    ks = [k for k in gk if lo <= T[k]['chars'] < hi]
    if ks: print('>=35 [%d,%d) n %d T %.1f S %.1f gap %.1f ret %.2f P(S|T right) %.1f P(S|T wrong) %.1f' % ((lo, hi) + stats(ks)))
# Within each subject: split at the median prompt length
d = []
for s in good:
    ks = by[s]; med = st.median(T[k]['chars'] for k in ks)
    sh = [k for k in ks if T[k]['chars'] <= med]; lg = [k for k in ks if T[k]['chars'] > med]
    if sh and lg:
        g = lambda kk: 100*st.mean(T[k]['acc']-S[k]['acc'] for k in kk)
        d.append((len(ks), g(sh), g(lg)))
tot = sum(x[0] for x in d)
print('within-subject median split (teacher>=35%%): short gap %.1f long gap %.1f (weighted by n)' % (sum(x[0]*x[1] for x in d)/tot, sum(x[0]*x[2] for x in d)/tot))
# SEs of P(S|T right) per quartile, and within-subject median split of P(S|T right)
for name, pool in (('all', keys), ('>=35', gk)):
    for lo, hi in zip(edges, edges[1:]):
        tr = [k for k in pool if lo <= T[k]['chars'] < hi and T[k]['acc'] == 1]
        p = st.mean(S[k]['acc'] for k in tr)
        print(name, lo, 'n_Tright', len(tr), 'P %.1f SE %.1f' % (100*p, 100*math.sqrt(p*(1-p)/len(tr))))
sh_r, lg_r = [], []
for s in good:
    ks = by[s]; med = st.median(T[k]['chars'] for k in ks)
    sh_r += [S[k]['acc'] for k in ks if T[k]['chars'] <= med and T[k]['acc'] == 1]
    lg_r += [S[k]['acc'] for k in ks if T[k]['chars'] > med and T[k]['acc'] == 1]
for nm, x in (('short', sh_r), ('long', lg_r)):
    p = st.mean(x); print('within-subject', nm, 'n', len(x), 'P(S|T right) %.1f SE %.1f' % (100*p, 100*math.sqrt(p*(1-p)/len(x))))
