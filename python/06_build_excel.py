#!/usr/bin/env python3
"""Builds excel/EV_Charging_Analysis.xlsx. Inputs (blue) are aggregates from SQL/pandas; every KPI, flag, score and rank is a live formula."""
import pandas as pd, numpy as np, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule, FormulaRule, DataBarRule
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.utils import get_column_letter as L
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=f"{ROOT}/data"
F='Arial'; NAVY='1F3A5F'
hfont=Font(name=F,bold=True,color='FFFFFF',size=10); hfill=PatternFill('solid',fgColor=NAVY)
inp=Font(name=F,color='0000FF',size=10); frm=Font(name=F,color='000000',size=10); bold=Font(name=F,bold=True,size=10)
yel=PatternFill('solid',fgColor='FFF2CC'); thin=Side(style='thin',color='D0D0D0')
def hdr(ws,row,cols,start=1):
    for i,c in enumerate(cols):
        x=ws.cell(row=row,column=start+i,value=c); x.font=hfont; x.fill=hfill; x.alignment=Alignment(wrap_text=True,vertical='center',horizontal='center')
    ws.row_dimensions[row].height=32
def widths(ws,w):
    for i,x in enumerate(w,1): ws.column_dimensions[L(i)].width=x
wb=Workbook()
# ---------------- README ----------------
ws=wb.active; ws.title='README'
lines=[("VoltGrid NCR - EV Charging Network Analysis (Excel workbook)",True),
("Fictional company, synthetic data, 1 Nov 2025 to 31 Oct 2026. Built as a Business Analyst portfolio project.",False),("",False),
("HOW THIS WORKBOOK IS BUILT",True),
("Blue text = input values aggregated from the 127,676-row sessions table (see sql/ and python/). Black text = live formulas.",False),
("Yellow fill = assumptions you can change (Assumptions sheet). Change them and every flag, score and rank recalculates.",False),
("The full session-level data (CSV) is too large for a clean workbook. Use data/clean/sessions.csv for the Pivot Table and Power Query practice tasks in docs/excel_guide.md.",False),("",False),
("SHEETS",True),
("KPI_Summary - headline KPIs, all formulas over Station_Summary and Charger_Summary",False),
("Station_Summary - 80 stations: utilization, profit, abandonment, status flag (nested IF), conditional formatting",False),
("Charger_Summary - 225 chargers: uptime, chronic-fault flag, downtime rank",False),
("Type_City_Analysis - SUMIFS / COUNTIFS roll-ups by station type and by city",False),
("Monthly_Trend - revenue, margin, abandonment, MoM growth, running total, chart",False),
("Hourly_Heatmap - attempts by weekday and hour with colour scale, peak-hour lookup",False),
("Expansion_Model - weighted scoring of 31 candidate sites, rank, payback screen, Phase 1 / Phase 2 split",False),
("Assumptions - thresholds, score weights, capex by site type (illustrative)",False),
("Cleaning_Log - what was fixed in the raw data and how many rows were affected",False),("",False),
("LIMITS",True),
("All numbers are synthetic and illustrative. Costs, capex and tariffs are assumptions, not market facts. Lost revenue from abandoned sessions is an estimate (average kWh x tariff).",False)]
for i,(t,b) in enumerate(lines,1):
    c=ws.cell(row=i,column=1,value=t); c.font=Font(name=F,bold=b,size=13 if i==1 else 10); c.alignment=Alignment(wrap_text=True,vertical='top')
