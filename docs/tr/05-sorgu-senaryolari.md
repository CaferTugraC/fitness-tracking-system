# Sorgu Senaryoları ve Test Sorguları

Bu doküman, Fitness Takibi Sistemi'nin Microsoft Access (`.accdb`) veritabanı üzerinde çalışan `SELECT`, `UPDATE` ve `DELETE` senaryolarını (`QS-01`–`QS-10`) ve `ON DELETE RESTRICT` referans bütünlüğü doğrulama testini tanımlar.

Tüm çalışan sorgular aşağıdaki dosyalarda tek kaynak olarak tutulur ve `scripts/build_db.ps1 -Mode SaveQueries` (veya `-Mode Rebuild -CleanQueries`) komutuyla `database/fitness-tracking-system.accdb` içerisine sıralı MS Access kayıtlı sorguları (`QueryDefs`) olarak kaydedilir:

- `sql/queries/select_queries.sql` (`04_select_01_...` – `04_select_04_...`)
- `sql/queries/update_queries.sql` (`05_update_01_...` – `05_update_03_...`)
- `sql/queries/delete_queries.sql` (`06_delete_01_...` – `06_delete_03_...`)

> **MS Access (ACE/Jet SQL) Uyum Kuralları:**
> - 3 ve daha fazla tablolu `JOIN` ifadelerinde iç içe parantez yapısı kullanılır.
> - Tarih sabitleri `#YYYY-MM-DD#` biçiminde yazılır.
> - Tüm güncellemeler [04-veri-sozlugu.md](./04-veri-sozlugu.md) içindeki 10 `Validation Rule` kısıtına, tüm silmeler `ON DELETE RESTRICT` kuralına uygundur.

---

## 1. `SELECT` Senaryoları (`sql/queries/select_queries.sql`)

### QS-01 — Kullanıcıların Antrenman Programları ve Sıralı Aktivite Planı
- **Kayıtlı Sorgu Adı:** `04_select_01_program_schedule`
- **İlgili Gereksinimler / Kurallar:** `FR-01`, `FR-02`, `FR-03`, `FR-04`, `BR-01`, `BR-02`
- **Amaç:** Her kullanıcının sahip olduğu antrenman programlarını ve bu programlarda yer alan aktiviteleri uygulama sırasına (`order_no`) göre listeler. Aynı aktivitenin bir programda farklı sıralarda tekrarlanabilmesini (`Program 1`: `1: Running`, `2: Push-up`, `3: Running`) doğrular.
- **SQL Yapısı:** 4 tablolu iç içe `INNER JOIN`, `ORDER BY`.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    wp.program_id,
    wp.program_name,
    pa.order_no,
    a.activity_name
FROM ((users AS u
    INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id)
    INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id)
    INNER JOIN activities AS a ON pa.activity_id = a.activity_id
ORDER BY u.user_id, wp.program_id, pa.order_no;
```

- **Başlangıç Verisiyle Doğrulanan Sonuç (9 satır):**

| `user_id` | `full_name` | `program_id` | `program_name` | `order_no` | `activity_name` |
|---|---|---:|---|---:|---|
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 1 | Running |
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 2 | Push-up |
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 3 | Running |
| `10000000001` | Alice Johnson | 2 | Core and Mobility Plan | 1 | Plank |
| `10000000001` | Alice Johnson | 2 | Core and Mobility Plan | 2 | Squat |
| `10000000002` | Liam Carter | 3 | Full Body Strength | 1 | Push-up |
| `10000000002` | Liam Carter | 3 | Full Body Strength | 2 | Squat |
| `10000000003` | Maya Patel | 4 | Endurance Cycling Plan | 1 | Cycling |
| `10000000004` | Noah Brooks | 5 | Low-Impact Recovery | 1 | Swimming |

---

### QS-02 — Kullanıcı Bazlı Egzersiz Performans Özeti (Kasım 2026)
- **Kayıtlı Sorgu Adı:** `04_select_02_user_workout_summary`
- **İlgili Gereksinimler / Kurallar:** `FR-05`, `FR-07`, `BR-03`, `BR-04`
- **Amaç:** `#2026-11-01#`–`#2026-11-30#` tarih aralığında en az bir egzersiz gerçekleştirmiş kullanıcıların toplam seans sayısını, toplam egzersiz süresini, ortalama yoğunluğunu (`intensity_rpe`) ve en yüksek kalp atış hızını hesaplar.
- **SQL Yapısı:** 4 tablolu iç içe `INNER JOIN`, bileşik FK eşleşmesi `(program_id, order_no)`, `BETWEEN #...# AND #...#`, `GROUP BY`, `COUNT`, `SUM`, `AVG`, `MAX`, `ORDER BY`.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    COUNT(ad.activity_detail_id) AS total_sessions,
    SUM(ad.duration_minutes) AS total_duration_min,
    ROUND(AVG(ad.intensity_rpe), 2) AS avg_intensity_rpe,
    MAX(ad.heart_rate) AS max_heart_rate
