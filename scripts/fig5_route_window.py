# SPDX-License-Identifier: GPL-3.0-or-later
"""Figure 5, window tests and Dunn post-hoc. Usage: python scripts/fig5_route_window.py [data/flight_data_may2026.xlsx]"""
import sys, itertools
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from scipy import stats

ARQ = sys.argv[1] if len(sys.argv) > 1 else 'data/flight_data_may2026.xlsx'
d = pd.read_excel(ARQ)
P = d[d['preco_brl'].notna()].copy()
P['W'] = P['dias_antecedencia'] + 1  # 6/14/29/89 -> 7/15/30/90-day windows
P['rota'] = P['origem'] + '-' + P['destino']

H, p = stats.kruskal(*[g['preco_brl'].values for _, g in P.groupby('W')])
p_label = 'p < 0.001' if p == 0 else f'p = {p:.3g}'
n, k = len(P), P['W'].nunique()
print(f'n = {n}  Kruskal-Wallis H = {H:.2f}  {p_label}  epsilon2 = {H / (n - 1):.3f}')
print(P.groupby('W')['preco_brl'].agg(['size', 'median']))

# Dunn test with Bonferroni correction (tie-corrected)
P['r'] = stats.rankdata(P['preco_brl']); N = len(P)
_, c = np.unique(P['preco_brl'], return_counts=True); tie = (c ** 3 - c).sum() / (12 * (N - 1))
g = P.groupby('W')['r'].agg(['mean', 'size']); m = len(g) * (len(g) - 1) / 2
for i, j in itertools.combinations(g.index, 2):
    se = np.sqrt((N * (N + 1) / 12 - tie) * (1 / g.loc[i, 'size'] + 1 / g.loc[j, 'size']))
    zz = (g.loc[i, 'mean'] - g.loc[j, 'mean']) / se
    p_bonf = min(1, 2 * stats.norm.sf(abs(zz)) * m)
    p_bonf_label = 'p_bonf < 0.001' if p_bonf == 0 else f'p_bonf = {p_bonf:.3g}'
    print(f'Dunn {i} vs {j}: z = {zz:.2f}, {p_bonf_label}')

f = P.pivot_table(index='rota', columns='W', values='preco_brl', aggfunc='mean')
print(f.round(0))
fig, ax = plt.subplots(figsize=(6.4, 4.2))
for r, cor, marc in [('BSB-GIG', '#d62728', 'o'), ('PVH-BSB', '#2ca02c', 'x'), ('BSB-FLN', '#1f4fd6', 's'), ('JPA-BSB', '#ff7f0e', '^')]:
    ax.plot(range(4), [f.loc[r, w] for w in [90, 30, 15, 7]], color=cor, marker=marc, ms=6, lw=1.4, label=r.replace('-', '→'))
fig.suptitle('Average Price by Route and Advance Window', fontweight='bold', fontsize=12)
ax.set_title(f'Kruskal-Wallis test: H = {H:,.2f}, {p_label}, ε² = {H / (n - 1):.3f}', fontsize=8, style='italic', color='#555555')
ax.set_xticks(range(4)); ax.set_xticklabels(['90', '30', '15', '7'])
ax.set_xlabel('Advance Window (days before departure)'); ax.set_ylabel('Average Price (BRL)')
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.2f}'))
ax.grid(ls='--', alpha=.4); ax.legend(title='Route', fontsize=8, title_fontsize=9, loc='upper left')
for s in ax.spines.values():
    s.set_color('#bbbbbb'); s.set_linewidth(0.8)
fig.tight_layout(); fig.savefig('grafico_decaimento_antecedencia.pdf')
print('saved grafico_decaimento_antecedencia.pdf')
