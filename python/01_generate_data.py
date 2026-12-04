#!/usr/bin/env python3
"""
VoltGrid NCR - synthetic EV charging data generator (fixed seed = 42).
Fictional company. All data is synthetic. Seeded business patterns are documented in docs/09_data_generation_notes.md.
Window: 2025-11-01 to 2026-10-31 (365 days).
"""
import numpy as np, pandas as pd, os, bisect, json

rng = np.random.default_rng(42)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'data', 'raw'); os.makedirs(OUT, exist_ok=True)
START = pd.Timestamp('2025-11-01'); N_DAYS = 365; NH = N_DAYS * 24
TARGET_ARRIVALS = 128000

S = [
("Delhi","Connaught Place","Metro/Public Parking","A"),("Delhi","Saket","Mall","A"),("Delhi","Nehru Place","Office Park","A"),
("Delhi","Dwarka","Metro/Public Parking","B"),("Delhi","Rohini","Mall","B"),("Delhi","Lajpat Nagar","Metro/Public Parking","B"),
("Delhi","Karol Bagh","Metro/Public Parking","B"),("Delhi","Janakpuri","Mall","B"),("Delhi","Pitampura","Residential Society","B"),
("Delhi","Vasant Kunj","Mall","A"),("Delhi","Mayur Vihar","Residential Society","B"),("Delhi","Okhla","Office Park","B"),
("Delhi","Rajouri Garden","Mall","B"),("Delhi","Hauz Khas","Metro/Public Parking","A"),("Delhi","Laxmi Nagar","Metro/Public Parking","C"),
("Delhi","Preet Vihar","Office Park","B"),("Delhi","Narela","Fuel Station","C"),("Delhi","Mundka","Fuel Station","C"),
("Delhi","Najafgarh","Fuel Station","C"),("Delhi","Burari","Residential Society","C"),("Delhi","Aerocity","Office Park","A"),
("Delhi","Kashmere Gate","Metro/Public Parking","B"),("Delhi","Sarita Vihar","Residential Society","B"),("Delhi","Vikaspuri","Residential Society","C"),
("Delhi","Shalimar Bagh","Mall","B"),("Delhi","Pragati Maidan","Metro/Public Parking","A"),("Delhi","Kalkaji","Residential Society","C"),
("Delhi","Singhu Border NH-44","Highway","B"),
("Noida","Sector 18","Mall","A"),("Noida","Sector 62","Office Park","A"),("Noida","Sector 137","Residential Society","B"),
("Noida","Sector 50","Residential Society","B"),("Noida","Gaur City","Residential Society","B"),("Noida","Sector 44","Office Park","B"),
("Noida","Sector 126","Office Park","B"),("Noida","Pari Chowk","Metro/Public Parking","B"),("Noida","Sector 76","Residential Society","C"),
("Noida","Sector 93","Residential Society","C"),("Noida","Yamuna Expressway","Highway","B"),("Noida","Sector 98 Expressway","Fuel Station","C"),
("Noida","Sector 16","Metro/Public Parking","A"),("Noida","Sector 132","Office Park","B"),
("Gurugram","Cyber Hub","Mall","A"),("Gurugram","Golf Course Road","Office Park","A"),("Gurugram","Sohna Road","Residential Society","B"),
("Gurugram","Udyog Vihar","Office Park","A"),("Gurugram","Sector 56","Office Park","B"),("Gurugram","DLF Phase 3","Mall","A"),
("Gurugram","MG Road","Metro/Public Parking","A"),("Gurugram","Sector 82","Residential Society","B"),("Gurugram","Manesar","Fuel Station","C"),
("Gurugram","Sector 14","Metro/Public Parking","B"),("Gurugram","Kherki Daula NH-48","Highway","A"),("Gurugram","Sushant Lok","Residential Society","B"),
("Gurugram","Sector 29","Mall","A"),("Gurugram","Dwarka Expressway","Residential Society","B"),("Gurugram","Sector 49","Mall","B"),
("Gurugram","IMT Manesar","Office Park","C"),("Gurugram","Pataudi Road","Fuel Station","C"),("Gurugram","Sector 109","Residential Society","B"),
("Ghaziabad","Indirapuram","Mall","B"),("Ghaziabad","Vaishali","Metro/Public Parking","B"),("Ghaziabad","Raj Nagar Extension","Residential Society","C"),
("Ghaziabad","Kaushambi","Metro/Public Parking","B"),("Ghaziabad","Crossings Republik","Residential Society","C"),("Ghaziabad","NH-9 Dasna","Highway","B"),
("Ghaziabad","Vasundhara","Residential Society","B"),("Ghaziabad","Sahibabad","Fuel Station","C"),("Ghaziabad","Mohan Nagar","Fuel Station","C"),
("Ghaziabad","Siddharth Vihar","Residential Society","C"),
("Faridabad","Sector 15","Mall","B"),("Faridabad","NIT","Metro/Public Parking","B"),("Faridabad","Sector 21C","Residential Society","C"),
("Faridabad","Greater Faridabad","Residential Society","C"),("Faridabad","Ballabgarh","Fuel Station","C"),("Faridabad","Sector 37","Office Park","C"),
("Faridabad","Surajkund Road","Highway","B"),("Faridabad","Neharpar","Residential Society","C"),("Faridabad","Old Faridabad","Metro/Public Parking","C"),
("Faridabad","Sector 86","Residential Society","C"),
]
assert len(S) == 80
HOT = {("Gurugram","Cyber Hub"):['DC30','AC'],("Noida","Sector 18"):['DC30','AC'],("Delhi","Saket"):['DC30','DC30'],
       ("Delhi","Aerocity"):['AC','AC','DC30'],("Gurugram","Golf Course Road"):['AC','AC','DC30'],("Gurugram","Kherki Daula NH-48"):['DC60','DC60','DC30'],
       ("Noida","Sector 62"):['AC','AC','DC30'],("Gurugram","Udyog Vihar"):['AC','AC','DC30']}