ws.column_dimensions['A'].width=130
# ---------------- Assumptions ----------------
wa=wb.create_sheet('Assumptions'); wa['A1']='Assumptions (yellow cells can be edited)'; wa['A1'].font=Font(name=F,bold=True,size=12)
hdr(wa,3,['Parameter','Value','Note'])
AS=[("Underused: utilization below",0.05,'0.0%',"Bottom-quintile cutoff observed in the data"),
("Congested: abandonment above",0.25,'0.0%',"Share of attempts that leave without charging"),
("Chronic fault: downtime share of operating hours at or above",0.04,'0.0%',"Charger flagged for replacement review"),
("Watch: downtime share at or above",0.02,'0.0%',"Charger flagged for monitoring"),
("Score weight: demand pressure",0.35,'0%',"Nearest-station utilization and abandonment"),
("Score weight: EV density",0.20,'0%',"Index 0-100 (synthetic)"),
("Score weight: traffic",0.15,'0%',"Index 0-100 (synthetic)"),
("Score weight: competition gap",0.10,'0%',"Fewer competitor chargers within 2 km is better"),
("Score weight: grid ready",0.10,'0%',"Y = ready, N = needs upgrade"),
("Score weight: rent affordability",0.10,'0%',"Lower rent is better"),
("Weights total (must be 100%)",'=SUM(B8:B13)','0%',"Check cell"),
("Allocation: top rank cutoff 1",5,'0',"Ranks 1 to this value get tier-1 chargers"),
("Allocation: chargers at tier 1",4,'0',""),
("Allocation: rank cutoff 2",11,'0',""),
("Allocation: chargers at tier 2",3,'0',""),
("Allocation: rank cutoff 3",17,'0',""),
("Allocation: chargers at tier 3",2,'0',"4x5 + 3x6 + 2x6 = 50 chargers"),
("Haircut on nearby-station contribution",0.70,'0%',"Allows for cannibalisation and ramp-up at a new site"),
("Payback threshold (months)",72,'0',"Sites above this are held for Phase 2")]
for i,(p,v,fmt,n) in enumerate(AS,4):
    wa.cell(row=i,column=1,value=p).font=frm; c=wa.cell(row=i,column=2,value=v); c.number_format=fmt; wa.cell(row=i,column=3,value=n).font=frm
    if isinstance(v,str): c.font=frm
    else: c.font=inp; c.fill=yel
hdr(wa,25,['Site type','Blended capex per charger (INR)','Recommended charger mix'])
CAPX=[("Highway",1000000,"Mostly DC 60kW, one DC 30kW"),("Mall",600000,"DC 30kW with one AC"),("Metro/Public Parking",600000,"DC 30kW with AC"),("Office Park",300000,"AC 7.4kW plus one DC 30kW for visitors"),("Residential Society",150000,"AC 7.4kW with idle-fee rules"),("Fuel Station",800000,"DC 30kW")]
for i,(t,cx,mix) in enumerate(CAPX,26):
    wa.cell(row=i,column=1,value=t).font=frm; c=wa.cell(row=i,column=2,value=cx); c.font=inp; c.fill=yel; c.number_format='#,##0'; wa.cell(row=i,column=3,value=mix).font=frm
wa['A33']="Capex values are illustrative blended assumptions for a portfolio exercise, not quotes."; wa['A33'].font=Font(name=F,italic=True,size=9)
widths(wa,[58,24,60])
# ---------------- Station_Summary ----------------
ss=pd.read_csv(f"{D}/summary/station_summary.csv"); ws=wb.create_sheet('Station_Summary')
cols=['Station ID','Station','City','Type','Install date','Chargers','Operating months','Host rent / month','Maintenance / month (all chargers)','Attempts','Billed sessions','Abandoned','Energy (kWh)','Revenue','Electricity cost','Charging hours','Charger operating hours','Down hours','Est. lost revenue (abandoned)',
'Available hours','Utilization %','Gross margin','Fixed cost','Net profit','Net margin %','Abandonment %','Revenue / charger / month','Status']
hdr(ws,1,cols); N=len(ss); last=N+1
for i,r in enumerate(ss.itertuples(index=False),2):
    vals=[r.station_id,r.station_name,r.city,r.station_type,pd.to_datetime(r.install_date).to_pydatetime(),r.chargers,r.operating_months,r.monthly_host_rent,r.monthly_maintenance_total,r.attempts,r.billed_sessions,r.abandoned,r.energy_kwh,r.revenue,r.electricity_cost,r.charging_hours,r.charger_operating_hours,r.down_hours,r.est_lost_revenue]
    for j,v in enumerate(vals,1):
        c=ws.cell(row=i,column=j,value=v); c.font=inp
        if j==5: c.number_format='dd-mmm-yy'
        elif j in (7,): c.number_format='0.0'
        elif j>=8: c.number_format='#,##0'
    f=[f"=Q{i}-R{i}",f"=IF(T{i}=0,0,P{i}/T{i})",f"=N{i}-O{i}",f"=(H{i}+I{i})*G{i}",f"=V{i}-W{i}",f"=IF(N{i}=0,0,X{i}/N{i})",f"=IF(J{i}=0,0,L{i}/J{i})",f"=IF(F{i}*G{i}=0,0,N{i}/(F{i}*G{i}))",
       f'=IF(Z{i}>Assumptions!$B$5,"Congested",IF(U{i}<Assumptions!$B$4,"Underused",IF(X{i}<0,"Loss-making","Healthy")))']
    fm=['#,##0','0.0%','#,##0','#,##0','#,##0;[Red](#,##0)','0.0%;[Red]-0.0%','0.0%','#,##0','@']
    for j,(fx,nf) in enumerate(zip(f,fm),20):
        c=ws.cell(row=i,column=j,value=fx); c.font=frm; c.number_format=nf
