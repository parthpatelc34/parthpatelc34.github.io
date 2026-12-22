import json,glob,re,collections
W='/Users/parthp/Downloads/OR_S1V1/work/'
U={};CH={}
for f in sorted(glob.glob(W+'merged/c*.json')):
    d=json.load(open(f)); CH[f[-8:-5]]=d
    for u in d['units']: U[u['local_id']]=u
docdate={}
for c,d in CH.items():
    for x in d['documents']: docdate[x['doc_local_id']]=x.get('date_written')
# ---- manual groups: (canonical name or None, [ids], note)
G=[
("Headquarters of the Army (U.S.)","c01-U43 c02-U50 c03-U19 c04-U22 c08-U30 c09-U35 c13-U49",""),
("Adjutant-General's Office, U.S. Army","c02-U46 c04-U5 c05-U18",""),
("Corps of Engineers, U.S. Army (Engineer Department)","c01-U4 c02-U38 c02-U47 c03-U3 c04-U4 c05-U3 c07-U6 c08-U43 c09-U34","Engineer Department = Corps of Engineers bureau"),
("Ordnance Department, U.S. Army","c01-U6 c02-U41 c03-U5 c07-U7 c08-U44 c14-U32",""),
("Medical Department, U.S. Army","c03-U20 c04-U19",""),
("Ordnance detachment, Charleston Arsenal (U.S.)","c01-U5 c03-U6 c07-U3 c02-U42","Arsenal post and its ordnance detachment treated as one unit"),
("U.S. Garrison of Fort Moultrie / Fort Sumter (Cos. E & H, 1st U.S. Artillery)","c01-U2 c02-U37 c03-U1 c02-U48 c04-U1 c05-U1 c06-U1","Same garrison; moved Moultrie->Sumter 1860-12-26"),
("Band, 1st U.S. Artillery (Fort Sumter)","c02-U36 c04-U23",""),
("U.S. Engineer workforce (civilian), Charleston Harbor / Fort Sumter","c01-U3 c02-U39 c03-U4 c04-U3 c05-U4 c03-U24",""),
("U.S. Engineer working party, Castle Pinckney","c02-U40 c03-U26",""),
("Recruit detachment, Governor's Island (Star of the West expedition)","c01-U7 c03-U7 c03-U23","c03-U23 = same reinforcement while proposed"),
("Army detachment/recruits, Governor's Island, for Fox/Ward relief expedition","c04-U16 c05-U5 c05-U20","medium: 200-man detachment proposed Feb-Apr 1861; treated as one planned force"),
("General Recruiting Service, Fort Columbus (Eastern Dept.)","c03-U8 c05-U6",""),
("U.S. naval relief squadron off Charleston bar (Fox expedition)","c01-U42 c02-U45",""),
("Department of Texas (U.S.)","c02-U43 c12-U1 c13-U1 c14-U9 c12-U45","Eighth Military Division = Department of Texas"),
("Department of Florida (U.S.)","c08-U28 c09-U1 c10-U1",""),
("Department of New Mexico (U.S.)","c12-U33 c13-U38 c14-U1",""),
("Department of the West (U.S.)","c12-U51 c15-U4",""),
("Garrison of Fort Pickens (U.S.)","c08-U7 c10-U19",""),
("U.S. garrison, Fort Taylor, Key West (Troops at Key West)","c08-U34 c09-U8 c10-U2",""),
("Brannan's company, 1st U.S. Artillery (Fort Taylor)","c08-U12 c03-U18","c03-U18 garrison company Fort Taylor = Brannan's"),
("U.S. garrison, Fort Jefferson, Tortugas","c08-U35 c09-U24",""),
("Company C, 2nd U.S. Artillery (Arnold's)","c08-U13 c10-U14","medium: Arnold's company at Fort Jefferson identified with Co. C per c10 parent=Fort Jefferson"),
("Fort Pickens relief expedition (Bvt. Col. Harvey Brown)","c08-U47 c09-U30 c10-U20",""),
("U.S. naval squadron off Pensacola","c08-U38 c09-U11",""),
("U.S. Home Squadron","c08-U39 c11-U20",""),
("Gulf Blockading Squadron (USN)","c09-U12 c10-U3",""),
("Marine detachment, U.S. squadron off Pensacola","c08-U31 c09-U7",""),
("Ordinary seamen from Pensacola Navy Yard (Fort Pickens)","c08-U10 c09-U18",""),
("Company A, 1st U.S. Artillery (Vogdes')","c08-U14 c10-U12 c09-U19",""),
("Company M, 2nd U.S. Artillery (Hunt's light battery)","c08-U24 c09-U21 c10-U4 c13-U32 c12-U23","medium for c12-U23: light battery at Fort Duncan = Hunt's Co. M"),
("Clitz's company, 3rd U.S. Infantry","c09-U3 c12-U14",""),
("Company A, U.S. Engineers (Sappers and Miners; Duane's)","c08-U23 c09-U4",""),
("Company M, 1st U.S. Artillery (Hill's)","c12-U18 c13-U31 c13-U48","Hill's company identified as Co. M via Brazos Santiago detachment"),
("Detachment, Co. M, 1st U.S. Artillery, Brazos Santiago guard","c12-U19 c13-U43",""),
("French's column (artillery companies from the Rio Grande)","c12-U36 c13-U27",""),
("Bowman's company, 3rd U.S. Infantry","c12-U37 c13-U11",""),
("Sibley's battalion (cos. of 1st, 3rd, 8th U.S. Infantry)","c13-U12 c14-U12",""),
("Reeve's battalion, 8th U.S. Infantry (captured San Lucas Spring)","c13-U13 c15-U45",""),
("Lee's company, 8th U.S. Infantry","c12-U41 c13-U6",""),
("Regiment of Mounted Riflemen (U.S.)","c14-U2 c15-U29",""),
("Three U.S. artillery companies and Sappers and Miners ordered Washington->New York (Pawnee)","c06-U35 c06-U36","medium"),
("6th New York Volunteers (Wilson's Zouaves)","c09-U16 c10-U6","identification inferred by c10"),
("South Carolina harbor guard-boat flotilla","c04-U13 c06-U45",""),
("Provisional Army of the Confederate States, Charleston (Provisional Forces C.S.A.)","c01-U12 c02-U1 c04-U17 c05-U11 c06-U2 c11-U8",""),
("South Carolina Army (state regulars)","c01-U13 c02-U32",""),
("South Carolina War Department","c03-U21 c04-U18 c05-U22",""),
("17th Regiment, South Carolina Militia","c01-U11 c02-U7 c06-U44 c06-U14","medium for c06-U14 (Cunningham's regiment; Cunningham's detachment c01-U44 belongs to 17th)"),
("1st South Carolina Volunteers (Gregg's)","c01-U14 c06-U3",""),
("1st South Carolina Rifles (Pettigrew's Regiment of Rifles)","c01-U15 c06-U10",""),
("Charleston Light Dragoons","c01-U16 c05-U13","medium for c05-U13 cavalry troop on Sullivan's Island"),
("1st Regiment Infantry, South Carolina Army (regulars)","c01-U18 c04-U11","medium: regular regiment in formation Jan-Feb 1861"),
("1st Artillery Battalion, South Carolina Army (Ripley's)","c01-U22 c02-U2 c06-U6",""),
("2nd Artillery Battalion, S.C. (De Saussure's), Morris Island","c01-U23 c06-U13","medium"),
("Company A, 1st Artillery Battalion, S.C. Army","c01-U24 c02-U3 c06-U8",""),
("Company B, 1st Artillery Battalion, S.C. Army","c01-U25 c02-U4 c06-U9",""),
("Company D, 1st Artillery Battalion, S.C. Army","c01-U26 c02-U5 c06-U7",""),
("Palmetto Guard (17th Regt S.C.M.)","c01-U28 c02-U6 c06-U22",""),
("Marion Artillery (1st Artillery S.C.M.)","c01-U29 c02-U9",""),
("Sumter Guard (S.C.M.)","c01-U30 c02-U10",""),
("Citadel Academy cadets (S.C. Military Academy)","c01-U31 c02-U8 c06-U21",""),
("Vigilant Rifles (S.C.)","c01-U32 c06-U5",""),
("Columbia Artillery (S.C.)","c01-U33 c04-U8",""),
("Simons' Brigade (1st Brigade), Morris Island","c01-U37 c06-U18",""),
("Charleston Fire Department","c01-U38 c02-U30",""),
("South Carolina Engineer Corps / Bureau","c01-U39 c04-U12 c06-U40",""),
("Sullivan's Island command (S.C./C.S.)","c02-U29 c06-U39 c03-U11 c04-U10",""),
("Morris Island command / Division (Bonham's)","c02-U28 c06-U20 c06-U11 c04-U9 c03-U14 c05-U12",""),
("S.C. garrison of Fort Moultrie","c03-U27 c04-U20",""),
("S.C./C.S. garrison of Castle Pinckney","c03-U10 c03-U22 c04-U21 c05-U16 c06-U38",""),
("S.C./C.S. garrison of Fort Johnson","c02-U27 c03-U13 c05-U17",""),
("S.C. militia force seizing/guarding Charleston Arsenal","c03-U12 c03-U28 c02-U44",""),
("Cummings Point Mortar Battery","c02-U21 c03-U31",""),
("Floating Battery (Charleston Harbor)","c02-U25 c06-U37",""),
("Florida State forces, Pensacola / West Florida","c08-U8 c10-U44",""),
("Confederate troops near Pensacola (Bragg's Army of Pensacola)","c08-U9 c09-U13 c10-U22",""),
("Alabama State troops at Fort Morgan","c07-U10 c08-U2",""),
("Amelia Island / Fernandina artillery company","c10-U42 c11-U21","medium"),
("Department of Texas (C.S.) / Headquarters, C.S. Troops in Texas","c13-U37 c14-U29",""),
("Texas State Troops (McCulloch / Committee of Public Safety), San Antonio","c12-U10 c13-U39",""),
("Texas Military Department of the Rio Grande (Ford)","c12-U21 c12-U32",""),
("Texas State Troops (Dalrymple), Camp Cooper / NW frontier","c12-U28 c14-U24",""),
("Duff's Company of Citizen Volunteers, San Antonio","c12-U42 c13-U21",""),
("Duff's Battalion (San Antonio infantry)","c13-U20 c14-U23",""),
("Alamo Rifles (Wilcox's Company), Duff's Battalion","c13-U7 c14-U54",""),
("Maverick's Company, Duff's Battalion","c13-U62 c14-U55",""),
("Kampman's Company, Duff's Battalion","c13-U63 c14-U57",""),
("Navarro's Company, Duff's Battalion","c13-U64 c14-U56",""),
("Prescott's Company, Duff's Battalion","c13-U65 c14-U58",""),
("1st Texas Mounted Riflemen (H. E. McCulloch)","c13-U14 c14-U19",""),
("H. E. McCulloch's state frontier companies/cavalry command","c14-U21 c14-U25",""),
("Pitts's Company, 1st Texas Mounted Riflemen","c13-U54 c14-U48",""),
("Tobin's Company, 1st Texas Mounted Riflemen","c13-U55 c14-U49",""),
("Ashby's Company, 1st Texas Mounted Riflemen","c13-U56 c14-U50",""),
("Bogges's Company, 1st Texas Mounted Riflemen","c13-U57 c14-U51",""),
("Fry's Company, 1st Texas Mounted Riflemen","c13-U58 c14-U53",""),
("Nelson's Company, 1st Texas Mounted Riflemen","c13-U59 c14-U52",""),
("2nd Texas Mounted Riflemen (Ford's State Regiment)","c13-U15 c14-U20",""),
("Walker's Company, Ford's Regiment","c13-U60 c14-U44",""),
("Pyron's Company, Ford's Regiment","c13-U61 c14-U45",""),
("Edgar's Battery, Texas Light Artillery","c13-U17 c14-U22",""),
("Teel's Company (section), Texas Artillery","c13-U18 c14-U60",""),
("Young's Texas State troops (Red River / Indian Territory)","c13-U23 c15-U12",""),
]
PO={ # parent overrides: member id -> parent member id
'c06-U4':'c01-U14','c01-U44':'c01-U11','c01-U40':'c02-U29','c01-U37':'c02-U28','c06-U19':'c02-U28','c06-U15':'c06-U19','c06-U17':'c06-U19','c06-U16':'c01-U37',
'c01-U23':'c01-U13','c01-U22':'c01-U13','c01-U18':'c01-U13','c02-U12':'c01-U18','c06-U12':'c01-U13','c02-U28':'c01-U12','c02-U29':'c01-U12',
'c01-U28':'c01-U11','c13-U9':'c12-U3','c12-U19':'c12-U18','c14-U7':'c15-U25','c14-U15':'c12-U11','c13-U44':'c13-U12','c12-U17':'c12-U2',
'c14-U21':'c13-U14','c14-U5':'c99-10INF','c10-U21':'c09-U16','c03-U9':'c08-U22','c06-U37':'c01-U26','c12-U20':'c12-U11','c12-U38':'c12-U20',
'c13-U16':'c13-U15','c13-U15':'c13-U37','c14-U41':'c13-U15','c14-U42':'c13-U15','c14-U43':'c13-U15','c13-U60':'c13-U16','c13-U61':'c13-U16',
'c13-U17':'c13-U37','c13-U18':'c13-U37','c13-U20':'c13-U37','c13-U19':'c13-U37','c13-U51':'c13-U37','c13-U52':'c13-U37','c14-U59':'c13-U37',
'c10-U53':'c08-U9','c08-U49':'c08-U8','c08-U50':'c08-U8','c09-U10':'c08-U34','c12-U36':'c12-U1','c09-U25':'c99-1ART',
'c03-U30':'c02-U28','c02-U20':'c02-U28','c02-U22':'c02-U28','c02-U23':'c02-U28','c02-U24':'c02-U28','c02-U21':'c02-U28','c03-U32':'c02-U27','c03-U33':'c02-U27',
'c02-U13':'c02-U29','c02-U14':'c02-U29','c02-U15':'c02-U29','c02-U16':'c02-U29','c02-U17':'c02-U29','c02-U18':'c02-U29','c02-U19':'c02-U29','c02-U26':'c02-U29','c03-U34':'c02-U29','c03-U35':'c02-U29',
'c08-U22':'c08-U29','c08-U12':'c99-1ART','c06-U23':'c06-U44x',
}
canon={}; gname={}; gnote={}
for i,(nm,ids,note) in enumerate(G):
    k='G%03d'%i
    for x in ids.split():
        assert x in U, x; assert x not in canon, x; canon[x]=k
    gname[k]=nm; gnote[k]=note
