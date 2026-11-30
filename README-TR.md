# Fitness Takibi Sistemi

[English](./README.md) | **Türkçe**

Kullanıcı profillerini, kişisel antrenman programlarını, sıralı antrenman aktivitelerini, egzersiz gerçekleştirme kayıtlarını ve beslenme kayıtlarını yönetmek için tasarlanmış, **Microsoft Access (`.accdb`)** tabanlı ilişkisel veritabanı uygulaması.

> **Proje Durumu:** Aktif geliştirme aşamasında (Çekirdek MS Access şeması, örnek veriler, kurulum betiği, sorgu senaryoları ve kullanıcı arayüzü seçenekleri tamamlandı; isteğe bağlı External Views henüz uygulanmadı, sıradaki adım İngilizce dokümantasyon senkronizasyonu).

---

## Özellikler

- **Kullanıcı Yönetimi:** Kullanıcı profillerini (kimlik, ad, soyad, adres, yaş, cinsiyet) saklama ve yönetme.
- **Kişisel Antrenman Programları:** Başlangıç ve bitiş tarihleriyle kullanıcıya özel antrenman programları oluşturma ve yönetme.
- **Aktivite Kataloğu ve Sıralı Programlar:** Yeniden kullanılabilir bir aktivite kataloğu tutma ve her antrenman programı için sıralı aktivite listeleri tanımlama.
- **Antrenman Gerçekleştirme Takibi:** Tamamlanan program aktivitelerini tarih, süre, yoğunluk ve kalp atış hızı bilgileriyle kaydetme; aynı program aktivitesinin farklı zamanlarda tekrar kaydedilmesini destekleme.
- **Beslenme Takibi:** Öğün türü, kalori alımı ve tarih bilgileriyle günlük beslenme kayıtlarını tutma.
- **Kullanıcı Arayüzü ve İsteğe Bağlı External Views:** `.accdb` veritabanına doğrudan bağlanan iki bağımsız kullanıcı arayüzü (Flask ve Streamlit) mevcuttur; rol/ekran odaklı SQL görünümleri (`sql/03_views.sql`) hâlâ isteğe bağlıdır ve henüz uygulanmamıştır.

---

## Teknoloji Yığını

- **Veritabanı:** Microsoft Access (`.accdb`, ACE/Jet SQL)
- **Şema Tasarımı:** Varlık-İlişki (ER) modellemesi, **3NF / BCNF** seviyesinde normalizasyon
- **Uygulama Arayüzleri (`src/`):** Aynı `.accdb` dosyasına 64-bit Access ODBC sürücüsü (`pyodbc`) ile bağlanan iki bağımsız Python 3 seçeneği:
  - **Flask Web Arayüzü (Varsayılan):** `src/fitness_ui/` + `src/run.py`
  - **Streamlit Arayüzü (Alternatif):** `src/streamlit_ui/`

---

## Depo Yapısı

```text
.
├── docs/                   # Proje dokümantasyonu (tr/ kaynak, en/ çeviriler)
│   ├── README.md           # Dokümantasyon dizini ve çeviri kuralları
│   ├── tr/                 # Kaynak dokümantasyon (Türkçe)
│   ├── en/                 # Çevrilmiş dokümantasyon (İngilizce, sürüm öncesi senkronize edilir)
│   └── diagrams/           # Final ER ve şema diyagramları
├── scripts/                # Veritabanı kurulum, doğrulama kuralı ve Access sorgu senkronizasyon betikleri
│   ├── README.md           # Hızlı başlangıç komutları (TR / EN)
│   └── build_db.ps1
├── sql/                    # Veritabanı betikleri için tek kaynak
│   ├── 00_drop_tables.sql
│   ├── 01_create_tables.sql
│   ├── 02_seed_data.sql
│   ├── 03_views.sql        # İsteğe bağlı (henüz uygulanmadı)
│   └── queries/            # Senaryo ve doğrulama sorguları (select, update, delete)
└── src/                    # Bağımsız kullanıcı arayüzü seçenekleri
    ├── run.py              # Flask arayüzü başlatıcısı
    ├── requirements.txt    # Flask arayüzü bağımlılıkları
    ├── fitness_ui/         # Flask web arayüzü paketi (varsayılan)
    └── streamlit_ui/       # Streamlit arayüzü (alternatif: app.py, db.py, requirements.txt)
```

---

## Dokümantasyon

