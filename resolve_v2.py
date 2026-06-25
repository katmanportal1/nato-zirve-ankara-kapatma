# -*- coding: utf-8 -*-
"""Eksik sokaklar v2: webden duzeltilmis otel GPS + OSM cevre tarama.
Numarali sokaklarda Sokak/Cadde farkini yok say (lead-number match).
Yakinsa (radius icinde) isaretle.
"""
import json, time, requests, re

OVERPASS = "https://overpass-api.de/api/interpreter"
PHOTON   = "https://photon.komoot.io/api"
HDR = {"User-Agent":"nato-zirve/2.0"}

# otel: (kategori, [(anchor_query, lat_hint, lon_hint)], radius, [hedef sokaklar])
# anchor None -> Photon ile geocode; (lat,lon) verilmisse direkt kullan
VENUES = {
 "Alegria Business Otel": ("kesin",(39.9632,32.7711),700,["350","286"]),                # M.Akif Ersoy, 286.Cad
 "Hilton Garden Inn Gimat":("kesin",None,800,["147","145"],"Hilton Garden Inn Ankara Gimat Anadolu Bulvarı"),
 "Mövenpick": ("kesin",(39.9118,32.8082),700,["Adalet Sokak","5"]),
 "Wyndham/Mercure": ("kesin",(39.9145,32.8069),700,["Nergiz Sokak","3"]),
 "Bilkent Otel": ("sartli",(39.8705,32.7539),1500,["1613"]),
 "Ankara HiltonSA": ("kesin",(39.9017,32.8644),900,["Bülten Sokak"]),
 "Intercontinental/Grand Ankara":("kesin",None,800,["Gülözü Sokak"],"Grand Ankara Hotel Atatürk Bulvarı Çankaya"),
 "JW Marriott": ("kesin",(39.9096,32.8066),800,["1443"]),
 "Metropolitan": ("kesin",(39.9025,32.8149),800,["1377"]),
 "ATO Congresium": ("kesin",(39.9115,32.8028),900,["2169"]),
 "Türk Kızılayı Caddesi": ("sartli",None,2500,["Türk Kızılayı Caddesi"],"Kızılay Meydanı Çankaya Ankara"),
}

def photon(q):
    try:
        r=requests.get(PHOTON,params={"q":q,"limit":1,"lat":39.92,"lon":32.85},headers=HDR,timeout=30)
        f=r.json().get("features",[])
        if f:
            lon,lat=f[0]["geometry"]["coordinates"]; return lat,lon,f[0]["properties"]
    except Exception as ex: print("  photon err",ex)
    return None

def overpass(q):
    for a in range(4):
        try:
            r=requests.post(OVERPASS,data={"data":q},headers=HDR,timeout=90)
            r.raise_for_status(); return r.json().get("elements",[])
        except Exception as ex: print("  ovp retry",a+1,ex); time.sleep(6)
    return []

def leadnum(name):
    m=re.match(r"\s*(\d+)\s*\.",name or ""); return m.group(1) if m else None

resolved={}
for venue,cfg in VENUES.items():
    cat,anchor,rad,targets=cfg[0],cfg[1],cfg[2],cfg[3]
    if anchor is None:
        loc=photon(cfg[4]);
        if not loc: print(f"!! {venue}: anchor yok"); continue
        alat,alon=loc[0],loc[1]; print(f"## {venue} @ {alat:.4f},{alon:.4f} (web: {loc[2].get('name')})")
    else:
        alat,alon=anchor; print(f"## {venue} @ {alat:.4f},{alon:.4f} (sabit)")
    # cevredeki TUM adli highway'leri dump et
    els=overpass(f'[out:json][timeout:60];way["highway"]["name"](around:{rad},{alat},{alon});out geom;')
    time.sleep(2)
    bynum={}; byname={}
    for el in els:
        nm=el["tags"].get("name","")
        if el.get("geometry"):
            ln=leadnum(nm)
            if ln: bynum.setdefault(ln,[]).append((nm,el))
            byname.setdefault(nm.lower(),[]).append((nm,el))
    for t in targets:
        if t.isdigit():
            hits=bynum.get(t,[])
        else:
            hits=[x for k,v in byname.items() if t.lower() in k for x in v]
        if hits:
            segs=[[(p["lat"],p["lon"]) for p in e["geometry"]] for _,e in hits if e.get("geometry")]
            flat=[pt for s in segs for pt in s]; mlat=sum(p[0] for p in flat)/len(flat); mlon=sum(p[1] for p in flat)/len(flat)
            osmname=hits[0][0]
            resolved[f"{t} ({venue})"]={"segs":segs,"lat":mlat,"lon":mlon,"venue":venue,"cat":cat,"osm":osmname}
            print(f"   OK {t} -> '{osmname}' {len(segs)}seg @{mlat:.4f},{mlon:.4f}")
        else:
            resolved[f"{t} ({venue})"]=None
            print(f"   -- {t}: cevrede yok (mevcut numaralar: {sorted(bynum)[:12]})")

json.dump({k:v for k,v in resolved.items()},open(r"C:\Users\ismet\Downloads\nato_zirve_kapatma\resolved_v2.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
ok=sum(1 for v in resolved.values() if v)
print(f"\n=== {ok}/{len(resolved)} cozuldu ===")
