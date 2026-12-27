import random, json, argparse, shutil, time
from datetime import datetime,timedelta
from .db import *
REF=datetime(2027,1,4,10)
def seed(reset=False):
    if reset and DB.exists():
        main_database = (ROOT/'data'/'demo.db').resolve()
        test_mode = os.environ.get('HVAC_TEST') == '1'
        if test_mode and DB.resolve() == main_database:
            raise RuntimeError('Tests cannot reset the main demo database')
        if DB.resolve()!=main_database and not test_mode:
            raise RuntimeError("Reset limited to disposable demo database")
        with connect() as old:
            if one(old,"SELECT value FROM meta WHERE key='office'"):
                raise RuntimeError("Protected offices cannot be reset")
            if one(old,"SELECT value FROM meta WHERE key='demo'")!={'value':'cedar-ridge-demo'}:raise RuntimeError("Not a demo DB")
            backup=DB.with_suffix(".backup.db")
            with sqlite3.connect(backup) as dest: old.backup(dest)
            dest.close()
        DB.unlink()
        for suffix in ('-wal','-shm'):
            p=Path(str(DB)+suffix)
            if p.exists():p.unlink()
    with connect() as c:
        c.executescript(SCHEMA)
        if one(c,"SELECT value FROM meta WHERE key='demo'"):return
        r=random.Random(2027)
        for k,v in {'demo':'cedar-ridge-demo','clock':stamp(REF),'brand':'Cedar Ridge Heating & Air','schema':'1','pilot_fee':'65000'}.items():insert(c,'meta',key=k,value=v)
        first=['Morgan','Jordan','Avery','Taylor','Casey','Riley','Cameron','Jamie','Alex','Quinn','Drew','Reese']
        last=['Bennett','Hayes','Brooks','Parker','Reed','Sullivan','Carter','Ellis','Morris','Foster','Walsh','Lane']
        def cust(i):return f'C{i:04}'
        def branch(i):return 'RDU' if i>=1000 else 'CLT'
        def zone(i):return ['North','South','West'][i%3]
        for i in range(1200):
            insert(c,'customers',id=cust(i),branch=branch(i),name=f'{first[i%12]} {last[(i//12)%12]} {i:04}',email=f'household{i}@example.test',phone=f'704-555-{100+i%100:04}',zone=zone(i),consent=int(i%13!=0 or i==0),optout=int(i%41==0 and i!=0))
        for i in range(1400):
            insert(c,'equipment',id=f'E{i:04}',customer=cust(i%1200),model=f'CR-{24+i%4*12}X',serial=f'FICT-{i:06}' if i%17 else '',installed=f'202{1+i%5}-06-15',verified=int(i%17!=0),warranty='Parts only; labor unverified')
        for i in range(17):
            insert(c,'staff',id=f'S{i:02}',branch='RDU' if i in (9,10,11,15,16) else 'CLT',name=f'{first[i%12]} {last[i%12]}',role='technician' if i<12 else 'advisor',skill=['repair','maintenance','replacement'][i%3] if i<12 else 'all',zone='all')
        for i in range(1800):
            day=REF-timedelta(days=1+i%365,hours=i%6)
            service=['repair','maintenance','replacement'][i%3]
            insert(c,'leads',id=f'L{i:04}',customer=cust(i%1200),created=stamp(day),source=['web','call','CRM','SMS'][i%4],service=service,message=f'Request for {service}; system {["not cooling","needs annual tune-up","aging"][i%3]}.',status='converted' if i<1200 else 'new',priority='normal',owner='S15' if branch(i%1200)=='RDU' else 'S12',response_seconds=40+i%720)
        for i in range(650):
            status='open' if i==0 or i>=350 else ('sold' if i<280 else 'declined')
            date=REF-timedelta(days=14 if i==0 else 3+i%110)
            evidence='Does labor warranty differ between the three options?' if i==0 else ['Is financing available?','Please call next week.','Can you explain the labor coverage?','Comparing another quote.'][i%4]
            insert(c,'opportunities',id=f'Q{i:04}',customer=cust(i),created=stamp(date),status=status,objection='warranty' if i==0 else ['financing','timing','warranty','comparison'][i%4],evidence=evidence,owner='S12',selected=f'O{i:04}-1' if status=='sold' else None)
            for j in range(3 if i==0 else 2 if i<350 else 1):
                amount=(900000+j*200000) if i==0 else 700000+(i%12)*35000+j*100000
                insert(c,'options',id=f'O{i:04}-{j+1}',opportunity=f'Q{i:04}',label=['Essential','Comfort','Premium'][j],amount=amount,cost=amount*75//100,warranty='Parts coverage listed; labor not specified')
        # Actual historical jobs; technician calendar staggered and non-overlapping.
        historical_counts={};future_counts={}
        for i in range(1200):
            ci=(i%279)+1 if i<279 else 650+(i%500)
            q=f'Q{ci:04}' if i<279 else None
            service='replacement' if q else ['repair','maintenance','replacement'][i%3]
            amount=one(c,"SELECT amount FROM options WHERE id=?",(f'O{ci:04}-1',))['amount'] if q else [35000,15900,850000][i%3]
            status='complete' if i<950 else 'scheduled'
            skill=['repair','maintenance','replacement'].index(service)
            pools=[j for j in range(12) if j%3==skill and ('RDU' if j>=9 else 'CLT')==branch(ci)]
            tech=f'S{pools[(i//3)%len(pools)]:02}'
            counts_for_time=historical_counts if i<950 else future_counts
            sequence=counts_for_time.get(tech,0);counts_for_time[tech]=sequence+1
            if i<950:
                start=REF-timedelta(days=360)+timedelta(days=(sequence//2)*3)
                while start.weekday()>=5:start+=timedelta(days=1)
                start=start.replace(hour=8 if sequence%2==0 else 13,minute=0)
                if q:
                    c.execute('UPDATE opportunities SET created=? WHERE id=?',(stamp(start-timedelta(days=7)),q))
                    c.execute('UPDATE leads SET created=? WHERE customer=? AND created>?',(stamp(start-timedelta(days=8)),cust(ci),stamp(start-timedelta(days=8))))
            else:
                future=[REF+timedelta(days=d) for d in range(15,165) if (REF+timedelta(days=d)).weekday()<5]
                start=future[sequence//2].replace(hour=8 if sequence%2==0 else 13,minute=0)
            insert(c,'jobs',id=f'J{i:04}',customer=cust(ci),opportunity=q,tech=tech,start=stamp(start),duration=120,service=service,zone=zone(ci),status=status,amount=amount,cost=amount*75//100,notes='Synthetic service history')
            if i<900:
                inv=f'I{i:04}'
                paid=amount if i%11 else amount//2
                insert(c,'invoices',id=inv,job=f'J{i:04}',issued=stamp(start+timedelta(hours=2)),due=stamp(start+timedelta(days=15,hours=2)),total=amount,status='paid' if paid==amount else 'partial')
                if i<100:
                    insert(c,'payments',id=f'P{i:04}-deposit',invoice=inv,created=stamp(start+timedelta(hours=3)),amount=paid//2,kind='payment')
                    paid-=paid//2
                insert(c,'payments',id=f'P{i:04}',invoice=inv,created=stamp(start+timedelta(hours=3)),amount=paid,kind='payment')
                if i%37==1:
                    refund=min(10000,amount//10)
                    insert(c,'payments',id=f'P{i:04}-refund',invoice=inv,created=stamp(start+timedelta(days=2)),amount=-refund,kind='refund')
                    c.execute("UPDATE invoices SET status='partial' WHERE id=?",(inv,))
        for i in range(6000):
            ci=i%1200
            household=one(c,'SELECT name FROM customers WHERE id=?',(cust(ci),))['name']
            quote=one(c,'SELECT * FROM opportunities WHERE customer=?',(cust(ci),))
            message=(f'{household}: '+(['Can you explain parts versus labor coverage for my replacement estimate?', 'My budget needs a staged repair option; please ask the advisor.', 'I need a callback after 5 PM about the scope comparison.', 'The upstairs system is uneven; annual service is due.', 'Please clarify financing eligibility without promising approval.'][i%5])+f' Reference conversation {i//1200+1}, household {ci:04}.')
            created=stamp(dt(quote['created'])+timedelta(hours=1+i//1200)) if quote else stamp(REF-timedelta(days=i%365+1))
            insert(c,'interactions',id=f'M{i:05}',customer=cust(ci),created=created,channel=['SMS','email','call'][i%3],direction='inbound' if i%2==0 else 'outbound',message=message,status='historical')
        for i in range(350):
            quote=one(c,'SELECT * FROM opportunities WHERE customer=?',(cust(i),))
            transcript=f"Customer {i:04}: {quote['evidence']} Automated assistant: I have recorded your question on estimate {quote['id']}; an advisor must verify the scope and terms. Customer: Please keep this callback request as conversation {i+1}."
            insert(c,'calls',id=f'CALL{i:04}',customer=cust(i),created=stamp(dt(quote['created'])+timedelta(hours=2)),transcript=transcript,status='historical')
        for i in range(250):insert(c,'memberships',id=f'MEM{i:04}',customer=cust(i),expires=stamp(REF+timedelta(days=i%90)),status='active',plan='Comfort Care')
        for i in range(200):insert(c,'reviews',id=f'R{i:04}',customer=one(c,"SELECT customer FROM jobs WHERE id=?",(f'J{i:04}',))['customer'],job=f'J{i:04}',created=stamp(dt(one(c,'SELECT start FROM jobs WHERE id=?',(f'J{i:04}',))['start'])+timedelta(days=2)),rating=2 if i%9==0 else 5,comment='Need manager follow-up' if i%9==0 else 'Friendly service and clear communication',status='complaint' if i%9==0 else 'received')
        for i in range(100):insert(c,'warranties',id=f'W{i:04}',equipment=f'E{i:04}',status='verify' if i%17==0 else 'recorded',document='Fictional parts coverage record')
        for i in range(4000):insert(c,'audit',id=f'A{i:05}',customer=cust(i%1200),created=stamp(REF-timedelta(days=i%365+1)),actor='seed',action=['lead_received','job_updated','message_recorded','payment_recorded'][i%4],detail='Synthetic historical audit',status='complete')
        for i in range(1,10):
            insert(c,'tasks',id=f'T-SEED{i}',customer=cust(400+i),created=stamp(REF),kind='callback',status='pending',detail='Advisor verify customer question before follow-up',evidence=f'Q{400+i:04}',due=stamp(REF),opportunity=f'Q{400+i:04}')
        for i in range(12):insert(c,'waitlist',customer=cust(700+i),service='repair',status='waiting')
        counts={t:c.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in ['customers','equipment','staff','leads','opportunities','options','jobs','invoices','payments','interactions','calls','memberships','reviews','warranties','audit']}
        counts['quality']={
            'unique_messages':c.execute('SELECT count(DISTINCT message) FROM interactions').fetchone()[0],
            'unique_transcripts':c.execute('SELECT count(DISTINCT transcript) FROM calls').fetchone()[0],
            'duplicate_phone_identifiers':c.execute('SELECT count(*) FROM (SELECT phone FROM customers GROUP BY phone HAVING count(*)>1)').fetchone()[0],
            'cross_branch_jobs':c.execute('SELECT count(*) FROM jobs j JOIN customers u ON u.id=j.customer JOIN staff s ON s.id=j.tech WHERE u.branch<>s.branch').fetchone()[0],
            'quote_after_job_violations':c.execute('SELECT count(*) FROM jobs j JOIN opportunities q ON q.id=j.opportunity WHERE q.created>j.start').fetchone()[0],
            'payment_before_invoice_violations':c.execute('SELECT count(*) FROM payments p JOIN invoices i ON i.id=p.invoice WHERE p.created<i.issued').fetchone()[0],
            'net_collected_cents':c.execute('SELECT sum(amount) FROM payments').fetchone()[0],
            'invoiced_cents':c.execute('SELECT sum(total) FROM invoices').fetchone()[0],
            'refund_cents':-c.execute("SELECT sum(amount) FROM payments WHERE kind='refund'").fetchone()[0],
            'intentional_exceptions':['Reserved fictional phone numbers repeat across distinct stable household IDs; never deduplicate on phone alone.', 'Labor warranty deliberately unverified.', 'Some equipment serial numbers intentionally absent.', 'Suppressed and no-consent households retained for exclusion tests.'],
        }
        DB.parent.mkdir(parents=True,exist_ok=True)
        (DB.parent/(DB.stem+'_seed_manifest.json')).write_text(json.dumps(counts,indent=2))
        print(counts)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reset',action='store_true');seed(p.parse_args().reset)