DEAD = {("Delhi","Mundka"),("Delhi","Narela"),("Delhi","Najafgarh"),("Ghaziabad","Sahibabad"),("Ghaziabad","Mohan Nagar"),
        ("Faridabad","Ballabgarh"),("Gurugram","Pataudi Road"),("Faridabad","Neharpar"),("Faridabad","Sector 86"),("Noida","Sector 98 Expressway")}
CENTRE = {"Delhi":(28.6139,77.2090),"Noida":(28.5355,77.3910),"Gurugram":(28.4595,77.0266),"Ghaziabad":(28.6692,77.4538),"Faridabad":(28.4089,77.3178)}
RENT = {"Mall":15000,"Office Park":8000,"Highway":12000,"Residential Society":3000,"Metro/Public Parking":8000,"Fuel Station":5000}
HOST = {"Mall":"Mall operator","Office Park":"Corporate park","Highway":"Dhaba/Highway plaza","Residential Society":"RWA/Society","Metro/Public Parking":"Municipal/Metro parking","Fuel Station":"Fuel retailer"}
TYPE_BASE = {"Mall":4.6,"Office Park":3.6,"Highway":4.2,"Residential Society":2.3,"Metro/Public Parking":3.6,"Fuel Station":2.9}
TIER = {"A":1.6,"B":1.0,"C":0.5}
CH_PROB = {"Mall":[.45,.45,.10],"Office Park":[.7,.3,0],"Highway":[0,.35,.65],"Residential Society":[.85,.15,0],"Metro/Public Parking":[.35,.55,.10],"Fuel Station":[0,.45,.55]}

rows = []
for i,(city,area,typ,tier) in enumerate(S):
    rows.append(dict(station_id=f"ST{i+1:03d}", station_name=f"VoltGrid {area}", city=city, area=area, station_type=typ, tier=tier))
st = pd.DataFrame(rows)
st['hot'] = [ (r.city,r.area) in HOT for r in st.itertuples()]
st['dead'] = [ (r.city,r.area) in DEAD for r in st.itertuples()]
cand_new = st.index[~st.hot & ~st.dead].to_numpy()
new_idx = set(rng.choice(cand_new, 12, replace=False).tolist())
inst = []
for i in range(80):
    if i in new_idx: inst.append(pd.Timestamp('2026-01-10') + pd.Timedelta(days=int(rng.integers(0,186))))
    else: inst.append(pd.Timestamp('2023-03-01') + pd.Timedelta(days=int(rng.integers(0,960))))
st['install_date'] = inst
st['is_new'] = st.install_date > START
st['monthly_host_rent'] = st.station_type.map(RENT)
st['host_type'] = st.station_type.map(HOST)
st['latitude'] = [CENTRE[c][0] + rng.normal(0,0.07) for c in st.city]
st['longitude'] = [CENTRE[c][1] + rng.normal(0,0.07) for c in st.city]

SPEC = {'AC':dict(label='AC Slow 7.4kW',kw=7.4,tariff=14,maint=800,conn='Type 2'),
        'DC30':dict(label='DC Fast 30kW',kw=30,tariff=18,maint=2500,conn='CCS2'),
        'DC60':dict(label='DC Fast 60kW',kw=60,tariff=21,maint=4500,conn='CCS2')}