ws.freeze_panes='C2'; ws.auto_filter.ref=f"A1:{L(len(cols))}{last}"
widths(ws,[10,28,11,20,11,9,10,11,14,10,10,10,11,13,13,11,13,10,15,11,11,13,13,13,10,11,14,14])
ws.conditional_formatting.add(f"U2:U{last}",ColorScaleRule(start_type='min',start_color='F8CBAD',mid_type='percentile',mid_value=50,mid_color='FFFFFF',end_type='max',end_color='9FD5B6'))
ws.conditional_formatting.add(f"Z2:Z{last}",DataBarRule(start_type='num',start_value=0,end_type='num',end_value=0.5,color='EF9F27'))
for txt,col in [("Congested",'FCE4D6'),("Underused",'FFF2CC'),("Loss-making",'F8CBAD'),("Healthy",'E2F0D9')]:
    ws.conditional_formatting.add(f"AB2:AB{last}",FormulaRule(formula=[f'$AB2="{txt}"'],fill=PatternFill('solid',bgColor=col,fgColor=col)))
SR=f"Station_Summary!$%s$2:$%s${last}"
# ---------------- Charger_Summary ----------------
cs=pd.read_csv(f"{D}/summary/charger_summary.csv"); wc=wb.create_sheet('Charger_Summary')
ccols=['Charger ID','Station ID','Station','City','Type','Charger type','Install date','Operating hours','Down hours','Fault events','SLA breaches','Billed sessions','Charging hours','Energy (kWh)','Revenue','Electricity cost','Maintenance / month','Uptime %','Downtime %','Flag','Downtime rank']
hdr(wc,1,ccols); CN=len(cs); clast=CN+1
for i,r in enumerate(cs.itertuples(index=False),2):
    vals=[r.charger_id,r.station_id,r.station_name,r.city,r.station_type,r.charger_type,pd.to_datetime(r.install_date).to_pydatetime(),r.op_hours,r.down_hours,r.fault_events,r.sla_breaches,r.sessions,r.charging_hours,r.energy_kwh,r.revenue,r.electricity_cost,r.monthly_maintenance_cost]
    for j,v in enumerate(vals,1):
        c=wc.cell(row=i,column=j,value=v); c.font=inp
        if j==7: c.number_format='dd-mmm-yy'
        elif j>=8: c.number_format='#,##0'
    for j,(fx,nf) in enumerate([(f"=1-I{i}/H{i}",'0.0%'),(f"=I{i}/H{i}",'0.0%'),(f'=IF(S{i}>=Assumptions!$B$6,"Chronic fault",IF(S{i}>=Assumptions!$B$7,"Watch","OK"))','@'),(f"=RANK(I{i},$I$2:$I${clast})",'0')],18):
        c=wc.cell(row=i,column=j,value=fx); c.font=frm; c.number_format=nf
