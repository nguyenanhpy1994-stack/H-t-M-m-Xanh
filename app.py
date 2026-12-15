import os, sqlite3, secrets, zipfile, io, pathlib
from flask import Flask, request, session, redirect, abort, send_file, render_template_string, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY') or secrets.token_hex(32); app.config.update(MAX_CONTENT_LENGTH=50*1024*1024,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax')
ROOT=pathlib.Path(os.environ.get('DATA_DIR','data')).resolve(); ROOT.mkdir(exist_ok=True); (ROOT/'uploads').mkdir(exist_ok=True)
def db():
 c=sqlite3.connect(ROOT/'site.db'); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.executescript('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE,password TEXT,role TEXT); CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY,title TEXT,category TEXT,age TEXT,topic TEXT,description TEXT,kind TEXT,source TEXT,cover TEXT,public INTEGER DEFAULT 1,featured INTEGER DEFAULT 0,plays INTEGER DEFAULT 0,ord INTEGER DEFAULT 0); CREATE TABLE IF NOT EXISTS favorites(uid INTEGER,item INTEGER, UNIQUE(uid,item)); CREATE TABLE IF NOT EXISTS history(uid INTEGER,item INTEGER,stamp TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY,v TEXT);')
 if not c.execute('SELECT 1 FROM settings WHERE k="seeded"').fetchone():
  for i,t in enumerate(['Vườn táo chữ cái','Hộp quà bí mật','Tìm mẹ cho con','Sắp xếp theo quy tắc','Bé vui học toán','Bé tìm hình giống nhau','Ai thông minh hơn','Ghép đôi kỳ diệu','Bé khám phá thế giới động vật','Vòng quay may mắn','Thử tài ghi nhớ','Bé học chữ số']):
   c.execute('INSERT INTO items(title,category,age,topic,description,kind,source,cover,featured) VALUES(?,?,?,?,?,?,?,?,?)',(t,['Làm quen chữ cái','Khám phá khoa học','Khám phá khoa học','Làm quen với toán','Làm quen với toán'][min(i,4)],'4–5 tuổi','Thế giới động vật' if i in [2,8] else 'Trường mầm non','Trò chơi luyện tập tương tác','demo',str(i),'',int(i<4)))
  c.execute('INSERT INTO settings VALUES("seeded","1")')
 if os.environ.get('ADMIN_EMAIL') and os.environ.get('ADMIN_PASSWORD'):
  c.execute('INSERT OR IGNORE INTO users(email,password,role) VALUES(?,?,"admin")',(os.environ['ADMIN_EMAIL'].lower(),generate_password_hash(os.environ['ADMIN_PASSWORD'])))
CATS=['Trang chủ','Kho game','Làm quen với toán','Làm quen chữ cái','Khám phá khoa học','Văn học','Âm nhạc','Tạo hình','Kỹ năng sống','Video giáo dục','Bài giảng điện tử','Học liệu tải về']; ICONS=['🏡','🎮','🔢','🔤','🔍','📖','🎵','🎨','💗','🎬','🖥️','📁']; AGES=['24–36 tháng','3–4 tuổi','4–5 tuổi','5–6 tuổi']; TOPICS=['Trường mầm non','Bản thân','Gia đình','Nghề nghiệp','Thế giới động vật','Thế giới thực vật – Tết mùa xuân','Giao thông','Nước và hiện tượng tự nhiên','Quê hương, đất nước, Bác Hồ','Các ngày lễ, ngày hội']
def user():
 with db() as c:return c.execute('SELECT * FROM users WHERE id=?',(session.get('uid'),)).fetchone()
def admin():
 if not user() or user()['role']!='admin':abort(403)
def csrf():
 if request.form.get('csrf')!=session.get('csrf'):abort(400)
@app.before_request
def before():
 session.setdefault('csrf',secrets.token_hex(24))
 if request.method=='POST':csrf()
def settings():
 with db() as c:return dict(c.execute('SELECT k,v FROM settings').fetchall())
