# -*- coding: utf-8 -*-
"""Eksik 19 sokak icin Ankara ozelinde cozumleme (geospatial L1).
(a) Photon: sokak adi dogrudan  (b) Overpass: regex/case-insensitive `around` otel.
Hatali ankrajlar duzeltildi (sokak-adindan geocode).
"""
import json, time, requests, re

OVERPASS = "https://overpass-api.de/api/interpreter"
PHOTON   = "https://photon.komoot.io/api"
HDR = {"User-Agent":"nato-zirve/1.1"}

# Eksik sokaklar: (sokak, otel/etkinlik, ankraj_geocode_sorgu, radius)
# ankraj None ise sokak adindan dogrudan geocode denenir
MISS = [
 ("Türk Kızılayı Caddesi","Kızılay-Çankaya","Türk Kızılayı Caddesi Çankaya Ankara",1500),
 ("350. Sokak","Alegria Business Otel","Alegria Business Hotel Ankara",900),
 ("286. Sokak","Alegria Business Otel","Alegria Business Hotel Ankara",900),
 ("147. Sokak","Hilton Garden Inn","Hilton Garden Inn Ankara Çankaya",900),
 ("145. Sokak","Hilton Garden Inn","Hilton Garden Inn Ankara Çankaya",900),
 ("Adalet Sokak","Mövenpick","Mövenpick Hotel Ankara",900),
 ("5. Sokak","Mövenpick","Mövenpick Hotel Ankara",600),
 ("Nergiz Sokak","Wyndham/Mercure","Wyndham Ankara",900),
 ("3. Sokak","Wyndham/Mercure","Wyndham Ankara",600),
 ("1613. Cadde","Bilkent","Bilkent Üniversitesi Ankara",1500),
 ("Kişinev Caddesi","Divan Ankara","Kişinev Caddesi Çankaya Ankara",1200),
 ("Jose Marti Caddesi","Divan Ankara","Jose Marti Caddesi Çankaya Ankara",1200),
 ("720. Sokak","Divan Ankara","Kişinev Caddesi Çankaya Ankara",1200),
 ("721. Sokak","Divan Ankara","Kişinev Caddesi Çankaya Ankara",1200),
 ("Bülten Sokak","Ankara HiltonSA","Bülten Sokak Kavaklıdere Ankara",1000),
 ("Gülözü Sokak","Intercontinental","Gülözü Sokak Ankara",1200),
 ("1443. Sokak","JW Marriott","JW Marriott Ankara",900),
 ("1377. Sokak","Metropolitan","Metropolitan Hotel Ankara Balgat",900),
 ("2169. Sokak","ATO Congresium","ATO Congresium Ankara",900),
]

def photon(q):
    try:
        r = requests.get(PHOTON, params={"q":q,"limit":1,"lat":39.92,"lon":32.85},
                         headers=HDR, timeout=30); r.raise_for_status()
        f = r.json().get("features",[])
        if f:
            lon,lat = f[0]["geometry"]["coordinates"]
            return lat, lon, f[0]["properties"]
    except Exception as ex:
        print("   photon err:", ex)
    return None

def overpass(q):
    for a in range(4):
        try:
            r = requests.post(OVERPASS, data={"data":q}, headers=HDR, timeout=90)
            r.raise_for_status(); return r.json().get("elements",[])
        except Exception as ex:
            print("   ovp retry", a+1, ex); time.sleep(6)
    return []

def esc(s): return re.escape(s).replace("/","\\/")

resolved = {}
for street, venue, anchor, rad in MISS:
    key = f"{street} ({venue})"
    print(f"\n>> {key}  anchor='{anchor}'")
    loc = photon(anchor)
    if not loc:
        print("   !! anchor geocode yok"); resolved[key]=None; continue
    alat,alon,props = loc
    print(f"   anchor @ {alat:.4f},{alon:.4f}  ({props.get('name')}, {props.get('city')}/{props.get('district','')})")
    # regex + case-insensitive name match around anchor
    pat = esc(street).replace("\\ "," ")
    els = overpass(f'[out:json][timeout:60];way["highway"]["name"~"{pat}",i](around:{rad},{alat},{alon});out geom;')
    segs=[[(p["lat"],p["lon"]) for p in el["geometry"]] for el in els if el.get("geometry")]
    names=sorted({el["tags"].get("name","") for el in els})
    if segs:
        # marker = ilk segmentin orta noktasi
        flat=[pt for s in segs for pt in s]; mlat=sum(p[0] for p in flat)/len(flat); mlon=sum(p[1] for p in flat)/len(flat)
        resolved[key]={"segs":segs,"lat":mlat,"lon":mlon,"venue":venue,"street":street,"osm_names":names}
        print(f"   OK overpass: {len(segs)} seg  names={names}")
    else:
        # fallback: sokak adini dogrudan photon
        loc2 = photon(f"{street} Ankara")
        if loc2 and ("ankara" in str(loc2[2].get("city","")).lower() or loc2[2].get("type")=="street"):
            resolved[key]={"segs":None,"lat":loc2[0],"lon":loc2[1],"venue":venue,"street":street,"osm_names":[loc2[2].get("name")]}
            print(f"   ~ photon street @ {loc2[0]:.4f},{loc2[1]:.4f} ({loc2[2].get('name')})")
        else:
            resolved[key]=None; print("   -- cozulemedi")
    time.sleep(2)

out=r"C:\Users\ismet\Downloads\nato_zirve_kapatma\resolved_missing.json"
json.dump({k:(v if v else None) for k,v in resolved.items()},
          open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
ok=sum(1 for v in resolved.values() if v)
print(f"\n=== {ok}/{len(MISS)} cozuldu -> {out} ===")
for k,v in resolved.items():
    print(("OK  " if v else "--  ")+k+(f"  @{v['lat']:.4f},{v['lon']:.4f}" if v else ""))
