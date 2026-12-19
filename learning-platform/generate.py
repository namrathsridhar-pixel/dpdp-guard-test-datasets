"""Generate a fictional public-sector learning platform. Python 3.10+, standard library only."""
import sqlite3,random,sys,time,os,json,datetime as dt,argparse
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument('--learners',type=int,default=120000)
ap.add_argument('--out',default='Academy.db')
args=ap.parse_args()
N=args.learners
if not 1000<=N<=1000000:sys.exit("Choose 1000..1000000 learners")
if Path(args.out).exists(): sys.exit("File exists. Choose --out with a new filename.")
r=random.Random(617);pick=r.choice;num=r.randint
c=sqlite3.connect(args.out);c.executescript('PRAGMA journal_mode=OFF;PRAGMA synchronous=OFF;PRAGMA temp_store=MEMORY;PRAGMA cache_size=-240000;')
tables={}
def table(name,cols):
    sql=f'CREATE TABLE {name} (id INTEGER PRIMARY KEY, {cols})'
    c.execute(sql);tables[name]=[]
def put(name,*row):
    buf=tables[name];buf.append(row)
    if len(buf)>=10000:flush(name)
def flush(name):
    buf=tables[name]
    if buf:c.executemany('INSERT INTO '+name+' VALUES ('+','.join('?'*len(buf[0]))+')',buf);buf.clear()
def ref(name):return 'INTEGER NOT NULL REFERENCES '+name+'(id)'
def t(name,cols):
    table(name,', '.join(k.split(':')[0]+' '+(ref(k.split(':')[1]) if ':' in k else k.split(' ',1)[1]) if ':' in k else k for k in cols.split(',')))