BASE='''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{s.get('name','Mầm xanh số')}}</title><style>
*{box-sizing:border-box}body{margin:0;font:16px system-ui,sans-serif;color:#40504e;background:linear-gradient(125deg,#fff4fa,#eee9ff,#dffaf2);min-height:100vh}header{position:sticky;top:0;z-index:5;background:#ffffffed;padding:12px 5%;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;border-bottom:1px solid #e5d9ef}a{color:#386b61;text-decoration:none}button,.btn{display:inline-block;border:0;border-radius:16px;background:#d2f5df;color:#235b45;padding:12px 17px;font:inherit;font-weight:700;cursor:pointer}button:hover,.btn:hover{filter:brightness(.96);transform:translateY(-2px)}main{max-width:1200px;margin:auto;padding:24px}.hero{text-align:center;padding:30px 10px}.hero img{width:145px;animation:bob 3s infinite ease-in-out}@keyframes bob{50%{transform:translateY(-10px)}}h1{font-size:clamp(40px,7vw,84px);margin:0;color:#4ebc91;text-shadow:0 3px white,0 6px #b7e5d5,0 9px #a4c9dc;letter-spacing:-2px}h2{color:#7553a0}input,select,textarea{font:inherit;border:1px solid #ded8e9;border-radius:13px;padding:12px;background:white;max-width:100%}form{margin:8px 0}.filters{display:flex;gap:8px;flex-wrap:wrap}.filters input{flex:1;min-width:180px}.nav,.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(145px,1fr))}.nav a,.card,.story{background:#ffffffc9;border:1px solid #e4d8f1;border-radius:24px;padding:18px;box-shadow:0 7px 20px #9a85b315}.nav a{text-align:center;font-weight:700}.nav a:hover{transform:scale(1.04)}.nav span{display:block;font-size:38px;filter:drop-shadow(0 4px 3px #c7b5ea)}.grid{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}.cover{width:100%;aspect-ratio:16/9;border-radius:16px;background:linear-gradient(135deg,#c6f5d7,#e7d8ff,#ffe0ed);display:grid;place-items:center;font-size:65px;object-fit:cover}.story{text-align:center;margin:30px 0;padding:32px}.story p{max-width:800px;margin:15px auto;line-height:1.8}footer{text-align:center;padding:30px;background:#ffffff99}label{display:block;margin:8px 0}label input,label select,label textarea{display:block;width:100%}iframe{width:100%;height:65vh;border:0;background:white;border-radius:20px}.inline{display:inline}small{color:#716580}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}body.reduce *{animation:none!important} .hero img.banner{width:100%;display:block;animation:none;border-radius:28px;box-shadow:0 12px 36px #438c4830}.hero{padding:0 0 18px}.hero h2{color:#287c43;margin:18px 0 8px}.nav{grid-template-columns:repeat(6,minmax(0,1fr));margin:20px 0}.nav a{transition:transform .2s;background:linear-gradient(150deg,#fff,#f2fff0);padding:18px 8px}.nav span{font-size:42px}.filters input[name=q]{flex-basis:100%;font-size:18px;padding:18px}.story img,header img{border-radius:25%;mix-blend-mode:multiply}.story{background:linear-gradient(135deg,#fffdf0,#f0fff2)}body{background:linear-gradient(125deg,#fff5f8,#f0edff,#dff9ed)}@media(max-width:700px){main{padding:12px}.nav{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.nav a{font-size:13px}.nav span{font-size:30px}.hero img.banner{border-radius:16px}header{padding:8px 12px}header .btn{padding:8px;font-size:13px}.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.card{padding:12px}.card .btn,.card button{font-size:12px;padding:8px}.filters select{max-width:48%}} </style><header><a href="/"><img src="/static/mascot.webp" width="42" style="vertical-align:middle"> <b>{{s.get('name','Mầm xanh số')}}</b></a><nav>{% if u %}{{u.email}} {% if u.role=='admin' %}<a class="btn" href="/admin">Quản trị</a>{% endif %}<a class="btn" href="/account">Cá nhân</a><form class="inline" method="post" action="/logout"><input type="hidden" name="csrf" value="{{token}}"><button>Đăng xuất</button></form>{% else %}<a class="btn" href="/login">Đăng nhập</a> <a class="btn" href="/register">Đăng ký</a>{% endif %}</nav></header><main>BODY</main><footer>🌱 {{s.get('name','Mầm xanh số')}}<p style="font-size:19px;color:#386b61">Người sáng lập website: <strong>{{s.get('author') or 'Cô Nhật Ánh'}}</strong></p> {{s.get('contact','')}}<p>Không yêu cầu trẻ đăng ký để chơi công khai. Tài khoản lưu email và lịch sử hoạt động. Chỉ chia sẻ học liệu có quyền sử dụng.</p><button onclick="document.body.classList.toggle('reduce')">Giảm chuyển động</button></footer></html>'''
def page(body,**kw):return render_template_string(BASE.replace('BODY',body),s=settings(),u=user(),token=session['csrf'],cats=CATS,icons=ICONS,ages=AGES,topics=TOPICS,**kw)
@app.route('/')
def home():
 q=request.args.get('q',''); cat=request.args.get('cat',''); age=request.args.get('age',''); topic=request.args.get('topic',''); sql='SELECT * FROM items WHERE public=1'; args=[]
 for field,val in [('category',cat),('age',age),('topic',topic)]:
  if val and val not in ['Trang chủ','Kho game']:sql+=' AND '+field+'=?';args.append(val)
 if cat=='Kho game':sql+=' AND kind!="file"'
 if q:sql+=' AND (title LIKE ? OR description LIKE ? OR topic LIKE ? OR age LIKE ?)';args.extend(['%'+q+'%']*4)
 with db() as c:items=c.execute(sql+' ORDER BY featured DESC,ord,id',args).fetchall()
 return page('''<section class="hero"><img class="banner" src="/static/banner.webp" alt="Học cùng Hạt Mầm Xanh"><h2>{{s.get('slogan','Gieo mầm tri thức – Ươm mầm sáng tạo')}}</h2><b>HẠT MẦM SỐ</b><p>Nơi những hạt mầm yêu thương bắt đầu hành trình lớn khôn!</p></section><form class="filters"><input name="q" value="{{q}}" placeholder="Tìm tên trò chơi, chủ đề hoặc học liệu…"><input type="hidden" name="cat" value="{{cat}}"><select name="age"><option value="">Mọi độ tuổi</option>{% for a in ages %}<option {% if a==age %}selected{% endif %}>{{a}}</option>{% endfor %}</select><select name="topic"><option value="">Mọi chủ đề</option>{% for t in topics %}<option {% if t==topic %}selected{% endif %}>{{t}}</option>{% endfor %}</select><button>Tìm kiếm</button></form><div class="nav">{% for c in cats %}<a href="/?cat={{c|urlencode}}"><span>{{icons[loop.index0]}}</span>{{c}}</a>{% endfor %}</div><h2>{{cat or 'Trò chơi nổi bật'}}</h2><div class="grid">{% for i in items %}<article class="card">{% if i.cover %}<img class="cover" src="/asset/{{i.cover}}">{% else %}<div class="cover">{{['🍎','🎁','🐥','🔶','🔢','🧩'][i.id%6]}}</div>{% endif %}<h3>{{i.title}}</h3><small>{{i.age}} · {{i.category}} · {{i.plays}} lượt</small><p>{{i.description}}</p><a class="btn" href="/play/{{i.id}}">{{'Xem học liệu' if i.kind=='file' else 'Chơi ngay'}}</a> <form class="inline" method="post" action="/favorite/{{i.id}}"><input type="hidden" name="csrf" value="{{token}}"><button aria-label="Yêu thích">♡</button></form> <button onclick="navigator.clipboard.writeText(location.origin+'/play/{{i.id}}').then(()=>alert('Đã sao chép liên kết')).catch(()=>prompt('Sao chép liên kết',location.origin+'/play/{{i.id}}'))">Chia sẻ</button></article>{% else %}<p>Chưa có học liệu phù hợp.</p>{% endfor %}</div><section class="story"><img width="110" src="/static/mascot.webp"><h2>Câu chuyện của chúng tôi</h2><i>Gieo yêu thương – Ươm mầm tri thức – Chắp cánh tương lai</i><p>{{s.get('story','Website được xây dựng từ mong muốn mang đến cho trẻ những giờ học vui vẻ, sáng tạo và đầy trải nghiệm. Mỗi trò chơi, mỗi học liệu là một món quà nhỏ giúp trẻ khám phá thế giới, phát triển tư duy và nuôi dưỡng niềm yêu thích học tập. Đây cũng là nơi giáo viên có thể tìm kiếm, chia sẻ và lan tỏa những ý tưởng giáo dục sáng tạo trong thời đại chuyển đổi số.')}}</p></section>''',items=items,q=q,cat=cat,age=age,topic=topic)
