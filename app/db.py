"""SQLite access layer. This is the only module that reads the project clock."""
import json, os, sqlite3
from dotenv import load_dotenv
load_dotenv()
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

DB_PATH = os.getenv("DATABASE_PATH", "jeevsanket.db")
_CLOCK_OFFSET_DAYS = 0

@contextmanager
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def now():
    return (datetime.now(timezone.utc) + timedelta(days=_CLOCK_OFFSET_DAYS)).isoformat(timespec="seconds")

def set_clock_offset(days):
    global _CLOCK_OFFSET_DAYS
    _CLOCK_OFFSET_DAYS = int(days)
    return now()

def init():
    with connect() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS villages(village_id TEXT PRIMARY KEY,name TEXT NOT NULL,lat REAL,lon REAL,simulated INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS users(user_id TEXT PRIMARY KEY,username TEXT UNIQUE,role TEXT NOT NULL,name TEXT NOT NULL,phone TEXT UNIQUE,password_hash TEXT NOT NULL,village_id TEXT,FOREIGN KEY(village_id) REFERENCES villages(village_id));
        CREATE TABLE IF NOT EXISTS animals(animal_id TEXT PRIMARY KEY,id_type TEXT NOT NULL,nickname TEXT,species TEXT NOT NULL,owner_user_id TEXT NOT NULL,village_id TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(owner_user_id) REFERENCES users(user_id),FOREIGN KEY(village_id) REFERENCES villages(village_id));
        CREATE TABLE IF NOT EXISTS cases(case_id TEXT PRIMARY KEY,animal_id TEXT NOT NULL,village_id TEXT NOT NULL,symptoms TEXT NOT NULL,modifiers TEXT NOT NULL,confidence REAL NOT NULL,confirmed INTEGER NOT NULL,level TEXT,urgent INTEGER,reasons TEXT,message TEXT,status TEXT NOT NULL,heard_text TEXT,created_at TEXT NOT NULL,FOREIGN KEY(animal_id) REFERENCES animals(animal_id));
        CREATE TABLE IF NOT EXISTS events(event_id TEXT PRIMARY KEY,animal_id TEXT NOT NULL,case_id TEXT, type TEXT NOT NULL,detail TEXT,photo_path TEXT,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS notifications(notification_id TEXT PRIMARY KEY,to_user_id TEXT NOT NULL,case_id TEXT,message TEXT NOT NULL,channel TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,acknowledged_at TEXT);
        CREATE TABLE IF NOT EXISTS payouts(payout_id TEXT PRIMARY KEY,case_id TEXT NOT NULL,paravet_id TEXT,amount REAL NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS alerts(alert_id TEXT PRIMARY KEY,cluster TEXT,village_ids TEXT,case_ids TEXT,first_case_at TEXT,fired_at TEXT);
        CREATE TABLE IF NOT EXISTS reminders(reminder_id TEXT PRIMARY KEY,animal_id TEXT NOT NULL,kind TEXT NOT NULL,due_at TEXT NOT NULL,status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS paravets(user_id TEXT PRIMARY KEY,assigned_village_ids TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS clinics(clinic_id TEXT PRIMARY KEY,name TEXT NOT NULL,village_id TEXT,kind TEXT,note TEXT);
        CREATE TABLE IF NOT EXISTS vaccine_schedule(schedule_id TEXT PRIMARY KEY,species TEXT,age_days INTEGER,vaccine TEXT,note TEXT);
        CREATE INDEX IF NOT EXISTS idx_cases_village ON cases(village_id);
        CREATE INDEX IF NOT EXISTS idx_events_animal ON events(animal_id);
        CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(to_user_id);
        ''')

        # Backward-compatible village provenance migration.
        village_columns = {r[1] for r in c.execute("PRAGMA table_info(villages)")}
        for column, sql_type in (
            ("source_id", "TEXT"),
            ("data_origin", "TEXT"),
            ("coord_quality", "TEXT"),
            ("cattle", "INTEGER"),
            ("buffalo", "INTEGER"),
            ("taluk", "TEXT"),
            ("district", "TEXT"),
            ("state", "TEXT"),
        ):
            if column not in village_columns:
                c.execute(f"ALTER TABLE villages ADD COLUMN {column} {sql_type}")


def _dict(row):
    return dict(row) if row else None

def _decode_case(row):
    d = _dict(row)
    if d:
        d['symptoms'] = json.loads(d['symptoms']); d['modifiers'] = json.loads(d['modifiers']); d['reasons'] = json.loads(d['reasons'] or '[]')
        d['confirmed'] = bool(d['confirmed']); d['urgent'] = bool(d['urgent']) if d['urgent'] is not None else None
    return d

def get_user(user_id):
    with connect() as c: return _dict(c.execute('SELECT * FROM users WHERE user_id=?',(user_id,)).fetchone())
def get_user_by_login(login):
    with connect() as c: return _dict(c.execute('SELECT * FROM users WHERE username=? OR phone=?',(login,login)).fetchone())
def get_animal(animal_id):
    with connect() as c: return _dict(c.execute('SELECT * FROM animals WHERE animal_id=?',(animal_id,)).fetchone())
def get_case(case_id):
    with connect() as c: return _decode_case(c.execute('SELECT * FROM cases WHERE case_id=?',(case_id,)).fetchone())
def list_cases(filters=None):
    filters = filters or {}; sql='SELECT * FROM cases WHERE 1=1'; args=[]
    for key in ('village_id','animal_id','status'):
        if filters.get(key): sql += f' AND {key}=?'; args.append(filters[key])
    with connect() as c: return [_decode_case(r) for r in c.execute(sql+' ORDER BY created_at DESC',args).fetchall()]
def update_case(case_id, **fields):
    allowed={'symptoms','modifiers','confidence','confirmed','level','urgent','reasons','message','status','heard_text'}
    data={k:v for k,v in fields.items() if k in allowed}
    for k in ('symptoms','modifiers','reasons'):
        if k in data: data[k]=json.dumps(data[k])
    if not data: return get_case(case_id)
    sql=', '.join(f'{k}=?' for k in data)
    with connect() as c: c.execute(f'UPDATE cases SET {sql} WHERE case_id=?',[*data.values(),case_id])
    return get_case(case_id)
def add_event(animal_id, case_id, event_type, detail='', photo_path=''):
    import uuid
    event_id='EV-'+uuid.uuid4().hex[:10]
    with connect() as c: c.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?)',(event_id,animal_id,case_id,event_type,detail,photo_path,now()))
    return get_event(event_id)
def get_event(event_id):
    with connect() as c: return _dict(c.execute('SELECT * FROM events WHERE event_id=?',(event_id,)).fetchone())
def list_events(animal_id):
    with connect() as c: return [_dict(r) for r in c.execute('SELECT * FROM events WHERE animal_id=? ORDER BY created_at',(animal_id,)).fetchall()]
def create_notification(to_user_id,case_id,message,channel='in_app'):
    import uuid
    nid='NT-'+uuid.uuid4().hex[:10]
    with connect() as c: c.execute('INSERT INTO notifications VALUES(?,?,?,?,?,?,?,?)',(nid,to_user_id,case_id,message,channel,'sent',now(),None))
    return get_notification(nid)
def get_notification(nid):
    with connect() as c: return _dict(c.execute('SELECT * FROM notifications WHERE notification_id=?',(nid,)).fetchone())
def set_notification_status(nid,status):
    with connect() as c: c.execute('UPDATE notifications SET status=?,acknowledged_at=? WHERE notification_id=?',(status,now() if status=='acknowledged' else None,nid))
    return get_notification(nid)
def list_notifications(user_id):
    with connect() as c: return [_dict(r) for r in c.execute('SELECT * FROM notifications WHERE to_user_id=? ORDER BY created_at DESC',(user_id,)).fetchall()]
def create_payout(case_id,paravet_id,amount,status='pending_family_confirmation'):
    import uuid
    pid='PO-'+uuid.uuid4().hex[:10]
    with connect() as c: c.execute('INSERT INTO payouts VALUES(?,?,?,?,?,?)',(pid,case_id,paravet_id,amount,status,now()))
    return get_payout(pid)
def get_payout(pid):
    with connect() as c: return _dict(c.execute('SELECT * FROM payouts WHERE payout_id=?',(pid,)).fetchone())
def set_payout_status(pid,status):
    with connect() as c: c.execute('UPDATE payouts SET status=? WHERE payout_id=?',(status,pid))
    return get_payout(pid)
def list_payouts():
    with connect() as c: return [_dict(r) for r in c.execute('SELECT * FROM payouts ORDER BY created_at DESC').fetchall()]
def list_reminders(user_id):
    with connect() as c: return [dict(r) for r in c.execute('SELECT r.* FROM reminders r JOIN animals a ON a.animal_id=r.animal_id WHERE a.owner_user_id=? ORDER BY r.due_at',(user_id,)).fetchall()]
def create_reminder(animal_id,kind,due_at,status='due'):
    import uuid
    rid='RM-'+uuid.uuid4().hex[:10]
    with connect() as c: c.execute('INSERT INTO reminders VALUES(?,?,?,?,?)',(rid,animal_id,kind,due_at,status))
    with connect() as c: return _dict(c.execute('SELECT * FROM reminders WHERE reminder_id=?',(rid,)).fetchone())
def list_villages():
    with connect() as c:
        return [_dict(r) for r in c.execute(
            'SELECT village_id,name,lat,lon,simulated,source_id,data_origin,coord_quality,cattle,buffalo,taluk,district,state FROM villages ORDER BY name'
        ).fetchall()]
def list_animals():
    with connect() as c: return [_dict(r) for r in c.execute('SELECT * FROM animals').fetchall()]
def list_users(role=None):
    with connect() as c:
        rows=c.execute('SELECT * FROM users WHERE role=?',(role,)).fetchall() if role else c.execute('SELECT * FROM users').fetchall()
        return [_dict(r) for r in rows]
def list_paravet_villages(user_id):
    with connect() as c:
        row=c.execute('SELECT assigned_village_ids FROM paravets WHERE user_id=?',(user_id,)).fetchone()
    return json.loads(row['assigned_village_ids']) if row else []
