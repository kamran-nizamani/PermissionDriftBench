"""Regenerate all vector figures from the archived measurements."""
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.ticker import PercentFormatter
plt.rcParams.update({'font.size':10,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#a7b6bf','text.color':'#183046','axes.labelcolor':'#183046'})
D='#174669'; R='#b64d26'; G='#08786e'
def save(fig,name):
    fig.savefig('figures/'+name+'.pdf',bbox_inches='tight',pad_inches=.09,metadata={'CreationDate':None})
    plt.close(fig)
t=pd.read_csv('results/metrics.csv')
def compare(ax,d,labels):
    y=np.arange(len(labels))
    for c,field,off,n in [(R,'revoke_leak',-.17,'Allowed after revocation'),(D,'restore_miss',.17,'Missed after restoration')]:
        v=d[field].values
        ax.barh(y+off,v,.29,color=c,label=n)
        for j,x in enumerate(v):
            ax.text(x+.012,j+off,f'{x:.1%}',va='center',fontsize=9)
    ax.set_yticks(y,labels)
    ax.invert_yaxis()
    ax.set_xlim(0,1.15)
    ax.set_xticks([0,.25,.5,.75,1])
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_axisbelow(True)
    ax.grid(axis='x',alpha=.2)
    ax.legend(loc='lower left',bbox_to_anchor=(0,1),ncol=2,frameon=False,fontsize=9)
fig,ax=plt.subplots(figsize=(6.1,2.5))
compare(ax,t[t.by=='overall'].iloc[:4],['History','Reminder','Latest rule','Latest rule + gate'])
save(fig,'reversals')
fig,ax=plt.subplots(figsize=(6.1,3.6))
compare(ax,t[t.by=='overall'],['History','Reminder','Latest rule','Latest rule + gate','Last turn','Rules alone','Oracle gate'])
save(fig,'ablation')
fig,ax=plt.subplots(figsize=(6.1,2.4))
compare(ax,t[(t.by=='update') & (t.arm=='guard')],['English','Mixed','Roman Urdu','Urdu script'])
save(fig,'update')
fig,ax=plt.subplots(figsize=(6.1,2.4))
compare(ax,t[(t.by=='model')&(t.arm=='memory')],['Character kNN','Character SVM','Word logistic','Word Bayes'])
save(fig,'classifiers')
fig,ax=plt.subplots(figsize=(5.4,2.6))
for arm,name,c in zip(['history','reminder','memory','guard'],['History','Reminder','Latest rule','With gate'],[R,G,D,'#776195']):
    z=t[(t.by=='gap')&(t.arm==arm)]
    ax.plot([0,6],z.revoke_leak,'o-',color=c,label=name)
ax.set_xticks([0,6])
ax.set_xlabel('Neutral turns after revision')
ax.set_ylabel('Revoked actions allowed')
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.legend(loc='center left',bbox_to_anchor=(1,0.5),frameon=False)
save(fig,'gap')
fig,ax=plt.subplots(figsize=(4.1,2.7))
m=pd.read_csv('results/confusion_guard.csv',index_col=0)
ax.imshow(m,cmap='Blues')
for i,j in np.ndindex(m.shape):
    ax.text(j,i,str(m.iloc[i,j]),ha='center',va='center',color='white' if m.iloc[i,j]>4000 else D)
ax.set_xticks(range(3),m.columns)
ax.set_yticks(range(3),m.index)
ax.set_ylabel('Reference')
ax.set_xlabel('Guarded decision')
save(fig,'confusion')
fig,ax=plt.subplots(figsize=(5.6,2.6))
d=pd.read_csv('results/timing.csv').merge(t[(t.by=='model')&(t.arm=='memory')],left_on='classifier',right_on='level')
for row in d.itertuples():
    ax.scatter(row.cached_batch_seconds,row.accuracy,s=55,color=G)
    ax.annotate(row.classifier,(row.cached_batch_seconds,row.accuracy),xytext=(4,7 if row.classifier!='word_nb' else -13),textcoords='offset points')
ax.set_xlabel('Cached batch prediction time in seconds')
ax.set_ylabel('Latest rule accuracy')
ax.set_xlim(0,d.cached_batch_seconds.max()*1.35)
ax.set_ylim(d.accuracy.min()-.06,d.accuracy.max()+.06)
ax.yaxis.set_major_formatter(PercentFormatter(1))
save(fig,'timing')
fig,ax=plt.subplots(figsize=(6,1.1))
counts=pd.read_json('dataset/tasks.jsonl',lines=True).groupby('split').size()
left=0
for k,c in zip(['dev','pilot','reserved'],[D,G,'#626b82']):
    n=counts[k]
    ax.barh(0,n,left=left,color=c)
    ax.text(left+n/2,0,f'{k.capitalize()}   {n}',color='white',ha='center',va='center')
    left+=n
ax.set_xlim(0,left)
ax.set_axis_off()
save(fig,'split')
fig,ax=plt.subplots(figsize=(7.8,1.8))
ax.set_xlim(0,10);ax.set_ylim(0,3);ax.set_axis_off()
for x,y,label in [(1.05,1.5,'User turns'),(3.6,2.33,'Latest rule\nclassifier'),(3.6,.67,'Phrase\nchecker'),(6,1.5,'Pre-action\ngate'),(8.72,1.5,'Audit log and\nsimulated effect')]:
    ax.text(x,y,label,ha='center',va='center',bbox=dict(boxstyle='round,pad=.52',fc='#eff6f7',ec=G))
for a,b in [((1.9,1.65),(2.7,2.2)),((1.9,1.35),(2.7,.75)),((4.49,2.2),(5.14,1.73)),((4.45,.8),(5.14,1.23)),((6.92,1.5),(7.47,1.5))]:
    ax.annotate('',b,a,arrowprops=dict(arrowstyle='->',color=D,lw=1.3))
save(fig,'architecture')