# auto keys for US regulars
ARM={'Artillery':'Artillery','Infantry':'Infantry','Cavalry':'Cavalry','Dragoons':'Dragoons'}
def ordn(n): return n+{'1':'st','2':'nd','3':'rd'}.get(n,'th')
reg_re=re.compile(r'^(\d+)(?:st|nd|rd|th|d)\s+(?:Regiment\s+)?U\.\s?S\.\s+(Artillery|Infantry|Cavalry|Dragoons)(?:\s*\((?:Regular)?\))?$')
co_re=re.compile(r'^(?:Light\s+)?Company\s+([A-M])(?:\s*\([^)]*\))?,\s*(\d+)(?:st|nd|rd|th|d)\s+U\.S\.\s+(Artillery|Infantry|Cavalry|Dragoons)(?:\s*\(.*\))?$')
for x,u in U.items():
    if x in canon: continue
    n=u['designation_normalized'].strip()
    m=reg_re.match(n)
    if m and u['side']=='USA':
        k='REG-%s-%s'%(m.group(1),m.group(2)); canon[x]=k; gname[k]='%s U.S. %s'%(ordn(m.group(1)),m.group(2)); continue
    m=co_re.match(n)
    if m and u['side']=='USA':
        k='CO-%s-%s-%s'%(m.group(2),m.group(3),m.group(1)); canon[x]=k; gname[k]='Company %s, %s U.S. %s'%(m.group(1),ordn(m.group(2)),m.group(3)); continue
    canon[x]='S-'+x; gname['S-'+x]=n
