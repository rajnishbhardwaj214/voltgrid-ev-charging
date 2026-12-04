#!/usr/bin/env python3
"""Builds summary tables (for Excel/Power BI) and metrics.json used by the insights document."""
import pandas as pd, numpy as np, sqlite3, json, os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); con=sqlite3.connect(f"{ROOT}/data/ev_network.db")
os.makedirs(f"{ROOT}/data/summary",exist_ok=True)
rd=lambda q: pd.read_sql_query(q,con)
q=open(f"{ROOT}/sql/queries.sql").read()
sess=rd("select * from sessions"); st=rd("select * from stations"); ch=rd("select * from chargers"); dt=rd("select * from downtime_logs")
sess['request_time']=pd.to_datetime(sess.request_time); sess['hour']=sess.request_time.dt.hour; sess['month']=sess.request_time.dt.strftime('%Y-%m')
END=pd.Timestamp('2026-11-01'); START=pd.Timestamp('2025-11-01')
ch['install_date']=pd.to_datetime(ch.install_date); st['install_date']=pd.to_datetime(st.install_date)
ch['op_hours']=((END-ch.install_date.clip(lower=START)).dt.total_seconds()/3600)
dh=dt.groupby('charger_id').agg(down_hours=('duration_hours','sum'),fault_events=('downtime_id','count'),sla_breaches=('duration_hours',lambda x:0)).reset_index()
dt['breach']=dt.duration_hours>dt.sla_hours
dh=dt.groupby('charger_id').agg(down_hours=('duration_hours','sum'),fault_events=('downtime_id','count'),sla_breaches=('breach','sum'),repair_cost=('repair_cost','sum')).reset_index()
ok=sess[sess.session_status!='Abandoned']
u=ok.groupby('charger_id').agg(sessions=('session_id','count'),charging_hours=('charging_min',lambda x:x.sum()/60),energy_kwh=('energy_kwh','sum')).reset_index()
rv=sess.groupby('charger_id').agg(revenue=('revenue','sum'),electricity_cost=('electricity_cost','sum'),abandoned=('session_status',lambda x:(x=='Abandoned').sum()),attempts=('session_id','count'),est_lost_revenue=('estimated_lost_revenue','sum')).reset_index()
c=ch.merge(dh,on='charger_id',how='left').merge(u,on='charger_id',how='left').merge(rv,on='charger_id',how='left').fillna({'down_hours':0,'fault_events':0,'sla_breaches':0,'repair_cost':0,'sessions':0,'charging_hours':0,'energy_kwh':0,'revenue':0,'electricity_cost':0,'abandoned':0,'attempts':0,'est_lost_revenue':0})
c=c.merge(st[['station_id','station_name','city','station_type']],on='station_id')
chs=c[['charger_id','station_id','station_name','city','station_type','charger_type','install_date','op_hours','down_hours','fault_events','sla_breaches','sessions','charging_hours','energy_kwh','revenue','electricity_cost','monthly_maintenance_cost']].copy()
chs['install_date']=chs.install_date.dt.strftime('%Y-%m-%d')
chs.round(2).to_csv(f"{ROOT}/data/summary/charger_summary.csv",index=False)
g=c.groupby('station_id').agg(chargers=('charger_id','count'),op_hours=('op_hours','sum'),down_hours=('down_hours','sum'),charging_hours=('charging_hours','sum'),sessions=('sessions','sum'),attempts=('attempts','sum'),abandoned=('abandoned','sum'),energy_kwh=('energy_kwh','sum'),revenue=('revenue','sum'),electricity_cost=('electricity_cost','sum'),maint=('monthly_maintenance_cost','sum'),est_lost=('est_lost_revenue','sum')).reset_index()
s=st.merge(g,on='station_id')
s['op_months']=((END-s.install_date.clip(lower=START)).dt.days/30.4375)
ss=s[['station_id','station_name','city','station_type','install_date','chargers','op_months','monthly_host_rent','maint','attempts','sessions','abandoned','energy_kwh','revenue','electricity_cost','charging_hours','op_hours','down_hours','est_lost']].copy()
ss.columns=['station_id','station_name','city','station_type','install_date','chargers','operating_months','monthly_host_rent','monthly_maintenance_total','attempts','billed_sessions','abandoned','energy_kwh','revenue','electricity_cost','charging_hours','charger_operating_hours','down_hours','est_lost_revenue']
ss['install_date']=ss.install_date.dt.strftime('%Y-%m-%d'); ss.round(2).to_csv(f"{ROOT}/data/summary/station_summary.csv",index=False)
# derived for metrics
s['avail']=s.op_hours-s.down_hours; s['util']=100*s.charging_hours/s.avail
s['fixed']=(s.monthly_host_rent+s.maint)*s.op_months; s['net']=s.revenue-s.electricity_cost-s.fixed
s['abandon_rate']=100*s.abandoned/s.attempts
M={}
M['attempts']=len(sess); M['revenue']=ok.revenue.sum(); M['gm']=(sess.revenue-sess.electricity_cost).sum(); M['gm_pct']=100*M['gm']/M['revenue']
M['abandon_rate']=100*(sess.session_status=='Abandoned').mean(); M['abandoned']=int((sess.session_status=='Abandoned').sum())
M['interrupt_rate']=100*(sess.session_status=='Interrupted').mean()
M['lost_total']=sess.estimated_lost_revenue.sum(); M['lost_pct_of_rev']=100*M['lost_total']/M['revenue']
M['lost_by_reason']=sess.groupby('non_completion_reason').estimated_lost_revenue.sum().to_dict()
M['n_loss']=int((s.net<0).sum()); M['loss_types']=s[s.net<0].station_type.value_counts().to_dict(); M['total_net']=s.net.sum(); M['loss_total']=s[s.net<0].net.sum(); M['profit_total']=s[s.net>0].net.sum()
M['util_mean']=s.charging_hours.sum()/s.avail.sum()*100; M['util_median']=s.util.median()
b=s.sort_values('util').head(16); M['bottom16_rev_share']=100*b.revenue.sum()/s.revenue.sum(); M['bottom16_types']=b.station_type.value_counts().to_dict(); M['bottom16_cities']=b.city.value_counts().to_dict(); M['bottom16_util_max']=b.util.max(); M['bottom16_net']=b.net.sum(); M['bottom16_chargers']=int(b.chargers.sum()); M['bottom16_fixed']=b.fixed.sum()
hot=['VoltGrid Cyber Hub','VoltGrid Sector 18','VoltGrid Saket','VoltGrid Aerocity','VoltGrid Golf Course Road','VoltGrid Kherki Daula NH-48','VoltGrid Sector 62','VoltGrid Udyog Vihar']
h=s[s.abandon_rate>25]; M['congested_names']=h.station_name.tolist(); M['hot_rev_share']=100*h.revenue.sum()/s.revenue.sum(); M['hot_lost']=h.est_lost.sum(); M['hot_abandon']=100*h.abandoned.sum()/h.attempts.sum(); M['hot_chargers']=int(h.chargers.sum())
M['top8_by_lost']=s.sort_values('est_lost',ascending=False).head(8)[['station_name','abandon_rate','est_lost']].round(1).to_dict('records')
M['uptime_pct']=100*(1-c.down_hours.sum()/c.op_hours.sum()); M['down_hours']=c.down_hours.sum(); M['fault_events']=int(c.fault_events.sum())
top10=c.sort_values('down_hours',ascending=False).head(10); M['chronic10_share_hours']=100*top10.down_hours.sum()/c.down_hours.sum(); M['chronic10_share_events']=100*top10.fault_events.sum()/c.fault_events.sum(); M['chronic10_ids']=top10.charger_id.tolist()
M['chronic10_repair']=top10.repair_cost.sum() if 'repair_cost' in top10 else None
rep=dt.merge(ch[['charger_id']].assign(x=1),on='charger_id'); M['repair_cost_total']=dt.repair_cost.sum(); M['sla_breach_pct']=100*dt.breach.mean()
dtc=dt.copy(); dtc['m']=pd.to_datetime(dtc.start_time).dt.month
M['overheat_share_MayJun']=100*dtc[dtc.fault_type=='Overheating'].m.isin([5,6]).mean()
M['dc_sla_breach']=100*dt[dt.sla_hours==12].breach.mean(); M['ac_sla_breach']=100*dt[dt.sla_hours==24].breach.mean()
dtg=dt.merge(st[['station_id','city']],on='station_id'); gr=dtg[dtg.fault_type=='Grid/Power outage'].groupby('city').duration_hours.sum(); nch=ch.merge(st[['station_id','city']],on='station_id').groupby('city').size()
M['grid_hours_per_charger']=(gr/nch).round(1).to_dict()
M['downtime_lost_rev_est']=float((c.down_hours*c.revenue/(c.op_hours-c.down_hours)).sum())
M['hour_attempts']=sess.groupby('hour').size().to_dict()
pk=sess.groupby('hour').size(); M['peak_share_17_21']=100*pk.loc[17:21].sum()/pk.sum(); M['night_share']=100*pk.loc[[23,0,1,2,3,4,5]].sum()/pk.sum()
ct=ok.groupby('customer_type').agg(rev=('revenue','sum'),sess=('session_id','count'),kwh=('energy_kwh','sum')); M['fleet_rev_share']=100*ct.loc['Cab Fleet','rev']/ct.rev.sum(); M['fleet_sess_share']=100*ct.loc['Cab Fleet','sess']/ct.sess.sum(); M['commercial_rev_share']=100*ct.loc['Commercial 2W/3W Fleet','rev']/ct.rev.sum()
cust=ok[ok.customer_id!='GUEST'].groupby(['customer_id','customer_type']).revenue.sum().reset_index().sort_values('revenue',ascending=False); topn=int(len(cust)*.1); M['top10pct_rev_share']=100*cust.head(topn).revenue.sum()/cust.revenue.sum(); M['top10pct_fleet_share']=100*(cust.head(topn).customer_type!='Private EV Owner').mean(); M['n_customers']=len(cust)
M['fleet_cust_n']=int((cust.customer_type=='Cab Fleet').sum())
# fast vs slow
chm=c.copy(); chm['avail']=chm.op_hours-chm.down_hours
fs=chm.groupby('charger_type').agg(n=('charger_id','count'),rev=('revenue','sum'),avail=('avail','sum'),chg=('charging_hours','sum'),months=('op_hours',lambda x:x.sum()/24/30.4375)); fs['rev_per_charger_month']=fs.rev/fs.months; fs['util']=100*fs.chg/fs.avail; M['fast_slow']=fs.round(1).to_dict('index')
# offers
off=ok.groupby('offer_applied').agg(n=('session_id','count'),rev=('revenue','sum'),kwh=('energy_kwh','sum'),el=('electricity_cost','sum'),disc=('discount_amount','sum')); off['margin_kwh']=(off.rev-off.el)/off.kwh; M['offers']=off.round(2).to_dict('index')
night=sess[(sess.hour.isin([23,0,1,2,3,4,5]))].merge(st[['station_id','city']],on='station_id'); night['grp']=np.where(night.city.isin(['Delhi','Noida']),'offer','control'); night['per']=np.where(night.request_time<'2026-03-01','before','after')
t=night.groupby(['grp','per']).size().unstack(); t['after_pm']=t['after']/8; t['before_pm']=t['before']/4; M['night_ratio_offer']=float(t.loc['offer','after_pm']/t.loc['offer','before_pm']); M['night_ratio_control']=float(t.loc['control','after_pm']/t.loc['control','before_pm']); M['night_lift_pct']=100*(M['night_ratio_offer']/M['night_ratio_control']-1)
nm=night[(night.per=='after')&(night.grp=='offer')&(night.session_status!='Abandoned')]; M['night_offer_margin_kwh']=float((nm.revenue-nm.electricity_cost).sum()/nm.energy_kwh.sum())
# elec cost peak vs night
okh=ok.copy(); okh['el_kwh']=okh.electricity_cost/okh.energy_kwh; M['elec_kwh_peak']=float(okh[okh.hour.isin([18,19,20,21])].el_kwh.mean()); M['elec_kwh_night']=float(okh[okh.hour.isin([23,0,1,2,3,4,5])].el_kwh.mean()); M['elec_kwh_other']=float(okh[~okh.hour.isin([18,19,20,21,23,0,1,2,3,4,5])].el_kwh.mean())
# ratings
okr=sess[sess.rating.notna()].copy(); okr['wb']=pd.cut(okr.wait_time_min,[-1,0,10,30,1000],labels=['no wait','1-10 min','11-30 min','30+ min'])
M['rating_by_wait']=okr[okr.session_status=='Completed'].groupby('wb',observed=True).rating.mean().round(2).to_dict(); M['rating_interrupted']=float(okr[okr.session_status=='Interrupted'].rating.mean()); M['rating_completed']=float(okr[okr.session_status=='Completed'].rating.mean()); M['rating_coverage']=100*sess[sess.session_status=='Completed'].rating.notna().mean()
# idle fees
M['idle_fee_total']=float(sess.idle_fee.sum()); M['idle_fee_share']=100*M['idle_fee_total']/M['revenue']
okc=ok.merge(ch[['charger_id','charger_type']],on='charger_id'); dcs=okc[okc.charger_type!='AC Slow 7.4kW']; M['dc_idle_over10_pct']=float(100*(dcs.idle_min>10).mean()); M['dc_idle_over10_n']=int((dcs.idle_min>10).sum())
# AC residential occupancy
res=sess.merge(st[['station_id','station_type']],on='station_id'); M['res_ac_avg_dur_h']=float(res[(res.station_type=='Residential Society')&(res.duration_min.notna())&(res.charging_min<res.duration_min*0.5)].duration_min.mean()/60)
M['res_idle_share']=float(100*res[(res.station_type=='Residential Society')&res.idle_min.notna()].idle_min.sum()/res[(res.station_type=='Residential Society')&res.duration_min.notna()].duration_min.sum())
# monthly
mm=sess.groupby('month').agg(rev=('revenue','sum'),att=('session_id','count')); M['rev_nov']=float(mm.rev.iloc[0]); M['rev_oct']=float(mm.rev.iloc[-1]); M['growth_pct']=100*(M['rev_oct']/M['rev_nov']-1); M['rev_jun']=float(mm.rev.loc['2026-06']); M['rev_may']=float(mm.rev.loc['2026-05']); M['rev_jul']=float(mm.rev.loc['2026-07']); M['rev_sep']=float(mm.rev.loc['2026-09'])
ab=sess.groupby('month').session_status.apply(lambda x:100*(x=='Abandoned').mean()); M['abandon_nov']=float(ab.iloc[0]); M['abandon_oct']=float(ab.iloc[-1])
# station type
stt=s.groupby('station_type').agg(rev=('revenue','sum'),el=('electricity_cost','sum'),fixed=('fixed','sum'),n=('station_id','count'),ch=('chargers','sum')); stt['net']=stt.rev-stt.el-stt.fixed; stt['net_margin']=100*stt.net/stt.rev; M['station_type']=stt.round(1).to_dict('index')
# new stations
nw=s[s.install_date>START]; M['new_n']=len(nw); M['new_net']=nw.net.sum(); 
M['launch_discount_cost']=float(sess[sess.offer_applied=='Launch Offer 25%'].discount_amount.sum()); M['fleet_discount_cost']=float(sess[sess.offer_applied=='Fleet Contract 12%'].discount_amount.sum()); M['night_discount_cost']=float(sess[sess.offer_applied=='Night Saver 20%'].discount_amount.sum())
M['city_abandon']=s.groupby('city').apply(lambda d:100*d.abandoned.sum()/d.attempts.sum()).round(1).to_dict(); M['city_rev']=s.groupby('city').revenue.sum().round(0).to_dict()
# profitable concentration
sp=s.sort_values('revenue',ascending=False); M['top10_rev_share']=100*sp.head(10).revenue.sum()/s.revenue.sum()
# hours: weekend mall ratio
M['n_stations']=len(s); M['n_chargers']=len(ch); M['n_customers_total']=int(rd("select count(*) n from customers").n[0])
# expansion
cand=rd("select * from candidate_sites"); 
json.dump(M,open(f"{ROOT}/data/summary/metrics.json",'w'),indent=1,default=float)
s[['station_id','station_name','city','station_type','chargers','util','net','abandon_rate','revenue','est_lost']].round(1).to_csv(f"{ROOT}/data/summary/_station_derived.csv",index=False)
print(json.dumps(M,indent=1,default=float)[:9000])