@app.route('/<mode>',methods=['GET','POST'])
def auth(mode):
 if mode not in ['login','register']:abort(404)
 error=''
 if request.method=='POST':
  email=request.form['email'].strip().lower(); pw=request.form['password']
  with db() as c:
   if mode=='register':
    if len(pw)<10:error='Mật khẩu tối thiểu 10 ký tự.'
    else:
     try:c.execute('INSERT INTO users(email,password,role) VALUES(?,?,"member")',(email,generate_password_hash(pw)));return redirect('/login')
     except sqlite3.IntegrityError:error='Email đã tồn tại.'
   else:
    u=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
    if u and check_password_hash(u['password'],pw):session.clear();session['uid']=u['id'];return redirect('/')
    error='Thông tin đăng nhập không đúng.'
 return page('''<section class="card"><h2>{{'Đăng nhập' if mode=='login' else 'Đăng ký'}}</h2><p>{{error}}</p><form method="post"><input type="hidden" name="csrf" value="{{token}}"><label>Email<input type="email" name="email" required></label><label>Mật khẩu<input type="password" name="password" required></label><button>Tiếp tục</button></form></section>''',mode=mode,error=error)
@app.post('/logout')
def logout():session.clear();return redirect('/')
def item(id):
 with db() as c:i=c.execute('SELECT * FROM items WHERE id=?',(id,)).fetchone()
 if not i or (not i['public'] and not(user() and user()['role']=='admin')):abort(404)
 return i