wc.freeze_panes='C2'; wc.auto_filter.ref=f"A1:U{clast}"; widths(wc,[10,10,26,11,20,15,11,11,10,9,9,10,10,11,12,12,12,9,10,13,9])
wc.conditional_formatting.add(f"T2:T{clast}",FormulaRule(formula=['$T2="Chronic fault"'],fill=PatternFill('solid',bgColor='F8CBAD',fgColor='F8CBAD')))
wc.conditional_formatting.add(f"T2:T{clast}",FormulaRule(formula=['$T2="Watch"'],fill=PatternFill('solid',bgColor='FFF2CC',fgColor='FFF2CC')))
# ---------------- KPI_Summary ----------------
wk=wb.create_sheet('KPI_Summary',1); wk['A1']='Network KPI summary'; wk['A1'].font=Font(name=F,bold=True,size=14)
hdr(wk,3,['KPI','Value','How it is calculated'])
S=lambda col: f"Station_Summary!${col}$2:${col}${last}"; C=lambda col: f"Charger_Summary!${col}$2:${col}${clast}"
K=[("Stations",f"=COUNTA({S('A')})",'0',"Count of station rows"),
("Chargers",f"=SUM({S('F')})",'0',"Sum of chargers by station"),
("Charging attempts",f"=SUM({S('J')})",'#,##0',"Completed + interrupted + abandoned"),
("Billed sessions",f"=SUM({S('K')})",'#,##0',"Attempts that delivered energy"),
("Abandonment rate",f"=SUM({S('L')})/SUM({S('J')})",'0.0%',"Abandoned / attempts"),
("Revenue (INR)",f"=SUM({S('N')})",'#,##0',"Sum of billed revenue (ex-GST)"),
("Electricity cost (INR)",f"=SUM({S('O')})",'#,##0',"Energy purchase cost incl. time-of-day effect"),
("Gross margin (INR)",f"=B9-B10",'#,##0',"Revenue - electricity"),
("Gross margin %",f"=B11/B9",'0.0%',"Gross margin / revenue"),
("Fixed cost: rent + maintenance (INR)",f"=SUM({S('W')})",'#,##0',"(Rent + maintenance) x operating months"),
("Network net profit (INR)",f"=SUM({S('X')})",'#,##0;[Red](#,##0)',"Gross margin - fixed cost (before overheads and capex)"),
("Network net margin %",f"=B14/B9",'0.0%',"Net profit / revenue"),
("Average utilization %",f"=SUM({S('P')})/SUM({S('T')})",'0.0%',"Charging hours / available hours"),
("Loss-making stations",f'=COUNTIF({S("X")},"<0")','0',"Net profit below zero"),
("Loss-making stations (share)",f"=B17/B4",'0.0%',"Loss-making / all stations"),
("Underused stations",f'=COUNTIF({S("AB")},"Underused")','0',"Status flag from Station_Summary"),
("Congested stations",f'=COUNTIF({S("AB")},"Congested")','0',"Abandonment above threshold"),
("Est. revenue lost to walk-aways (INR)",f"=SUM({S('S')})",'#,##0',"Abandoned attempts x average kWh x tariff"),
("Lost revenue as % of actual revenue",f"=B21/B9",'0.0%',"Size of the unserved-demand prize"),
("Network uptime %",f"=1-SUM({C('I')})/SUM({C('H')})",'0.0%',"1 - downtime hours / charger operating hours"),
("Chronic-fault chargers",f'=COUNTIF({C("T")},"Chronic fault")','0',"Downtime above threshold"),
("Share of downtime hours from the worst 10 chargers",f'=SUMPRODUCT(({C("U")}<=10)*{C("I")})/SUM({C("I")})','0.0%',"Concentration of faults"),
("Highest-revenue station",f"=INDEX({S('B')},MATCH(MAX({S('N')}),{S('N')},0))",'@',"INDEX / MATCH (XLOOKUP equivalent)"),
("Lowest-utilization station",f"=INDEX({S('B')},MATCH(MIN({S('U')}),{S('U')},0))",'@',"INDEX / MATCH on the minimum")]
for i,(k,fx,nf,note) in enumerate(K,4):
    wk.cell(row=i,column=1,value=k).font=bold if False else frm; c=wk.cell(row=i,column=2,value=fx); c.font=frm; c.number_format=nf; wk.cell(row=i,column=3,value=note).font=frm