FROM ((users AS u
    INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id)
    INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id)
    INNER JOIN activity_details AS ad ON (pa.program_id = ad.program_id AND pa.order_no = ad.order_no)
WHERE ad.activity_date BETWEEN #2026-11-01# AND #2026-11-30#
GROUP BY u.user_id, u.first_name, u.last_name
ORDER BY SUM(ad.duration_minutes) DESC;
```

- **Başlangıç Verisiyle Doğrulanan Sonuç (3 satır):**

| `user_id` | `full_name` | `total_sessions` | `total_duration_min` | `avg_intensity_rpe` | `max_heart_rate` |
|---|---|---:|---:|---:|---:|
| `10000000001` | Alice Johnson | 4 | 90 | 6,5 | 158 |
| `10000000003` | Maya Patel | 1 | 45 | 7 | 148 |
| `10000000002` | Liam Carter | 2 | 45 | 8,5 | 144 |

---

### QS-03 — Günlük Yüksek Kalori Alımı Raporu (`>= 1000` kcal)
- **Kayıtlı Sorgu Adı:** `04_select_03_daily_calorie_intake`
- **İlgili Gereksinimler / Kurallar:** `FR-06`, `FR-07`, `BR-05`
- **Amaç:** Kullanıcıların gün bazında öğün sayısını ve toplam kalori alımını hesaplar; günlük toplam kalorisi `1000` kcal ve üzerinde olan günleri yüksekten düşüğe sıralar.
- **SQL Yapısı:** `INNER JOIN`, `GROUP BY`, `COUNT`, `SUM`, `HAVING`, `ORDER BY`.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    m.meal_date,
    COUNT(m.meal_id) AS meal_count,
    SUM(m.calories) AS total_calories
FROM users AS u
    INNER JOIN meals AS m ON u.user_id = m.user_id
GROUP BY u.user_id, u.first_name, u.last_name, m.meal_date
HAVING SUM(m.calories) >= 1000
ORDER BY SUM(m.calories) DESC;
```

- **Başlangıç Verisiyle Doğrulanan Sonuç (2 satır):**

| `user_id` | `full_name` | `meal_date` | `meal_count` | `total_calories` |
|---|---|---|---:|---:|
| `10000000001` | Alice Johnson | `2026-11-03` | 3 | 1310 |
| `10000000002` | Liam Carter | `2026-11-04` | 2 | 1300 |

---

### QS-04 — Henüz Gerçekleştirilmemiş Program Adımları
- **Kayıtlı Sorgu Adı:** `04_select_04_unlogged_program_steps`
- **İlgili Gereksinimler / Kurallar:** `FR-04`, `FR-05`, `BR-02`, `BR-03`
- **Amaç:** Antrenman programlarında tanımlı olduğu hâlde henüz hiçbir gerçekleştirme kaydı (`activity_details`) bulunmayan program adımlarını tespit eder.
- **SQL Yapısı:** 5 tablo, bileşik anahtar üzerinden dış `LEFT JOIN` ve `WHERE ... IS NULL` filtresi.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    wp.program_id,
    wp.program_name,
    pa.order_no,
    a.activity_name
