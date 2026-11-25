# SPDX-License-Identifier: GPL-3.0-or-later
"""Figure 4 and profile tests. Usage: python scripts/fig4_profile_hour.py [data/flight_data_may2026.xlsx]"""
import sys
import pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from scipy import stats

ARQ = sys.argv[1] if len(sys.argv) > 1 else 'data/flight_data_may2026.xlsx'
d = pd.read_excel(ARQ)
d['t'] = pd.to_datetime(d['data_hora_local'])
P = d[d['preco_brl'].notna()].copy()  # 6,758 priced queries

H, p = stats.kruskal(*[g['preco_brl'].values for _, g in P.groupby('modo_privacidade')])
p_label = 'p < 0.001' if p == 0 else f'p = {p:.3g}'
z = (P.preco_brl - P.preco_brl.mean()) / P.preco_brl.std()
print(f'n = {len(P)}  Kruskal-Wallis H = {H:.2f}  {p_label}  KS D = {stats.kstest(z, "norm").statistic:.3f}')
print(P.groupby('modo_privacidade')['preco_brl'].agg(['size', 'median']))

f = P.pivot_table(index=P['t'].dt.hour, columns='modo_privacidade', values='preco_brl', aggfunc='mean')
estilos = [('Incognito', 'Incognito', '#d62728', 'o'),
           ('Normal (com cookies)', 'Normal (with cookies)', '#2ca02c', 'x'),
           ('Sem cookies (perfil limpo)', 'Clean (no history)', '#1f4fd6', 's')]
fig, ax = plt.subplots(figsize=(6.4, 4.2))
for col, rotulo, cor, marc in estilos:
    ax.plot(f.index, f[col], color=cor, marker=marc, ms=5, lw=1.4, label=rotulo)
    print(rotulo, 'minimum', round(f[col].min(), 2), 'at', f[col].idxmin(), 'h')
fig.suptitle('Price Variation by Hour of Day and Browsing Profile', fontweight='bold', fontsize=12)
ax.set_title(f'Kruskal-Wallis test: H = {H:.2f}, {p_label}', fontsize=8, style='italic', color='#555555')
ax.set_xlabel('Hour of Collection (0h–23h)'); ax.set_ylabel('Average Price (BRL)')
ax.set_xticks(range(24)); ax.set_xlim(-0.6, 23.6)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.2f}'))
ax.grid(ls='--', alpha=.4)
ax.legend(title='Browsing Profile', fontsize=8, title_fontsize=9, loc='upper right')
for s in ax.spines.values():
    s.set_color('#bbbbbb'); s.set_linewidth(0.8)
fig.tight_layout(); fig.savefig('grafico_hora_privacidade_id_print.pdf')
print('saved grafico_hora_privacidade_id_print.pdf')
