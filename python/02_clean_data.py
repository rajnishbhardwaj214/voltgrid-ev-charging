#!/usr/bin/env python3
"""Cleans raw CSVs -> data/clean and builds data/ev_network.db (SQLite). Writes data/cleaning_log.json"""
import pandas as pd, numpy as np, sqlite3, json, os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); R=f"{ROOT}/data/raw"; C=f"{ROOT}/data/clean"; os.makedirs(C,exist_ok=True)
log={}
s=pd.read_csv(f"{R}/sessions_raw.csv"); log['sessions_rows_raw']=len(s)
d=s.duplicated('session_id').sum(); s=s.drop_duplicates('session_id'); log['duplicate_sessions_removed']=int(d)
bad=(~s.session_status.isin(['Completed','Interrupted','Abandoned'])).sum(); s['session_status']=s.session_status.str.strip().str.title(); log['status_labels_standardised']=int(bad)
# energy: recompute from billed energy charge (energy_charge = energy x tariff) where missing or implausible
need=s.energy_kwh.isna() & s.session_status.ne('Abandoned'); out=(s.energy_kwh>50)
log['energy_missing_imputed']=int(need.sum()); log['energy_outliers_corrected']=int(out.sum())
fix=need|out; s.loc[fix,'energy_kwh']=(s.loc[fix,'energy_charge']/s.loc[fix,'tariff_per_kwh']).round(2)
log['payment_method_missing_set_unknown']=int((s.payment_method.isna()&s.session_status.ne('Abandoned')).sum())
s.loc[s.session_status.ne('Abandoned')&s.payment_method.isna(),'payment_method']='Unknown'
log['guest_sessions_customer_id_set_GUEST']=int(s.customer_id.isna().sum()); s['customer_id']=s.customer_id.fillna('GUEST')
log['ratings_missing_left_as_null']=int(s.rating.isna().sum())
s['net_margin_before_fixed']=(s.revenue-s.electricity_cost).round(2)
s.to_csv(f"{C}/sessions.csv",index=False); log['sessions_rows_clean']=len(s)
st=pd.read_csv(f"{R}/stations_raw.csv")
cm={'gurgaon':'Gurugram','gurugram':'Gurugram','noida':'Noida','delhi':'Delhi','new delhi':'Delhi','ghaziabad':'Ghaziabad','faridabad':'Faridabad'}
log['city_labels_standardised']=int((~st.city.isin(['Delhi','Noida','Gurugram','Ghaziabad','Faridabad'])).sum()); st['city']=st.city.str.strip().str.lower().map(cm)
log['station_type_labels_standardised']=int((st.station_type=='mall').sum()); st['station_type']=st.station_type.replace({'mall':'Mall'})
st.to_csv(f"{C}/stations.csv",index=False)
for f in ['chargers','downtime_logs','customers','candidate_sites','dim_date']: pd.read_csv(f"{R}/{f}.csv").to_csv(f"{C}/{f}.csv",index=False)
db=f"{ROOT}/data/ev_network.db"
if os.path.exists(db): os.remove(db)
con=sqlite3.connect(db)
for t,f in [('stations','stations'),('chargers','chargers'),('sessions','sessions'),('downtime_logs','downtime_logs'),('customers','customers'),('candidate_sites','candidate_sites'),('dim_date','dim_date')]:
    pd.read_csv(f"{C}/{f}.csv").to_sql(t,con,index=False)
con.close(); json.dump(log,open(f"{ROOT}/data/cleaning_log.json",'w'),indent=1); print(json.dumps(log,indent=1))
