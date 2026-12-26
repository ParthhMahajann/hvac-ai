import sqlite3, os
from pathlib import Path
from datetime import datetime, timedelta
ROOT=Path(__file__).resolve().parents[1]
DB=Path(os.environ.get("HVAC_DB",str(ROOT/"data"/"demo.db")))
SCHEMA="""
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS customers(id TEXT PRIMARY KEY,branch TEXT NOT NULL,name TEXT,email TEXT,phone TEXT,zone TEXT,consent INTEGER,optout INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS equipment(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),model TEXT,serial TEXT,installed TEXT,verified INTEGER DEFAULT 0,warranty TEXT);
CREATE TABLE IF NOT EXISTS staff(id TEXT PRIMARY KEY,branch TEXT,name TEXT,role TEXT,skill TEXT,zone TEXT);
CREATE TABLE IF NOT EXISTS leads(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),created TEXT,source TEXT,service TEXT,message TEXT,status TEXT,priority TEXT,owner TEXT,response_seconds INTEGER);
CREATE TABLE IF NOT EXISTS opportunities(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),created TEXT,status TEXT,objection TEXT,evidence TEXT,owner TEXT,selected TEXT);
CREATE TABLE IF NOT EXISTS options(id TEXT PRIMARY KEY,opportunity TEXT REFERENCES opportunities(id),label TEXT,amount INTEGER,cost INTEGER,warranty TEXT);
CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),opportunity TEXT REFERENCES opportunities(id),tech TEXT REFERENCES staff(id),start TEXT,duration INTEGER,service TEXT,zone TEXT,status TEXT,amount INTEGER,cost INTEGER,notes TEXT);
CREATE TABLE IF NOT EXISTS invoices(id TEXT PRIMARY KEY,job TEXT UNIQUE REFERENCES jobs(id),issued TEXT,due TEXT,total INTEGER,status TEXT);
CREATE TABLE IF NOT EXISTS payments(id TEXT PRIMARY KEY,invoice TEXT REFERENCES invoices(id),created TEXT,amount INTEGER,kind TEXT);
CREATE TABLE IF NOT EXISTS interactions(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),created TEXT,channel TEXT,direction TEXT,message TEXT,status TEXT);
CREATE TABLE IF NOT EXISTS calls(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),created TEXT,transcript TEXT,status TEXT);
CREATE TABLE IF NOT EXISTS memberships(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),expires TEXT,status TEXT,plan TEXT);
CREATE TABLE IF NOT EXISTS reviews(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),job TEXT REFERENCES jobs(id),created TEXT,rating INTEGER,comment TEXT,status TEXT);
CREATE TABLE IF NOT EXISTS warranties(id TEXT PRIMARY KEY,equipment TEXT REFERENCES equipment(id),status TEXT,document TEXT);
CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),created TEXT,kind TEXT,status TEXT,detail TEXT,evidence TEXT,due TEXT,opportunity TEXT REFERENCES opportunities(id));
CREATE TABLE IF NOT EXISTS audit(id TEXT PRIMARY KEY,customer TEXT REFERENCES customers(id),created TEXT,actor TEXT,action TEXT,detail TEXT,status TEXT);
CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,created TEXT,kind TEXT,status TEXT,detail TEXT);
CREATE TABLE IF NOT EXISTS pilot(customer TEXT PRIMARY KEY REFERENCES customers(id),opportunity TEXT REFERENCES opportunities(id),cohort TEXT,assigned TEXT);
CREATE TABLE IF NOT EXISTS waitlist(customer TEXT PRIMARY KEY REFERENCES customers(id),service TEXT,status TEXT);
CREATE INDEX IF NOT EXISTS ix_jobs_slot ON jobs(tech,start);
CREATE INDEX IF NOT EXISTS ix_tasks_due ON tasks(status,due);
CREATE INDEX IF NOT EXISTS ix_interactions_customer ON interactions(customer);
"""
class Connection(sqlite3.Connection):
    def __exit__(self,*args):
        try:return super().__exit__(*args)
        finally:self.close()
def connect():
    DB.parent.mkdir(exist_ok=True,parents=True)
    c=sqlite3.connect(DB,timeout=10,factory=Connection)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    c.execute("PRAGMA journal_mode=WAL")
    return c
def rows(c,sql,args=()): return [dict(r) for r in c.execute(sql,args)]
def one(c,sql,args=()):
    r=c.execute(sql,args).fetchone()
    return dict(r) if r else None
def insert(c,table,**kw):
    c.execute(f"INSERT INTO {table} ({','.join(kw)}) VALUES ({','.join('?' for _ in kw)})",tuple(kw.values()))
def now(c): return one(c,"SELECT value FROM meta WHERE key='clock'")['value']
def dt(s): return datetime.fromisoformat(s)
def stamp(d): return d.isoformat(timespec='minutes')
def business_days(s,n):
    d=dt(s)
    while n:
        d+=timedelta(days=1)
        if d.weekday()<5:n-=1
    return stamp(d)