ch_rows=[]; cn=0
for r in st.itertuples():
    key=(r.city,r.area)
    if key in HOT: types=HOT[key]
    else:
        n = int(rng.choice([3,4,5],p=[.3,.4,.3])) if r.tier=='A' else int(rng.choice([2,3,4],p=[.3,.5,.2])) if r.tier=='B' else int(rng.choice([2,3],p=[.6,.4]))
        types = list(rng.choice(['AC','DC30','DC60'], n, p=CH_PROB[r.station_type]))
    for t in types:
        cn+=1; sp=SPEC[t]
        tariff = sp['tariff'] + (1 if r.station_type=='Mall' else 3 if r.station_type=='Highway' else 0)
        ch_rows.append(dict(charger_id=f"CH{cn:04d}", station_id=r.station_id, charger_type=sp['label'], ctype=t, power_kw=sp['kw'],
                            connector_type=sp['conn'], tariff_per_kwh=tariff, install_date=r.install_date, monthly_maintenance_cost=sp['maint']))
ch = pd.DataFrame(ch_rows)
dc = ch[(ch.ctype!='AC')]
forced=[]
for key in [("Gurugram","Kherki Daula NH-48"),("Noida","Sector 62"),("Gurugram","Cyber Hub")]:
    sid = st[(st.city==key[0])&(st.area==key[1])].station_id.iloc[0]
    forced.append(dc[dc.station_id==sid].charger_id.iloc[0])
elig = dc[dc.station_id.isin(st[(st.tier.isin(['A','B']))&(~st.hot)&(~st.is_new)].station_id) & ~dc.charger_id.isin(forced)].charger_id.to_numpy()
lemons = set(forced) | set(rng.choice(elig, 7, replace=False).tolist())
ch['lemon'] = ch.charger_id.isin(lemons)
st_ch = {sid: ch.index[ch.station_id==sid].tolist() for sid in st.station_id}
op_off_station = {r.station_id: max(0,(r.install_date-START).total_seconds()/3600) for r in st.itertuples()}

FT = ['Connector/Cable damage','Communication (OCPP) loss','Payment gateway error','Power module failure','Grid/Power outage','Overheating','Software/Firmware']
P_NORM=[.20,.24,.10,.12,.14,.06,.14]; P_HOT=[.15,.17,.08,.12,.22,.20,.06]; P_LEM=[.10,.20,0,.35,0,.20,.15]
COST = {'Connector/Cable damage':(1000,4000),'Communication (OCPP) loss':(300,1500),'Payment gateway error':(300,1200),'Power module failure':(6000,20000),
        'Grid/Power outage':(0,0),'Overheating':(2000,8000),'Software/Firmware':(300,1500)}
day_w = np.ones(N_DAYS)
dmonth = (START + pd.to_timedelta(np.arange(N_DAYS), unit='D')).month.to_numpy()
day_w[np.isin(dmonth,[5,6,7])] = 1.6; day_w = day_w/day_w.sum()
station_grid = {}
for r in st.itertuples():
    rate = 4.0 if (r.city in ('Ghaziabad','Faridabad') or r.tier=='C') else 1.2
    ex = max(0.05,(NH-op_off_station[r.station_id])/NH)
    n = rng.poisson(rate*ex); ev=[]
    for _ in range(n):
        d = rng.choice(N_DAYS,p=day_w); s = d*24 + rng.random()*24
        if s < op_off_station[r.station_id]: continue
        ev.append((s, s+float(np.clip(rng.lognormal(1.0,0.7),0.5,24))))
    station_grid[r.station_id]=ev
dt_rows=[]; dt_s={}; dt_e={}
for ci,c in ch.iterrows():
    off = op_off_station[c.station_id]; ex=max(0.05,(NH-off)/NH)
    rate = 28 if c.lemon else {'AC':2.5,'DC30':5,'DC60':6}[c.ctype]
    n = rng.poisson(rate*ex); ev=[]
    for _ in range(n):
        d = rng.choice(N_DAYS,p=day_w); s = d*24 + rng.random()*24
        if s < off: continue
        m = (START+pd.Timedelta(hours=s)).month
        p = np.array(P_LEM if c.lemon else (P_HOT if m in (5,6) else P_NORM),float)
        if c.ctype=='AC':
            p[0]+=p[3]+p[5]; p[3]=0; p[5]=0
        p = p/p.sum()
        ft = FT[rng.choice(7,p=p)]
        dur = float(np.clip(rng.lognormal(2.5,0.7) if c.lemon else rng.lognormal(1.45,0.8),0.5,96))
        ev.append((s,s+dur,ft))
    for (s,e) in station_grid[c.station_id]: ev.append((s,e,'Grid/Power outage'))
    ev.sort(); merged=[]; prev_end=-1
    for s,e,ft in ev:
        if s<prev_end: s=prev_end
        if e>NH: e=NH
        if s>=e: continue
        merged.append((s,e,ft)); prev_end=e
    dt_s[c.charger_id]=[m_[0] for m_ in merged]; dt_e[c.charger_id]=[m_[1] for m_ in merged]
    for s,e,ft in merged:
        lo,hi = COST[ft]; cost = round(float(rng.uniform(lo,hi)),-2) if hi>0 else 0
        rep = rng.choice(['Auto-alert (OCPP)','Customer complaint','Field audit'],p=[.7,.2,.1])
        dt_rows.append(dict(charger_id=c.charger_id, station_id=c.station_id, fault_type=ft,
            start_time=START+pd.Timedelta(hours=s), end_time=START+pd.Timedelta(hours=e), duration_hours=round(e-s,2),
            repair_cost=cost, reported_by=rep, sla_hours=24 if c.ctype=='AC' else 12))
