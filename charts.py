import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for p in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc']: fm.fontManager.addfont(p)
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
 'axes.edgecolor':'#999','xtick.color':'#444','ytick.color':'#444','axes.labelcolor':'#444','axes.unicode_minus':False})
B='#257de0'; G='#b8b8b8'; O='#f47230'; T='#191919'; LB='#9cc3f0'
def save(fig,n): fig.tight_layout(); fig.savefig(f'charts/{n}.png',dpi=220); plt.close(fig)
def title(ax,t): ax.set_title(t,fontsize=10.5,loc='left',color=T)
q=pd.read_csv('data/quarterly_revenue.csv')

# c1 quarterly revenue
fig,ax=plt.subplots(figsize=(8.6,2.7))
cols=[B if s.startswith('2026') else LB for s in q.quarter]
ax.bar(q.quarter,q.revenue_100m,color=cols,width=0.62)
for x,v in zip(q.quarter,q.revenue_100m): ax.text(x,v+2,f'{v:.0f}',ha='center',fontsize=8,color=T)
ax.set_ylim(0,220); ax.set_ylabel('净营业收入（亿元）'); ax.tick_params(axis='x',labelsize=8)
title(ax,'季度收入：三季度旺季明显，2026 年（深色）规模仍创新高')
save(fig,'c1_quarterly')

# c2 yoy with band
y=q.revenue_100m.values; yoy=(y[4:]/y[:-4]-1)*100; qs=q.quarter[4:].tolist()
ref=yoy[1:9]; m,s=ref.mean(),ref.std(ddof=1)
fig,ax=plt.subplots(figsize=(4.2,2.8))
ax.axhspan(m-2*s,m+2*s,color='#eaf2fd',zorder=0); ax.axhline(m,color='#9cc3f0',lw=1,ls='--',zorder=1)
ax.plot(qs,yoy,color=B,lw=2,marker='o',ms=5,zorder=2)
for i in (9,10): ax.scatter([qs[i]],[yoy[i]],color=O,s=60,zorder=3)
ax.annotate('2026Q2–Q3\n低于均值 3.6–3.8 个标准差',(qs[10],yoy[10]),xytext=(-150,22),textcoords='offset points',fontsize=8,color=T)
ax.set_xticks(range(len(qs))); ax.set_xticklabels([x[2:] for x in qs],fontsize=7.5,rotation=0)
ax.set_ylim(0,33); ax.set_ylabel('收入同比（%）'); title(ax,'同比增速监控：浅蓝带为均值 ±2 标准差')
save(fig,'c2_yoy_monitor')

# c3 contribution Q3
seg=['住宿预订','旅游度假','其他','商旅管理','交通票务']; val=[2.68,1.24,1.15,0.36,-0.45]
fig,ax=plt.subplots(figsize=(4.2,2.8))
ax.barh(seg[::-1],val[::-1],color=[O if v<0 else B for v in val[::-1]],height=0.55)
for n,v in zip(seg[::-1],val[::-1]): ax.text(v+(0.06 if v>0 else -0.06),n,f'{v:+.2f}',va='center',ha='left' if v>0 else 'right',fontsize=8.5,color=T)
ax.axvline(0,color='#999',lw=0.8); ax.set_xlim(-1,3.3); ax.set_xlabel('对总收入同比的贡献（百分点）')
title(ax,'2026Q3 收入 +5.0%：住宿贡献过半，交通拖累')
save(fig,'c3_contribution')

# c4 segment yoy Q1 vs Q3
s=['住宿预订','交通票务','旅游度假','商旅管理']; q1=[17.3,12.6,16.2,20.4]; q3=[6.1,-1.3,14.2,8.7]; x=np.arange(4); w=0.36
fig,ax=plt.subplots(figsize=(4.2,2.8))
ax.bar(x-w/2,q1,w,color=G,label='2026Q1'); ax.bar(x+w/2,q3,w,color=B,label='2026Q3')
for i in range(4):
    ax.text(i-w/2,q1[i]+0.5,f'{q1[i]:.1f}',ha='center',fontsize=8,color=T)
    ax.text(i+w/2,q3[i]+(0.5 if q3[i]>0 else -1.8),f'{q3[i]:.1f}',ha='center',fontsize=8,color=T)
ax.axhline(0,color='#999',lw=0.8); ax.set_xticks(x); ax.set_xticklabels(s); ax.set_ylim(-4,24); ax.set_ylabel('同比（%）')
ax.legend(frameon=False,fontsize=8); title(ax,'放缓是全面的，旅游度假最有韧性')
save(fig,'c4_segment_slowdown')

# c5 backtest
bt=pd.read_csv('data/backtest.csv')
fig,ax=plt.subplots(figsize=(4.2,2.8))
ax.plot(bt.quarter,bt.actual,color=T,lw=2,marker='o',ms=4,label='实际')
ax.plot(bt.quarter,bt['去年同季×上季同比'],color=B,lw=1.8,marker='o',ms=4,label='去年同季×上季同比')
ax.plot(bt.quarter,bt['趋势+季节回归'],color=O,lw=1.5,ls='--',marker='o',ms=3.5,label='趋势+季节回归')
ax.plot(['2026Q3','2026Q4'],[192.5,161.4],color=B,lw=1.5,ls=':')
ax.scatter(['2026Q4'],[161.4],color=B,s=40,zorder=3); ax.text('2026Q4',161.4+8,'预测 161',ha='center',fontsize=8,color=T)
ax.set_ylim(100,230); ax.tick_params(axis='x',labelsize=7.5); ax.set_ylabel('收入（亿元）')
ax.legend(frameon=False,fontsize=7.5,loc='upper left'); title(ax,'滚动回测：增速突变时趋势模型失效')
save(fig,'c5_backtest')

# c6 annual mix
a=pd.read_csv('data/segment_annual_2025.csv')
fig,ax=plt.subplots(figsize=(4.2,2.8))
ax.bar(a.segment,a.rev_2025_100m,color=[B,B,LB,LB],width=0.55)
for n,v,g in zip(a.segment,a.rev_2025_100m,a.yoy_pct): ax.text(n,v+5,f'{v} 亿\n+{g}%',ha='center',fontsize=8.5,color=T)
ax.set_ylim(0,330); ax.set_ylabel('2025 年收入（亿元）'); title(ax,'2025 年：住宿与交通占四大业务 87%')
save(fig,'c6_mix')