FROM (((users AS u
    INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id)
    INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id)
    INNER JOIN activities AS a ON pa.activity_id = a.activity_id)
    LEFT JOIN activity_details AS ad ON (pa.program_id = ad.program_id AND pa.order_no = ad.order_no)
WHERE ad.activity_detail_id IS NULL
ORDER BY wp.program_id, pa.order_no;
```

- **Başlangıç Verisiyle Doğrulanan Sonuç (3 satır):**

| `user_id` | `full_name` | `program_id` | `program_name` | `order_no` | `activity_name` |
|---|---|---:|---|---:|---|
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 3 | Running |
| `10000000001` | Alice Johnson | 2 | Core and Mobility Plan | 2 | Squat |
| `10000000004` | Noah Brooks | 5 | Low-Impact Recovery | 1 | Swimming |

---

## 2. `UPDATE` Senaryoları (`sql/queries/update_queries.sql`)

### QS-05 — Kullanıcı Adres Bilgisi Güncelleme
- **Kayıtlı Sorgu Adı:** `05_update_01_user_address`
- **İlgili Gereksinimler / Kurallar:** `FR-01`, `FR-07`
- **Amaç:** `user_id = '10000000001'` (Alice Johnson) kullanıcısının açık adres bilgisini günceller.
- **Doğrulama Sonucu:** `1` satır etkilenir (`120 Oak Street, Austin, TX` → `250 Congress Ave, Austin, TX`).

```sql
UPDATE users
SET address = '250 Congress Ave, Austin, TX'
WHERE user_id = '10000000001';
```

---

### QS-06 — Antrenman Programı Bitiş Tarihini Uzatma
- **Kayıtlı Sorgu Adı:** `05_update_02_extend_program_end_date`
- **İlgili Gereksinimler / Kurallar:** `FR-02`, `FR-07`, `BR-06`
- **Amaç:** `program_id = 1` (`Morning Cardio Boost`) programının bitiş tarihini `#2026-11-30#` değerinden `#2026-12-15#` değerine uzatır.
- **Doğrulama Kuralı Uyumu:** `workout_programs` tablo seviyesi `Validation Rule` (`[end_date] >= [start_date]`) sağlanır (`#2026-12-15# >= #2026-11-01#`).
- **Doğrulama Sonucu:** `1` satır etkilenir.

```sql
UPDATE workout_programs
SET end_date = #2026-12-15#
WHERE program_id = 1;
```

---

### QS-07 — Gerçekleştirilen Egzersiz Kaydının Ölçümlerini Düzeltme
- **Kayıtlı Sorgu Adı:** `05_update_03_activity_detail_metrics`
- **İlgili Gereksinimler / Kurallar:** `FR-05`, `FR-07`, `BR-06`
- **Amaç:** `activity_detail_id = 2` (Program 1, Sıra 2 — Push-up) kaydındaki süre, yoğunluk ve kalp atış hızı değerlerini düzeltir.
- **Doğrulama Kuralı Uyumu:** `duration_minutes > 0` (`20`), `intensity_rpe Between 1 And 10` (`7`), `heart_rate > 0 And <= 250` (`132`).
- **Doğrulama Sonucu:** `1` satır etkilenir.

```sql
UPDATE activity_details
SET duration_minutes = 20,
    intensity_rpe = 7,
    heart_rate = 132
WHERE activity_detail_id = 2;
```

---

## 3. `DELETE` Senaryoları (`sql/queries/delete_queries.sql`)

Aşağıdaki tüm silme sorguları `ON DELETE RESTRICT` kuralına tam uyumludur. Üç sorgunun tamamı başlangıç verisi üzerinde sırayla çalıştırıldığında dahi tüm tablolarda en az **5 kayıt** kalır.