dt = pd.DataFrame(dt_rows).sort_values('start_time').reset_index(drop=True)
dt.insert(0,'downtime_id',[f"DT{i+1:05d}" for i in range(len(dt))])

hrs=np.arange(24)
def bump(mu,sd,amp):
    d=np.minimum(np.abs(hrs-mu),24-np.abs(hrs-mu)); return amp*np.exp(-0.5*(d/sd)**2)
def nm(v): return v/v.sum()
PROF={
 'Mall':{'wd':nm(.12+bump(19,2,1)+bump(13,2,.4)+bump(2,2,.05)),'we':nm(.18+bump(13,2.5,.8)+bump(19.5,2.5,1.3)+bump(2,2,.05))},
 'Office Park':{'wd':nm(.08+bump(9.5,1.3,1.2)+bump(17.5,1.5,.8)+bump(13,1.5,.3)),'we':nm(.2+bump(12,4,.5))},
 'Highway':{'wd':nm(.3+bump(11,3,.6)+bump(17,2.5,.7)+bump(21,2,.3)+bump(2,2.5,.3)),'we':nm(.4+bump(10,3,.8)+bump(17,3,1)+bump(2,2.5,.3))},
 'Residential Society':{'wd':nm(.2+bump(22,2.5,1.2)+bump(6,2,.6)+bump(1,2,.5)),'we':nm(.25+bump(21,3,1.1)+bump(7,2,.6)+bump(1,2,.5))},
 'Metro/Public Parking':{'wd':nm(.2+bump(9,1.5,1)+bump(18.5,2,1.1)+bump(14,3,.3)+bump(2,2.5,.35)),'we':nm(.3+bump(13,4,.6)+bump(19,3,.6)+bump(2,2.5,.35))},
 'Fuel Station':{'wd':nm(.25+bump(8,2,.5)+bump(13,3,.6)+bump(20,3,.6)+bump(2,2.5,.4)),'we':nm(.25+bump(8,2,.5)+bump(13,3,.6)+bump(20,3,.6)+bump(2,2.5,.4))},
}
DOWF={'Mall':[.8,.8,.85,.9,1.2,1.6,1.65],'Office Park':[1.2,1.25,1.25,1.2,1.0,.3,.2],'Highway':[.85,.8,.8,.9,1.3,1.35,1.4],
      'Residential Society':[.95,.95,.95,1,1.05,1.1,1.1],'Metro/Public Parking':[1.1,1.1,1.1,1.1,1.05,.7,.6],'Fuel Station':[1,1,1,1,1.05,1,.95]}
DOWF={k:np.array(v)/np.mean(v) for k,v in DOWF.items()}
SEAS={1:.96,2:1.0,3:1.0,4:1.0,5:.94,6:.90,7:.95,8:.97,9:1.0,10:1.08,11:1.08,12:1.04}
H = START + pd.to_timedelta(np.arange(NH),unit='h')
hod=H.hour.to_numpy(); dow=H.dayofweek.to_numpy(); mon=H.month.to_numpy()
growth = 1.035**(np.arange(NH)/(24*30.4)); season=np.array([SEAS[m] for m in mon])
night_offer_on = np.asarray(H >= pd.Timestamp('2026-03-01'))
lam = np.zeros((80,NH))
for i,r in enumerate(st.itertuples()):
    mult = 0.22 if r.dead else TIER[r.tier]
    if r.hot: mult*=1.5
    prof = np.where(dow>=5, PROF[r.station_type]['we'][hod], PROF[r.station_type]['wd'][hod])
    v = TYPE_BASE[r.station_type]*mult*DOWF[r.station_type][dow]*prof*growth*season
    if r.is_new:
        t=(np.arange(NH)-op_off_station[r.station_id])/24.0
        v = v*np.where(t<0,0,0.4+0.6*np.minimum(t/90,1))
    if r.city in ('Delhi','Noida'):
        f=np.ones(NH); f[night_offer_on & np.isin(hod,[23,0,1,2,3,4,5])]=1.35; f[night_offer_on & np.isin(hod,[18,19,20,21])]=0.95
        v=v*f
    lam[i]=v
lam *= TARGET_ARRIVALS/lam.sum()
N = rng.poisson(lam)