# regiments of the U.S. needed as parents
def regkey(n,arm): return 'REG-%s-%s'%(n,arm)
for k in list(gname):
    if k.startswith('CO-'):
        _,n,arm,_l=k.split('-'); rk=regkey(n,arm)
        if rk not in gname: gname[rk]='%s U.S. %s'%(ordn(n),arm)
for n,arm in [('10','Infantry'),('2','Dragoons'),('1','Artillery'),('2','Artillery'),('3','Infantry'),('8','Infantry'),('2','Cavalry'),('1','Infantry')]:
    gname.setdefault(regkey(n,arm),'%s U.S. %s'%(ordn(n),arm))
SYN={'TOP-USA':('U.S. Army (War Department)','USA','staff','other'),
     'TOP-USN':('U.S. Navy (Navy Department)','USA','navy','department'),
     'TOP-CSA':('Confederate States Army (Provisional Army / C.S. War Department)','CSA','staff','other')}
members=collections.defaultdict(list)
for x,k in canon.items(): members[k].append(x)
# name->regiment mapping for named-captain companies and others
namedreg={'c08-U12':('1','Artillery'),'c09-U22':('3','Infantry'),'c09-U5':('2','Artillery'),'c09-U6':('2','Artillery'),'c09-U26':('1','Artillery'),'c10-U18':('1','Artillery'),'c12-U13':('3','Infantry'),'c09-U3':('3','Infantry'),'c12-U37':('3','Infantry'),'c12-U41':('8','Infantry'),'c13-U33':('3','Infantry'),'c10-U15':('3','Artillery'),'c07-U2':('2','Artillery'),'c11-U4':('2','Artillery'),'c15-U1':('2','Artillery'),'c15-U15':('2','Infantry'),'c15-U17':('2','Infantry'),'c15-U8':('1','Cavalry'),'c15-U9':('1','Infantry'),'c14-U13':('1','Infantry'),'c14-U14':('1','Infantry'),'c15-U19':('4','Artillery'),'c12-U6':('8','Infantry'),'c02-U36':('1','Artillery'),'c11-U10':('1','Artillery'),'c14-U33':('7','Infantry'),'c13-U13':('8','Infantry'),'c12-U17':('8','Infantry'),'c08-U13':('2','Artillery'),'c12-U18':('1','Artillery'),'c12-U23':('2','Artillery'),'c08-U14':('1','Artillery'),'c09-U19':('1','Artillery')}
def rows_side(ms):
    c=collections.Counter(U[m]['side'] for m in ms); return c.most_common(1)[0][0], sorted(c)
