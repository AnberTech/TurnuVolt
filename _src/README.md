# Site kaynağı

Ana sayfalar (`index.html`, `<dil>/index.html`) ve fikstür oluşturucu sayfaları (`fikstur/`, `<dil>/<slug>/`) bu klasördeki şablonlardan üretilir. **Üretilen HTML dosyalarını elle düzenleme**; değişikliği burada yap, sonra scripti çalıştır.

```
python3 _src/build.py
```

iOS uygulamasındaki oyun adları ya da çeviriler değiştiyse önce uygulama metinlerini yenile:

```
python3 _src/build.py --app ~/Encephala/TurnuVolt_Local/4.2_ios
```

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `home.html` | Ana sayfa şablonu |
| `fixture.html` | Fikstür oluşturucu şablonu (lig ve eleme hesabı bu dosyadaki JS'te) |
| `site.css`, `fixture.css` | Ortak stil ve fikstür sayfası stili (sayfalara gömülür) |
| `i18n/<dil>.json` | Sayfa metinleri. Hangi dilin dosyası varsa o dil üretilir. Ana dil `tr.json` |
| `app_strings.json` | Uygulamadan alınan metinler: oyun adları, kategoriler, tablo başlıkları, tur adları |
| `legal/<dil>.json` | Gizlilik politikası ve destek sayfası metinleri. Dosyası olmayan dil İngilizce sayfalara bağlanır |
| `doc.html`, `doc.css` | Gizlilik ve destek sayfası şablonu ve stili |
| `og.html` | Paylaşım görseli `assets/img/og.jpg` için kaynak |

Script ayrıca `sitemap.xml` ve `llms.txt` dosyalarını üretir. Dil dosyasında eksik anahtar, bozuk yer tutucu (`%d`, `%1$d`, `%s`) ya da izin verilmeyen HTML varsa hata verip durur.

## Çeviri kuralları

- Gizlilik metninde (`pv_sections`) her bölüm kaynaktakiyle aynı HTML etiketlerini taşımalı (`<p>`, `<b>`, `<ul>`, `<li>`, `<br>`); script farklıysa durur.
- `_html` ile biten anahtarlarda yalnızca `<b>`, `<em>`, `<br>` kullanılır; diğerleri düz metindir.
- `fx_slug`: fikstür sayfasının adresi; küçük harf, rakam ve tire (ASCII).
- `steps` 3, `feats` 6, `faq_home` 8, `faq_fx` 6 adet `[başlık, metin]` çiftidir.
- Fiyat yapılandırılmış veride sabit: TR sayfası 19,99 TRY, diğerleri 2,99 USD. App Store fiyatı değişirse `build.py` içindeki `offer()` güncellenmeli.

## Paylaşım görseli

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --window-size=1200,630 --virtual-time-budget=4000 --screenshot=/tmp/og.png "file://$PWD/_src/og.html"
sips -s format jpeg -s formatOptions 86 /tmp/og.png --out assets/img/og.jpg
```

## Fikstür bağlantısı

Fikstür sayfası adresle doldurulabilir: `?t=A|B|C|D&f=league&d=1`
(`t` takımlar, `f` = `league` ya da `knockout`, `d=1` rövanşlı). Bu biçim `llms.txt` içinde yapay zekâ asistanlarına da anlatılıyor.

**2026-12-16:** Paylaşım görselleri artık her dilde ayrı: `assets/img/og-<dil>.jpg`. Üretim ve metinler `~/Encephala/anbertech.app_Local/kartlar/uret_diller.py`; kart başlığı ve açıklaması `_src/kart.json` (Google başlığından ayrı). `og.html` eski karttır.

## Aramaya açık diller (LISTED)

`build.py` içindeki `LISTED`, sayı sayfalarının (vize X / takım sayısı) hangi dillerde aramaya açık olduğunu söyler; şimdi yalnız `tr` ve `en`. Diğer diller yayında kalır ama `noindex` alır, site haritasına ve hreflang'a girmez (17.12.2026). Hepsini geri açmak için `LISTED = None`.

Takım sayısı sayfalarındaki "takım adları" kutusu yalnız metni (`names_label`, `names_ph`, `names_hint`) olan dillerde görünür: `teams/tr.json`, `teams/en.json`.

## Canlı turnuva linki (17.12.2026)

`live/<dil>.json` metinleri olan dilde fikstür sayfasında "Turnuvanın linkini oluştur" kartı ve karşılaştırma tablosu çıkar; gizlilik sayfasına da ilgili bölüm eklenir. Kod `live.html`, `live.css`, `live.js`. Adres `/fikstur/#l=KİMLİK`; yönetici linkinde `&k=ANAHTAR` vardır (açılınca adresten silinir, cihazda `tv_live` altında saklanır). Veri Supabase `turnuvolt` projesinde (üyelik yok, yalnız `tv_*` işlevleri; sayfa 10 saniyede bir yeni skora bakar). Tablo ve testler: `~/Encephala/TurnuVolt_Local/canli`. 180 gün güncellenmeyen turnuvayı veritabanındaki `turnuva-temizlik` işi siler.