FLEET_BASE={'Highway':.30,'Fuel Station':.45,'Metro/Public Parking':.35,'Mall':.08,'Office Park':.10,'Residential Society':.05}
COMM_BASE={'Metro/Public Parking':.10,'Fuel Station':.08}
DC_PREF={'Highway':.85,'Fuel Station':.9,'Mall':.55,'Metro/Public Parking':.55,'Office Park':.15,'Residential Society':.10}
DWELL={'Residential Society':3,'Office Park':3.5,'Mall':2.5,'Metro/Public Parking':3.5,'Highway':1.5,'Fuel Station':1.5}
def energy_for(ctype,cust,stype):
    if cust=='Commercial 2W/3W Fleet': m={'AC':6,'DC30':8,'DC60':10}[ctype]; lo,hi=2,14
    elif cust=='Cab Fleet': m={'AC':14,'DC30':22,'DC60':26}[ctype]; lo,hi=5,45
    else: m={'AC':13,'DC30':20,'DC60':32 if stype=='Highway' else 28}[ctype]; lo,hi=3,48
    return float(np.clip(rng.gamma(4,m/4),lo,hi))
MEAN_E={'AC':13,'DC30':20,'DC60':28}
ch_info = ch.to_dict('records')
sess=[]
for si,r in enumerate(st.itertuples()):
    cidx = st_ch[r.station_id]
    hs = np.nonzero(N[si])[0]; counts = N[si][hs]
    times = np.sort(np.repeat(hs,counts) + rng.random(counts.sum()))
    busy = {c:0.0 for c in cidx}
    for t in times:
        h=int(t); hd=h%24
        pf = FLEET_BASE[r.station_type]*(2.2 if (hd>=23 or hd<=5) else 1.0)
        pc = COMM_BASE.get(r.station_type,.03)
        u=rng.random()
        cust = 'Cab Fleet' if u<pf else ('Commercial 2W/3W Fleet' if u<pf+pc else 'Private EV Owner')
        up=[]
        for c in cidx:
            cid=ch_info[c]['charger_id']; s_=dt_s[cid]; e_=dt_e[cid]
            k=bisect.bisect_right(s_,t)-1
            if not (k>=0 and t<e_[k]): up.append(c)
        base_row=dict(station_id=r.station_id, request_h=t, customer_type=cust)
        if not up:
            c0=ch_info[cidx[0]]; e0=energy_for(c0['ctype'],cust,r.station_type)
            sess.append({**base_row,'charger_id':c0['charger_id'],'status':'Abandoned','reason':'Charger unavailable','wait':0.0,'plug_h':None,'dur':None,'chg_min':None,'idle_min':None,'energy':0.0,'tariff':c0['tariff_per_kwh'],'ctype':c0['ctype'],'lost':round(e0*c0['tariff_per_kwh'],2)})
            continue
        want_dc = rng.random() < (0.92 if cust=='Cab Fleet' else 0.3 if cust.startswith('Commercial') else DC_PREF[r.station_type])
        pool=[c for c in up if (ch_info[c]['ctype']!='AC')==want_dc] or up
        c=min(pool,key=lambda x:max(busy[x],t)); ci=ch_info[c]
        free=max(busy[c],t); wait_min=(free-t)*60
        patience = rng.lognormal(np.log(9 if cust!='Private EV Owner' else 14),0.6)
        e_need=energy_for(ci['ctype'],cust,r.station_type)
        if wait_min>patience:
            sess.append({**base_row,'charger_id':ci['charger_id'],'status':'Abandoned','reason':'Long wait','wait':round(wait_min,1),'plug_h':None,'dur':None,'chg_min':None,'idle_min':None,'energy':0.0,'tariff':ci['tariff_per_kwh'],'ctype':ci['ctype'],'lost':round(MEAN_E[ci['ctype']]*ci['tariff_per_kwh'],2)})
            continue
        if ci['ctype']=='AC': eff=rng.uniform(3.3,7.2)
        elif ci['ctype']=='DC30': eff=rng.uniform(20,26)
        else: eff=rng.uniform(30,48)
        chg_min=e_need/eff*60
        if ci['ctype']=='AC':
            dw = 7 if (r.station_type=='Residential Society' and (hd>=20 or hd<=3)) else DWELL[r.station_type]
            dur=max(chg_min, rng.lognormal(np.log(dw*60),0.35))
        else:
            idle = rng.lognormal(np.log(40),0.5) if rng.random()<0.08 else rng.exponential(6)
            dur=chg_min+idle
        plug=free; end=plug+dur/60
        cid=ci['charger_id']; s_=dt_s[cid]
        k=bisect.bisect_right(s_,plug); nxt = s_[k] if k<len(s_) else 1e9
        status='Completed'; reason=None; energy=e_need
        if end>nxt:
            avail_min=(nxt-plug)*60
            if avail_min>=chg_min: dur=avail_min; end=nxt
            else:
                status='Interrupted'; reason='Charger fault'; energy=e_need*max(0.02,avail_min/chg_min); dur=avail_min; chg_min=avail_min; end=nxt
        elif rng.random()<0.012:
            status='Interrupted'; reason='Vehicle/BMS cut-off'; fr=rng.uniform(.2,.8); energy=e_need*fr; chg_min=chg_min*fr; dur=chg_min+2; end=plug+dur/60
        busy[c]=end
        sess.append({**base_row,'charger_id':cid,'status':status,'reason':reason,'wait':round(wait_min,1),'plug_h':plug,'dur':round(dur,1),
                     'chg_min':round(chg_min,1),'idle_min':round(max(0,dur-chg_min),1),'energy':round(energy,2),'tariff':ci['tariff_per_kwh'],'ctype':ci['ctype'],'lost':None})
