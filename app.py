import os,json,sqlite3,hmac,hashlib,time,urllib.request
from urllib.parse import parse_qsl
from fastapi import FastAPI,HTTPException,Header
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
app=FastAPI(); DB=os.getenv('DB_PATH','wellness.db'); TOKEN=os.getenv('BOT_TOKEN',''); ADMIN=os.getenv('ADMIN_KEY',''); CHAT=os.getenv('ADMIN_CHAT_ID','')
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, created INTEGER, contact TEXT, message TEXT, status TEXT DEFAULT "new")'); return c
def request(url,data,headers={}):
 r=urllib.request.Request(url,json.dumps(data).encode(),{'Content-Type':'application/json',**headers}); return json.load(urllib.request.urlopen(r,timeout=25))
def auth(init):
 if not TOKEN: raise HTTPException(503,'Bot not configured')
 try:
  d=dict(parse_qsl(init)); sig=d.pop('hash'); secret=hmac.new(b'WebAppData',TOKEN.encode(),hashlib.sha256).digest(); check=hmac.new(secret,'\n'.join(f'{k}={v}' for k,v in sorted(d.items())).encode(),hashlib.sha256).hexdigest()
  if not hmac.compare_digest(sig,check) or not 0<=time.time()-int(d['auth_date'])<86400: raise ValueError()
  return json.loads(d['user'])
 except Exception: raise HTTPException(401,'Invalid Telegram session')
class Lead(BaseModel):
 contact:str=Field(min_length=1,max_length=100); message:str=Field(max_length=500); consent:bool=False
@app.post('/api/leads')
def lead(x:Lead,x_telegram_init:str=Header('')):
 auth(x_telegram_init)
 if not x.consent: raise HTTPException(400,'Consent required')
 with db() as c: i=c.execute('INSERT INTO leads(created,contact,message) VALUES(?,?,?)',(int(time.time()),x.contact,x.message)).lastrowid
 notified=False
 if CHAT:
  try: notified=request(f'https://api.telegram.org/bot{TOKEN}/sendMessage',{'chat_id':CHAT,'text':f'Coral Wellness: новая заявка #{i}. Откройте CRM.'}).get('ok',False)
  except Exception: pass
 return {'id':i,'notified':notified}
def admin(key):
 if not ADMIN or not hmac.compare_digest(key,ADMIN): raise HTTPException(401,'Unauthorized')
@app.get('/api/admin/leads')
def leads(x_admin_key:str=Header('')):
 admin(x_admin_key)
 with db() as c:return [dict(r) for r in c.execute('SELECT * FROM leads ORDER BY id DESC')]
@app.patch('/api/admin/leads/{i}')
def status(i:int,status:str,x_admin_key:str=Header('')):
 admin(x_admin_key)
 if status not in ['new','contacted','closed']:raise HTTPException(400,'Invalid status')
 with db() as c:c.execute('UPDATE leads SET status=? WHERE id=?',(status,i))
 return {'ok':True}
@app.delete('/api/admin/leads/{i}')
def delete(i:int,x_admin_key:str=Header('')):
 admin(x_admin_key)
 with db() as c:c.execute('DELETE FROM leads WHERE id=?',(i,))
 return {'ok':True}
class Question(BaseModel):
 question:str=Field(min_length=1,max_length=500); lang:str='ru'
@app.post('/api/ask')
def ask(x:Question,x_telegram_init:str=Header('')):
 auth(x_telegram_init); key=os.getenv('OPENAI_API_KEY')
 if not key:raise HTTPException(503,'AI not configured')
 allowed={'catalog','delivery','order','consultation','ingredients'}
 if x.question not in allowed:raise HTTPException(400,'Choose a supported topic')
 try:
  r=request('https://api.openai.com/v1/chat/completions',{'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'max_tokens':300,'messages':[{'role':'system','content':'Answer in '+('English' if x.lang=='en' else 'Russian')+'. You are a store navigation assistant. Only explain how to use catalog, official store https://coral.club/7362690.html and contact @coralzhuk. No medical advice, no supplement recommendations, no invented ingredients, prices, delivery terms or benefits. Refer to official labels. Disclose affiliate link.'},{'role':'user','content':x.question}]},{'Authorization':'Bearer '+key});return {'answer':r['choices'][0]['message']['content']}
 except Exception:raise HTTPException(502,'AI unavailable')
@app.get('/api/health')
def health():return {'status':'ok'}
app.mount('/',StaticFiles(directory='public',html=True),name='public')