widths(wk,[52,26,62])
# ---------------- Type_City_Analysis ----------------
wt=wb.create_sheet('Type_City_Analysis'); wt['A1']='Roll-ups with SUMIFS and COUNTIFS'; wt['A1'].font=Font(name=F,bold=True,size=12)
th=['Group','Stations','Chargers','Revenue','Electricity','Fixed cost','Net profit','Net margin %','Attempts','Abandoned','Abandonment %','Utilization %','Loss-making stations','Loss-making share']
def block(r0,title,items,col):
    wt.cell(row=r0,column=1,value=title).font=Font(name=F,bold=True,size=11); hdr(wt,r0+1,th)
    for k,name in enumerate(items):
        r=r0+2+k; wt.cell(row=r,column=1,value=name).font=inp
        g=f'{S(col)},$A{r}'
        fx=[f"=COUNTIFS({g})",f"=SUMIFS({S('F')},{g})",f"=SUMIFS({S('N')},{g})",f"=SUMIFS({S('O')},{g})",f"=SUMIFS({S('W')},{g})",f"=D{r}-E{r}-F{r}",f"=IF(D{r}=0,0,G{r}/D{r})",
            f"=SUMIFS({S('J')},{g})",f"=SUMIFS({S('L')},{g})",f"=IF(I{r}=0,0,J{r}/I{r})",f"=SUMIFS({S('P')},{g})/SUMIFS({S('T')},{g})",f'=COUNTIFS({g},{S("X")},"<0")',f"=M{r}/B{r}"]
        nfs=['0','0','#,##0','#,##0','#,##0','#,##0;[Red](#,##0)','0.0%','#,##0','#,##0','0.0%','0.0%','0','0%']
        for j,(x,nf) in enumerate(zip(fx,nfs),2):
            c=wt.cell(row=r,column=j,value=x); c.font=frm; c.number_format=nf
    return r0+2+len(items)
types=sorted(ss.station_type.unique()); cities=['Delhi','Noida','Gurugram','Ghaziabad','Faridabad']
e=block(3,'By station type',types,'D'); e2=block(e+2,'By city',cities,'C')
widths(wt,[24,9,9,13,13,13,13,10,10,10,12,11,12,12])
ch=BarChart(); ch.type='bar'; ch.title='Net profit by station type (INR)'; ch.roundedCorners=False
ch.add_data(Reference(wt,min_col=7,min_row=4,max_row=4+len(types)),titles_from_data=True); ch.set_categories(Reference(wt,min_col=1,min_row=5,max_row=4+len(types)))
ch.legend=None; ch.x_axis.delete=False; ch.y_axis.delete=False; ch.height=7; ch.width=16; wt.add_chart(ch,f"A{e2+3}")
# ---------------- Monthly_Trend ----------------
m5=pd.read_sql_query if False else None
import sqlite3; con=sqlite3.connect(f"{D}/ev_network.db")
mt=pd.read_sql_query("""SELECT strftime('%Y-%m',request_time) AS month, COUNT(*) AS attempts, SUM(session_status<>'Abandoned') AS billed, SUM(session_status='Abandoned') AS abandoned,
 SUM(energy_kwh) AS kwh, SUM(revenue) AS revenue, SUM(electricity_cost) AS elec FROM sessions GROUP BY month ORDER BY month""",con)
