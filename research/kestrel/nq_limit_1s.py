"""Audit exact 1s highs against the CME-published NQZ6 limit, 2026-11-23."""
from pathlib import Path
import csv,json,hashlib,sys
def run(path):
    p=Path(path);rr=list(csv.reader(p.open(encoding='utf-8-sig')));h=rr[0]
    assert len(h)==len(set(h))
    rows=[dict(zip(h,r)) for r in rr[1:]]
    window=[r for r in rows if '2026-11-23T09:03:00'<=r['time']<'2026-11-23T09:06:00']
    level=26878.50
    contacts=[r for r in window if float(r['high'])==level]
    info={'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source':'TradingView UI export CME_MINI:NQ1!1s ETH B-ADJ, front month observed NQZ2026','export_rows':len(rows),'export_first':rows[0]['time'],'export_last':rows[-1]['time'],'window_rows':len(window),'exact_high_contacts':len(contacts),'first_contact':contacts[0]['time'],'last_contact':contacts[-1]['time'],'above_limit_in_window':sum(float(r['high'])>level for r in window),'maximum_export':max(float(r['high']) for r in rows),'limit':level,'contract':'NQZ6','CME_trade_date':'2026-11-23','CME_reference_price':25126.50,'CME_raw_table_limit':'2687850','CME_source':'https://www.cmegroup.com/trading/price-limits.html','CME_rule':'7pct hard upper/lower overnight price limits17:00-08:30CT;09:30NY end','CME_FAQ':'https://www.cmegroup.com/trading/equity-index/us-based-equity-index-futures-price-limits-faq.html','contact_rows':[{k:r[k] for k in ['time','open','high','low','close']} for r in contacts]}
    out=Path(__file__).with_name('nq_limit_20261123');out.mkdir(exist_ok=True)
    (out/'verification.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from datetime import datetime
    times=[datetime.fromisoformat(r['time']) for r in window]
    fig,ax=plt.subplots(figsize=(11,4.5))
    ax.plot(times,[float(r['close']) for r in window],color='#334e68',lw=.8,label='Cloture1s')
    ax.plot(times,[float(r['high']) for r in window],color='#8ba6bc',lw=.6,label='Plus haut1s')
    ax.axhline(level,color='#bc3c33',label='Limite haute CME26878,50')
    ax.scatter([datetime.fromisoformat(r['time']) for r in contacts],[level]*len(contacts),s=12,color='#bc3c33',zorder=3)
    import matplotlib.dates as md
    ax.xaxis.set_major_formatter(md.DateFormatter('%H:%M:%S',tz=times[0].tzinfo))
    ax.set_title('NQ1! - 23novembre2026 - 33bougies1s touchent la limite CME')
    ax.set_xlabel('Heure New York UTC-5');ax.set_ylabel('Points NQ');ax.legend(loc='lower left',fontsize=8);ax.grid(alpha=.15)
    fig.tight_layout();fig.savefig(out/'plateau.png',dpi=160);plt.close(fig)
    print(json.dumps({k:v for k,v in info.items() if k!='contact_rows'},indent=2))
if __name__=='__main__':run(sys.argv[1])
