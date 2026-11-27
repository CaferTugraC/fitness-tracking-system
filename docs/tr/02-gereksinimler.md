# Sistem Gereksinimleri ve İş Kuralları

Bu doküman, Fitness Takibi Veritabanı Projesi'nin işlevsel gereksinimlerini (`FR`), iş kurallarını (`BR`), işlevsel olmayan gereksinimlerini (`NFR`) ve dış görünümlerini (`EV`) benzersiz kimliklerle tanımlar.

---

## 1. İşlevsel Gereksinimler (`FR`)

| ID | Gereksinim | Açıklama |
|---|---|---|
| **FR-01** | Kullanıcı Yönetimi | Sistem; her kullanıcı için benzersiz kimlik numarası, ad, soyad, adres, yaş ve cinsiyet bilgilerini saklayabilmeli, güncelleyebilmeli ve sorgulayabilmelidir. |
| **FR-02** | Antrenman Programı Yönetimi | Sistem; belirli bir kullanıcıya atanmış, benzersiz kimlik numarası, program adı, başlangıç tarihi ve bitiş tarihine sahip kişisel antrenman programlarını oluşturabilmeli ve yönetebilmelidir. |
| **FR-03** | Aktivite Kataloğu Yönetimi | Sistem; antrenman programlarından bağımsız, benzersiz kimlik numarasına ve ada sahip temel aktiviteleri (hareketleri) tanımlayabilmelidir. |
| **FR-04** | Sıralı Program Aktivitesi Tanımlama | Sistem; her antrenman programı için belirli bir sırada (`SıraNo`) gerçekleştirilecek aktivitelerin listesini tanımlayabilmelidir. |
| **FR-05** | Gerçekleştirilen Aktivite Kaydı | Kullanıcılar kendi antrenman programlarında yer alan aktiviteleri gerçekleştirdikçe tarih, egzersiz süresi, yoğunluk ve kalp atış hızı bilgileri kaydedilebilmelidir. Aynı program aktivitesi farklı zamanlarda birden fazla kez kaydedilebilmelidir. |
| **FR-06** | Beslenme Kaydı Yönetimi | Sistem; kullanıcılar için kalori alımı, öğün türü ve tarih bilgilerini içeren birden fazla beslenme kaydı (`Yemek Öğünü`) tutabilmelidir. |
| **FR-07** | Temel Veri İşlemleri ve Raporlama | Sistem; veriler üzerinde `SELECT`, `INSERT`, `UPDATE` ve `DELETE` işlemlerini desteklemelidir. |
| **FR-08** | Kullanıcı Arayüzü *(Planlandı — Faz 5)* | Veritabanı (`.accdb`) ile haberleşerek temel işlemleri gerçekleştiren bir kullanıcı arayüzü sunulacaktır. |

---

## 2. İş Kuralları (`BR`)

| ID | Kural | Uygulama Katmanı |
|---|---|---|
| **BR-01** | Her antrenman programı yalnızca tek bir kullanıcıya atanabilir; bir kullanıcının birden fazla kişisel antrenman programı olabilir (`1:N`). | Veritabanı Şeması (`Antrenman Programı.Kimlik FK`) |
| **BR-02** | Bir antrenman programında her sıra numarası (`SıraNo`) o program içinde benzersizdir ve tam olarak bir aktiviteye karşılık gelir. | Veritabanı Şeması (`Program Aktivitesi` bileşik PK `(ProgramID, SıraNo)` + `AktiviteID FK`) |
| **BR-03** | Kullanıcılar yalnızca ilgili antrenman programının içeriğinde tanımlı olan aktiviteleri o program kapsamında gerçekleştirebilir. | Veritabanı Şeması (`Aktivite Detayı` bileşik FK `(ProgramID, SıraNo) → Program Aktivitesi`) |
| **BR-04** | Gerçekleştirilen her aktivite kaydı, ait olduğu program üzerinden yalnızca o programın sahibi olan kullanıcıyla ilişkilendirilir; başka bir kullanıcının programına çelişkili kayıt girilemez. | Veritabanı Şeması (döngüsüz zincir: `Aktivite Detayı → Program Aktivitesi → Antrenman Programı → Kullanıcı`) + Uygulama Yetkilendirmesi |
| **BR-05** | Bir kullanıcının birden fazla beslenme kaydı olabilir; her beslenme kaydı tek bir kullanıcıya aittir (`1:N`). | Veritabanı Şeması (`Yemek Öğünü.Kimlik FK`) |
| **BR-06** | Değer aralığı ve tarih doğrulama kuralları (`intensity_rpe` `1–10`, `duration_minutes > 0`, `calories > 0`, `heart_rate > 0`, `end_date >= start_date`, `activity_details.activity_date` değerinin program tarih aralığında olması, izin verilen `meal_type` listesi). | Access Tablo Doğrulama Kuralı + Uygulama Katmanı *(bkz. [04-veri-sozlugu.md](./04-veri-sozlugu.md))* |