wm=wb.create_sheet('Monthly_Trend'); hdr(wm,1,['Month','Attempts','Billed sessions','Abandoned','Energy (kWh)','Revenue','Electricity cost','Gross margin','Gross margin %','Abandonment %','Revenue MoM %','Running revenue'])
for i,r in enumerate(mt.itertuples(index=False),2):
    for j,v in enumerate([r.month,r.attempts,r.billed,r.abandoned,r.kwh,r.revenue,r.elec],1):
        c=wm.cell(row=i,column=j,value=v if j>1 else v); c.font=inp; c.number_format='#,##0' if j>1 else '@'
    fx=[f"=F{i}-G{i}",f"=H{i}/F{i}",f"=D{i}/B{i}",("=\"\"" if i==2 else f"=F{i}/F{i-1}-1"),f"=SUM($F$2:F{i})"]
    for j,(x,nf) in enumerate(zip(fx,['#,##0','0.0%','0.0%','0.0%','#,##0']),8):
        c=wm.cell(row=i,column=j,value=x); c.font=frm; c.number_format=nf
widths(wm,[10,10,12,11,12,13,14,13,11,12,12,15]); wm.freeze_panes='B2'
lc=LineChart(); lc.title='Monthly revenue (INR)'; lc.roundedCorners=False; lc.add_data(Reference(wm,min_col=6,min_row=1,max_row=13),titles_from_data=True); lc.set_categories(Reference(wm,min_col=1,min_row=2,max_row=13)); lc.legend=None; lc.x_axis.delete=False; lc.y_axis.delete=False; lc.height=7.5; lc.width=16; wm.add_chart(lc,"A16")
# ---------------- Hourly_Heatmap ----------------
h=pd.read_csv(f"{ROOT}/sql/results/Q16.csv"); pv=h.pivot(index='day_of_week',columns='hour_of_day',values='attempts').reindex(['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'])
wh=wb.create_sheet('Hourly_Heatmap'); wh['A1']='Charging attempts by weekday and hour (network)'; wh['A1'].font=Font(name=F,bold=True,size=12)
hdr(wh,3,['Day']+list(range(24))+['Total'])
for i,(d,row) in enumerate(pv.iterrows(),4):
    wh.cell(row=i,column=1,value=d).font=inp
    for j,v in enumerate(row.values,2): c=wh.cell(row=i,column=j,value=int(v)); c.font=inp; c.number_format='#,##0'
    c=wh.cell(row=i,column=26,value=f"=SUM(B{i}:Y{i})"); c.font=frm; c.number_format='#,##0'
wh.cell(row=11,column=1,value='Total').font=bold
for j in range(2,27): c=wh.cell(row=11,column=j,value=f"=SUM({L(j)}4:{L(j)}10)"); c.font=frm; c.number_format='#,##0'
wh.conditional_formatting.add("B4:Y10",ColorScaleRule(start_type='min',start_color='FFFFFF',mid_type='percentile',mid_value=60,mid_color='9FD5B6',end_type='max',end_color='1F3A5F'))
wh['A13']='Peak hour (network)'; wh['B13']='=INDEX($B$3:$Y$3,MATCH(MAX($B$11:$Y$11),$B$11:$Y$11,0))'; wh['A14']='Peak day'; wh['B14']='=INDEX($A$4:$A$10,MATCH(MAX($Z$4:$Z$10),$Z$4:$Z$10,0))'
wh['A15']='Share of attempts 17:00-21:59'; wh['B15']='=SUM(R11:V11)/Z11'; wh['B15'].number_format='0.0%'
for a in ('A13','A14','A15'): wh[a].font=bold
widths(wh,[26]+[7]*24+[10])
# ---------------- Expansion_Model ----------------
cd=pd.read_csv(f"{D}/summary/_expansion_reference.csv"); cd=pd.read_csv(f"{D}/clean/candidate_sites.csv").merge(pd.read_sql_query("select station_id, station_name from stations",con),left_on='nearest_station_id',right_on='station_id')
we=wb.create_sheet('Expansion_Model'); we['A1']='Expansion scoring model: where should the next 50 chargers go?'; we['A1'].font=Font(name=F,bold=True,size=13)
we['A2']='Weights, tiers, haircut and payback threshold are on the Assumptions sheet. Nearby-station metrics are pulled from Station_Summary with INDEX / MATCH.'; we['A2'].font=Font(name=F,italic=True,size=9)
R0=11; cols=['Site ID','City','Area','Site type','Nearest station','EV density idx','Traffic idx','Competitor chargers (2 km)','Grid ready','Est. rent / month','Nearby utilization %','Nearby abandonment %','Nearby contribution / charger / month','Match row',
 'Demand pressure (0-1)','EV density (0-1)','Traffic (0-1)','Competition gap (0-1)','Grid (0/1)','Rent affordability (0-1)','Score (0-100)','Rank','Proposed chargers','Capex / charger','Total capex','Site net / month','Payback (months)','Decision','Recommended mix']
