# -*- coding: utf-8 -*-
"""36. NATO Zirvesi (7-8 Temmuz 2026) Ankara trafige kapatma haritasi.
Adli ana yollar: Overpass bbox name match.
Otel cevresi (numarali) sokaklar: otel Photon ile geocode -> Overpass `around`.
Kesin = kirmizi, Ihtiyac halinde (sartli) = turuncu.
"""
import json, time, requests, folium

OVERPASS = "https://overpass-api.de/api/interpreter"
PHOTON   = "https://photon.komoot.io/api"
BBOX = (39.65, 32.40, 40.15, 33.10)        # Ankara merkez (S,W,N,E)
HDR  = {"User-Agent": "nato-zirve-kapatma/1.0"}

# --- Madde-1 (zirve) + Madde-4 (guzergah): adli ana yollar, bbox ---
NAMED = [
  ("Cumhurbaşkanlığı Bulvarı","kesin","M1","tamamı"),
  ("Cumhurbaşkanlığı Caddesi","kesin","M1","tamamı"),
  ("Alparslan Türkeş Caddesi","kesin","M1","tamamı"),
  ("Beştepe Caddesi","kesin","M1","tamamı"),
  ("Söğütözü Caddesi","kesin","M1","tamamı"),
  ("Bahriye Üçok Caddesi","kesin","M1","tamamı"),
  # Şenay Aybüke Yalçın: koridor olarak (2123 doğusu+Nizami+2166) resolved_v2 overlay'de çiziliyor

  ("Muhsin Yazıcıoğlu Caddesi","kesin","M1","Dumlupınar–Çetin Emeç"),
  ("Sakıp Sabancı Bulvarı","sartli","M1","Beştepe–AŞTİ (ihtiyaç halinde)"),
  ("İhsan Doğramacı Bulvarı","sartli","M2-Bilkent","ihtiyaç halinde"),
  ("Özal Bulvarı","sartli","M4","tamamı (ihtiyaç halinde)"),
  ("İsmet İnönü Bulvarı","sartli","M4","tamamı"),
  ("Ankara Bulvarı","sartli","M4","tamamı"),
  ("Anadolu Bulvarı","sartli","M4","tamamı"),
  ("Atatürk Bulvarı","sartli","M4","Sıhhiye–Çankaya"),
  ("Mevlana Bulvarı","sartli","M4","Kepekli–Akköprü"),
  ("Dumlupınar Bulvarı","sartli","M4","İsmet İnönü–1596 Cad"),
  ("1071 Malazgirt Bulvarı","sartli","M4","Dumlupınar–Mevlana"),
  ("Türk Kızılayı Caddesi","sartli","M4","tamamı"),
  ("Cinnah Caddesi","sartli","M4","tamamı"),
  ("Çankaya Caddesi","sartli","M4","tamamı"),
  ("Simon Bolivar Caddesi","sartli","M4","tamamı"),
  ("Rabindranath Tagore Caddesi","sartli","M4","tamamı"),
  ("John F. Kennedy Caddesi","sartli","M4","tamamı"),
]

# --- Madde-2/3: otel/etkinlik cevresi sokaklar ---
# otel_adi: (kategori, geocode_sorgu, [sokak adlari], radius_m)
VENUES = {
  "Alegria Business Otel":   ("kesin","Alegria Business Hotel Ankara",["350. Sokak","286. Sokak"],700),
  "Hilton Garden Inn Gimat":("kesin","Hilton Garden Inn Ankara Gimat Anadolu Bulvarı",["147. Cadde","145. Cadde"],800),
  "Crowne Plaza Ankara":     ("kesin","Crowne Plaza Ankara",["173. Cadde","171. Cadde","172. Cadde"],700),
  "Mövenpick Ankara":        ("kesin","Mövenpick Hotel Ankara",["Yaşam Caddesi","Adalet Sokak","5. Sokak"],700),
  "Wyndham/Grand Mercure":   ("kesin","Wyndham Ankara",["Nergiz Sokak","4. Sokak","3. Sokak","1. Sokak"],700),
  "Bilkent Otel":            ("sartli","Bilkent Hotel Ankara",["1600. Cadde","1613. Cadde"],900),
  "Divan Ankara":            ("kesin","Kişinev Caddesi Çankaya Ankara",["Kişinev Caddesi","Jose Marti Caddesi","720. Sokak","721. Sokak"],1200),
  "Ankara HiltonSA":         ("kesin","Ankara HiltonSA",["Tahran Caddesi","Billur Sokak","Bülten Sokak","Güniz Sokak"],700),
  "Sheraton/Lugal":          ("kesin","Sheraton Ankara Hotel",["Arjantin Caddesi","İran Caddesi","Polonya Caddesi","Şehit Ömer Haluk Sipahioğlu Sokak","Boğaz Sokak"],700),
  "Intercontinental":        ("kesin","InterContinental Ankara",["Gülözü Sokak"],700),
  "JW Marriott Ankara":      ("kesin","JW Marriott Ankara",["Ufuk Üniversitesi Caddesi","1443. Sokak","1452. Sokak"],700),
  "Metropolitan Ankara":     ("kesin","Metropolitan Hotel Ankara",["1377. Sokak","1380. Sokak","1381. Sokak"],700),
  "ATO Congresium":          ("kesin","ATO Congresium Ankara",["2168. Sokak","2169. Sokak","2170. Sokak"],800),
}

