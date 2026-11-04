# zikrflow-vakitler

ZikrFlow'un Türkiye'deki ilçe bazlı namaz vakitleri için statik JSON veri deposu.
Veri, Diyanet İşleri Başkanlığı'nın Namaz Vakitleri sayfasından haftalık otomasyonla (her pazartesi) alınır; her ilçe için bugünden başlayan 60 gün yazılır (aylık tablo bugün + 30 günü, yıllık tablo Diyanet'in o an gösterdiği takvim yılını verir; ikisi birleştirilir). Pencere haftalık döngüden uzun olduğundan bir iki başarısız çalışma uygulamaları Diyanet verisiz bırakmaz.

Uygulamalar bir ilçeyi şu URL'den okur:

`https://raw.githubusercontent.com/mtunahanyollar/zikrflow-vakitler/main/vakitler/<ilceId>.json`

Örnek şema:

```json
{
  "ilceId": "9206",
  "il": "Ankara",
  "ilce": "Ankara",
  "fetchedAt": "2026-09-25",
  "gunler": [{"t": "2026-09-25", "h": "13 Rebiülahir 1448", "imsak": "05:08", "gunes": "06:32", "ogle": "12:45", "ikindi": "16:09", "aksam": "18:49", "yatsi": "20:07"}]
}
```

`iller.json`, Diyanet ile aynı kimlikleri taşıyan il/ilçe kataloğudur. İlk üretiminde
kimlikler e-Mushaf listesinden alınır; çalışma zamanı ve GitHub Action yalnız Diyanet
sayfasına bağlıdır. İlçe koordinatları Wikidata'dan, eşleşmeyenler OSM Nominatim'den
tamamlanır.

## Kaynak ve lisans

Namaz vakti verisi **Diyanet İşleri Başkanlığı** kaynaklıdır. Koordinatlar Wikidata ve
OpenStreetMap katkıcılarından gelir; OSM koordinatları ODbL koşullarına tabidir.
Depodaki kod MIT lisanslıdır; veri üzerindeki haklar Diyanet'e aittir.

## Çalışma modeli

**Asıl üretim GitHub Actions'tır** (`.github/workflows/fetch.yml`): her pazartesi 03:00 UTC GitHub'ın kendi runner'ı
869 ilçeyi çeker ve JSON'u depoya commit eder; uygulama `raw.githubusercontent.com` üzerinden okur. Sunucuya yük binmez.
Depo herkese açık olmalıdır (anahtarsız okuma).
