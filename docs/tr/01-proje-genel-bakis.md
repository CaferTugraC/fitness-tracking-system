# Proje Genel Bakışı ve Yol Haritası

## 1. Proje Senaryosu

Her kullanıcının benzersiz bir kimlik numarası, adı, soyadı, adresi, yaşı ve cinsiyeti vardır. Kullanıcıların kişisel antrenman programları bulunur ve her antrenman programının benzersiz bir kimlik numarası ve adı vardır. Her antrenman programı belirli bir kullanıcıya atanır ve belirli bir sırada gerçekleştirilecek aktivitelerin listesini içerir. Kullanıcılar antrenman programlarında bulunan aktiviteleri gerçekleştirir. Gerçekleştirilen her aktivite için egzersiz süresi, yoğunluk ve kalp atış hızı kaydedilir. Kullanıcıların ayrıca birden fazla beslenme kaydı olabilir. Her beslenme kaydı kalori alımı, öğün türü ve tarih bilgilerini içerir.

## 2. Teknik Mimari ve Veritabanı Yaklaşımı

- **Hedef VTYS:** Microsoft Access (`.accdb`) — veritabanı dosyası `database/fitness_tracking.accdb` konumunda tutulur ve `.gitignore` ile sürüm kontrolü dışında bırakılır; uygulama arayüzü bu dosya üzerinden haberleşir.
- **Tek Kaynak Yaklaşımı:** Tüm şema, başlangıç verisi, görünüm ve sorgu tanımları `sql/` dizininde sürüm kontrollü olarak tutulur; `.accdb` dosyası bu SQL betikleri temel alınarak oluşturulur ve güncellenir.
- **Uygulama Arayüzü:** `.accdb` veritabanı ile haberleşen bir kullanıcı arayüzü geliştirilecektir.

### Planlanan `sql/` Dizin Yapısı

Veritabanını inşa eden kurulum betikleri ile senaryo ve test sorguları birbirinden ayrılmıştır:

```text
sql/
├── 00_drop_tables.sql          # [Sıfırlama] Ters bağımlılık sırasıyla DROP TABLE komutları
├── 01_create_tables.sql        # [Kurulum 1] 6 tablonun CREATE TABLE (DDL) tanımları
├── 02_seed_data.sql            # [Kurulum 2] Başlangıç ve örnek INSERT verileri (DML)
├── 03_views.sql                # [Kurulum 3] External Views tanımları (Faz 4'te eklenecek)
└── queries/                    # [Senaryo ve Test Sorguları — Faz 3'te eklenecek]
    ├── select_queries.sql      # Kurgulanan SELECT senaryoları
    ├── update_queries.sql      # Kurgulanan UPDATE senaryoları
    └── delete_queries.sql      # Kurgulanan DELETE senaryoları
```

## 3. Proje Yol Haritası

| Faz | Aşama | Hedef Çıktılar | Durum |
|---|---|---|---|
| **Faz 1** | Tasarım Kararları ve Dokümantasyon | ER tasarımı, ilişkisel şema, 3NF analizi, temel `docs/tr/` dokümanları, veri sözlüğü ve açık kararların netleştirilmesi | Devam Ediyor |
| **Faz 2** | Çekirdek Veritabanı Kurulumu | `sql/01_create_tables.sql`, `sql/02_seed_data.sql` ve MS Access `.accdb` dosyasının oluşturulup doğrulanması | Planlandı |
| **Faz 3** | Sorgu Senaryoları ve Testler | Dokümanda `SELECT` / `UPDATE` / `DELETE` senaryolarının kurgulanması ve `sql/queries/` dosyalarının `.accdb` üzerinde doğrulanması | Planlandı |
| **Faz 4** | External Views | External Views (`EV-xx`) gereksinimlerinin belirlenmesi ve `sql/03_views.sql` ile `.accdb`'ye eklenmesi | Planlandı |
| **Faz 5** | Kullanıcı Arayüzü | `.accdb` (tablolar ve External Views) ile haberleşen kullanıcı arayüzünün geliştirilmesi | Planlandı |
| **Faz 6** | Çeviri (`docs/en/`) ve Sürüm Hazırlığı | `docs/en/` çevirilerinin senkronize edilmesi, `.accdb` ve dokümantasyonun son doğrulaması | Planlandı |

## 4. Tasarım Kararları Durumu

SQL ve arayüz aşamaları için alınan ve açık kalan tasarım kararları:

- [x] SQL tablo ve sütun adlandırma standardı: İngilizce `snake_case`
- [x] Birincil anahtar stratejisi: `users.user_id` manuel (`TEXT(20)`), `program_activities` bileşik PK (`LONG`, `INTEGER`), diğer 4 tablo `AUTOINCREMENT`
- [x] `Yaş` alanı: Senaryoyla uyumlu olarak doğrudan `age` (`INTEGER`) saklanır
- [x] Silme politikası: Tüm FK'lerde bilinçli olarak `ON DELETE RESTRICT` (kasıtlı toplu silme uygulama katmanında kullanıcı onayıyla yönetilir)
- [x] Sütun değer kısıtları ve birimler: `intensity_rpe` (`1–10` RPE), `duration_minutes` (dakika), `meal_type` (`Breakfast`, `Lunch`, `Dinner`, `Snack`, `Other`), tarih alanları `DATETIME` — detaylar için bkz. [04-veri-sozlugu.md](./04-veri-sozlugu.md)
- [ ] External Views kapsamı ve rol yapısı (Faz 4)
- [ ] Arayüz programlama dili ve platformu (Faz 5)