hdr(we,R0-1,cols); n=len(cd); r_last=R0+n-1
rng=lambda col: f"${col}${R0}:${col}${r_last}"
for k,r in enumerate(cd.itertuples(index=False)):
    i=R0+k
    vals=[r.site_id,r.city,r.area,r.site_type,r.station_name,r.ev_density_index,r.traffic_index,r.competitor_chargers_2km,r.grid_ready,r.est_monthly_rent]
    for j,v in enumerate(vals,1):
        c=we.cell(row=i,column=j,value=v); c.font=inp
        if j==10: c.number_format='#,##0'
    sm=lambda col: f"INDEX({SR % (col,col)},$N{i})"
    fx=[f"=INDEX({SR % ('U','U')},N{i})",f"=INDEX({SR % ('Z','Z')},N{i})",
        f"=({sm('V')}-{sm('I')}*{sm('G')})/({sm('F')}*{sm('G')})",f"=MATCH(E{i},{SR % ('B','B')},0)",
        f"=0.5*(K{i}-MIN({rng('K')}))/(MAX({rng('K')})-MIN({rng('K')}))+0.5*(L{i}-MIN({rng('L')}))/(MAX({rng('L')})-MIN({rng('L')}))",
        f"=(F{i}-MIN({rng('F')}))/(MAX({rng('F')})-MIN({rng('F')}))",f"=(G{i}-MIN({rng('G')}))/(MAX({rng('G')})-MIN({rng('G')}))",
        f"=1-(H{i}-MIN({rng('H')}))/(MAX({rng('H')})-MIN({rng('H')}))",f'=IF(I{i}="Y",1,0)',f"=1-(J{i}-MIN({rng('J')}))/(MAX({rng('J')})-MIN({rng('J')}))",
        f"=100*(Assumptions!$B$8*O{i}+Assumptions!$B$9*P{i}+Assumptions!$B$10*Q{i}+Assumptions!$B$11*R{i}+Assumptions!$B$12*S{i}+Assumptions!$B$13*T{i})",
        f"=RANK(U{i},{rng('U')})+COUNTIF($U${R0}:U{i},U{i})-1",
        f"=IF(V{i}<=Assumptions!$B$15,Assumptions!$B$16,IF(V{i}<=Assumptions!$B$17,Assumptions!$B$18,IF(V{i}<=Assumptions!$B$19,Assumptions!$B$20,0)))",
        f"=INDEX(Assumptions!$B$26:$B$31,MATCH(D{i},Assumptions!$A$26:$A$31,0))",f"=W{i}*X{i}",
        f"=IF(W{i}=0,0,W{i}*M{i}*Assumptions!$B$21-J{i})",f'=IF(AND(W{i}>0,Z{i}>0),Y{i}/Z{i},"n/a")',
        f'=IF(W{i}=0,"Not shortlisted",IF(AND(Z{i}>0,ISNUMBER(AA{i}),AA{i}<=Assumptions!$B$22),"Phase 1 - fund now","Phase 2 - hold until trigger met"))',
        f"=INDEX(Assumptions!$C$26:$C$31,MATCH(D{i},Assumptions!$A$26:$A$31,0))"]
    nfs=['0.0%','0.0%','#,##0','0','0.00','0.00','0.00','0.00','0','0.00','0.0','0','0','#,##0','#,##0','#,##0;[Red](#,##0)','0','@','@']
    # K,L are fractions stored as pct in station sheet already (0-1)
    for j,(x,nf) in enumerate(zip(fx,nfs),11):
        c=we.cell(row=i,column=j,value=x); c.font=frm; c.number_format=nf
