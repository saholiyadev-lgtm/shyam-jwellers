"""Shyam Jewellers live bhav. Koi install ni jarur nathi.
Chalavo: python shyam_jewellers.py   pachhi kholo http://localhost:8000
"""
import json, os, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FEED = "https://bcast.{}:7768/VOTSBroadcastStreaming/Services/xml/GetLiveRateByTemplateID/{}"
BANSHREE = FEED.format("banshreebullion.com", "banshree")
JKSONS = FEED.format("jksons.in", "jksons")
DATA = {"mcx": [], "mcx_at": 0, "khapat": [], "khapat_at": 0, "bill": [], "bill_at": 0, "spot": None, "inr": None}

def feed_rows(text):
    """Darek line: ID, naam, kharid, vechan, uncho, nicho (tab thi alag)"""
    out = {}
    for line in text.splitlines():
        p = [x.strip() for x in line.split("\t") if x.strip()]
        if len(p) >= 4:
            out[p[1].upper()] = p[2:]
    return out

def num(v):
    try:
        return float(v)
    except ValueError:
        return None

def row(name, v, range_=False):
    r = {"name": name, "buy": num(v[0]), "sell": num(v[1])}
    if range_ and len(v) >= 4:
        r["high"], r["low"] = num(v[2]), num(v[3])
    return r if r["sell"] is not None else None

def pick(feed, wanted, range_=False):
    found = []
    for start, label in wanted:
        for key, v in feed.items():
            if key.startswith(start):  # "2-JAN" jevi tarikh pachhal hoy to pan chale
                r = row(label, v, range_)
                if r:
                    found.append(r)
                break
    return found

def read_banshree(text):
    f = feed_rows(text)
    mcx = pick(f, [("GOLD COSTING", "ગોલ્ડ કોસ્ટિંગ"), ("GOLD FUTURE", "ગોલ્ડ ફ્યુચર")], True)
    khapat = pick(f, [("GOLD 999 IMP RETAIL", "ગોલ્ડ 999 ઈમ્પોર્ટેડ (અંદાજિત)"),
                      ("GOLD 999 LOCAL RETAIL", "ગોલ્ડ 999 લોકલ (અંદાજિત)")])
    spot = next((num(v[1]) for k, v in f.items() if k == "GOLD SPOT"), None)
    inr = next((num(v[1]) for k, v in f.items() if k.startswith("INR")), None)
    out = {"spot": spot, "inr": inr}
    if mcx:
        out.update(mcx=mcx, mcx_at=time.time())
    if khapat:
        out.update(khapat=khapat, khapat_at=time.time())
    return out

def read_jksons(text):
    bill = pick(feed_rows(text), [("GLD 999 IMP AMD", "ગોલ્ડ 999 અમદાવાદ (T+1)"),
                                  ("GLD 999 IMP RJT", "ગોલ્ડ 999 રાજકોટ (T+1)")])
    for r in bill:
        r["buy"] = None  # JK Sons site fakt ek rate batave chhe
    return {"bill": bill, "bill_at": time.time()} if bill else {}

def poll(url, reader):
    logged = 0
    while True:
        try:
            req = urllib.request.Request(url + "?_=%d" % (time.time() * 1000), headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=5) as res:
                DATA.update(reader(res.read().decode("utf-8", "replace")))
        except Exception as e:
            if time.time() - logged > 60:
                logged = time.time()
                print("Error:", url, e)
        time.sleep(1)

PORT = int(os.environ.get("PORT", 8000))
HOST = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"