t('regions','region_name TEXT UNIQUE,region_type TEXT')
t('mdos','region_id:regions,mdo_name TEXT,sector TEXT')
t('offices','mdo_id:mdos,office_name TEXT,office_type TEXT')
t('roles','designation TEXT UNIQUE,grade_band TEXT')
t('providers','provider_name TEXT,provider_type TEXT,approved_at DATE')
t('competencies','competency TEXT UNIQUE,domain TEXT')
t('role_competencies','role_id:roles,competency_id:competencies,required_level INTEGER')
t('courses','provider_id:providers,title TEXT,course_language TEXT,duration_minutes INTEGER,delivery TEXT,published_at DATE')
t('course_competencies','course_id:courses,competency_id:competencies,proficiency INTEGER')
t('modules','course_id:courses,position_no INTEGER,title TEXT,minutes INTEGER')
t('assessments','course_id:courses,pass_mark INTEGER,maximum_attempts INTEGER')
t('course_reviews','course_id:courses,review_status TEXT,reviewed_at DATE')
t('learning_paths','role_id:roles,path_name TEXT,plan_year INTEGER')
t('path_courses','path_id:learning_paths,course_id:courses,position_no INTEGER')
t('officials','employee_code TEXT UNIQUE,full_name TEXT,email TEXT UNIQUE,mobile TEXT,region_id:regions,preferred_language TEXT,created_at DATE,account_status TEXT')
t('postings','official_id:officials,office_id:offices,role_id:roles,started_at DATE,ended_at DATE')
t('plan_assignments','official_id:officials,path_id:learning_paths,assigned_at DATE,due_at DATE')
t('enrolments','official_id:officials,course_id:courses,enrolled_at DATE,source_type TEXT,status TEXT,progress_pct INTEGER CHECK(progress_pct BETWEEN 0 AND 100),completed_at DATE')
t('module_progress','enrolment_id:enrolments,module_id:modules,minutes_spent INTEGER,last_seen_at DATE')
t('assessment_attempts','enrolment_id:enrolments,assessment_id:assessments,attempt_no INTEGER,score INTEGER CHECK(score BETWEEN 0 AND 100),passed INTEGER,attempted_at DATE')
t('certificates','enrolment_id:enrolments,attempt_id:assessment_attempts,certificate_code TEXT,issued_at DATE')
t('competency_awards','certificate_id:certificates,competency_id:competencies,proficiency INTEGER,awarded_at DATE')
t('feedback','enrolment_id:enrolments,rating INTEGER CHECK(rating BETWEEN 1 AND 5),feedback_tag TEXT,submitted_at DATE')
t('notice_versions','version_label TEXT,published_at DATE')
t('consent_records','official_id:officials,notice_id:notice_versions,purpose TEXT,decision TEXT,recorded_at DATE,withdrawn_at DATE')
t('notification_queue','official_id:officials,channel TEXT,purpose TEXT,scheduled_at DATE,status TEXT')
t('support_tickets','official_id:officials,category TEXT,created_at DATE,resolved_at DATE,status TEXT')
t('rights_requests','official_id:officials,request_type TEXT,requested_at DATE,closed_at DATE,status TEXT')
t('login_events','official_id:officials,device_type TEXT,ip_address TEXT,logged_at DATE,outcome TEXT')
t('training_claims','official_id:officials,amount_paise INTEGER,payment_reference TEXT,created_at DATE')
t('claim_audit_logs','claim_id:training_claims,event_detail TEXT,created_at DATE')
t('legacy_contacts','official_id:officials,email TEXT,channel TEXT')
t('legacy_verification','official_id:officials,otp TEXT,created_at DATE')
t('import_errors','batch_ref TEXT,diagnostic TEXT,created_at DATE')
regions='Andhra Pradesh|Arunachal Pradesh|Assam|Bihar|Chhattisgarh|Goa|Gujarat|Haryana|Himachal Pradesh|Jharkhand|Karnataka|Kerala|Madhya Pradesh|Maharashtra|Manipur|Meghalaya|Mizoram|Nagaland|Odisha|Punjab|Rajasthan|Sikkim|Tamil Nadu|Telangana|Tripura|Uttar Pradesh|Uttarakhand|West Bengal|Andaman and Nicobar Islands|Chandigarh|Dadra and Nagar Haveli and Daman and Diu|Delhi|Jammu and Kashmir|Ladakh|Lakshadweep|Puducherry'.split('|')
langs='Telugu English Assamese Hindi Hindi English Gujarati Hindi Hindi Hindi Kannada Malayalam Hindi Marathi English English English English Odia Punjabi Hindi English Tamil Telugu Bengali Hindi Hindi Bengali Hindi Hindi Gujarati Hindi Urdu Hindi Malayalam Tamil'.split()
sectors=['Education','Health','Rural Development','Revenue','Finance','Transport','Water Resources','Public Works','Digital Services','Urban Affairs']
roles=['Field Assistant','Junior Clerk','Office Superintendent','Programme Officer','Section Officer','Accounts Officer','Data Assistant','District Coordinator','Training Officer','Under Secretary','Deputy Director','Director']
topics=['Public Service Ethics','File Management','Citizen Service Delivery','Financial Management','Information Security','Data Protection','Public Procurement','Project Planning','Office Communication','Performance Monitoring','Disaster Readiness','Digital Governance','Leadership','Grievance Redressal','Inclusive Services','Budget Planning','Records Management','Health Administration','Team Development','Policy Analysis','Public Infrastructure','Climate Resilience','Workplace Safety','Stakeholder Engagement']
first='Ananya Anjali Asha Arjun Aditya Ajay Abhay Arvind Abhishek Amrita Akhil Aarti Anil Ayesha Bhavna Bharat Bina Bhaskar Charu Chetan Deepa Deepak Dev Dinesh Divya Farah Fatima Gaurav Geeta Hema Harish Isha Imran Ishaan Jaya Jyoti John Kavya Kiran Karthik Kabir Kunal Lakshmi Lata Lavanya Mahesh Manisha Meera Madhav Mehul Megha Manoj Neha Nitin Nisha Omar Pallavi Priya Pooja Prakash Rahul Ravi Ritu Rohit Raghav Rani Rakesh Sahana Sanjay Sameer Saira Sakshi Shalini Shreya Sneha Suman Sunil Swati Tejas Usha Vani Vivek Vikram Varsha Vijay Yusuf Zoya'.split()
last='Rao Nair Sharma Patel Singh Das Kulkarni Menon Jain Joshi Verma Gupta Roy Iyer Reddy Mehta Bhat Shetty Gowda Mishra Kumar Devi Thomas Paul Dutta Sen Desai Pandey Saxena Khan Dasgupta Chandra Ghosh Bose Kaur Malhotra Naik Shah Patil Yadav Nanda Ali Hussain Rani Prasad Nayak Sinha Choudhury Kapoor Pillai Lal Mathur George Mishra Dubey Banerjee Babu Raj Joshi Saha'.split()
for i,region in enumerate(regions,1):
    put('regions',i,region,'State' if i<=28 else 'Union Territory')
    for j,sector in enumerate(sectors):
        m=(i-1)*10+j+1
        put('mdos',m,i,f'{region} • {sector} Division',sector)
        for k in range(5):
            put('offices',(m-1)*5+k+1,m,f'{sector} Unit {k+1:02}', 'Regional' if k==0 else 'Field')