Tüm mimari belgeler, gereksinimler, veritabanı tasarımı, normalizasyon analizi, veri sözlüğü, sorgu senaryoları ve Mimari Karar Kayıtları (ADR) [`docs/`](./docs/README.md#türkçe) dizininde yer alır.

- Dokümantasyon Dizini ve Çeviri Kuralları: [docs/README.md](./docs/README.md#türkçe)
- Veritabanı Otomasyon Betiği Kılavuzu: [scripts/README.md](./scripts/README.md#türkçe)

---

## Başlangıç

### Gereksinimler

- Microsoft Access (veya `.accdb` bağlantısı için Microsoft Access Database Engine)
- Python 3.10+ (64-bit) ve 64-bit *Microsoft Access Driver (\*.mdb, \*.accdb)* ODBC sürücüsü

### Veritabanı Kurulumu

1. Depoyu klonlayın. `database/fitness-tracking-system.accdb` dosyası Git tarafından yoksayılır; aşağıdaki betik dosya yoksa onu kendisi oluşturur.
2. Microsoft Access'i kapatıp proje kök dizininden kurulum betiğini çalıştırın:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode Rebuild -CleanQueries
   ```

   Bu komut sırasıyla `sql/00_drop_tables.sql` ve `sql/01_create_tables.sql` dosyalarını çalıştırır, 10 MS Access *Validation Rule* kuralını uygular, `sql/02_seed_data.sql` verilerini yükler ve tüm `-- @query:` sorgularını sıralı olarak Access Sorgular paneline kaydeder.
   *(İsteğe bağlı olarak `sql/` içindeki her komut MS Access SQL Görünümünden el ile tek tek de çalıştırılabilir.)*

### Uygulamayı Çalıştırma

Proje, aynı `.accdb` veritabanına bağlanan iki bağımsız arayüz seçeneği sunar. Önce MS Access'i kapatın (`.accdb` kilitli olmamalı) ve depo kökünden sanal ortam oluşturun:

```powershell
py -3 -m venv .venv
```

#### Seçenek 1: Flask Web Arayüzü (Varsayılan)

```powershell
.\.venv\Scripts\python -m pip install -r src\requirements.txt
.\.venv\Scripts\python src\run.py
```

Ardından <http://127.0.0.1:5000> adresini açın.
İsteğe bağlı ortam değişkenleri: `FTS_DB_PATH` (farklı `.accdb` yolu), `FTS_PORT`, `FTS_DEBUG=1`.

Ekranlar: panel, kullanıcılar (onaylı kademeli silme), aktivite kataloğu, sıralı adımlarıyla antrenman programları, egzersiz kayıtları (tarih program aralığıyla, adım seçilen programla sınırlı), beslenme ve doğrudan `sql/queries/select_queries.sql` dosyasından okunan QS-01..QS-04 raporları.

#### Seçenek 2: Streamlit Arayüzü (Alternatif)

```powershell
.\.venv\Scripts\python -m pip install -r src\streamlit_ui\requirements.txt
.\.venv\Scripts\python -m streamlit run src\streamlit_ui\app.py
```

Ardından <http://localhost:8501> adresini açın. `FTS_DB_PATH` ortam değişkeni bu seçenekte de desteklenir.

#### Veritabanı Bağlantı Kontrolü

**Veritabanına bağlanılamıyor mu?** Kurulum kontrolünü çalıştırın; Python'un bit sürümünü, bulunan Access ODBC sürücüsünü ve sorunu çözümüyle birlikte yazar:

```powershell
.\.venv\Scripts\python src\run.py --check
```

En sık neden, Python'un bit sürümüne uygun Access ODBC sürücüsünün olmamasıdır: Python ile Office aynı bit sürümünde olmalıdır. Office/Access yoksa ya da Office 32-bit, Python 64-bit ise 64-bit [Microsoft Access Database Engine 2016](https://www.microsoft.com/en-us/download/details.aspx?id=54920) kurun (32-bit Office kuruluysa `accessdatabaseengine_X64.exe /quiet` ile) ya da 32-bit Python kullanın.

---

## Yol Haritası

- [x] Kavramsal ER tasarımı, ilişkisel şema dönüşümü ve 3NF/BCNF doğrulaması
- [x] Temel Türkçe dokümantasyon (`docs/tr/`) ve ADR-001
- [x] Veri sözlüğü, SQL adlandırma ve kısıt kararlarının netleştirilmesi
- [x] Çekirdek MS Access SQL betikleri (`00_drop_tables.sql`, `01_create_tables.sql`, `02_seed_data.sql`), `scripts/build_db.ps1` ve `.accdb` kurulumu
- [x] Sorgu senaryoları (`sql/queries/`)
- [x] Kullanıcı arayüzü (`src/` — Flask ve Streamlit seçenekleri tamamlandı)
- [ ] İsteğe bağlı External Views (`sql/03_views.sql`, henüz uygulanmadı — arayüzde çok tablolu `JOIN` soyutlaması ve bakım kolaylığı için isteğe bağlı)
- [ ] İngilizce dokümantasyon senkronizasyonu (`docs/en/`)

---

## Lisans

Bu proje [MIT Lisansı](./LICENSE) ile lisanslanmıştır.