PAGE = """<!doctype html><html lang="gu"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Shyam Jewellers</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@1,700&family=Noto+Sans+Gujarati:wght@400;700&display=swap" rel="stylesheet">
<style>
body{margin:0;background:#fff;color:#2b1220;font-family:'Noto Sans Gujarati',sans-serif}
main{max-width:640px;margin:auto;padding:16px}
svg{display:block;width:100%;max-width:440px;margin:auto}
.call{background:#7a0f35;color:#fff;border-radius:14px;padding:12px;text-align:center}
.call a{display:inline-block;margin:4px 6px;color:#ffe39a;font-weight:700;text-decoration:none}
.spot{display:flex;gap:10px;margin:14px 0;text-align:center}
.spot div{flex:1;background:#fff6de;border:1px solid #d9a441;border-radius:10px;padding:8px}
.spot b{display:block;font-size:1.3rem}
h2{margin:24px 0 8px;color:#7a0f35}#bill h2,h2+#bill th{color:#fff}
table{width:100%;border-collapse:collapse;box-shadow:0 3px 14px #7a0f3522}
th{background:#7a0f35;color:#fff}#bill th{background:#0b5d4b}
td,th{padding:11px 8px;text-align:right;border-bottom:1px solid #f0e2c0}
td:first-child,th:first-child{text-align:left}
td b{font-size:1.25rem}.up{color:#08752f}.down{color:#c01818}
small{display:block;opacity:.75}
</style><main>
<svg viewBox="0 0 440 190" role="img" aria-label="Shyam Jewellers">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#c8922b"/><stop offset=".5" stop-color="#8a5a0a"/><stop offset="1" stop-color="#c8922b"/></linearGradient></defs>
<path fill="none" stroke="url(#g)" stroke-width="10" stroke-linecap="round" d="M108 34C92 8 36 16 40 50C44 80 104 76 100 108C96 140 34 140 26 112C20 92 44 92 48 108C56 146 130 142 210 132S350 112 418 130"/>
<g fill="url(#g)" font-family="'Playfair Display',Georgia,serif" font-style="italic" font-weight="700">
<text x="108" y="108" font-size="96">hyam</text><text x="205" y="180" font-size="34">Jewellers</text></g></svg>
<div class="call">કોઈ પણ ડીલ કરવી હોય તો સંપર્ક કરો<br>
<a href="tel:+919428259119">મહેન્દ્રભાઈ 9428259119</a>
<a href="tel:+919427439154">શૈલેષભાઈ 9427439154</a>
<a href="tel:+919427439149">હસાભાઈ 9427439149</a></div>
<div class="spot"><div>ગોલ્ડ સ્પોટ ($) <b id="spot">–</b></div><div>USD/INR <b id="inr">–</b></div></div>
<h2>MCX ભાવ</h2><div id="mcx">લોડ થાય છે…</div>
<h2>ખપવાના ભાવ</h2><div id="khapat">લોડ થાય છે…</div>
<h2>બિલના ભાવ</h2><div id="bill">લોડ થાય છે…</div>
</main><script>
const old={};
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function cell(k,v){if(v==null)return '–';
 const p=old[k];old[k]={v,c:!p?'':v>p.v?'up':v<p.v?'down':p.c};
 return `<b class="${old[k].c}">${v.toLocaleString('en-IN')}</b>`}
function table(id,rows,at,now){
 let h='<table><tr><th>વિગત<th>ખરીદ<th>વેચાણ</tr>';
 for(const r of rows){h+=`<tr><td>${esc(r.name)}${r.low?`<small>નીચો ${r.low} / ઊંચો ${r.high}</small>`:''}<td>${cell(id+r.name+'b',r.buy)}<td>${cell(id+r.name+'s',r.sell)}</tr>`}
 try{ // chhello bhav browser ma yaad rakho
  if(rows.length)localStorage.setItem(id,JSON.stringify({rows,at}));
  else{const l=JSON.parse(localStorage.getItem(id));if(l){rows=l.rows;at=l.at;
   h='<table><tr><th>વિગત<th>ખરીદ<th>વેચાણ</tr>';for(const r of rows)h+=`<tr><td>${esc(r.name)}<td>${r.buy?.toLocaleString('en-IN')??'–'}<td>${r.sell.toLocaleString('en-IN')}</tr>`}}
 }catch(e){}
 const stale=now-at>20;
 document.getElementById(id).innerHTML=rows.length?h+'</table>'+(stale?'<small>⚠ '+new Date(at*1000).toLocaleTimeString('en-IN')+' નો જૂનો ભાવ છે, ડીલ પહેલાં ફોન કરો</small>':''):'ભાવ લોડ થાય છે…';
}
async function tick(){
 try{const d=await (await fetch('/data')).json();
  table('mcx',d.mcx,d.mcx_at,d.now);table('khapat',d.khapat,d.khapat_at,d.now);table('bill',d.bill,d.bill_at,d.now);
  spot.textContent=d.spot??'–';inr.textContent=d.inr??'–';
 }catch(e){mcx.textContent=khapat.textContent=bill.textContent='સર્વર બંધ છે'}
 setTimeout(tick,1000)}
tick();
</script></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/data":
            body, kind = json.dumps({**DATA, "now": time.time()}), "application/json"
        else:
            body, kind = PAGE, "text/html"
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass

def main():
    for url, reader in ((BANSHREE, read_banshree), (JKSONS, read_jksons)):
        threading.Thread(target=poll, args=(url, reader), daemon=True).start()
    print("Port:", PORT)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

if __name__ == "__main__":
    main()