---

## 3. İşlevsel Olmayan Gereksinimler (`NFR`)

| ID | Kategori | Gereksinim |
|---|---|---|
| **NFR-01** | Veri Bütünlüğü ve Normalizasyon | İlişkisel veritabanı şeması en az **3. Normal Form (3NF)** (mevcut tasarımda **BCNF**) kurallarını sağlamalı ve tüm referans bütünlüğü kuralları PK/FK kısıtlarıyla zorlanmalıdır. |
| **NFR-02** | Platform Uyumluluğu | Tüm SQL tanımları ve sorguları **Microsoft Access (`.accdb`)** (ACE/Jet SQL) sözdizimi ile tam uyumlu olmalıdır. |
| **NFR-03** | Tek Kaynak ve Sürüm Kontrolü | Tüm DDL/DML SQL komutları `sql/` dizininde düzenli dosyalar halinde tutulmalı; kurulum SQL betikleri (`00_`, `01_`, `02_`, `03_`) ile senaryo ve test sorguları (`sql/queries/`) ayrılmalı, `scripts/build_db.ps1` ile `.accdb` üzerinde yeniden üretilebilmelidir. |
| **NFR-04** | Çift Dilli Dokümantasyon | Dokümantasyon `docs/tr/` altında kaynak olarak hazırlanır, sürüm öncesi `docs/en/` ile senkronize edilir. |

---

## 4. External Views (`EV`)

> **Durum:** Faz 4'te tanımlanacaktır (`EV-01`, `EV-02`, ...).

---

## 5. Sorgu Senaryoları (`QS`)

> **Durum:** Faz 3'te `SELECT`, `UPDATE` ve `DELETE` senaryoları kurgulanıp `sql/queries/` ile eşleştirilecektir.

---

## 6. İzlenebilirlik Matrisi

| Gereksinim / Kural | Karşılayan SQL Tablosu | Veritabanı Mekanizması | SQL Dosyası |
|---|---|---|---|
| `FR-01` | `users` | `PK(user_id)` | `sql/01_create_tables.sql` |
| `FR-02`, `BR-01` | `workout_programs` | `PK(program_id)`, `FK(user_id)` | `sql/01_create_tables.sql` |
| `FR-03` | `activities` | `PK(activity_id)`, `UNIQUE(activity_name)` | `sql/01_create_tables.sql` |
| `FR-04`, `BR-02` | `program_activities` | Bileşik `PK(program_id, order_no)`, `FK(program_id)`, `FK(activity_id)` | `sql/01_create_tables.sql` |
| `FR-05`, `BR-03`, `BR-04` | `activity_details` | `PK(activity_detail_id)`, Bileşik `FK(program_id, order_no)` | `sql/01_create_tables.sql` |
| `FR-06`, `BR-05` | `meals` | `PK(meal_id)`, `FK(user_id)` | `sql/01_create_tables.sql` |
| `BR-06` | Tüm ilgili tablolar | MS Access *Validation Rules* + Uygulama Katmanı | `scripts/build_db.ps1` |
| `FR-07` | Tüm tablolar | `INSERT`, `SELECT`, `UPDATE`, `DELETE` | `sql/02_seed_data.sql`, `sql/queries/` |
