"""Deterministic simulated demo data. No real farmer information is used."""
import json
from .passwords import hash_password
from . import db

def _hash(password):
    return hash_password(password)

def reset():
    db.init()
    with db.connect() as c:
        for table in ('alerts','reminders','payouts','notifications','events','cases','animals','paravets','clinics','vaccine_schedule','users','villages'):
            c.execute(f'DELETE FROM {table}')
        villages=[]
        for i in range(12):
            vid=f'V{i+1:02d}'; villages.append(vid)
            c.execute('INSERT INTO villages VALUES(?,?,?,?,1)',(vid,f'Simulated Village {i+1}',15.20+(i//4)*0.04,75.70+(i%4)*0.035))
        roles=[('U-F01','farmer','Demo Farmer 1','9000000001','V01'),('U-F02','farmer','Demo Farmer 2','9000000002','V02'),('U-F03','farmer','Demo Farmer 3','9000000003','V05'),('U-F04','farmer','Demo Farmer 4','9000000004','V08'),('U-F05','farmer','Demo Farmer 5','9000000005','V10')]
        for i in range(3): roles.append((f'U-P{i+1:02}','paravet',f'Demo Paravet {i+1}',f'910000000{i+1}',villages[i*4]))
        roles.append(('U-UNION','union','Demo Union Officer','9200000001','V01'))
        for uid,role,name,phone,vid in roles:
            c.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',(uid,uid.lower(),role,name,phone,_hash('demo123'),vid))
        for i in range(3): c.execute('INSERT INTO paravets VALUES(?,?)',(f'U-P{i+1:02}',json.dumps(villages[i*4:(i+1)*4])))
        animals=[('TAG001','tag','Gauri','cow','U-F01','V01'),('TAG002','tag','Lakshmi','buffalo','U-F01','V01'),('TAG003','tag','Nandi','cow','U-F02','V02'),('TAG004','tag','Kamala','buffalo','U-F03','V05'),('TAG005','tag','Rani','cow','U-F03','V05'),('TAG006','tag','Moti','cow','U-F04','V08'),('TAG007','tag','Chinni','cow','U-F05','V10'),('TMP-0008','temporary','Young calf','cow','U-F02','V02')]
        for aid,itype,nick,species,owner,vid in animals: c.execute('INSERT INTO animals VALUES(?,?,?,?,?,?,?)',(aid,itype,nick,species,owner,vid,db.now()))
        c.execute('INSERT INTO clinics VALUES(?,?,?,?,?)',('CL-01','District Veterinary Clinic','V01','clinic','Simulated clinic for prototype'))
        c.execute('INSERT INTO clinics VALUES(?,?,?,?,?)',('CL-1962','1962 Mobile Unit','V01','mobile_unit','free doorstep service, daytime hours (target 40 minutes)'))
        c.execute('INSERT INTO vaccine_schedule VALUES(?,?,?,?,?)',('VS-01','cow',90,'Demo vaccine','placeholder until the DAHD schedule is verified'))
        samples=[('C-001','TAG001',['not_eating','milk_drop_or_blood'],['recently_calved'],'amber',1),('C-002','TAG002',['mild_limp'],[],'green',0),('C-003','TAG003',['high_fever'],[],'amber',1),('C-004','TAG004',['cannot_stand'],['getting_worse'],'red',1),('C-005','TAG006',['mild_cough'],[],'green',0),('C-006','TMP-0008',['watery_diarrhoea'],['young_calf'],'amber',1)]
        for cid,aid,sym,mods,level,urgent in samples:
            animal=next(x for x in animals if x[0]==aid); vid=animal[5]
            c.execute('INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(cid,aid,vid,json.dumps(sym),json.dumps(mods),0.9,1,level,urgent,json.dumps(['Simulated historical demo case']),f'{level.title()} case recorded. This is guidance, not a diagnosis.','closed','Simulated historical report',db.now()))
            c.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?)',(f'EV-{cid}',aid,cid,'case','Simulated historical case',None,db.now()))
    return True

def load_if_empty():
    db.init()
    with db.connect() as c: count=c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    if count==0: reset()
