#!/usr/bin/env python3
"""Creates README charts and a reference calculation of the expansion scoring model (mirrors the Excel formulas)."""
import pandas as pd, numpy as np, sqlite3, os, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); os.makedirs(f"{ROOT}/charts",exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlesize':12,'figure.dpi':140})
NAVY='#1F3A5F'; TEAL='#1D9E75'; AMB='#EF9F27'; RED='#D85A30'; GREY='#8A8F98'
con=sqlite3.connect(f"{ROOT}/data/ev_network.db")
m=pd.read_csv(f"{ROOT}/sql/results/Q05.csv"); m27=pd.read_csv(f"{ROOT}/sql/results/Q27.csv")
fig,ax=plt.subplots(figsize=(8,4)); ax.bar(m.month,m27.revenue_inr/1e5,color=NAVY); ax.set_ylabel('Revenue (₹ lakh)'); ax.set_title('Monthly revenue and abandonment rate')
ax2=ax.twinx(); ax2.plot(m.month,m.abandon_rate_pct,color=RED,marker='o'); ax2.set_ylabel('Abandonment rate (%)',color=RED); ax2.set_ylim(0,25); ax2.spines['top'].set_visible(False)
ax.set_xticks(range(12)); ax.set_xticklabels(m.month,rotation=45,ha='right',fontsize=8); fig.tight_layout(); fig.savefig(f"{ROOT}/charts/01_monthly_revenue_abandonment.png"); plt.close()
h=pd.read_csv(f"{ROOT}/sql/results/Q16.csv"); pv=h.pivot(index='day_of_week',columns='hour_of_day',values='attempts').reindex(['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'])
fig,ax=plt.subplots(figsize=(9,3.6)); im=ax.imshow(pv.values,aspect='auto',cmap='YlGnBu'); ax.set_yticks(range(7)); ax.set_yticklabels([d[:3] for d in pv.index]); ax.set_xticks(range(0,24,2)); ax.set_xticklabels(range(0,24,2)); ax.set_xlabel('Hour of day'); ax.set_title('Charging attempts by day and hour (peak: evenings and weekday mornings)'); fig.colorbar(im,ax=ax,label='Attempts'); fig.tight_layout(); fig.savefig(f"{ROOT}/charts/02_demand_heatmap.png"); plt.close()
d=pd.read_csv(f"{ROOT}/data/summary/_station_derived.csv").sort_values('util')
fig,ax=plt.subplots(figsize=(8,4)); cols=[RED if i<16 else NAVY for i in range(len(d))]; ax.bar(range(len(d)),d.util,color=cols); ax.set_xlabel('Stations ranked by utilization (lowest to highest)'); ax.set_ylabel('Utilization (%)'); ax.set_title('Utilization by station: weakest 20% highlighted'); ax.set_xticks([]); fig.tight_layout(); fig.savefig(f"{ROOT}/charts/03_station_utilization.png"); plt.close()
q22=pd.read_csv(f"{ROOT}/sql/results/Q22.csv").sort_values('est_lost_revenue_inr')
fig,ax=plt.subplots(figsize=(8,4)); ax.barh(q22.station_name.str.replace('VoltGrid ',''),q22.est_lost_revenue_inr/1e5,color=AMB); ax.set_xlabel('Estimated revenue lost to walk-aways (₹ lakh)'); ax.set_title('Where queues cost the most (top 10 stations)'); fig.tight_layout(); fig.savefig(f"{ROOT}/charts/04_lost_revenue_by_station.png"); plt.close()
c=pd.read_csv(f"{ROOT}/data/summary/charger_summary.csv").sort_values('down_hours',ascending=False); cum=100*c.down_hours.cumsum()/c.down_hours.sum()
fig,ax=plt.subplots(figsize=(8,4)); ax.plot(range(1,len(c)+1),cum,color=NAVY); ax.axvline(10,color=RED,ls='--'); ax.set_xlabel('Chargers ranked by downtime hours'); ax.set_ylabel('Cumulative share of downtime hours (%)'); ax.set_title(f'10 chargers cause {cum.iloc[9]:.0f}% of all downtime hours'); fig.tight_layout(); fig.savefig(f"{ROOT}/charts/05_downtime_pareto.png"); plt.close()
q24=pd.read_csv(f"{ROOT}/sql/results/Q24.csv").sort_values('net_margin_pct')
fig,ax=plt.subplots(figsize=(8,4)); ax.barh(q24.station_type,q24.net_margin_pct,color=[RED if v<0 else TEAL for v in q24.net_margin_pct]); ax.axvline(0,color='k',lw=.8); ax.set_xlabel('Net margin after electricity, rent and maintenance (%)'); ax.set_title('Profitability by station type'); fig.tight_layout(); fig.savefig(f"{ROOT}/charts/06_profit_by_station_type.png"); plt.close()
# ---- expansion model (mirror of Excel) ----
q29=pd.read_csv(f"{ROOT}/sql/results/Q29.csv"); sd=pd.read_csv(f"{ROOT}/data/summary/station_summary.csv")
sd['contrib_pcm']=(sd.revenue-sd.electricity_cost-sd.monthly_maintenance_total*sd.operating_months)/(sd.chargers*sd.operating_months)
q29=q29.merge(sd[['station_name','contrib_pcm']],left_on='nearest_station',right_on='station_name')
W=dict(demand=.35,ev=.20,traffic=.15,comp=.10,grid=.10,rent=.10)
nm=lambda x:(x-x.min())/(x.max()-x.min())
q29['demand']=.5*nm(q29.nearest_utilization_pct)+.5*nm(q29.nearest_abandon_rate_pct)
q29['score']=100*(W['demand']*q29.demand+W['ev']*nm(q29.ev_density_index)+W['traffic']*nm(q29.traffic_index)+W['comp']*(1-nm(q29.competitor_chargers_2km))+W['grid']*(q29.grid_ready=='Y')+W['rent']*(1-nm(q29.est_monthly_rent)))
q29=q29.sort_values('score',ascending=False).reset_index(drop=True); q29['rank']=q29.index+1
q29['alloc']=np.where(q29['rank']<=5,4,np.where(q29['rank']<=11,3,np.where(q29['rank']<=17,2,0)))
CAP={'Highway':('DC 60kW',1000000),'Mall':('DC 30kW',600000),'Metro/Public Parking':('DC 30kW',600000),'Office Park':('AC 7.4kW',300000),'Residential Society':('AC 7.4kW',150000),'Fuel Station':('DC 30kW',800000)}
q29['rec_type']=q29.site_type.map(lambda t:CAP[t][0]); q29['capex_pc']=q29.site_type.map(lambda t:CAP[t][1])
q29['site_net_monthly']=q29.alloc*q29.contrib_pcm*0.7-q29.est_monthly_rent; q29['capex']=q29.alloc*q29.capex_pc; q29['payback_m']=np.where((q29.alloc>0)&(q29.site_net_monthly>0),q29.capex/q29.site_net_monthly,np.nan)
q29['phase1']=(q29.alloc>0)&(q29.payback_m<=72)
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
print(q29[['rank','site_id','city','area','site_type','nearest_station','nearest_utilization_pct','nearest_abandon_rate_pct','ev_density_index','competitor_chargers_2km','grid_ready','score','alloc','rec_type','contrib_pcm','site_net_monthly','payback_m']].round(1).to_string(index=False))
print('total alloc',q29.alloc.sum(),'capex',q29.capex.sum(), 'net monthly of funded', q29[q29.alloc>0].site_net_monthly.sum())
q29.to_csv(f"{ROOT}/data/summary/_expansion_reference.csv",index=False)
top=q29.head(17).iloc[::-1]
fig,ax=plt.subplots(figsize=(8,5)); ax.barh(top.area+' ('+top.city+')',top.score,color=[TEAL if x else AMB for x in top.phase1]); ax.set_xlabel('Expansion score (0-100)'); ax.set_title('Candidate sites: score and payback decision')
from matplotlib.patches import Patch; ax.legend(handles=[Patch(color=TEAL,label='Phase 1: fund now (payback within 72 months)'),Patch(color=AMB,label='Phase 2: hold until trigger met')],loc='lower right',frameon=False,fontsize=8)
fig.tight_layout(); fig.savefig(f"{ROOT}/charts/07_expansion_ranking.png"); plt.close()
print('phase1 chargers',int(q29[q29.phase1].alloc.sum()),'sites',int(q29.phase1.sum()),'capex',q29[q29.phase1].capex.sum())
