# 36. NATO Zirvesi — Ankara Trafiğe Kapatma Haritası (7-8 Temmuz 2026)

Ankara Valiliği İl Emniyet Müdürlüğü'nün **36. NATO Devlet ve Hükümet Başkanları Zirvesi** kapsamındaki trafiğe kapatma kararının (Sayı: 58604142-(62415)/1516, 22.06.2026) interaktif haritası.

🗺️ **Canlı harita:** https://katmanportal1.github.io/nato-zirve-ankara-kapatma/

## Özellikler
- **Gün filtresi** (buton): Tümü · 6-10 Temmuz · 7-10 Temmuz
  - 6 Temmuz: oteller (Madde-2) + heyet güzergâhı (Madde-4)
  - 7 Temmuz: zirve alanı (Madde-1) + ATO Congresium (Madde-3) — 6 Tem kapatmaları kümülatif sürer
- **Katman aç/kapat** (sağ üst): Kesin kapatma · İhtiyaç halinde (şartlı) · Oteller · TEPAV
- **Altlık seçimi**: Açık · OpenStreetMap · Karanlık · Uydu (Esri)
- Renk: 🔴 kesin · 🟠 şartlı · kesik çizgi = OSM'de adı/konumu kullanıcı teyidiyle eşlenen tahmini yol

## Veri & Yöntem
- Yol geometrileri: **OpenStreetMap** (Overpass API), geocode: **Photon**
- Ad-varyantı eşleme (Sokak/Sokağı/Cadde/Sk. + numara), otel GPS web doğrulaması, yakınlık teyidi
- `build_map.py` haritayı üretir (Overpass cache: `geom_cache.json`)

## Dosyalar
| Dosya | Açıklama |
|-------|----------|
| `index.html` / `harita.html` | İnteraktif harita |
| `build_map.py` | Harita üretici |
| `resolved_v2.json` | Eksik/teyitli yolların çözülmüş geometrileri |
| `geom_cache.json` | Overpass sorgu cache |

Veri lisansı: © OpenStreetMap katkıcıları (ODbL).