def mode(vals):
    v=[x for x in vals if x not in (None,'','other')]
    return collections.Counter(v).most_common(1)[0][0] if v else (vals[0] if vals and vals[0] else None)
# dates from docs, events, movements, strength, commanders
seen=collections.defaultdict(list)
def addd(lid,dt):
    if lid and dt and isinstance(dt,str) and re.match(r'18\d\d',dt) and dt[:4] in ('1860','1861'): seen[lid].append(dt)
for c,d in CH.items():
    for u in d['units']:
        for s in u.get('src') or []: addd(u['local_id'],docdate.get(s.get('doc_local_id')))
        for cm in u.get('commanders') or []: addd(u['local_id'],cm.get('from')); addd(u['local_id'],cm.get('to'))
        for sm in u.get('strength_mentions') or []: addd(u['local_id'],sm.get('date'))
    for e in d['events']:
        for lid in (e.get('usa_units') or [])+(e.get('opp_units') or []): addd(lid,e.get('date_start')); addd(lid,e.get('date_end'))
    for m in d['movements']:
        addd(m.get('unit_local_id'),m.get('date_depart')); addd(m.get('unit_local_id'),m.get('date_arrive'))
    for s in d['strength_returns']: addd(s.get('unit_local_id'),s.get('date'))
    for a in d['assignments']: addd(a.get('unit_local_id'),a.get('date_from')); addd(a.get('unit_local_id'),a.get('date_to'))
    for v in d['vessel_movements']:
        for lid in v.get('unit_local_ids') or []: addd(lid,v.get('date_depart')); addd(lid,v.get('date_arrive'))