@app.post('/favorite/<int:id>')
def favorite(id):
 item(id);u=user()
 if not u:return redirect('/login')
 with db() as c:
  if c.execute('SELECT 1 FROM favorites WHERE uid=? AND item=?',(u['id'],id)).fetchone():c.execute('DELETE FROM favorites WHERE uid=? AND item=?',(u['id'],id))
  else:c.execute('INSERT INTO favorites VALUES(?,?)',(u['id'],id))
 return redirect('/account')
@app.get('/account')
def account():
 u=user()
 if not u:return redirect('/login')
 with db() as c:f=c.execute('SELECT items.* FROM items JOIN favorites ON items.id=favorites.item WHERE uid=? AND public=1',(u['id'],)).fetchall();h=c.execute('SELECT items.*,stamp FROM items JOIN history ON items.id=history.item WHERE uid=? AND public=1 ORDER BY stamp DESC LIMIT 50',(u['id'],)).fetchall()
 return page('<h2>Yêu thích</h2>{% for i in f %}<p><a href="/play/{{i.id}}">{{i.title}}</a></p>{% endfor %}<h2>Lịch sử</h2>{% for i in h %}<p>{{i.stamp}} · <a href="/play/{{i.id}}">{{i.title}}</a></p>{% endfor %}',f=f,h=h)
