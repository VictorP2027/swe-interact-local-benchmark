"""Render the registered repeated repair result as a presentation figure."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
META=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(META/'.matplotlib-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
def main():
 data=json.loads((META/'findings.json').read_text());plan=json.loads((META/'plan.json').read_text())
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
 for arm in plan['arms']:
  fig,axes=plt.subplots(1,2,figsize=(12,5.6),sharey=True)
  colors=['#94a3b8','#2563eb'];labels=['Generic failure notice','Specific check failures']
  for ax,repeat,title in zip(axes,[1,3],['Candidate A: identity priority','Candidate B: API and incremental data']):
   for pos,condition,color,label in zip([0,1],['generic','specific'],colors,labels):
    g=data['groups'][f'{arm}-{repeat}-{condition}'];rate=g['strict_pass_rate_percent']
    if rate is None:
     ax.text(pos,5,'Unevaluable',ha='center');continue
    low,high=g['descriptive_wilson95_percent']
    ax.bar(pos,rate,width=.58,color=color,label=label,zorder=3)
    ax.errorbar(pos,rate,yerr=[[max(0,rate-low)],[max(0,high-rate)]],fmt='none',ecolor='#334155',capsize=6,linewidth=1.5,zorder=4)
    ax.text(pos,high+4,f"{g['strict_passes']}/{g['valid']}",ha='center',va='bottom',weight='bold',fontsize=14,color='#0f172a')
   ax.set_title(title,loc='left',fontsize=13,pad=14);ax.set_xticks([0,1],['Generic','Specific'])
   ax.set_xlim(-.65,1.65);ax.set_ylim(0,118);ax.set_yticks([0,25,50,75,100]);ax.yaxis.set_major_formatter(PercentFormatter(100))
   ax.grid(axis='y',color='#e2e8f0',zorder=0);ax.set_axisbelow(True)
   for spine in ax.spines.values():spine.set_color('#cbd5e1')
  axes[0].set_ylabel('Passes both public and canonical checks')
  fig.suptitle(f"{arm.upper() if arm=='adapt' else 'Stock Codex'}: repeated repair-feedback ablation",x=.08,ha='left',y=.98,fontsize=19,weight='bold',color='#0f172a')
  fig.text(.08,.885,'GPT-6 Luna · medium · 48K context · at most two repairs per cell',fontsize=11,color='#475569')
  fig.text(.08,.035,'One Wazero task; two fixed failed implementations. Ten repetitions per condition and candidate.\nError bars: descriptive 95% Wilson intervals. Earlier pilot excluded; original generation scores unchanged.',fontsize=10,color='#475569',linespacing=1.5)
  fig.subplots_adjust(top=.79,bottom=.22,left=.08,right=.98,wspace=.16)
  fig.savefig(META/f'{arm}-feedback-ablation.png',dpi=190,facecolor='white')
  fig.savefig(META/f'{arm}-feedback-ablation.svg',facecolor='white')
  plt.close(fig)
 print('Presentation figure rendered from audited final findings.')
if __name__=='__main__':main()
