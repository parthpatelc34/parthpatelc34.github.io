import csv,json,sys
C='/Users/parthp/Downloads/OR_S1V1/csv/'
def rd(n): return list(csv.DictReader(open(C+n+'.csv',encoding='utf-8')))
def num(x):
    try: return float(x)
    except: return None
def ids(s): return [t.strip() for t in (s or '').replace('|',';').replace(',',';').split(';') if t.strip()]
def pick(r,keys): return {k:r[k] for k in keys if r.get(k) not in (None,'')}
L={}
for r in rd('locations'):
    la,lo=num(r['lat']),num(r['lon'])
    L[r['loc_id']]=pick(r,['name_normalized','loc_type','state_1861','state_modern','geocode_method','geocode_precision','parent_loc_id'])|({'lat':round(la,4),'lon':round(lo,4)} if la is not None else {})
def sot(x):
    if not x or not x.strip().startswith('{'): return x
    try:
        parts=[json.loads(t) for t in x.replace('};{','}\n{').split('\n')]
        return ' → '.join(dict.fromkeys(q.get('side','') for q in sorted(parts,key=lambda q:q.get('first_seen') or '9') if q.get('side')))
    except Exception: return x
for_p=rd('persons')
for r in for_p: r['sides_over_time']=sot(r['sides_over_time'])
P={r['person_id']:pick(r,['name_normalized','side','sides_over_time','branch','highest_rank_in_volume','highest_rank_grade','civil_office','west_point_or_background','notes','src_or_pages']) for r in for_p}
U={r['unit_id']:pick(r,['designation_normalized','side','branch','echelon','parent_unit_id','state','regular_or_militia','date_first_seen','date_last_seen','fate','src_or_pages']) for r in rd('units')}
E=[]
for r in rd('events'):
    e=pick(r,['event_id','name_normalized','event_type','category','chapter','chapter_title','campaign','parent_event_id','date_start','date_end','duration_days','time_notes','primary_loc_id','state','opp_side','usa_strength','opp_strength','usa_killed','usa_wounded','usa_missing_captured','opp_killed','opp_wounded','opp_missing_captured','casualty_notes','result','outcome_side','terms_of_surrender','summary','source_count','src_or_pages','src_pdf_pages','confidence'])
    e['locs']=ids(r['location_ids']); e['uc']=ids(r['usa_commander_ids']); e['oc']=ids(r['opp_commander_ids']); e['docs']=ids(r['src_doc_ids'])[:40]
    E.append(e)
ph={}
for r in rd('event_phases'): ph.setdefault(r['event_id'],[]).append(pick(r,['phase_no','date','time','description','src_or_pages']))
pa={}
for r in rd('event_participants'): pa.setdefault(r['event_id'],[]).append(pick(r,['side','unit_id','person_id','role','strength']))
M=[pick(r,['movement_id','mover_type','side','unit_id','person_id','vessel_id','date_depart','date_arrive','from_loc_id','to_loc_id','mode','strength_moving','purpose','distance_km','src_or_pages']) for r in rd('movements')]
V={r['vessel_id']:pick(r,['name_normalized','vessel_type','service','side','guns','tonnage','fate_in_volume','notes','src_or_pages']) for r in rd('vessels') if r.get('is_generic','').lower() not in ('true','1','yes')}
NE=[pick(r,['naval_event_id','name_normalized','action_type','date_start','date_end','side_acting','shots','damage','casualties','summary','src_or_pages'])|{'vessels':ids(r['vessel_ids']),'locs':ids(r['location_ids']),'links':ids(r['linked_event_ids'])} for r in rd('naval_events')]
D=[pick(r,['doc_id','doc_type','report_number','title_or_heading','date_written','place_written_raw','author_raw','recipient_raw','author_side','or_page_start','or_page_end','pdf_page_start','chapter','subject_summary','author_person_id','recipient_person_id']) for r in rd('documents')]
S={}
for r in rd('person_service'): S.setdefault(r['person_id'],[]).append(pick(r,['rank','brevet','unit_text','unit_id','role','side_at_time','date_from','date_to','rank_grade_order','src_or_pages']))
OB={'USA':[pick(r,['depth','unit_id','designation','echelon','commanders','latest_aggregate_present','fate']) for r in rd('union_order_of_battle')],
    'CSA':[pick(r,['depth','unit_id','designation','echelon','commanders','latest_aggregate_present','fate']) for r in rd('confederate_order_of_battle')]}
NC=[pick(r,['name_raw','type','circumstances','person_id','event_id','src_or_pages']) for r in rd('named_casualties')]
out=dict(locs=L,persons=P,units=U,events=E,phases=ph,parts=pa,moves=M,vessels=V,naval=NE,docs=D,service=S,oob=OB,casualties=NC)
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print({k:len(v) for k,v in out.items()})
