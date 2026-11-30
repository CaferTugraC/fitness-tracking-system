# Proje Genel Bakışı ve Yol Haritası

## 1. Proje Senaryosu

Her kullanıcının benzersiz bir kimlik numarası, adı, soyadı, adresi, yaşı ve cinsiyeti vardır. Kullanıcıların kişisel antrenman programları bulunur ve her antrenman programının benzersiz bir kimlik numarası ve adı vardır. Her antrenman programı belirli bir kullanıcıya atanır ve belirli bir sırada gerçekleştirilecek aktivitelerin listesini içerir. Kullanıcılar antrenman programlarında bulunan aktiviteleri gerçekleştirir. Gerçekleştirilen her aktivite için egzersiz süresi, yoğunluk ve kalp atış hızı kaydedilir. Kullanıcıların ayrıca birden fazla beslenme kaydı olabilir. Her beslenme kaydı kalori alımı, öğün türü ve tarih bilgilerini içerir.

## 2. Teknik Mimari ve Veritabanı Yaklaşımı

- **Hedef VTYS:** Microsoft Access (`.accdb`) — veritabanı dosyası `database/fitness-tracking-system.accdb` konumunda tutulur ve `.gitignore` ile sürüm kontrolü dışında bırakılır; uygulama arayüzü bu dosya üzerinden haberleşir.
- **Tek Kaynak Yaklaşımı:** Tüm şema, başlangıç verisi, görünüm ve sorgu tanımları `sql/` dizininde sürüm kontrollü olarak tutulur; `.accdb` dosyası bu SQL betikleri ve `scripts/build_db.ps1` yardımıyla oluşturulup senkronize edilir.
- **Uygulama Arayüzü:** `.accdb` veritabanına `pyodbc` (64-bit Access ODBC sürücüsü) ile bağlanan iki bağımsız Python 3 arayüz seçeneği sunulur: Flask web arayüzü (`src/fitness_ui/`, varsayılan) ve Streamlit arayüzü (`src/streamlit_ui/`, alternatif).

### Planlanan `sql/` ve `scripts/` Yapısı

Veritabanını inşa eden kurulum betikleri ile senaryo ve test sorguları birbirinden ayrılmıştır:

```text
sql/
├── 00_drop_tables.sql          # [Sıfırlama] Ters bağımlılık sırasıyla DROP TABLE komutları
├── 01_create_tables.sql        # [Kurulum 1] 6 tablonun CREATE TABLE (DDL) tanımları
├── 02_seed_data.sql            # [Kurulum 2] Başlangıç ve örnek INSERT verileri (DML)
├── 03_views.sql                # [Kurulum 3] External Views tanımları (isteğe bağlı, henüz uygulanmadı)
└── queries/                    # [Senaryo ve Test Sorguları]
    ├── select_queries.sql      # Kurgulanan SELECT senaryoları (QS-01..QS-04)
    ├── update_queries.sql      # Kurgulanan UPDATE senaryoları (QS-05..QS-07)
    └── delete_queries.sql      # Kurgulanan DELETE senaryoları (QS-08..QS-10)
scripts/
└── build_db.ps1                # MS Access DAO (DAO.DBEngine.120) ile kurulum, doğrulama kuralı ve kayıtlı sorgu senkronizasyonu
```

## 3. Proje Yol Haritası

| Faz | Aşama | Hedef Çıktılar | Durum |
|---|---|---|---|
| **Faz 1** | Tasarım Kararları ve Dokümantasyon | ER tasarımı, ilişkisel şema, 3NF analizi, temel `docs/tr/` dokümanları, veri sözlüğü ve tasarım kararlarının netleştirilmesi | Tamamlandı |
| **Faz 2** | Çekirdek Veritabanı Kurulumu | `sql/00_drop_tables.sql`, `01_create_tables.sql`, `02_seed_data.sql`, `scripts/build_db.ps1` ve `.accdb` (tablolar, 10 doğrulama kuralı, 50 sıralı kayıtlı sorgu) kurulumu | Tamamlandı |
| **Faz 3** | Sorgu Senaryoları ve Testler | [05-sorgu-senaryolari.md](./05-sorgu-senaryolari.md), `sql/queries/` (`4 SELECT`, `3 UPDATE`, `3 DELETE`) ve `.accdb` üzerinde 60 kayıtlı sorgu doğrulaması | Tamamlandı |
| **Faz 4** | Kullanıcı Arayüzü *(+ İsteğe Bağlı External Views)* | `.accdb` veritabanı ile haberleşen kullanıcı arayüzü (`src/fitness_ui/` ve `src/streamlit_ui/`); `sql/03_views.sql` (`EV-xx`) hâlâ isteğe bağlı olup henüz uygulanmamıştır | Tamamlandı *(External Views isteğe bağlı / yapılmadı)* |
| **Faz 5** | Çeviri (`docs/en/`) ve Sürüm Hazırlığı | `docs/en/` çevirilerinin senkronize edilmesi, `.accdb` ve dokümantasyonun son doğrulaması | Sıradaki |

## 4. Tasarım Kararları Durumu

SQL ve arayüz aşamaları için alınan ve açık kalan tasarım kararları:

- [x] SQL tablo ve sütun adlandırma standardı: İngilizce `snake_case`
- [x] Birincil anahtar stratejisi: `users.user_id` manuel (`TEXT(20)`), `program_activities` bileşik PK (`LONG`, `INTEGER`), diğer 4 tablo `AUTOINCREMENT`
- [x] `Yaş` alanı: Senaryoyla uyumlu olarak doğrudan `age` (`INTEGER`) saklanır
- [x] Silme politikası: Tüm FK'lerde bilinçli olarak `ON DELETE RESTRICT` (kasıtlı toplu silme uygulama katmanında kullanıcı onayıyla yönetilir)
- [x] Sütun değer kısıtları ve birimler: `intensity_rpe` (`1–10` RPE), `duration_minutes` (dakika), `meal_type` (`Breakfast`, `Lunch`, `Dinner`, `Snack`, `Other`), tarih alanları `DATETIME` — detaylar için bkz. [04-veri-sozlugu.md](./04-veri-sozlugu.md)
- [x] Arayüz programlama dili ve platformu: Python 3 + `pyodbc` (64-bit Access ODBC); Flask web arayüzü (`src/fitness_ui/`, varsayılan) ve Streamlit arayüzü (`src/streamlit_ui/`, alternatif)
- [ ] İsteğe bağlı External Views kapsamı (`sql/03_views.sql` — isteğe bağlı, henüz uygulanmadı)
