# Veri Sözlüğü

Bu doküman, Fitness Takibi Sistemi'nin mantıksal ve fiziksel (**Microsoft Access `.accdb`**) katmandaki tüm tablolarını, sütunlarını, veri tiplerini, anahtarlarını ve doğrulama kurallarını tanımlar.

---

## 1. Adlandırma ve ER → SQL Eşleme Standardı

Tüm veritabanı nesneleri İngilizce **`snake_case`** standardında tanımlanır.

| ER Varlığı (Türkçe) | SQL Tablo Adı | Birincil Anahtar (PK) | PK Üretim Stratejisi |
|---|---|---|---|
| `Kullanıcı` | `users` | `user_id` | Manuel (`TEXT(20)`) |
| `Antrenman Programı` | `workout_programs` | `program_id` | `AUTOINCREMENT` |
| `Yemek Öğünü` | `nutrition_logs` | `nutrition_log_id` | `AUTOINCREMENT` |
| `Aktivite` | `activities` | `activity_id` | `AUTOINCREMENT` |
| `Program Aktivitesi` | `program_activities` | `(program_id, sequence_no)` | Bileşik PK (`LONG`, `INTEGER`) |
| `Aktivite Detayı` | `activity_logs` | `activity_log_id` | `AUTOINCREMENT` |

---

## 2. Tablo ve Sütun Tanımları

### 2.1 `users` (`Kullanıcı`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `user_id` | `TEXT(20)` | `PK`, `NOT NULL` | Kullanıcının benzersiz kimlik numarası. Uzun kimlik numaralarında 32-bit `LONG` taşmasını önlemek için `TEXT(20)` seçilmiştir. |
| `first_name` | `TEXT(50)` | `NOT NULL` | Kullanıcının adı. |
| `last_name` | `TEXT(50)` | `NOT NULL` | Kullanıcının soyadı. |
| `address` | `TEXT(255)` | `NOT NULL` | Kullanıcının açık adresi. |
| `age` | `INTEGER` | `NOT NULL` | Kullanıcının yaşı (`age > 0 AND age <= 120`). |
| `gender` | `TEXT(20)` | `NOT NULL` | Cinsiyet (`'Male'`, `'Female'`, `'Other'`). |

---

### 2.2 `workout_programs` (`Antrenman Programı`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `program_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Antrenman programının benzersiz kimliği. |
| `user_id` | `TEXT(20)` | `FK → users(user_id)`, `NOT NULL` | Programın atandığı kullanıcı. |
| `program_name` | `TEXT(100)` | `NOT NULL` | Antrenman programının adı. |
| `start_date` | `DATETIME` | `NOT NULL` | Programın başlangıç tarihi. |
| `end_date` | `DATETIME` | `NOT NULL` | Programın bitiş tarihi (`end_date >= start_date`). |

---

### 2.3 `activities` (`Aktivite`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `activity_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Katalogdaki aktivitenin benzersiz kimliği. |
| `activity_name` | `TEXT(100)` | `NOT NULL`, `UNIQUE` | Aktivitenin (hareketin) benzersiz adı (ör. `'Running'`, `'Push-up'`). |

---

### 2.4 `program_activities` (`Program Aktivitesi` — Zayıf Varlık)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `program_id` | `LONG` | `PK`, `FK → workout_programs(program_id)`, `NOT NULL` | Ait olduğu antrenman programı (`AUTOINCREMENT` ile eşleşen 32-bit tamsayı). |
| `sequence_no` | `INTEGER` | `PK`, `NOT NULL` | Aktivitenin program içindeki sırası (`sequence_no >= 1`). |
| `activity_id` | `LONG` | `FK → activities(activity_id)`, `NOT NULL` | Bu sırada gerçekleştirilecek katalog aktivitesi. |

---

### 2.5 `activity_logs` (`Aktivite Detayı`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `activity_log_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Gerçekleştirilen aktivite kaydının benzersiz kimliği. |
| `program_id` | `LONG` | `FK (bileşik) → program_activities(program_id, sequence_no)`, `NOT NULL` | Gerçekleştirilen aktivitenin ait olduğu program. |
| `sequence_no` | `INTEGER` | `FK (bileşik) → program_activities(program_id, sequence_no)`, `NOT NULL` | Gerçekleştirilen aktivitenin program içindeki sırası. |
| `log_date` | `DATETIME` | `NOT NULL` | Aktivitenin gerçekleştirildiği tarih (`start_date <= log_date <= end_date`). |
| `duration_minutes` | `INTEGER` | `NOT NULL` | Egzersiz süresi, dakika cinsinden (`duration_minutes > 0`). |
| `intensity_rpe` | `INTEGER` | `NOT NULL` | Algılanan zorluk / yoğunluk ölçeği — RPE (`1 <= intensity_rpe <= 10`). |
| `heart_rate` | `INTEGER` | `NOT NULL` | Kalp atış hızı, atım/dakika (bpm) cinsinden (`heart_rate > 0 AND heart_rate <= 250`). |