import os
_CACHE_F = r"C:\Users\ismet\Downloads\nato_zirve_kapatma\geom_cache.json"
_CACHE = json.load(open(_CACHE_F,encoding="utf-8")) if os.path.exists(_CACHE_F) else {}
def _save_cache(): json.dump(_CACHE,open(_CACHE_F,"w",encoding="utf-8"))

def overpass(q):
    if q in _CACHE: return _CACHE[q]
    for a in range(3):
        try:
            r = requests.post(OVERPASS, data={"data":q}, headers=HDR, timeout=90)
            r.raise_for_status(); els=r.json().get("elements",[])
            _CACHE[q]=els; _save_cache(); time.sleep(1); return els
        except Exception as ex:
            print(f"   overpass retry {a+1}: {ex}"); time.sleep(5)
    return []

def geocode(query):
    ck="GEO:"+query
    if ck in _CACHE: return _CACHE[ck]
    try:
        r = requests.get(PHOTON, params={"q":query,"limit":1,"lat":39.92,"lon":32.85},
                         headers=HDR, timeout=30)
        f = r.json().get("features",[])
        if f:
            lon,lat = f[0]["geometry"]["coordinates"]
            _CACHE[ck]=[lat,lon]; _save_cache(); return [lat,lon]
    except Exception as ex:
        print(f"   geocode err {query}: {ex}")
    return None

def ways_to_segs(els):
    return [[(p["lat"],p["lon"]) for p in el["geometry"]] for el in els if el.get("geometry")]

found, missing, markers = [], [], []

# 1) adli ana yollar (bbox)
for name,cat,madde,note in NAMED:
    s,w,n,e = BBOX
    els = overpass(f'[out:json][timeout:60];way["highway"]["name"="{name}"]({s},{w},{n},{e});out geom;')
    segs = ways_to_segs(els)
    (found if segs else missing).append((name,cat,madde,note,segs) if segs else (name,cat,madde,note))
    print(("OK  " if segs else "--  ")+f"{name}: {len(segs)} seg")

# 2) otel cevresi sokaklar (around)
for hotel,(cat,q,streets,rad) in VENUES.items():
    loc = geocode(q)
    if not loc:
        print(f"!!  {hotel}: geocode BULUNAMADI");
        for st in streets: missing.append((f"{st} ({hotel})",cat,"M2/3",""))
        continue
    lat,lon = loc
    markers.append((hotel,cat,lat,lon))
    print(f"## {hotel} @ {lat:.4f},{lon:.4f}")
    for st in streets:
        els = overpass(f'[out:json][timeout:60];way["highway"]["name"="{st}"](around:{rad},{lat},{lon});out geom;')
        segs = ways_to_segs(els)
        if segs:
            found.append((f"{st} — {hotel}",cat,"M2/3",hotel,segs)); print(f"   OK  {st}: {len(segs)} seg")
        else:
            missing.append((f"{st} ({hotel})",cat,"M2/3","")); print(f"   --  {st}: yok")

# --- Harita ---
m = folium.Map(location=[39.90883,32.78600], zoom_start=13, tiles="CartoDB positron")
COL = {"kesin":"#d62728","sartli":"#ff9900"}
# Kategori katmanlari (LayerControl toggle) + gun (CSS class d6/d7) iki bagimsiz boyut
fg_kesin  = folium.FeatureGroup(name='<span style="color:#d62728">■</span> Kesin kapatma', show=True)
fg_sartli = folium.FeatureGroup(name='<span style="color:#ff9900">■</span> İhtiyaç halinde / şartlı', show=True)
fg_otel   = folium.FeatureGroup(name='⚑ Oteller', show=True)
fg_tepav  = folium.FeatureGroup(name='<span style="color:#1f6fe0">●</span> TEPAV', show=True)
FG = {"kesin":fg_kesin, "sartli":fg_sartli}

def daycls(label, madde="", venue=""):
    if "ATO Congresium" in (label+venue) or madde=="M3": return "d7"
    if madde.startswith("M1") or venue=="M1 koridor": return "d7"
    return "d6"   # M2 otel, M2-Bilkent, M4