we.freeze_panes=we.cell(row=R0,column=4)
widths(we,[8,10,24,20,26,9,9,11,7,11,11,11,13,7,10,9,9,10,7,11,9,7,9,11,12,12,10,28,34])
we.conditional_formatting.add(f"U{R0}:U{r_last}",DataBarRule(start_type='num',start_value=0,end_type='num',end_value=100,color='1D9E75'))
we.conditional_formatting.add(f"AB{R0}:AB{r_last}",FormulaRule(formula=[f'LEFT($AB{R0},7)="Phase 1"'],fill=PatternFill('solid',bgColor='C6E0B4',fgColor='C6E0B4')))
we.conditional_formatting.add(f"AB{R0}:AB{r_last}",FormulaRule(formula=[f'LEFT($AB{R0},7)="Phase 2"'],fill=PatternFill('solid',bgColor='FFF2CC',fgColor='FFF2CC')))
we['A4']='Summary'; we['A4'].font=bold
summ=[("Chargers proposed (target 50)",f"=SUM({rng('W')})",'0'),("Phase 1: chargers to fund now",f'=SUMIFS({rng("W")},{rng("AB")},"Phase 1*")','0'),("Phase 2: chargers held until trigger",f'=SUMIFS({rng("W")},{rng("AB")},"Phase 2*")','0'),("Phase 1 capex (INR)",f'=SUMIFS({rng("Y")},{rng("AB")},"Phase 1*")','#,##0'),("Phase 1 sites",f'=COUNTIFS({rng("AB")},"Phase 1*")','0')]
for k,(a,b,nf) in enumerate(summ,5):
    we.cell(row=k,column=1,value=a).font=frm; c=we.cell(row=k,column=5,value=b); c.font=frm; c.number_format=nf
we['F5']='Phase 2 trigger (suggested): nearest station abandonment stays above 25% for 3 consecutive months.'; we['F5'].font=Font(name=F,italic=True,size=9)
# ---------------- Cleaning_Log ----------------
wl=wb.create_sheet('Cleaning_Log'); lg=json.load(open(f"{D}/cleaning_log.json")); hdr(wl,1,['Issue found in raw data','Rows affected','Treatment'])
LG=[("Duplicate session rows","duplicate_sessions_removed","Dropped exact duplicates on session_id"),("Status labels in mixed case or with spaces","status_labels_standardised","Trimmed and converted to Title Case"),
("Missing energy_kwh on billed sessions","energy_missing_imputed","Recomputed as energy_charge / tariff_per_kwh"),("Implausible energy_kwh (> 50 kWh, likely 10x typo)","energy_outliers_corrected","Recomputed from billed energy_charge"),
("Missing payment_method","payment_method_missing_set_unknown","Set to 'Unknown'"),("Missing customer_id (guest sessions)","guest_sessions_customer_id_set_GUEST","Set to 'GUEST'; excluded from repeat-customer analysis"),
("Missing rating","ratings_missing_left_as_null","Left as null; ratings only exist for a minority of sessions, so averages describe responders only"),("City labels inconsistent in stations","city_labels_standardised","Mapped Gurgaon/NOIDA/New Delhi variants to five standard cities"),("Station type 'mall' lower case","station_type_labels_standardised","Standardised to 'Mall'")]
for i,(a,k,t) in enumerate(LG,2):
    wl.cell(row=i,column=1,value=a).font=frm; c=wl.cell(row=i,column=2,value=lg[k]); c.font=inp; c.number_format='#,##0'; wl.cell(row=i,column=3,value=t).font=frm
widths(wl,[52,14,70])
wb.move_sheet('KPI_Summary',offset=0)
os.makedirs(f"{ROOT}/excel",exist_ok=True); wb.save(f"{ROOT}/excel/EV_Charging_Analysis.xlsx"); print('saved')