---

### 2.6 `nutrition_logs` (`Yemek Öğünü`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `nutrition_log_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Beslenme kaydının benzersiz kimliği. |
| `user_id` | `TEXT(20)` | `FK → users(user_id)`, `NOT NULL` | Kaydın ait olduğu kullanıcı. |
| `meal_type` | `TEXT(30)` | `NOT NULL` | Öğün kategorisi (`'Breakfast'`, `'Lunch'`, `'Dinner'`, `'Snack'`, `'Other'`). |
| `calories` | `INTEGER` | `NOT NULL` | Alınan kalori miktarı, kcal (`calories > 0`). |
| `log_date` | `DATETIME` | `NOT NULL` | Beslenme kaydının tarihi. |

---

## 3. Silme Politikası ve Referans Bütünlüğü

Tüm yabancı anahtar ilişkilerinde **`ON DELETE RESTRICT`** (MS Access varsayılan referans bütünlüğü davranışı) bilinçli olarak uygulanır:

| İlişki (Alt Tablo → Üst Tablo) | Silme Politikası | Gerekçe |
|---|---|---|
| `workout_programs.user_id → users.user_id` | `RESTRICT` | Aktif programı bulunan kullanıcının yanlışlıkla silinerek ilişkili verilerini kaybetmesini önler. |
| `nutrition_logs.user_id → users.user_id` | `RESTRICT` | Beslenme geçmişi bulunan kullanıcının kazara silinmesini önler. |
| `program_activities.program_id → workout_programs.program_id` | `RESTRICT` | Program adımlarının ve bunlara bağlı egzersiz kayıtlarının habersiz silinmesini önler. |
| `program_activities.activity_id → activities.activity_id` | `RESTRICT` | Programlarda kullanılmış bir aktivitenin katalogdan silinerek geçmiş kayıtları bozmasını önler. |
| `activity_logs.(program_id, sequence_no) → program_activities.(program_id, sequence_no)` | `RESTRICT` | Gerçekleştirme geçmişi bulunan bir program adımının doğrudan silinmesini önler. |

> **Kasıtlı Toplu Silme:** Bir kullanıcı veya antrenman programı gerçekten silinmek istendiğinde, uygulama katmanında kullanıcıdan açık onay alınarak alt tablolardan üst tablolara doğru sıralı silme (`activity_logs` → `program_activities` → `workout_programs` / `nutrition_logs` → `users`) gerçekleştirilir.

---

## 4. Kısıt Uygulama Katmanları (MS Access Platform Sınırları)

Microsoft Access (ACE/Jet SQL) motorunun teknik sınırları nedeniyle kısıtlar aşağıdaki katmanlara dağıtılır:

| Kısıt Türü | Örnekler | Uygulama Katmanı |
|---|---|---|
| **Yapısal Kısıtlar (`PK`, `FK`, `UNIQUE`, `NOT NULL`, `RESTRICT`)** | Tüm birincil/yabancı anahtarlar, bileşik FK, benzersiz `activity_name` | `sql/01_create_tables.sql` (Veritabanı DDL) |
| **Tek Sütun / Satır İçi Alan Kısıtları** | `intensity_rpe BETWEEN 1 AND 10`, `duration_minutes > 0`, `calories > 0`, `meal_type IN (...)`, `end_date >= start_date` | Access Tablo Doğrulama Kuralı (*Validation Rule*) + Uygulama Katmanı *(MS Access standart SQL görünümü `CREATE TABLE` içinde `CHECK` desteklemez)* |
| **Çok Tablolu İş Kuralları ve Yetkilendirme** | `activity_logs.log_date` değerinin ilgili programın `start_date`–`end_date` aralığında olması; oturumdaki kullanıcının yalnızca kendi `program_id`'sine kayıt girmesi | Uygulama Katmanı *(MS Access standart SQL `CREATE TRIGGER` desteklemez)* |