sd = pd.DataFrame(sess).sort_values('request_h').reset_index(drop=True)
print("attempts:",len(sd), sd.status.value_counts().to_dict())

sd['request_time']=START+pd.to_timedelta(sd.request_h,unit='h')
sd['plug_in_time']=START+pd.to_timedelta(sd.plug_h.astype(float),unit='h')
sd['plug_out_time']=sd.plug_in_time+pd.to_timedelta(sd.dur.astype(float),unit='m')
sd['hour']=sd.request_time.dt.hour
sd=sd.merge(st[['station_id','city','is_new','install_date']],on='station_id',how='left')
sd['energy_charge']=(sd.energy*sd.tariff).round(2)
fleet=((sd.customer_type=='Cab Fleet')&(sd.ctype!='AC')).to_numpy()
disc=np.where(fleet,.12,0.0); offer=np.where(fleet,'Fleet Contract 12%','No offer').astype(object)
night=((sd.request_time>=pd.Timestamp('2026-03-01'))&sd.city.isin(['Delhi','Noida'])&sd.hour.isin([23,0,1,2,3,4,5])&(sd.customer_type!='Cab Fleet')).to_numpy()
disc=np.where(night,.20,disc); offer=np.where(night,'Night Saver 20%',offer)
launch=(sd.is_new&((sd.request_time-sd.install_date).dt.days<60)).to_numpy()
disc=np.where(launch,.25,disc); offer=np.where(launch,'Launch Offer 25%',offer)
sd['discount_amount']=(sd.energy_charge*disc).round(2); sd['offer_applied']=offer
idle_fee=np.where((sd.ctype!='AC')&(sd.status!='Abandoned'),np.maximum(0,sd.idle_min.fillna(0)-10)*np.where(sd.customer_type=='Cab Fleet',1.5,2.0),0)
sd['idle_fee']=np.round(idle_fee,2)
sd['revenue']=np.where(sd.status=='Abandoned',0.0,(sd.energy_charge-sd.discount_amount+sd.idle_fee).round(2))
costk=sd.ctype.map({'AC':7.0,'DC30':8.5,'DC60':9.5})*rng.normal(1,0.03,len(sd))
tod=np.where(sd.hour.isin([23,0,1,2,3,4,5]),.85,np.where(sd.hour.isin([18,19,20,21]),1.15,1.0))
sd['electricity_cost']=(sd.energy*costk*tod).round(2)
pay=[]
for ct in sd.customer_type:
    if ct=='Private EV Owner': pay.append(rng.choice(['UPI','Card','App Wallet','RFID Card'],p=[.55,.15,.25,.05]))
    elif ct=='Cab Fleet': pay.append(rng.choice(['Fleet Account','RFID Card','UPI'],p=[.8,.15,.05]))
    else: pay.append(rng.choice(['UPI','App Wallet','Fleet Account'],p=[.5,.3,.2]))
sd['payment_method']=pay
sd.loc[sd.status=='Abandoned','payment_method']=None
r_=4.5-0.03*np.maximum(0,sd.wait-8)+rng.normal(0,.6,len(sd))
r_=np.where(sd.status=='Interrupted',2.0+rng.normal(0,.7,len(sd)),r_)
r_=np.clip(np.round(r_),1,5).astype(float)
pmiss=np.where(sd.status=='Completed',.62,np.where(sd.status=='Interrupted',.35,1.0))
r_[rng.random(len(sd))<pmiss]=np.nan; sd['rating']=r_
pools={'Private EV Owner':[f"C{i:04d}" for i in range(1,4201)],'Cab Fleet':[f"F{i:04d}" for i in range(1,451)],'Commercial 2W/3W Fleet':[f"D{i:04d}" for i in range(1,701)]}
expo={'Private EV Owner':.55,'Cab Fleet':.35,'Commercial 2W/3W Fleet':.4}
cid_=np.empty(len(sd),dtype=object)
for k,pl in pools.items():
    w=1/np.arange(1,len(pl)+1)**expo[k]; w/=w.sum(); m=(sd.customer_type==k).to_numpy()
    cid_[m]=rng.choice(pl,m.sum(),p=w)