### QS-08 — Hatalı Beslenme Kaydını Silme
- **Kayıtlı Sorgu Adı:** `06_delete_01_meal_record`
- **İlgili Gereksinimler / Kurallar:** `FR-06`, `FR-07`, `BR-05`
- **Amaç:** `meal_id = 3` (Alice Johnson — Snack, 210 kcal) kaydını siler. `meals` tablosuna referans veren alt tablo bulunmadığından silme doğrudan gerçekleşir.
- **Doğrulama Sonucu:** `1` satır silinir (`meals`: `6 → 5` satır).

```sql
DELETE FROM meals
WHERE meal_id = 3;
```

---

### QS-09 — Gerçekleştirilen Egzersiz Kaydını Silme
- **Kayıtlı Sorgu Adı:** `06_delete_02_activity_detail_record`
- **İlgili Gereksinimler / Kurallar:** `FR-05`, `FR-07`
- **Amaç:** `activity_detail_id = 4` (Alice Johnson — Program 2 Sıra 1, Plank) egzersiz kaydını siler. `activity_details` uç tablo olduğundan silme doğrudan gerçekleşir.
- **Doğrulama Sonucu:** `1` satır silinir (`activity_details`: `7 → 6` satır).

```sql
DELETE FROM activity_details
WHERE activity_detail_id = 4;
```

---

### QS-10 — Henüz Gerçekleştirilmemiş Program Adımını Bileşik PK ile Silme
- **Kayıtlı Sorgu Adı:** `06_delete_03_unused_program_activity`
- **İlgili Gereksinimler / Kurallar:** `FR-04`, `FR-07`, `BR-02`
- **Amaç:** `program_id = 2` ve `order_no = 2` (`Core and Mobility Plan` — 2. adım: Squat) kaydını bileşik birincil anahtar koşuluyla siler. Bu adım için `activity_details` tablosunda alt kayıt bulunmadığından `ON DELETE RESTRICT` kuralını ihlal etmeden silinir.
- **Doğrulama Sonucu:** `1` satır silinir (`program_activities`: `9 → 8` satır).

```sql
DELETE FROM program_activities
WHERE program_id = 2 AND order_no = 2;
```

### Silme Senaryoları Sonrası Tablo Satır Sayıları

| Tablo | Başlangıç Satır Sayısı | `QS-08`..`QS-10` Sonrası |
|---|---:|---:|
| `users` | 5 | 5 |
| `activities` | 6 | 6 |
| `workout_programs` | 5 | 5 |
| `meals` | 6 | 5 |
| `program_activities` | 9 | 8 |
| `activity_details` | 7 | 6 |

---

## 4. `ON DELETE RESTRICT` Referans Bütünlüğü Doğrulama Testi (Negatif Senaryo)

Şemadaki tüm yabancı anahtar ilişkilerinde bilinçli olarak **`ON DELETE RESTRICT`** politikası uygulandığından ([04-veri-sozlugu.md](./04-veri-sozlugu.md) Bölüm 3), alt tablolarda ilişkili kaydı bulunan bir üst satırın doğrudan silinmesi veritabanı motoru tarafından engellenir.

**Test Sorgusu:**

```sql
DELETE FROM workout_programs
WHERE program_id = 1;
```

- **Beklenen ve Doğrulanan MS Access Davranışı:** `program_activities` tablosunda `program_id = 1` değerine bağlı 3 adım bulunduğundan MS Access işlemi reddeder ve şu referans bütünlüğü hatasını üretir:
  > `'program_activities' tablosunda ilişkili kayıtlar olduğundan kayıt silinemiyor veya değiştirilemiyor.`
- **Kayıtlı Sorgu Politikası:** Bu ifade kasıtlı olarak hata üretmek üzere tasarlanmış bir doğrulama testi olduğundan `sql/queries/delete_queries.sql` içine veya MS Access `QueryDefs` listesine eklenmemiştir.
- **Kasıtlı Toplu Silme Sırası:** İlişkili kayıtları bulunan bir antrenman programını silmek gerektiğinde uygulama katmanında kullanıcı onayıyla alt tablodan üst tabloya doğru `activity_details` → `program_activities` → `workout_programs` sırası izlenir.