@app.get('/play/<int:id>')
def play(id):
 i=item(id);u=user()
 with db() as c:
  c.execute('UPDATE items SET plays=plays+1 WHERE id=?',(id,))
  if u:c.execute('INSERT INTO history(uid,item) VALUES(?,?)',(u['id'],id))
 return page('''<a href="/">← Kho học liệu</a><h2>{{i.title}}</h2>{% if i.kind=='file' %}<a class="btn" href="/download/{{i.id}}">Tải xuống</a>{% else %}<button onclick="document.querySelector('iframe').requestFullscreen()">Toàn màn hình</button>{% if i.kind=='url' %}<a class="btn" href="{{i.source}}" target="_blank" rel="noopener">Mở trang gốc</a>{% endif %}<iframe sandbox="allow-scripts" allowfullscreen src="{{i.source if i.kind=='url' else '/demo/'+i.source if i.kind=='demo' else '/game/'+i.id|string+'/'+i.source}}"></iframe>{% endif %}''',i=i)
@app.get('/download/<int:id>')
def download(id):
 i=item(id)
 if i['kind']!='file':abort(404)
 return send_file(ROOT/'uploads'/i['source'],as_attachment=True)
@app.get('/asset/<name>')
def asset(name):
 if pathlib.Path(name).suffix.lower() not in ['.png','.jpg','.jpeg','.webp']:abort(404)
 return send_file(ROOT/'uploads'/secure_filename(name))
@app.get('/game/<int:id>/<path:name>')
def game(id,name):
 i=item(id)
 if i['kind']!='html':abort(404)
 base=(ROOT/'uploads'/str(id)).resolve();p=(base/name).resolve()
 if not p.is_relative_to(base) or not p.is_file():abort(404)
 r=send_file(p);r.headers['Content-Security-Policy']="sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval' data: blob: *; style-src 'unsafe-inline' data: *; img-src data: blob: *; media-src data: blob: *; connect-src 'none'; form-action 'none'; frame-ancestors 'self'";return r