sd['customer_id']=cid_
guest=((sd.customer_type=='Private EV Owner')&(rng.random(len(sd))<.05)).to_numpy(); sd.loc[guest,'customer_id']=None
sd['session_id']=[f"S{i+1:06d}" for i in range(len(sd))]
sess_out=sd[['session_id','customer_id','charger_id','station_id','request_time','plug_in_time','plug_out_time','wait','dur','chg_min','idle_min','energy','status','reason','customer_type','tariff','energy_charge','discount_amount','offer_applied','idle_fee','revenue','electricity_cost','payment_method','rating','lost']].copy()
sess_out.columns=['session_id','customer_id','charger_id','station_id','request_time','plug_in_time','plug_out_time','wait_time_min','duration_min','charging_min','idle_min','energy_kwh','session_status','non_completion_reason','customer_type','tariff_per_kwh','energy_charge','discount_amount','offer_applied','idle_fee','revenue','electricity_cost','payment_method','rating','estimated_lost_revenue']
cu=sess_out.dropna(subset=['customer_id']).groupby('customer_id').agg(customer_type=('customer_type','first'),first_seen=('request_time','min')).reset_index()
prim=sess_out.dropna(subset=['customer_id']).merge(st[['station_id','city']],on='station_id').groupby('customer_id').city.agg(lambda x:x.value_counts().index[0]).rename('primary_city')
cu=cu.merge(prim,on='customer_id')
VEH={'Private EV Owner':(['Hatchback EV','Compact SUV EV','Sedan EV','Premium EV'],[.45,.35,.15,.05]),'Cab Fleet':(['Cab EV (Sedan)'],[1]),'Commercial 2W/3W Fleet':(['E-Rickshaw','3W Cargo EV','2W Delivery EV'],[.35,.3,.35])}
cu['vehicle_type']=[rng.choice(VEH[t][0],p=VEH[t][1]) for t in cu.customer_type]
cu['signup_date']=(cu.first_seen-pd.to_timedelta(rng.integers(0,120,len(cu)),unit='D')).dt.date
cu=cu[['customer_id','customer_type','vehicle_type','primary_city','signup_date']]

CAND=[("Delhi","Greater Kailash II","Mall","Saket"),("Delhi","Vasant Vihar","Mall","Vasant Kunj"),("Delhi","RK Puram","Metro/Public Parking","Hauz Khas"),
("Delhi","Punjabi Bagh","Mall","Rajouri Garden"),("Delhi","Mahipalpur NH-48","Highway","Aerocity"),("Delhi","Dwarka Sector 10","Metro/Public Parking","Dwarka"),
("Delhi","Model Town","Residential Society","Pitampura"),("Delhi","Sarojini Nagar","Metro/Public Parking","Hauz Khas"),
("Noida","Sector 63","Office Park","Sector 62"),("Noida","Atta Market Sector 27","Mall","Sector 18"),("Noida","Sector 125","Office Park","Sector 126"),
("Noida","Alpha Greater Noida","Residential Society","Pari Chowk"),("Noida","Sector 143","Residential Society","Sector 137"),("Noida","Sector 1","Metro/Public Parking","Sector 16"),
("Gurugram","Udyog Vihar Phase 5","Office Park","Udyog Vihar"),("Gurugram","Golf Course Extension","Office Park","Golf Course Road"),("Gurugram","Sector 65","Mall","Sector 49"),
("Gurugram","Sector 15","Metro/Public Parking","Sector 14"),("Gurugram","Hero Honda Chowk NH-48","Highway","Kherki Daula NH-48"),("Gurugram","Sector 83","Residential Society","Sector 82"),
("Gurugram","Cyber City Phase 2","Office Park","Cyber Hub"),("Ghaziabad","Shipra Mall Indirapuram","Mall","Indirapuram"),("Ghaziabad","Hapur Bypass","Highway","NH-9 Dasna"),
("Ghaziabad","Vaishali Sector 4","Metro/Public Parking","Vaishali"),("Ghaziabad","Raj Nagar Ext Sector 3","Residential Society","Raj Nagar Extension"),
("Faridabad","Sector 16","Metro/Public Parking","NIT"),("Faridabad","Surajkund Road East","Highway","Surajkund Road"),("Faridabad","Sector 29","Office Park","Sector 37"),
("Delhi","Narela Sector A-10","Fuel Station","Narela"),("Delhi","Mundka Industrial","Fuel Station","Mundka"),("Noida","Sector 98 Service Road","Fuel Station","Sector 98 Expressway")]
cr=[]
for j,(city,area,typ,near) in enumerate(CAND):
    ns=st[(st.city==city)&(st.area==near)].iloc[0]
    mu=18 if ns.dead else {'A':78,'B':55,'C':30}[ns.tier]
    cr.append(dict(site_id=f"CS{j+1:02d}",city=city,area=area,site_type=typ,nearest_station_id=ns.station_id,
        nearest_station_distance_km=round(float(rng.uniform(0.8,3.5)),1),
        ev_density_index=int(np.clip(rng.normal(mu,8),5,100)),traffic_index=int(np.clip(rng.normal(75 if typ=='Highway' else 62,12),20,98)),
        competitor_chargers_2km=int(rng.poisson(0.5 if ns.dead else {'A':5,'B':3,'C':1}[ns.tier])),
        grid_ready=('Y' if rng.random()<(.8 if ns.tier!='C' else .5) else 'N'),
        est_monthly_rent=int(RENT[typ]*rng.uniform(.85,1.25))))