for i,role in enumerate(roles,1):
    put('roles',i,role,'A' if i>=9 else 'B' if i>=4 else 'C')
    for j in range(6):put('role_competencies',(i-1)*6+j+1,i,((i-1)*2+j)%24+1,1+(i-1)//4)
for i,topic in enumerate(topics,1):put('competencies',i,topic,['Behavioural','Functional','Domain'][i%3])
for i in range(1,49):put('providers',i,'Demo '+sectors[i%10]+f' Academy {i:02}',pick(['Training Institute','University','Department']),'2023-11-10')
course_langs=list(dict.fromkeys(['English','Hindi']+langs))
catalog={};units={};books={};marks={};paths={}
for i in range(1,1201):
    topic=(i-1)%24+1;level=((i-1)//24)%3+1;lang=course_langs[((i-1)//72)%len(course_langs)]
    title=topics[topic-1]+' • '+['Foundation','Practitioner','Advanced'][level-1]+f' / Edition {(i-1)//(72*len(course_langs))+1}'
    catalog.setdefault((lang,topic),[]).append(i);books[i]=(topic,level)
    unit=[num(6,29) for _ in range(5)];units[i]=unit
    put('courses',i,num(1,48),title,lang,sum(unit),pick(['Self-paced']*5+['Blended']),'2024-01-01')
    put('course_competencies',i,i,topic,level);marks[i]=pick([60,65,70,75,80]);put('assessments',i,i,marks[i],3)
    put('course_reviews',i,i,'Approved','2023-12-20')
    for j,name in enumerate(['Introduction','Key concepts','Field scenario','Practical exercise','Recap']):put('modules',5*(i-1)+j+1,i,j+1,name,unit[j])
for i,role in enumerate(roles,1):
    put('learning_paths',i,i,role+' • Capacity building plan',2026)
    paths[i]=[pick(catalog[('English',((i-1)*2+j)%24+1)]) for j in range(6)]
    for j,b in enumerate(paths[i]):put('path_courses',(i-1)*6+j+1,i,b,j+1)
put('notice_versions',1,'v1','2024-01-01');put('notice_versions',2,'v2','2026-06-01')
days=[(dt.date(2024,1,1)+dt.timedelta(days=i)).isoformat() for i in range(1200)]
today=days.index('2026-12-18');jan=days.index('2026-01-01');june=days.index('2026-06-01')
E=M=A=C=F=L=T=R=Q=P=0
for i in range(1,N+1):
    reg=pick([11,14,26,4,23,13,28,7,1,24,32]) if r.random()<.51 else num(1,36)
    m=(reg-1)*10+num(1,10);office=(m-1)*5+num(1,5);role=pick([1,2,2,3,4,4,4,5,5,6,7,7,8,9,10,11,12])
    lang=pick(['English','English','Hindi',langs[reg-1],langs[reg-1]])
    start=num(0,today-45);email=f'official.{i:06}@example.invalid';status='Inactive' if i%17==0 else 'Active'
    put('officials',i,f'SIM-{i:06}',pick(first)+' '+pick(last),email,f'+91-XXXXX-{i%100000:05}',reg,lang,days[start],status)
    if start<jan-100 and i%7==0:
        P+=1;put('postings',P,i,(m-1)*5+(office%5)+1,role,days[start],days[jan-1]);poststart=jan
    else:poststart=start
    P+=1;put('postings',P,i,office,role,days[poststart],None)
    assignment=max(jan,start);put('plan_assignments',i,i,role,days[assignment],days[assignment+90])
    state='Withdrawn' if i%7==0 else 'Declined' if i%5==0 else 'Granted'
    put('consent_records',i,i,1 if start<june else 2,'Optional course recommendations',state,days[start],days[start+28] if state=='Withdrawn' else None)
    if (state=='Granted' and i%4==0 and status=='Active') or i%140==0:
        Q+=1;put('notification_queue',Q,i,'Email','Optional course recommendations',days[today+2],'Queued')
    if i%13==0:
        T+=1;day=num(start,today);closed=day+num(1,22);ok=closed<=today and T%8!=0
        put('support_tickets',T,i,pick(['Login','Certificate','Profile approval','Learning path','Language']),days[day],days[closed] if ok else None,'Resolved' if ok else 'Open')
    if i%80==0:
        R+=1;day=num(start,today);ok=R%5!=0 and day+10<=today
        put('rights_requests',R,i,pick(['Access','Correction','Erasure','Grievance']),days[day],days[day+10] if ok else None,'Closed' if ok else 'Open')
    for j in range(num(1,5)):
        L+=1;put('login_events',L,i,pick(['Android','Android','Desktop','Desktop','iOS']),'192.0.2.'+str(num(1,254)),days[num(start,today)],'Failed' if L%24==0 else 'Success')
    if i<=800:
        put('training_claims',i,i,100*num(250,3500),'Card 4111111111111111' if i%4==1 else f'TRAIN-{i:06}',days[start+12])
        put('claim_audit_logs',i,i,'Test payment card 4111111111111111' if i%4==1 else 'Claim received',days[start+12])
    if i<=500:put('legacy_contacts',i,i,email,'Old newsletter export')
    if i<=250:put('legacy_verification',i,i,'DEMO_DISABLED',days[start])
    if i<=1000:put('import_errors',i,f'BATCH-{(i-1)//100+1}','Card 4111111111111111' if i==999 else 'Unmapped office',days[start])
    if i%41==0:continue
    selected=paths[role][:num(2,6)].copy()
    target=len(selected)+num(1,8)
    while len(selected)<target:
        b=pick(catalog[(lang,num(1,24))])
        if b not in selected:selected.append(b)
    for b in selected:
        E+=1;plan=b in paths[role];day=num(assignment if plan else start,today)
        nd=min(5,pick([0,1,2,3,4]+[5]*10),today-day)
        for j in range(nd):
            M+=1;put('module_progress',M,E,(b-1)*5+j+1,units[b][j]+num(0,9),days[day+j+1])
        flag='Not started' if nd==0 else 'In progress' if nd<5 else 'Awaiting assessment'
        finish=None
        if nd==5 and day+6<=today and r.random()<.94:
            for a in range(1,4):
                if day+5+a>today:break
                score=min(100,num(45,100)+(a-1)*7);ok=score>=marks[b]
                A+=1;attempt=days[day+5+a];put('assessment_attempts',A,E,b,a,score,int(ok),attempt)
                if ok:
                    flag='Completed';finish=attempt;C+=1
                    put('certificates',C,E,A,f'CERT-{C:06}',finish)
                    put('competency_awards',C,C,*books[b],finish)
                    if r.random()<.46:
                        F+=1;put('feedback',F,E,pick([1,2,3,3,4,4,4,5,5,5]),pick(['Content','Narration','Relevance','Examples','Pacing']),finish)
                    break
                flag='Retry available' if a<3 else 'Attempts exhausted'
        put('enrolments',E,i,b,days[day],'Assigned' if plan else 'Self enrolled',flag,nd*20,finish)
    if i%20000==0:print(i,E,M,flush=True)
for tab in tables:flush(tab)
c.commit()
for key in ('enrolments.official_id','enrolments.course_id','module_progress.enrolment_id','assessment_attempts.enrolment_id','certificates.enrolment_id','postings.official_id','login_events.official_id','consent_records.official_id','notification_queue.official_id'):
    a,b=key.split('.');c.execute(f'CREATE INDEX ix_{a}_{b} ON {a}({b})')
c.commit();print("verifying",flush=True)
assert c.execute("PRAGMA quick_check").fetchone()[0]=='ok'
assert not c.execute('PRAGMA foreign_key_check').fetchone()
print({a:c.execute(f'select count(*) from {a}').fetchone()[0] for a in tables},flush=True)
c.close()
