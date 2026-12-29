"""Shyam Jewellers live bhav (tamara computer par chale)
Ek vaar:  pip install playwright   ane   playwright install chromium
Chalavo:  python shyam_jewellers.py     pachhi kholo http://localhost:8000
"""
import base64, json, os, re, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BANSHREE = "https://www.banshreebullion.com/"
JKSONS = "https://jksons.in/"
DATA = {"mcx": [], "mcx_at": 0, "khapat": [], "bill": [], "spot": None, "inr": None, "khapat_at": 0, "bill_at": 0}
NUM = re.compile(r"^\d[\d,]*(\.\d+)?$")

def tokens(text):
    return [t.strip() for t in re.split(r"[\n\t|]+", text) if t.strip()]

def numbers_after(tok, i, limit=4):
    out = []
    for t in tok[i + 1:]:
        if t == "-":
            out.append(None)
        elif NUM.match(t):
            out.append(float(t.replace(",", "")))
        else:
            break
        if len(out) == limit:
            break
    return out

def parse_banshree(text):
    tok, rows, spot, inr = tokens(text), [], None, None
    for i, t in enumerate(tok):
        u, n = t.upper(), numbers_after(tok, i)
        if not n:
            continue
        if u in ("GOLD COSTING", "GOLD FUTURE") and len(n) >= 2:
            name = "ગોલ્ડ કોસ્ટિંગ" if u.endswith("COSTING") else "ગોલ્ડ ફ્યુચર"
            rows.append({"name": name, "buy": n[0], "sell": n[1],
                         "low": n[2] if len(n) > 2 else None, "high": n[3] if len(n) > 3 else None})
        elif u == "GOLD SPOT":
            spot = n[0]
        elif u.startswith("INR"):
            inr = n[0]
    return rows, spot, inr

def parse_retail(text):
    found = {}
    for kind, price in re.findall(r"(IMP|LOCAL)\s+RETAIL(?:\s*\([^)]*\))?[\s|\-]*(\d{5,7})", text, re.I):
        found.setdefault(kind.upper(), float(price))
    names = {"IMP": "ગોલ્ડ 999 ઈમ્પોર્ટેડ (અંદાજિત)", "LOCAL": "ગોલ્ડ 999 લોકલ (અંદાજિત)"}
    return [{"name": names[k], "buy": None, "sell": v} for k, v in found.items()]

def parse_jksons(text):
    found = {}
    for city, price in re.findall(r"GLD\s*999\s+IMP\s+(AMD|RJT)\s+T\s*\+\s*1[\s|\-]*(\d{5,7})", text, re.I):
        found.setdefault(city.upper(), float(price))
    names = {"AMD": "ગોલ્ડ 999 અમદાવાદ (T+1)", "RJT": "ગોલ્ડ 999 રાજકોટ (T+1)"}
    return [{"name": names[c], "buy": None, "sell": v} for c, v in found.items()]

PASSWORD = os.environ.get("SITE_PASSWORD", "")
PORT = int(os.environ.get("PORT", 8000))
HOST = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"

PAGE = """<!doctype html><html lang="gu"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Shyam Jewellers</title>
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
<h2>ખપાવના ભાવ</h2><div id="khapat">લોડ થાય છે…</div>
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
 const stale=now-at>20;
 document.getElementById(id).innerHTML=rows.length?h+'</table>'+(stale?'<small>⚠ ભાવ જૂનો છે, ડીલ પહેલાં ફોન કરો</small>':''):'ભાવ મળ્યો નથી';
}
async function tick(){
 try{const d=await (await fetch('/data')).json();
  table('mcx',d.mcx,d.mcx_at,d.now);table('khapat',d.khapat,d.khapat_at,d.now);table('bill',d.bill,d.bill_at,d.now);
  spot.textContent=d.spot??'–';inr.textContent=d.inr??'–';
 }catch(e){mcx.textContent=khapat.textContent=bill.textContent='સર્વર બંધ છે'}
 setTimeout(tick,2000)}
tick();
</script></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        key = base64.b64encode(f"shyam:{PASSWORD}".encode()).decode()
        if PASSWORD and self.headers.get("Authorization") != "Basic " + key:
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="Shyam"')
            self.end_headers()
            return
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
    from playwright.sync_api import sync_playwright
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if HOST == "0.0.0.0" and not PASSWORD:
        raise SystemExit("SITE_PASSWORD set karo")
    print("Port:", PORT)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--disable-dev-shm-usage", "--no-sandbox"])
        pages = {u: browser.new_page() for u in (BANSHREE, JKSONS)}
        for page in pages.values():  # memory bachavva
            page.route("**/*", lambda r: r.abort() if r.request.resource_type in ("image", "media", "font") else r.continue_())
        loaded = {u: 0 for u in pages}
        while True:
            for url, page in pages.items():
                try:
                    if time.time() - loaded[url] > 300:  # 5 minute e reload
                        page.goto(url, timeout=30000)
                        loaded[url] = time.time()
                        page.wait_for_timeout(4000)
                    text = page.inner_text("body")
                    if url == BANSHREE:
                        rows, spot, inr = parse_banshree(text)
                        if rows:
                            rows = list({r["name"]: r for r in reversed(rows)}.values())[::-1]  # ek row ek j vaar
                            DATA.update(mcx=rows, spot=spot, inr=inr, mcx_at=time.time())
                        retail = parse_retail(text)
                        if retail:
                            DATA.update(khapat=retail, khapat_at=time.time())
                    else:
                        rows = parse_jksons(text)
                        if rows:
                            DATA.update(bill=rows, bill_at=time.time())
                        elif time.time() - loaded.get("log", 0) > 120:  # JK Sons check karva
                            loaded["log"] = time.time()
                            print("JKSONS TEXT:", " / ".join(tokens(text))[:1500])
                except Exception as e:
                    print("Error:", url, e)
                    loaded[url] = 0
            time.sleep(2)

if __name__ == "__main__":
    main()