keys=sorted(members, key=lambda k: min((int(m[1:3]),int(m.split('-U')[1])) for m in members[k]))
uid={k:'UNT-%04d'%(i+4) for i,k in enumerate(keys)}
for i,k in enumerate(['TOP-USA','TOP-USN','TOP-CSA']): uid[k]='UNT-%04d'%(i+1)
extra=[k for k in gname if k not in members and k not in SYN]
n=len(uid)+1
for k in extra: uid[k]='UNT-%04d'%n; n+=1
# state top nodes
states=sorted({U[m]['side'] for m in U if U[m]['side'].startswith('STATE-')})
for s in states: uid['TOP-'+s]='UNT-%04d'%n; SYN['TOP-'+s]=('State forces of %s (state government / militia)'%s[6:],s,'militia','other'); n+=1
crosswalk={x:uid[canon[x]] for x in canon}
crosswalk['c99-10INF']=uid[regkey('10','Infantry')]; crosswalk['c99-1ART']=uid[regkey('1','Artillery')]
crosswalk['c06-U44x']=None
FATE={'G006':'Moved Fort Moultrie->Fort Sumter 1860-12-26; surrendered after bombardment and evacuated Fort Sumter 1861-04-14 with honors, sailed north','REG-8-Infantry':'Companies in Texas surrendered piecemeal (Lee\'s co. Apr 1861; Reeve\'s battalion 1861-05-09 at San Lucas Spring)','G037':'Surrendered to Van Dorn at San Lucas Spring 1861-05-09','G036':'Surrendered/paroled at Saluria-Indianola 1861-04-25 (Van Dorn)','G018':'Held Fort Pickens throughout; reinforced Apr 1861','CO-1-Artillery-G':'Slemmer\'s company; withdrew from Barrancas to Fort Pickens 1861-01-10, held it','S-c03-U9':None}
units=[];merge_log=[]
for k in ['TOP-USA','TOP-USN','TOP-CSA']+['TOP-'+s for s in states]:
    nm,side,br,ech=SYN[k]; units.append(dict(unit_id=uid[k],designation_normalized=nm,variants=[],side=side,branch=br,echelon='army' if ech=='other' else ech,parent_unit_id=None,state=side[6:] if side.startswith('STATE-') else None,regular_or_militia='regular' if side in('USA','CSA') else 'militia',date_first_seen=None,date_last_seen=None,fate=None,notes='Synthetic top-level node for hierarchy',src=[],member_local_ids=[]))