cand=pd.DataFrame(cr)
dd=pd.DataFrame({'date':pd.date_range(START,periods=N_DAYS)})
dd['year']=dd.date.dt.year; dd['month_num']=dd.date.dt.month; dd['month_name']=dd.date.dt.strftime('%b'); dd['year_month']=dd.date.dt.strftime('%Y-%m')
dd['quarter']='Q'+dd.date.dt.quarter.astype(str); dd['day_of_week']=dd.date.dt.day_name(); dd['dow_num']=dd.date.dt.dayofweek; dd['is_weekend']=dd.dow_num>=5

# ---------------- raw data issues (for the cleaning exercise) ----------------
n=len(sess_out)
dup=sess_out.sample(int(n*.0035),random_state=1)
raw=pd.concat([sess_out,dup]).sort_values('session_id',kind='stable').reset_index(drop=True)
m=raw.session_status.eq('Completed')
ix=raw.index[m & (rng.random(len(raw))<.008)]; raw.loc[ix,'energy_kwh']=np.nan
okx=raw.index[m & raw.energy_kwh.notna()].to_numpy(); ox=rng.choice(okx,12,replace=False); raw.loc[ox,'energy_kwh']=(raw.loc[ox,'energy_kwh']*10).round(2)
ix=raw.index[raw.payment_method.notna() & (rng.random(len(raw))<.015)]; raw.loc[ix,'payment_method']=np.nan
ix=raw.index[rng.random(len(raw))<.006]; raw.loc[ix,'session_status']=[ (s.lower() if rng.random()<.5 else s+' ') for s in raw.loc[ix,'session_status']]
st_raw=st[['station_id','station_name','city','area','station_type','install_date','monthly_host_rent','host_type','latitude','longitude']].copy()
for cty,var in {'Gurugram':['Gurgaon','Gurugram '],'Noida':['NOIDA','Noida '],'Delhi':['New Delhi','delhi']}.items():
    ids=st_raw.index[st_raw.city==cty]; pick=rng.choice(ids,2,replace=False)
    for p_,v in zip(pick,var): st_raw.loc[p_,'city']=v
st_raw.loc[st_raw.index[st_raw.station_type=='Mall'][:2],'station_type']='mall'
st_raw['latitude']=st_raw.latitude.round(5); st_raw['longitude']=st_raw.longitude.round(5)
for c_ in ['request_time','plug_in_time','plug_out_time']: raw[c_]=pd.to_datetime(raw[c_]).dt.strftime('%Y-%m-%d %H:%M:%S')
ch_out=ch[['charger_id','station_id','charger_type','power_kw','connector_type','tariff_per_kwh','install_date','monthly_maintenance_cost']]
dt['start_time']=dt.start_time.dt.strftime('%Y-%m-%d %H:%M:%S'); dt['end_time']=dt.end_time.dt.strftime('%Y-%m-%d %H:%M:%S')
raw.to_csv(f"{OUT}/sessions_raw.csv",index=False); st_raw.to_csv(f"{OUT}/stations_raw.csv",index=False)
ch_out.to_csv(f"{OUT}/chargers.csv",index=False); dt.to_csv(f"{OUT}/downtime_logs.csv",index=False)
cu.to_csv(f"{OUT}/customers.csv",index=False); cand.to_csv(f"{OUT}/candidate_sites.csv",index=False); dd.to_csv(f"{OUT}/dim_date.csv",index=False)
key=dict(hot=[f"{k[1]} ({k[0]})" for k in HOT], dead=sorted([f"{k[1]} ({k[0]})" for k in DEAD]), lemons=sorted(lemons), new_stations=st[st.is_new].station_name.tolist(), lemon_station_map={c: ch.loc[ch.charger_id==c,'station_id'].iloc[0] for c in sorted(lemons)})
json.dump(key,open(os.path.join(ROOT,'data','answer_key_facts.json'),'w'),indent=1)
print("stations",len(st),"chargers",len(ch),"downtime",len(dt),"customers",len(cu),"session rows (raw)",len(raw))
