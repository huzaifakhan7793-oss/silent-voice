import os, sqlite3, secrets, hashlib, hmac, time, sys
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, redirect, session, flash
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
RESOURCE_DIR=Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
DATA_DIR=Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'SilentVoice'
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB=str(DATA_DIR / 'silentvoice.db'); KF=str(DATA_DIR / 'secret.key')
app=Flask(__name__, template_folder=str(RESOURCE_DIR / 'templates'), static_folder=str(RESOURCE_DIR / 'static'));  app.secret_key=os.environ.get('SV_SESSION_SECRET',secrets.token_hex(32)); app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax')
def key():
 if not os.path.exists(KF): open(KF,'wb').write(AESGCM.generate_key(256))
 return open(KF,'rb').read()
K=key()
def con():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def hashpw(p,s=None):
 s=s or secrets.token_bytes(16); return s.hex()+':'+hashlib.pbkdf2_hmac('sha256',p.encode(),s,240000).hex()
def checkpw(p,v):
 try: s,h=v.split(':'); return hmac.compare_digest(hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),240000).hex(),h)
 except: return False
def encrypt(t):
 n=secrets.token_bytes(12); return n+AESGCM(K).encrypt(n,t.encode(),None)
def decrypt(b): return AESGCM(K).decrypt(b[:12],b[12:],None).decode()
def audit(c,a,d):
 r=c.execute('SELECT hash FROM audit ORDER BY id DESC LIMIT 1').fetchone(); prev=r['hash'] if r else 'GENESIS'; ts=int(time.time()); digest=hashlib.sha256(f'{ts}|{a}|{d}|{prev}'.encode()).hexdigest(); c.execute('INSERT INTO audit(ts,action,detail,prev_hash,hash) VALUES(?,?,?,?,?)',(ts,a,d,prev,digest))
def init():
 c=con(); c.executescript("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,password_hash TEXT,role TEXT); CREATE TABLE IF NOT EXISTS complaints(id INTEGER PRIMARY KEY,tracking TEXT UNIQUE,category TEXT,ciphertext BLOB,status TEXT,reply TEXT,created INTEGER); CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,ts INTEGER,action TEXT,detail TEXT,prev_hash TEXT,hash TEXT);")
 if not c.execute('SELECT 1 FROM users WHERE username=?',('admin',)).fetchone(): c.execute('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)',('admin',hashpw('Admin123!'),'admin'))
 c.commit(); c.close()
init()
@app.template_filter('dt')
def dt(v):
 try:return datetime.fromtimestamp(int(v)).strftime('%d %b %Y, %H:%M')
 except:return str(v)
@app.after_request
def headers(r):
 r.headers['X-Content-Type-Options']='nosniff'; r.headers['X-Frame-Options']='DENY'; r.headers['Referrer-Policy']='no-referrer'; r.headers['Content-Security-Policy']="default-src 'self'; style-src 'self'; frame-ancestors 'none'"; return r
@app.route('/')
def home():return render_template('home.html')
@app.route('/submit',methods=['GET','POST'])
def submit():
 if request.method=='POST':
  body=request.form.get('complaint','').strip(); category=request.form.get('category','General')[:60]
  if not body or len(body)>5000: flash('Enter a complaint up to 5,000 characters.'); return render_template('submit.html')
  code=secrets.token_urlsafe(9).upper(); c=con(); c.execute('INSERT INTO complaints(tracking,category,ciphertext,status,reply,created) VALUES(?,?,?,?,?,?)',(code,category,encrypt(body),'Submitted','',int(time.time()))); audit(c,'submission',code); c.commit(); c.close(); return render_template('submitted.html',code=code)
 return render_template('submit.html')
@app.route('/track',methods=['GET','POST'])
def track():
 r=None
 if request.method=='POST':
  c=con(); r=c.execute('SELECT tracking,status,reply,created FROM complaints WHERE tracking=?',(request.form.get('code','').strip().upper(),)).fetchone(); c.close()
 return render_template('track.html',result=r)
@app.route('/admin',methods=['GET','POST'])
def login():
 if session.get('admin'):return redirect('/dashboard')
 if request.method=='POST':
  c=con(); u=c.execute('SELECT * FROM users WHERE username=?',(request.form.get('username',''),)).fetchone()
  if u and checkpw(request.form.get('password',''),u['password_hash']) and u['role']=='admin': session.clear();session['admin']=True;audit(c,'login','admin');c.commit();c.close();return redirect('/dashboard')
  c.close();flash('Invalid login')
 return render_template('login.html')
@app.route('/dashboard')
def dashboard():
 if not session.get('admin'):return redirect('/admin')
 c=con(); rows=c.execute('SELECT * FROM complaints ORDER BY created DESC').fetchall(); out=[]
 for r in rows:
  try:b=decrypt(r['ciphertext'])
  except:b='Decryption error'
  out.append(dict(id=r['id'],tracking=r['tracking'],category=r['category'],body=b,status=r['status'],reply=r['reply']))
 c.close();return render_template('dashboard.html',rows=out)
@app.route('/update/<int:i>',methods=['POST'])
def update(i):
 if not session.get('admin'):return redirect('/admin')
 s=request.form.get('status','Submitted'); s=s if s in ['Submitted','Under Review','Resolved','Rejected'] else 'Submitted'; reply=request.form.get('reply','')[:1000]; c=con();c.execute('UPDATE complaints SET status=?,reply=? WHERE id=?',(s,reply,i));audit(c,'update',str(i));c.commit();c.close();flash('Updated');return redirect('/dashboard')
@app.route('/crypto-demo')
def crypto():
 if not session.get('admin'):return redirect('/admin')
 sample='Synthetic sample complaint text.'; b=encrypt(sample); tam=bytearray(b);tam[-1]^=1
 try:AESGCM(K).decrypt(bytes(tam[:12]),bytes(tam[12:]),None); verdict='Unexpected success'
 except:verdict='Tampering detected: authentication check failed'
 pw='campus123'; digest=hashlib.sha256(pw.encode()).hexdigest(); found=next((x for x in ['password','admin123','campus123','welcome'] if hashlib.sha256(x.encode()).hexdigest()==digest),None)
 return render_template('crypto.html',sample=sample,cipher=b.hex(),plain=decrypt(b),tamper=verdict,digest=digest,cracked=found)
@app.route('/attack-demo')
def attack():
 if not session.get('admin'):return redirect('/admin')
 return render_template('attack.html')
@app.route('/audit')
def auditview():
 if not session.get('admin'):return redirect('/admin')
 c=con();rows=c.execute('SELECT * FROM audit ORDER BY id DESC').fetchall();forward=list(reversed(rows));prev='GENESIS';ok=True
 for r in forward:
  p=f"{r['ts']}|{r['action']}|{r['detail']}|{prev}"
  if r['prev_hash']!=prev or hashlib.sha256(p.encode()).hexdigest()!=r['hash']:ok=False;break
  prev=r['hash']
 c.close();return render_template('audit.html',rows=rows,ok=ok)
@app.route('/logout')
def logout():session.clear();return redirect('/')
if __name__=='__main__':app.run(host='127.0.0.1',port=5000,debug=False)