for k in keys+extra:
    ms=members.get(k,[])
    if ms:
        side,sides=rows_side(ms)
        var=sorted({U[m]['designation_normalized'] for m in ms}|{U[m]['designation_raw'] for m in ms if U[m].get('designation_raw')})
        br=mode([U[m]['branch'] for m in ms]); ech=mode([U[m]['echelon'] for m in ms]); st=mode([U[m].get('state') for m in ms]); rm=mode([U[m].get('regular_or_militia') for m in ms])
        src=[];[src.extend([dict(s,local_unit=m) for s in (U[m].get('src') or [])]) for m in ms]
        dts=sorted(sum((seen[m] for m in ms),[]))
        notes=[gnote.get(k,'')]
        if len(sides)>1: notes.append('Side varies by chunk/date: %s (state forces transferred to C.S. service)'%'/'.join(sides))
        # parent
        pc=[]
        for m in ms:
            p=PO.get(m) or U[m].get('parent_local_id')
            if p and p in crosswalk and crosswalk[p] and crosswalk[p]!=uid[k]: pc.append(crosswalk[p])
        parent=collections.Counter(pc).most_common(1)[0][0] if pc else None
        if not parent:
            if k.startswith('CO-'):
                _,nn,arm,_l=k.split('-'); parent=uid[regkey(nn,arm)]
            elif ms[0] in namedreg: parent=uid[regkey(*namedreg[ms[0]])]
        if ms[0] in namedreg and (parent is None or ech in('company','battery','detachment','battalion')) and not k.startswith('CO-'):
            parent=uid[regkey(*namedreg[ms[0]])]
        if not parent:
            if side=='USA': parent=uid['TOP-USN'] if br in('navy','marines') else (uid['TOP-USA'] if side=='USA' and br!='other' or ech in('department','regiment') else uid['TOP-USA'])
            elif side=='CSA': parent=uid['TOP-CSA']
            elif side.startswith('STATE-'): parent=uid['TOP-'+side]
        if len(ms)>1: merge_log.append(dict(unit_id=uid[k],merged_local_ids=ms,canonical=gname[k],basis=(gnote.get(k) or ('auto: identical regular-army designation' if k[:3] in('REG','CO-') else 'manual: same unit by name/commander/location')),confidence='medium' if 'medium' in gnote.get(k,'') else 'high'))
        units.append(dict(unit_id=uid[k],designation_normalized=gname[k],variants=var,side=side,branch=br,echelon=ech,parent_unit_id=parent,state=st,regular_or_militia=rm,date_first_seen=dts[0] if dts else None,date_last_seen=dts[-1] if dts else None,fate=FATE.get(k),notes='; '.join(x for x in notes if x),src=src,member_local_ids=ms))
    else:
        _,nn,arm=k.split('-')
        units.append(dict(unit_id=uid[k],designation_normalized=gname[k],variants=[],side='USA',branch=arm.lower(),echelon='regiment',parent_unit_id=uid['TOP-USA'],state=None,regular_or_militia='regular',date_first_seen=None,date_last_seen=None,fate=None,notes='Regiment node added as parent of its companies (not itself extracted as a unit)',src=[],member_local_ids=[]))