@app.route('/admin',methods=['GET','POST'])
def dashboard():
 admin()
 with db() as c:
  if request.method=='POST':
   action=request.form['action']
   if action=='settings':
    for k in ['name','slogan','story','author','contact']:c.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',(k,request.form.get(k,'')))
   elif action=='delete':c.execute('DELETE FROM items WHERE id=?',(request.form['id'],))
   elif action=='toggle':c.execute('UPDATE items SET public=1-public WHERE id=?',(request.form['id'],))
   elif action=='add':
    f=request.files.get('file');source=request.form.get('url','');kind='url'; cover='';pic=request.files.get('cover')
    if pic and pic.filename:
     ext=pathlib.Path(pic.filename).suffix.lower()
     if ext not in ['.png','.jpg','.jpeg','.webp']:abort(400)
     cover=secrets.token_hex(12)+ext;pic.save(ROOT/'uploads'/cover)
    if f and f.filename:kind='html' if pathlib.Path(f.filename).suffix.lower() in ['.html','.zip'] else 'file'
    elif not source.startswith('https://'):abort(400)
    id=c.execute('INSERT INTO items(title,category,age,topic,description,kind,source,cover,featured,ord) VALUES(?,?,?,?,?,?,?,?,?,?)',tuple(request.form[k] for k in ['title','category','age','topic','description'])+(kind,source,cover,int('featured' in request.form),int(request.form.get('ord',0)))).lastrowid
    if f and f.filename:
     ext=pathlib.Path(f.filename).suffix.lower()
     if kind=='html':
      dest=ROOT/'uploads'/str(id);dest.mkdir(exist_ok=True)
      if ext=='.zip':
       z=zipfile.ZipFile(f); entries=z.infolist()
       if len(entries)>1000 or sum(x.file_size for x in entries)>100*1024*1024:abort(400)
       for x in entries:
        p=(dest/x.filename).resolve()
        if not p.is_relative_to(dest.resolve()):abort(400)
        if not x.is_dir():p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(x))
       candidates=list(dest.rglob('index.html'))
       if not candidates:abort(400,'ZIP cần index.html')
       source=str(candidates[0].relative_to(dest))
      else:source='index.html';f.save(dest/source)
     else:
      if ext not in ['.pdf','.docx','.doc','.pptx','.ppt','.png','.jpg','.jpeg','.mp4','.mp3','.webp']:abort(400)
      source=secrets.token_hex(12)+ext;f.save(ROOT/'uploads'/source)
     c.execute('UPDATE items SET source=? WHERE id=?',(source,id))
   elif action=='edit':c.execute('UPDATE items SET title=?,description=?,category=?,age=?,topic=?,ord=?,featured=? WHERE id=?',tuple(request.form[k] for k in ['title','description','category','age','topic','ord'])+(int('featured' in request.form),request.form['id']))
   return redirect('/admin')
  items=c.execute('SELECT * FROM items ORDER BY ord,id').fetchall();users=c.execute('SELECT email,role FROM users').fetchall()
 return page('''<h2>Quản trị học liệu</h2><section class="card"><h3>Thêm nội dung</h3><form method="post" enctype="multipart/form-data"><input type="hidden" name="csrf" value="{{token}}"><input type="hidden" name="action" value="add"><label>Tên<input name="title" required></label><label>Mô tả<textarea name="description"></textarea></label><label>Danh mục<select name="category">{% for c in cats[2:] %}<option>{{c}}</option>{% endfor %}</select></label><label>Độ tuổi<select name="age">{% for a in ages %}<option>{{a}}</option>{% endfor %}</select></label><label>Chủ đề<select name="topic">{% for t in topics %}<option>{{t}}</option>{% endfor %}</select></label><label>File HTML, ZIP hoặc học liệu<input type="file" name="file"></label><label>Hoặc URL HTTPS<input name="url" type="url"></label><label>Ảnh bìa<input type="file" name="cover" accept="image/png,image/jpeg,image/webp"></label><label>Thứ tự<input type="number" name="ord" value="0"></label><label><input type="checkbox" name="featured"> Nổi bật</label><button>Thêm nội dung</button></form></section><h2>Danh sách · {{items|length}} nội dung</h2>{% for i in items %}<details class="card"><summary>{{i.title}} · {{i.plays}} lượt · {{'Công khai' if i.public else 'Ẩn'}}</summary><form method="post"><input type="hidden" name="csrf" value="{{token}}"><input type="hidden" name="id" value="{{i.id}}"><input name="title" value="{{i.title}}"><textarea name="description">{{i.description}}</textarea>{% for field,options in [('category',cats[2:]),('age',ages),('topic',topics)] %}<select name="{{field}}">{% for a in options %}<option {% if i[field]==a %}selected{% endif %}>{{a}}</option>{% endfor %}</select>{% endfor %}<input type="number" name="ord" value="{{i.ord}}"><label><input type="checkbox" name="featured" {% if i.featured %}checked{% endif %}>Nổi bật</label><button name="action" value="edit">Lưu</button> <button name="action" value="toggle">Ẩn / hiện</button> <button name="action" value="delete" onclick="return confirm('Xóa nội dung?')">Xóa</button></form></details>{% endfor %}<section class="card"><h2>Cài đặt</h2><form method="post"><input type="hidden" name="csrf" value="{{token}}"><input type="hidden" name="action" value="settings">{% for k,label,default in [('name','Tên','Mầm xanh số'),('slogan','Slogan','Gieo mầm tri thức – Ươm mầm sáng tạo'),('story','Giới thiệu',''),('author','Tác giả',''),('contact','Liên hệ','')] %}<label>{{label}}<textarea name="{{k}}">{{s.get(k,default)}}</textarea></label>{% endfor %}<button>Lưu cài đặt</button></form></section><h2>Thành viên</h2>{% for a in users %}<p>{{a.email}} · {{a.role}}</p>{% endfor %}''',items=items,users=users)
@app.get('/demo/<int:n>')
def demo(n):return send_file(pathlib.Path(__file__).parent/'static'/'demo.html')
if __name__=='__main__':app.run(host='127.0.0.1',port=8000)
