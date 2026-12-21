import os, random, joblib, sqlite3, json
from flask import Flask, render_template, request, session, redirect, jsonify, flash
from jinja2 import DictLoader
app = Flask(__name__); app.secret_key = os.environ.get("SECRET_KEY", "tatasurya-dt-dev"); KKM = 70
def muat():
    try: return joblib.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.joblib"))
    except Exception: import train_model; return train_model.train()   # dilatih ulang jika versi scikit-learn berbeda
MODEL = muat()
DB = os.environ.get("DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "siswa.db"))
def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS siswa(nis TEXT PRIMARY KEY, nama TEXT, progres TEXT DEFAULT '{}')"); return c
def simpan():  # simpan progres siswa agar bisa dilanjutkan saat masuk lagi
    with db() as c: c.execute("UPDATE siswa SET progres=? WHERE nis=?", (json.dumps({k: session[k] for k in ("dibaca", "lat", "hasil") if k in session}), session["nis"]))

SUB = {  # sumber: buku IPA kelas VII Bab 7 Tata Surya
 "anggota": ("Anggota tata surya", "#F5B700", ["Tata surya adalah kumpulan benda langit (Matahari, planet, dan benda langit lain) yang bergerak mengelilingi Matahari karena pengaruh gravitasi dan medan magnet Matahari.", "Ada 8 planet: Merkurius, Venus, Bumi, Mars, Jupiter, Saturnus, Uranus, Neptunus.", "Urutan dari terkecil ke terbesar: Merkurius, Mars, Venus, Bumi, Neptunus, Uranus, Saturnus, Jupiter.", "1 SA (satuan astronomi) = 150 juta km, yaitu jarak rata-rata Bumi–Matahari."]),
 "dalam": ("Planet dalam", "#1A9A94", ["Merkurius: terdekat dengan Matahari (0,39 SA), tanpa satelit, siang 350 °C dan malam −170 °C; rotasi 59 hari, revolusi 88 hari.", "Venus: 0,72 SA, tanpa satelit, suhu ±480 °C, rotasi 243 hari, revolusi 225 hari; berotasi berlawanan arah sehingga Matahari terbit di barat.", "Bumi: 1 SA, rotasi 23 jam 56 menit, revolusi 365,25 hari, satelit: Bulan, suhu rata-rata 22 °C, ±70% permukaan berupa lautan.", "Mars: 1,52 SA, tampak kemerahan, revolusi 687 hari, dua satelit: Deimos dan Fobos."]),
 "luar": ("Planet luar", "#E8A87C", ["Jupiter: terbesar (diameter 139.500 km), 5,2 SA, rotasi 9 jam 50 menit, revolusi 11,86 tahun; Ganymede adalah satelit terbesar di tata surya.", "Saturnus: bercincin es dan batuan, 9,5 SA, revolusi 29,5 tahun, satelit terbesar Titan.", "Uranus: 19,2 SA, revolusi 84 tahun, biru kehijauan karena metana, satelit terbesar Titania.", "Neptunus: terjauh (30,07 SA), revolusi 164,8 tahun, biru karena metana, satelit terbesar Triton."]),
 "benda": ("Asteroid, meteor, komet", "#7A8BB5", ["Asteroid: planet kecil berbatuan yang berada di antara orbit Mars dan Jupiter; Ceres yang pertama ditemukan (1801).", "Meteoroid: pecahan batuan asteroid yang melayang di antariksa.", "Meteor (\"bintang jatuh\"): meteoroid yang terbakar di atmosfer Bumi. Meteorit: sisa meteor yang sampai ke permukaan Bumi.", "Komet: inti dari debu, gas, dan es; ekornya selalu menjauhi Matahari akibat angin Matahari. Komet Halley muncul tiap ±75–76 tahun."]),
 "gravitasi": ("Gaya gravitasi Newton", "#C77DFF", ["Semua benda langit saling tarik-menarik; benda bermassa lebih besar (Matahari) menarik benda lain.", "Planet mengelilingi Matahari karena gaya gravitasi Matahari; tanpa gravitasi, planet akan bergerak lurus.", "Rumus Newton: F = G·M·m / r² (r = jarak antara Matahari dan planet).", "Makin jauh jarak (r), makin kecil gaya gravitasinya."]),
}
LAT = [("anggota", "Tata surya bergerak mengelilingi Matahari karena pengaruh...", ["Gaya gravitasi Matahari", "Angin Matahari", "Gaya gesek", "Gaya magnet Bumi"], 0),
 ("dalam", "Planet yang tidak memiliki satelit alami adalah...", ["Merkurius dan Venus", "Bumi dan Mars", "Mars dan Jupiter", "Saturnus dan Uranus"], 0),
 ("luar", "Satelit terbesar Jupiter (dan terbesar di tata surya) adalah...", ["Titan", "Ganymede", "Triton", "Titania"], 1),
 ("benda", "Benda langit kecil berbatuan di antara orbit Mars dan Jupiter adalah...", ["Komet", "Meteor", "Asteroid", "Satelit"], 2),
 ("gravitasi", "Jika tidak ada gravitasi Matahari, planet akan bergerak...", ["Tetap mengorbit", "Lurus meninggalkan orbit", "Berhenti seketika", "Jatuh ke Matahari"], 1)]
Q = [("anggota", "Jumlah planet dalam tata surya yang telah diketahui saat ini adalah...", ["7", "8", "9", "10"], 1),
 ("anggota", "Planet terkecil di tata surya adalah...", ["Mars", "Venus", "Merkurius", "Bumi"], 2),
 ("dalam", "Planet dengan suhu ±480 °C dan Matahari terbit di barat adalah...", ["Merkurius", "Venus", "Mars", "Bumi"], 1),
 ("dalam", "Dua satelit alami Mars adalah...", ["Titan dan Triton", "Io dan Europa", "Deimos dan Fobos", "Bulan dan Fobos"], 2),
 ("luar", "Planet terbesar di tata surya adalah...", ["Saturnus", "Jupiter", "Neptunus", "Uranus"], 1),
 ("luar", "Warna biru kehijauan Uranus disebabkan oleh gas...", ["Oksigen", "Nitrogen", "Metana", "Karbon dioksida"], 2),
 ("benda", "Meteoroid yang terbakar di atmosfer dan tampak seperti bintang jatuh disebut...", ["Meteorit", "Meteor", "Komet", "Asteroid"], 1),
 ("benda", "Ekor komet selalu mengarah...", ["Mendekati Matahari", "Searah gerak komet", "Menjauhi Matahari", "Tidak menentu"], 2),
 ("gravitasi", "Planet mengelilingi Matahari karena adanya...", ["Gaya dorong planet", "Gaya gesek", "Gaya gravitasi Matahari", "Gaya magnet Bumi"], 2),
 ("gravitasi", "Menurut F = G·M·m/r², jika jarak r makin jauh, gaya gravitasi...", ["Makin kecil", "Makin besar", "Tetap", "Menjadi nol"], 0)]
MOTIVASI = {"Sedang": ["Kamu sudah di jalur yang benar. Sedikit lagi, kamu bisa mencapai nilai terbaik!", "Hebat, kamu lulus! Terus berlatih agar pemahamanmu makin kuat."], "Tinggi": ["Luar biasa! Pemahamanmu sudah sangat baik. Pertahankan semangat belajarmu!", "Keren! Kamu menguasai tata surya. Jadilah teman belajar bagi yang lain."], "Rendah": ["Tidak apa-apa, belajar adalah proses. Baca lagi materinya, kamu pasti bisa!"]}

def siap(): return len(session.get("dibaca", [])) == len(SUB)
@app.before_request
def guard():
    if request.endpoint not in ("login", "daftar", "static") and "nama" not in session: return redirect("/login")
@app.context_processor
def ctx(): return dict(lock={"kuis": session.get("lat") is None, "hasil": "hasil" not in session, "rekomendasi": "hasil" not in session})
def kunci(pesan, ke): flash(pesan, "lock"); return redirect(ke)

def norm(t): return " ".join(t.split()).casefold()
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nama, nis = request.form.get("nama", "").strip(), request.form.get("nis", "").strip(); r = db().execute("SELECT * FROM siswa WHERE nis=?", (nis,)).fetchone()
        if not r: flash("Kamu belum terdaftar. Silakan daftar dulu.", "err"); return redirect("/login")
        if norm(r["nama"]) != norm(nama): flash("Nama lengkap tidak sesuai dengan NIS yang terdaftar.", "err"); return redirect("/login")
        session.clear(); session.update(nis=nis, nama=r["nama"], dibaca=[]); session.update(json.loads(r["progres"] or "{}")); return redirect("/")
    return render_template("login.html")
@app.route("/daftar", methods=["GET", "POST"])
def daftar():
    if request.method == "POST":
        nama, nis = " ".join(request.form.get("nama", "").split()), request.form.get("nis", "").strip(); err = None
        if not (nama and nis): err = "Nama lengkap dan NIS wajib diisi."
        else:
            try:
                with db() as c: c.execute("INSERT INTO siswa(nis,nama) VALUES(?,?)", (nis, nama))
            except sqlite3.IntegrityError: err = "NIS sudah terdaftar. Silakan masuk."
        if err: flash(err, "err"); return redirect("/daftar")
        flash("Pendaftaran berhasil. Silakan masuk dengan nama lengkap dan NIS.", "ok"); return redirect("/login")
    return render_template("daftar.html")
@app.route("/logout")
def logout(): session.clear(); return redirect("/login")
@app.route("/")
def index():
    n = len(session["dibaca"]); L = session.get("lat") is not None
    langkah = [("1. Materi (baca semua subbab)", "/materi", True), ("2. Latihan 5 soal", "/latihan", n == len(SUB)), ("3. Kuis 10 soal", "/kuis", L), ("4. Hasil", "/hasil", "hasil" in session), ("5. Rekomendasi", "/rekomendasi", "hasil" in session)]
    return render_template("index.html", nav="beranda", n=n, tot=len(SUB), langkah=langkah)

@app.route("/materi")
def materi():
    s = request.args.get("s", next((k for k in SUB if k not in session["dibaca"]), "anggota")); s = s if s in SUB else "anggota"
    return render_template("materi.html", nav="materi", SUB=SUB, s=s, dibaca=session["dibaca"], siap=siap())
@app.post("/baca/<s>")
def baca(s):
    if s in SUB and s not in session["dibaca"]: session["dibaca"] = session["dibaca"] + [s]; simpan()
    return redirect("/materi" if not siap() else "/materi?s=" + s)

@app.route("/latihan")
def latihan():
    if not siap(): return kunci("Selesaikan membaca semua subbab materi dulu.", "/materi")
    return render_template("latihan.html", nav="materi", soal=[{"q": q, "o": o} for _, q, o, _ in LAT])
@app.post("/latihan/periksa")
def periksa():
    jw = request.get_json()["jawaban"]; kunci_j = [a for *_, a in LAT]; session["lat"] = sum(int(j == a) for j, a in zip(jw, kunci_j))
    simpan(); return jsonify(kunci=kunci_j, benar=session["lat"])

@app.route("/kuis")
def kuis():
    if not siap(): return kunci("Selesaikan membaca materi dulu.", "/materi")
    if session.get("lat") is None: return kunci("Kerjakan latihan 5 soal dulu sebelum kuis.", "/latihan")
    return render_template("kuis.html", nav="kuis", soal=[{"q": q, "o": o} for _, q, o, _ in Q])
@app.post("/kirim")
def kirim():
    if session.get("lat") is None: return jsonify(ok=False), 403
    d = request.get_json(); dur = min(max(int(d["durasi"]), 10), 3600); ben = {k: 0 for k in SUB}
    for (s, _, _, a), j in zip(Q, d["jawaban"]): ben[s] += int(j == a)
    benar = sum(ben.values()); frac = [ben[k] / 2 for k in SUB]
    pr = MODEL.predict_proba([[benar, *frac, session["lat"], dur]])[0]   # <-- Decision Tree dipanggil di sini
    label = str(MODEL.classes_[pr.argmax()]); skor = benar * 10
    session["hasil"] = dict(benar=benar, skor=skor, lulus=skor >= KKM, frac=frac, dur=dur, label=label, lat=session["lat"], prob={str(c): round(float(p) * 100) for c, p in zip(MODEL.classes_, pr)})
    simpan(); return jsonify(ok=True)
@app.route("/hasil")
def hasil():
    return render_template("hasil.html", nav="hasil", SUB=SUB, h=session["hasil"], KKM=KKM) if "hasil" in session else kunci("Selesaikan kuis dulu untuk melihat hasil.", "/kuis" if session.get("lat") is not None else "/materi")
@app.route("/rekomendasi")
def rekomendasi():
    if "hasil" not in session: return kunci("Selesaikan kuis dulu.", "/materi")
    h = session["hasil"]; ks = list(SUB); weak = sorted([k for i, k in enumerate(ks) if h["frac"][i] < 1], key=lambda k: h["frac"][ks.index(k)])
    return render_template("rekom.html", nav="rekomendasi", SUB=SUB, h=h, weak=weak, KKM=KKM, mot=random.choice(MOTIVASI["Tinggi" if h["label"] == "Tinggi" else "Sedang"]))
@app.post("/ulang")
def ulang(): session.pop("hasil", None); simpan(); return redirect("/kuis")

CSS = """:root{--p:#0B1D3A;--s:#EEF3FB;--a:#F5B700;--t:#1A9A94}*{box-sizing:border-box}body{margin:0;background:var(--s);font:15px Inter,sans-serif;color:var(--p)}h1,h2,h3,.btn,nav{font-family:Poppins,sans-serif}.app{max-width:430px;margin:auto;min-height:100vh;padding:18px 16px 90px}h1{font-size:22px;margin:6px 0 12px}h2{font-size:16px;margin:18px 0 8px}
.card{background:#fff;border-radius:16px;padding:14px;margin:10px 0;border:1px solid #dde5f3}.dark{background:var(--p);color:#fff;border:0}.muted{color:#5b6b86;font-size:13px}a{color:inherit}
.btn{display:block;width:100%;text-align:center;padding:13px;border:0;border-radius:12px;background:var(--a);color:var(--p);font-weight:700;font-size:15px;text-decoration:none;cursor:pointer;margin:8px 0}.btn.alt{background:#E3EAF7}.btn:disabled,.btn.off{opacity:.45;pointer-events:none}
input[type=text],input[type=password]{width:100%;padding:12px;border:1px solid #cdd7ea;border-radius:12px;font:inherit;margin:6px 0}.row{display:flex;justify-content:space-between;align-items:center;gap:8px}.dot{width:12px;height:12px;border-radius:50%;display:inline-block;margin-right:8px}
nav{position:fixed;bottom:0;left:0;right:0;max-width:430px;margin:auto;background:#fff;display:flex;padding:8px 0 10px;box-shadow:0 -2px 12px #0b1d3a14}nav a{text-align:center;font-size:11px;color:#6b7a96;text-decoration:none;flex:1}nav a b{display:block;font-size:18px}nav a.on{color:var(--p);font-weight:700}nav a.on b{color:var(--t)}
.opt{display:flex;gap:10px;align-items:center;padding:12px;margin:8px 0;background:#fff;border:1px solid #cdd7ea;border-radius:12px;cursor:pointer}.opt.sel{background:#DDF3F1;border-color:var(--t)}.opt.ok{background:#D5F2E3;border-color:#2e9d6a}.opt.no{background:#FBDADA;border-color:#d05a5a}.opt input{accent-color:var(--t)}
.bar{height:8px;border-radius:9px;background:#dbe3f2;overflow:hidden}.bar i{display:block;height:100%;background:var(--t)}.timer{background:#E3EAF7;border-radius:9px;padding:3px 10px;font-size:13px}.ring{width:84px;height:84px;border-radius:50%;border:7px solid var(--a);display:flex;align-items:center;justify-content:center;font:700 26px Poppins}
.tip{background:#FFF4D1;border-radius:12px;padding:10px;font-size:13px;margin:10px 0}.warn{background:#FDE6E6}.good{background:#E3F6EC}.chip{padding:6px 10px;border-radius:99px;background:#E3EAF7;display:inline-block;margin:3px;font-size:13px;text-decoration:none}.chip.on{background:var(--p);color:#fff}.chip.done{background:#D5F2E3}li{margin:6px 0}"""
BASE = """<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TataSurya Adaptif</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Poppins:wght@600;700&display=swap" rel="stylesheet"><style>""" + CSS + """</style></head><body><div class="app">{% for c,m in get_flashed_messages(with_categories=true) %}<div class="tip {{ 'good' if c=='ok' else 'warn' }}">{{ '🔒 ' if c=='lock' }}{{m}}</div>{% endfor %}{% block c %}{% endblock %}</div>
{% if nav %}<nav>{% for k,i,n,u in [('beranda','⌂','Beranda','/'),('materi','▤','Materi','/materi'),('kuis','✓','Kuis','/kuis'),('hasil','▥','Hasil','/hasil'),('rekomendasi','★','Rekomendasi','/rekomendasi')] %}<a href="{{u}}" class="{{ 'on' if nav==k }}"><b>{{ '🔒' if lock.get(k) else i }}</b>{{n}}</a>{% endfor %}</nav>{% endif %}
<script>const $=id=>document.getElementById(id);{% block js %}{% endblock %}</script></body></html>"""
T = {"b": BASE,
"login.html": """{% extends 'b' %}{% block c %}<div class="card dark" style="margin-top:40px"><h1>TataSurya Adaptif</h1><span class="muted" style="color:#cdd7ea">Belajar IPA sesuai kemampuanmu</span></div><form method="post" class="card"><h2>Masuk siswa</h2><input type="text" name="nama" placeholder="Nama lengkap" required><input type="text" name="nis" placeholder="NIS" required><button class="btn">Masuk</button><div class="muted" style="text-align:center">Belum terdaftar? <a href="/daftar"><b>Daftar dulu</b></a></div></form>{% endblock %}""",
"daftar.html": """{% extends 'b' %}{% block c %}<div class="card dark" style="margin-top:30px"><h1>Daftar siswa</h1><span class="muted" style="color:#cdd7ea">Cukup isi nama lengkap dan NIS</span></div><form method="post" class="card"><input type="text" name="nama" placeholder="Nama lengkap" required><input type="text" name="nis" placeholder="NIS" required><button class="btn">Daftar</button><div class="muted" style="text-align:center">Sudah terdaftar? <a href="/login"><b>Masuk</b></a></div></form>{% endblock %}""",
"index.html": """{% extends 'b' %}{% block c %}<h1>Halo, {{ session.nama }}!<br>Mau belajar apa hari ini?</h1><div class="card dark"><h2 style="margin-top:0">Misi: Jelajahi Tata Surya</h2><span class="muted" style="color:#cdd7ea">Materi {{n}}/{{tot}} subbab dibaca · KKM {{ 70 }}</span><a class="btn" href="/materi">{{ 'Mulai belajar' if n==0 else 'Lanjutkan' }}</a></div>
<h2>Langkah belajar</h2>{% for t,u,ok in langkah %}<a class="card row" href="{{u}}" style="text-decoration:none"><b>{{t}}</b><span>{{ '▶' if ok else '🔒' }}</span></a>{% endfor %}<a class="btn alt" href="/logout">Keluar</a>{% endblock %}""",
"materi.html": """{% extends 'b' %}{% block c %}<h1>{{ SUB[s][0] }}</h1><div>{% for k,v in SUB.items() %}<a class="chip {{ 'on' if k==s else 'done' if k in dibaca }}" href="/materi?s={{k}}">{{ '✓ ' if k in dibaca }}{{ v[0] }}</a>{% endfor %}</div>
<div class="card"><ul>{% for p in SUB[s][2] %}<li>{{p}}</li>{% endfor %}</ul></div>{% if s not in dibaca %}<form method="post" action="/baca/{{s}}"><button class="btn">Saya sudah membaca ✓</button></form>{% else %}<div class="tip good">Subbab ini sudah dibaca ✓</div>{% endif %}
<a class="btn {{ '' if siap else 'off' }}" href="/latihan">{{ 'Lanjut ke latihan' if siap else '🔒 Baca semua subbab dulu ('+dibaca|length|string+'/5)' }}</a>{% endblock %}""",
"latihan.html": """{% extends 'b' %}{% block c %}<h1>Latihan (5 soal)</h1><div class="muted">Latihan belum dinilai KKM; hasilnya membantu sistem membaca kemampuanmu.</div><div id="w"></div><div class="tip" id="sk" style="display:none"></div><button class="btn" id="cek">Periksa jawaban</button><a class="btn off" id="lanjut" href="/kuis">Lanjut ke kuis</a>{% endblock %}
{% block js %}const Q={{ soal|tojson }};let A=Array(5).fill(-1),done=false;function r(k){$('w').innerHTML=Q.map((q,i)=>`<div class="card"><b>${i+1}. ${q.q}</b>${q.o.map((o,j)=>`<label class="opt ${k?(j==k[i]?'ok':A[i]==j?'no':''):A[i]==j?'sel':''}"><input type="radio" name="q${i}" ${A[i]==j?'checked':''} ${done?'disabled':''} onchange="A[${i}]=${j};r()">${o}</label>`).join('')}</div>`).join('')}
$('cek').onclick=()=>{if(A.includes(-1))return alert('Jawab semua soal dulu.');fetch('/latihan/periksa',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({jawaban:A})}).then(x=>x.json()).then(d=>{done=true;r(d.kunci);$('sk').style.display='block';$('sk').textContent=`Benar ${d.benar} dari 5 soal.`;$('cek').style.display='none';$('lanjut').classList.remove('off')})};r()
{% endblock %}""",
"kuis.html": """{% extends 'b' %}{% block c %}<div class="row"><h1>Kuis tata surya</h1><span class="timer" id="tm">15:00</span></div><div class="muted" id="no"></div><div class="bar"><i id="bar"></i></div><h2 id="q" style="font-size:18px;margin:18px 0"></h2><div id="opts"></div><div class="row"><button class="btn alt" id="prev">Kembali</button><button class="btn" id="next"></button></div>{% endblock %}
{% block js %}const Q={{ soal|tojson }};let i=0,t=900,t0=Date.now(),A=Array(Q.length).fill(-1),sent=false;
function show(){const q=Q[i];$('no').textContent=`Soal ${i+1} dari ${Q.length}`;$('bar').style.width=(i+1)/Q.length*100+'%';$('q').textContent=q.q;$('opts').innerHTML=q.o.map((o,k)=>`<label class="opt ${A[i]==k?'sel':''}"><input type="radio" name="o" ${A[i]==k?'checked':''} onchange="A[i]=${k};show()">${o}</label>`).join('');$('prev').disabled=i==0;$('next').textContent=i==Q.length-1?'Kirim jawaban':'Selanjutnya'}
function kirim(){if(sent)return;sent=true;fetch('/kirim',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({jawaban:A,durasi:Math.round((Date.now()-t0)/1000)})}).then(()=>location='/hasil')}
$('prev').onclick=()=>{i--;show()};$('next').onclick=()=>{if(i<Q.length-1){i++;show()}else if(!A.includes(-1)||confirm('Masih ada soal belum dijawab. Kirim sekarang?'))kirim()};
setInterval(()=>{t--;$('tm').textContent=`${String(t/60|0).padStart(2,'0')}:${String(t%60).padStart(2,'0')}`;if(t<=0)kirim()},1000);show(){% endblock %}""",
"hasil.html": """{% extends 'b' %}{% block c %}<h1>Hasil belajar</h1><div class="card dark row"><div class="ring">{{ h.skor }}</div><div style="flex:1;margin-left:12px">{{ h.benar }} benar dan {{ 10-h.benar }} salah dari 10 soal<br><b style="color:{{ '#7ee0a8' if h.lulus else '#ff9a9a' }}">{{ 'Lulus (≥ KKM '+KKM|string+')' if h.lulus else 'Belum mencapai KKM '+KKM|string }}</b></div></div>
<div class="tip"><b>Prediksi AI (Decision Tree): kemampuan {{ h.label|lower }}</b><br>{% for k,v in h.prob.items() %}{{k}} {{v}}%{{ ' · ' if not loop.last }}{% endfor %}</div><h2>Skor per subbab</h2>
{% for k,v in SUB.items() %}<div class="muted">{{ v[0] }} — {{ (h.frac[loop.index0]*100)|round|int }}%</div><div class="bar" style="margin-bottom:8px"><i style="width:{{ h.frac[loop.index0]*100 }}%"></i></div>{% endfor %}<a class="btn" href="/rekomendasi">Lihat rekomendasi</a>{% endblock %}""",
"rekom.html": """{% extends 'b' %}{% block c %}<h1>Rekomendasi belajarmu</h1>
{% if h.lulus %}<div class="tip good"><b>🎉 Selamat, {{ session.nama }}! Nilaimu {{ h.skor }} (di atas KKM {{ KKM }}).</b><br>{{ mot }}</div><h2>Penguatan materi</h2>{% for k,v in SUB.items() %}<div class="card"><b>{{ v[0] }}</b><br><span class="muted">{{ v[2][1] }}</span></div>{% endfor %}{% if weak %}<div class="tip">Masih bisa kamu perkuat: {% for k in weak %}<a href="/materi?s={{k}}">{{ SUB[k][0] }}</a>{{ ', ' if not loop.last }}{% endfor %}.</div>{% endif %}
{% else %}<div class="tip warn"><b>Nilaimu {{ h.skor }}, belum mencapai KKM {{ KKM }}.</b><br>Semangat! Pelajari kembali materi yang belum kamu pahami lalu ulangi kuis.</div><h2>Materi yang perlu diulang</h2>{% for k in weak %}<div class="card"><b>{{ SUB[k][0] }}</b> <span class="muted">(benar {{ (h.frac[SUB.keys()|list|index(k)]*2)|int }} dari 2)</span><ul>{% for p in SUB[k][2] %}<li>{{p}}</li>{% endfor %}</ul><a class="btn alt" href="/materi?s={{k}}">Buka materi ini</a></div>{% endfor %}{% endif %}
<form method="post" action="/ulang"><button class="btn alt">Ulangi kuis</button></form>{% endblock %}"""}
app.jinja_loader = DictLoader(T); app.jinja_env.filters["index"] = lambda l, x: l.index(x)
if __name__ == "__main__": app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