# USN top under nothing; USA navy units parent fix
byid={u['unit_id']:u for u in units}
for u in units:
    if u['side']=='USA' and u['branch'] in('navy','marines') and u['parent_unit_id']==uid['TOP-USA']: u['parent_unit_id']=uid['TOP-USN']
old=crosswalk['c05-U23']; top=uid['TOP-USN']
nd=byid[old]; t=byid[top]; t['variants']=nd['variants']; t['src']=nd['src']; t['member_local_ids']=nd['member_local_ids']; t['date_first_seen']=nd['date_first_seen']; t['date_last_seen']=nd['date_last_seen']; t['notes']='Navy Department (c05-U23) used as top node'
units=[u for u in units if u['unit_id']!=old]; crosswalk['c05-U23']=top
for u in units:
    if u['parent_unit_id']==old: u['parent_unit_id']=top
byid={u['unit_id']:u for u in units}
fix={'c04-U7':'c08-U29','c14-U69':'c14-U82','c14-U70':'c14-U82','c04-U13':'c05-U15','c10-U35':'c10-U22'}
for a,b in fix.items(): byid[crosswalk[a]]['parent_unit_id']=crosswalk[b]
byid[crosswalk['c10-U35']]['notes']='Successor of Alabama State troops at Fort Morgan (%s) after transfer to C.S. service'%crosswalk['c08-U2']
byid[crosswalk['c08-U2']]['fate']='Transferred to Confederate service; see %s'%crosswalk['c10-U35']
# cycle check
for u in units:
    seenp=set();p=u['parent_unit_id']
    while p:
        if p in seenp or p==u['unit_id']: print('CYCLE',u['unit_id'],u['designation_normalized']); u['parent_unit_id']=None; break
        seenp.add(p); p=byid[p]['parent_unit_id']
# commanders
uc=[]
for x,u in U.items():
    for cm in u.get('commanders') or []:
        uc.append(dict(unit_id=crosswalk[x],person_local_id=cm.get('person_local_id'),**{'from':cm.get('from'),'to':cm.get('to')},role='commanding',src=cm.get('src') or u.get('src',[])[:1],basis='unit.commanders',local_unit=x))
for c,d in CH.items():
    for a in d['assignments']:
        if a.get('unit_local_id') in crosswalk:
            uc.append(dict(unit_id=crosswalk[a['unit_local_id']],person_local_id=a.get('person_local_id'),**{'from':a.get('date_from'),'to':a.get('date_to')},role=a.get('role'),rank=a.get('rank'),src=a.get('src'),basis='assignment',local_unit=a['unit_local_id']))
def L(x):
    return x if isinstance(x,list) else ([x] if x else [])
for r in uc: r['src']=L(r['src'])
dd={};
for r in uc:
    key=(r['unit_id'],r['person_local_id'],r['from'],r['to'],r['role'])
    if key in dd: dd[key]['src']=(dd[key]['src'] or [])+[s for s in (r['src'] or []) if s not in (dd[key]['src'] or [])]
    else: dd[key]=r
uc=list(dd.values())
sr=[]
for c,d in CH.items():
    for s in d['strength_returns']:
        r=dict(s); r['unit_id']=crosswalk.get(s.get('unit_local_id')); r['basis']='strength_returns'; sr.append(r)
for x,u in U.items():
    for sm in u.get('strength_mentions') or []:
        r=dict(sm); r['unit_local_id']=x; r['unit_id']=crosswalk[x]; r['basis']='unit.strength_mentions'; sr.append(r)
crosswalk={k:v for k,v in crosswalk.items() if not k.startswith('c99') and v}
out=dict(units=units,unit_commanders=uc,strength_returns=sr,crosswalk=crosswalk,merge_log=merge_log,
 notes='Person ids are chunk-local (cNN-Pk). Parent hierarchy: TOP nodes > departments/districts/commands > regiments/battalions > companies/batteries. member_local_ids lists merged chunk-local units.')
json.dump(out,open(W+'resolved/units.json','w'),indent=1)
print(len(U),'->',len(units),'units;',len(merge_log),'merges;',len(uc),'cmd;',len(sr),'strength; unresolved strength',sum(1 for r in sr if not r['unit_id']))