for name,cat,madde,note,segs in found:
    cl=daycls(name, madde)
    for seg in segs:
        folium.PolyLine(seg,color=COL[cat],weight=5,opacity=0.85,className=cl,
            tooltip=f"{name} [{madde}] {note}").add_to(FG[cat])
for hotel,cat,lat,lon in markers:
    folium.CircleMarker([lat,lon],radius=3,weight=1,color="#111",fill=True,className=daycls(hotel),
        fill_color=COL[cat],fill_opacity=0.9,tooltip=f"⚑ {hotel}").add_to(fg_otel)

# --- v2 cozulen eksikleri overlay et ---
try:
    rv = json.load(open(r"C:\Users\ismet\Downloads\nato_zirve_kapatma\resolved_v2.json",encoding="utf-8"))
    for k,v in rv.items():
        if not v or not v.get("segs"): continue
        cat = v.get("cat","kesin"); c = COL.get(cat,"#d62728")
        dash = "8,8" if v.get("tahmini") else None
        cl = daycls(k, venue=v.get("venue",""))
        for seg in v["segs"]:
            folium.PolyLine(seg,color=c,weight=5,opacity=0.85,dash_array=dash,className=cl,
                tooltip=f"{k} → OSM:{v.get('osm')}").add_to(FG.get(cat,fg_kesin))
    print("overlay v2:", sum(1 for v in rv.values() if v and v.get('segs')))
except Exception as ex:
    print("overlay yok:", ex)

# TEPAV isareti (mavi, gun filtresinden bagimsiz -> day class yok)
folium.CircleMarker([39.92031,32.79831],radius=6,weight=1,color="#111",fill=True,
    fill_color="#1f6fe0",fill_opacity=0.95,tooltip="TEPAV").add_to(fg_tepav)

# alternatif altliklar (LayerControl'da radyo ile secilir)
folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(m)
folium.TileLayer("CartoDB dark_matter", name="Karanlık").add_to(m)
folium.TileLayer("Esri.WorldImagery", name="Uydu (Esri)", attr="Esri").add_to(m)
folium.TileLayer("CartoDB positron", name="Açık (varsayılan)").add_to(m)

for fg in (fg_kesin,fg_sartli,fg_otel,fg_tepav): fg.add_to(m)
folium.LayerControl(collapsed=False).add_to(m)

# --- gun secim butonlari (CSS ile d6/d7 goster/gizle) ---
ctrl = """
<div style="position:fixed;top:12px;left:50px;z-index:9999;background:white;
padding:10px 14px;border:1px solid #888;border-radius:6px;font:13px Arial;box-shadow:0 1px 4px #0003">
<b>36. NATO Zirvesi — Trafiğe Kapatma</b><br><small>Ankara · gün seç:</small><br>
<div style="margin:6px 0">
<button onclick="selDay('all')" id="bAll" class="dbtn">Tümü</button>
<button onclick="selDay('6')"  id="b6"  class="dbtn">6-10 Temmuz</button>
<button onclick="selDay('7')"  id="b7"  class="dbtn">7-10 Temmuz</button>
</div>
<small>kesik çizgi = tahmini · 6 Tem: otel+güzergah · 7 Tem: zirve+ATO<br>
Sağ üst kutudan katman aç/kapat</small>
</div>
<style id="dayCss"></style>
<style>.dbtn{margin:2px;padding:4px 10px;border:1px solid #aaa;border-radius:4px;
background:#f4f4f4;cursor:pointer}.dbtn.on{background:#1f6fe0;color:#fff;border-color:#1f6fe0}</style>
<script>
function selDay(d){
 // 6 Tem kapatmalari her gun gecerli; 6 secilince d7 gizlenir
 document.getElementById('dayCss').textContent = (d=='6') ? '.d7{display:none !important}' : '';
 ['bAll','b6','b7'].forEach(function(x){document.getElementById(x).classList.remove('on');});
 document.getElementById(d=='all'?'bAll':(d=='6'?'b6':'b7')).classList.add('on');
}
setTimeout(function(){selDay('all');},300);
</script>"""
m.get_root().html.add_child(folium.Element(ctrl))
out = r"C:\Users\ismet\Downloads\nato_zirve_kapatma\harita.html"
m.save(out)

print("\n=== OZET ===")
print(f"Cizilen: {len(found)}  | Bulunamayan: {len(missing)}  | Otel marker: {len(markers)}")
for it in missing: print("   miss:", it[0])
print("Harita:", out)
json.dump({"found":[f[0] for f in found],"missing":[mm[0] for mm in missing]},
          open(r"C:\Users\ismet\Downloads\nato_zirve_kapatma\sonuc.json","w",encoding="utf-8"),
          ensure_ascii=False,indent=2)
