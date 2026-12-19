"""Local synthetic PostgreSQL lab for Docker Desktop, or standalone SQLite copy. No external Python packages."""
import sys,sqlite3,secrets,os,subprocess as sp,csv,time,io,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
mode=sys.argv[1] if len(sys.argv)>1 else 'help'
name='academy-dpdp-synthetic-lab'
label='org.academy.fixture'
port=55432
def run(*args,**kw):
    return sp.run(['docker',*args],check=True,**kw)
def owned():
    key=run('inspect','--format','{{index .Config.Labels "org.academy.fixture"}}',name,capture_output=True,text=True).stdout.strip()
    if key!='v1':sys.exit('Not the synthetic demo container.')
def execsql(sql):
    return run('exec','-i',name,'psql','-X','-q','-U','postgres','-d','academy','-v','ON_ERROR_STOP=1',input=sql.encode())
def read():
    db=sqlite3.connect('file:Academy.db?mode=ro',uri=True)
    db.execute('PRAGMA trusted_schema=OFF')
    return db
def ddl(db):
    return [row for row in db.execute("SELECT type,name,sql FROM sqlite_master WHERE type IN ('table','index') AND sql IS NOT NULL ORDER BY rowid")]
def safe(db):
    # Match exact controlled DDL before using any table or index name.
    if hashlib.sha256(repr(ddl(db)).encode()).hexdigest()!='c2fbb1b3ed2c54c1e203302355ad2f1b020e575d43fade99717114e4bd64110a':sys.exit('Schema does not match this synthetic lab.')
def stream(db,f,psql):
    def write(s): f.write(s.encode('utf-8'))
    write("BEGIN;\n")
    for kind,tab,sql in ddl(db):
        write(sql+';\n')
        if kind!='table':continue
        print('Loading',tab,flush=True)
        write(f"COPY {tab} FROM STDIN WITH (FORMAT csv);\n")
        buf=io.StringIO();w=csv.writer(buf,lineterminator='\n')
        cur=db.execute('SELECT * FROM '+tab+' ORDER BY id')
        while True:
            rows=cur.fetchmany(8192)
            if not rows:break
            w.writerows(rows);write(buf.getvalue());buf.seek(0);buf.truncate()
        write('\\.\n')
    write('COMMIT;\nANALYZE;\n')
def login(created):
    pw=secrets.token_hex(16)
    verb='CREATE' if created else 'ALTER'
    execsql(f"""BEGIN;
{verb} ROLE academy_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD '{pw}';
ALTER ROLE academy_reader SET default_transaction_read_only=on;
ALTER ROLE academy_reader SET statement_timeout='10s';
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE TEMP ON DATABASE academy FROM PUBLIC;
GRANT CONNECT ON DATABASE academy TO academy_reader;
GRANT USAGE ON SCHEMA public TO academy_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO academy_reader;
COMMIT;""")
    run('exec','-e','PGPASSWORD',name,'psql','-X','-h','127.0.0.1','-U','academy_reader','-d','academy','-c',
        "SELECT count(*) AS officials FROM officials; SHOW transaction_read_only; SELECT has_table_privilege('officials','UPDATE') AS can_update;",
        env={**os.environ,'PGPASSWORD':pw})
    print('PostgreSQL | Host 127.0.0.1 | Port',port,'| Database academy | User academy_reader')
    print('Temporary local demo password (keep private):',pw)
def main():
    if mode=='sqlite-fixed':
        db=read();safe(db)
        out=Path('Academy-fixed.db')
        if out.exists():sys.exit('Academy-fixed.db already exists. Preserve or move it first.')
        dest=sqlite3.connect(out);db.backup(dest);dest.executescript(Path('remediation.sql').read_text())
        assert dest.execute('PRAGMA quick_check').fetchone()[0]=='ok'
        dest.close();print('Created Academy-fixed.db. Original unchanged.')
    elif mode=='start':
        db=read();safe(db)
        run('run','-d','--rm','--name',name,'--label',label+'=v1','-p',f'127.0.0.1:{port}:5432',
            '-e','POSTGRES_DB=academy','-e','POSTGRES_PASSWORD','postgres:16-alpine',
            env={**os.environ,'POSTGRES_PASSWORD':secrets.token_hex(24)})
        for _ in range(120):
            if sp.run(['docker','exec',name,'pg_isready','-h','127.0.0.1','-d','academy','-U','postgres'],capture_output=True).returncode==0:break
            time.sleep(1)
        else:sys.exit('Startup timed out. Check Docker and use the stop command before retrying.')
        p=sp.Popen(['docker','exec','-i',name,'psql','-X','-q','-U','postgres','-d','academy','-v','ON_ERROR_STOP=1'],stdin=sp.PIPE)
        try:stream(db,p.stdin,True)
        finally:p.stdin.close()
        if p.wait():sys.exit('Load failed. Use stop, then start.')
        login(True)
    elif mode=='export':
        db=read();safe(db)
        with open('academy-postgres.sql','xb') as f:stream(db,f,True)
        print('Import with psql into an empty disposable PostgreSQL database.')
    elif mode in ('fix','check','reset-password','stop'):
        owned()
        if mode=='stop':run('stop',name)
        elif mode=='reset-password':login(False)
        else:execsql(Path('remediation.sql' if mode=='fix' else 'checks.sql').read_text())
    else:print('Usage: python lab.py start | check | fix | reset-password | stop | sqlite-fixed | export')
if __name__=='__main__':main()
