# Veri Sözlüğü

Bu doküman, Fitness Takibi Sistemi'nin mantıksal ve fiziksel (**Microsoft Access `.accdb`**) katmandaki tüm tablolarını, sütunlarını, veri tiplerini, anahtarlarını ve doğrulama kurallarını tanımlar.

---

## 1. Adlandırma ve ER → SQL Eşleme Standardı

Tüm veritabanı nesneleri İngilizce **`snake_case`** standardında tanımlanır; MS Access/SQL rezerve kelimelerinden (`User`, `Name`, `Date`) kaçınılmıştır.

| ER Varlığı (Türkçe) | ER Varlığı (`er-diagram-en.png`) | SQL Tablo Adı | Birincil Anahtar (PK) | PK Üretim Stratejisi |
|---|---|---|---|---|
| `Kullanıcı` | `User` | `users` | `user_id` | Manuel (`TEXT(20)`) |
| `Antrenman Programı` | `Workout Program` | `workout_programs` | `program_id` | `AUTOINCREMENT` |
| `Yemek Öğünü` | `Meal` | `meals` | `meal_id` | `AUTOINCREMENT` |
| `Aktivite` | `Activity` | `activities` | `activity_id` | `AUTOINCREMENT` |
| `Program Aktivitesi` | `Program Activity` | `program_activities` | `(program_id, order_no)` | Bileşik PK (`LONG`, `INTEGER`) |
| `Aktivite Detayı` | `Activity Detail` | `activity_details` | `activity_detail_id` | `AUTOINCREMENT` |

---

## 2. Tablo ve Sütun Tanımları

### 2.1 `users` (`User` / `Kullanıcı`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `user_id` | `TEXT(20)` | `PK`, `NOT NULL` | Kullanıcının 11 haneli benzersiz kimlik numarası (ör. `'10000000001'`). 32-bit `LONG` taşmasını önlemek için `TEXT(20)` seçilmiştir. |
| `first_name` | `TEXT(50)` | `NOT NULL` | Kullanıcının adı (`Name` rezerve kelimesi yerine `first_name`). |
| `last_name` | `TEXT(50)` | `NOT NULL` | Kullanıcının soyadı. |
| `address` | `TEXT(255)` | `NOT NULL` | Kullanıcının açık adresi. |
| `age` | `INTEGER` | `NOT NULL` | Kullanıcının yaşı (`age > 0 AND age <= 120`). |
| `gender` | `TEXT(20)` | `NOT NULL` | Cinsiyet (`'Male'`, `'Female'`, `'Other'`). |

---

### 2.2 `workout_programs` (`Workout Program` / `Antrenman Programı`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `program_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Antrenman programının benzersiz kimliği. |
| `user_id` | `TEXT(20)` | `FK → users(user_id)`, `NOT NULL` | Programın atandığı kullanıcı. |
| `program_name` | `TEXT(100)` | `NOT NULL` | Antrenman programının adı. |
| `start_date` | `DATETIME` | `NOT NULL` | Programın başlangıç tarihi. |
| `end_date` | `DATETIME` | `NOT NULL` | Programın bitiş tarihi (`end_date >= start_date`). |

---

### 2.3 `activities` (`Activity` / `Aktivite`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `activity_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Katalogdaki aktivitenin benzersiz kimliği. |
| `activity_name` | `TEXT(100)` | `NOT NULL`, `UNIQUE` | Aktivitenin (hareketin) benzersiz adı (ör. `'Running'`, `'Push-up'`). |

---

### 2.4 `program_activities` (`Program Activity` / `Program Aktivitesi` — Zayıf Varlık)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `program_id` | `LONG` | `PK`, `FK → workout_programs(program_id)`, `NOT NULL` | Ait olduğu antrenman programı (`AUTOINCREMENT` ile eşleşen 32-bit tamsayı). |
| `order_no` | `INTEGER` | `PK`, `NOT NULL` | Aktivitenin program içindeki sırası (`order_no >= 1`). |
| `activity_id` | `LONG` | `FK → activities(activity_id)`, `NOT NULL` | Bu sırada gerçekleştirilecek katalog aktivitesi. |

---

### 2.5 `activity_details` (`Activity Detail` / `Aktivite Detayı`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `activity_detail_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Gerçekleştirilen aktivite kaydının benzersiz kimliği. |
| `program_id` | `LONG` | `FK (bileşik) → program_activities(program_id, order_no)`, `NOT NULL` | Gerçekleştirilen aktivitenin ait olduğu program. |
| `order_no` | `INTEGER` | `FK (bileşik) → program_activities(program_id, order_no)`, `NOT NULL` | Gerçekleştirilen aktivitenin program içindeki sırası. |
| `activity_date` | `DATETIME` | `NOT NULL` | Aktivitenin gerçekleştirildiği tarih (`start_date <= activity_date <= end_date`; `Date` rezerve fonksiyonu yerine `activity_date`). |
| `duration_minutes` | `INTEGER` | `NOT NULL` | Egzersiz süresi, dakika cinsinden (`duration_minutes > 0`). |
| `intensity_rpe` | `INTEGER` | `NOT NULL` | Algılanan zorluk / yoğunluk ölçeği — RPE (`1 <= intensity_rpe <= 10`). |
| `heart_rate` | `INTEGER` | `NOT NULL` | Kalp atış hızı, atım/dakika (bpm) cinsinden (`heart_rate > 0 AND heart_rate <= 250`). |

---

### 2.6 `meals` (`Meal` / `Yemek Öğünü`)

| Sütun Adı | MS Access Tipi | Kısıtlar | Açıklama ve Doğrulama Kuralı |
|---|---|---|---|
| `meal_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Beslenme kaydının benzersiz kimliği. |
| `user_id` | `TEXT(20)` | `FK → users(user_id)`, `NOT NULL` | Kaydın ait olduğu kullanıcı. |
| `meal_type` | `TEXT(30)` | `NOT NULL` | Öğün kategorisi (`'Breakfast'`, `'Lunch'`, `'Dinner'`, `'Snack'`, `'Other'`). |
| `calories` | `INTEGER` | `NOT NULL` | Alınan kalori miktarı, kcal (`calories > 0`). |
| `meal_date` | `DATETIME` | `NOT NULL` | Beslenme kaydının tarihi (`Date` rezerve fonksiyonu yerine `meal_date`). |

---

## 3. Silme Politikası ve Referans Bütünlüğü

Tüm yabancı anahtar ilişkilerinde **`ON DELETE RESTRICT`** (MS Access varsayılan referans bütünlüğü davranışı) bilinçli olarak uygulanır:

| İlişki (Alt Tablo → Üst Tablo) | Silme Politikası | Gerekçe |
|---|---|---|
| `workout_programs.user_id → users.user_id` | `RESTRICT` | Aktif programı bulunan kullanıcının yanlışlıkla silinerek ilişkili verilerini kaybetmesini önler. |
| `meals.user_id → users.user_id` | `RESTRICT` | Beslenme geçmişi bulunan kullanıcının kazara silinmesini önler. |
| `program_activities.program_id → workout_programs.program_id` | `RESTRICT` | Program adımlarının ve bunlara bağlı egzersiz kayıtlarının habersiz silinmesini önler. |
| `program_activities.activity_id → activities.activity_id` | `RESTRICT` | Programlarda kullanılmış bir aktivitenin katalogdan silinerek geçmiş kayıtları bozmasını önler. |
| `activity_details.(program_id, order_no) → program_activities.(program_id, order_no)` | `RESTRICT` | Gerçekleştirme geçmişi bulunan bir program adımının doğrudan silinmesini önler. |

> **Kasıtlı Toplu Silme:** Bir kullanıcı veya antrenman programı gerçekten silinmek istendiğinde, uygulama katmanında kullanıcıdan açık onay alınarak alt tablolardan üst tablolara doğru sıralı silme (`activity_details` → `program_activities` → `workout_programs` / `meals` → `users`) gerçekleştirilir.

---

## 4. Kısıt Uygulama Katmanları (MS Access Platform Sınırları)

Microsoft Access (ACE/Jet SQL) motorunun teknik sınırları nedeniyle kısıtlar aşağıdaki katmanlara dağıtılır:

| Kısıt Türü | Örnekler | Uygulama Katmanı |
|---|---|---|
| **Yapısal Kısıtlar (`PK`, `FK`, `UNIQUE`, `NOT NULL`, `RESTRICT`)** | Tüm birincil/yabancı anahtarlar, bileşik FK, benzersiz `activity_name` | `sql/01_create_tables.sql` (Veritabanı DDL) |
| **Tek Sütun / Satır İçi Alan Kısıtları** | `intensity_rpe BETWEEN 1 AND 10`, `duration_minutes > 0`, `calories > 0`, `meal_type IN (...)`, `end_date >= start_date` | Access Tablo Doğrulama Kuralı (*Validation Rule*) + Uygulama Katmanı *(MS Access standart SQL görünümü `CREATE TABLE` içinde `CHECK` desteklemez)* |
| **Çok Tablolu İş Kuralları ve Yetkilendirme** | `activity_details.activity_date` değerinin ilgili programın `start_date`–`end_date` aralığında olması; oturumdaki kullanıcının yalnızca kendi `program_id`'sine kayıt girmesi | Uygulama Katmanı *(MS Access standart SQL `CREATE TRIGGER` desteklemez)* |

---

## 5. MS Access Tasarım Görünümü Doğrulama Kuralları (*Validation Rules*)

`sql/01_create_tables.sql` çalıştırıldıktan sonra aşağıdaki ifadeler MS Access Tablo Tasarım Görünümüne (*Design View*) el ile girilebileceği gibi, `scripts/build_db.ps1 -Mode ApplyRules` (veya `-Mode Rebuild`) komutuyla otomatik olarak da uygulanabilir:

| Tablo | Hedef (Alan / Tablo) | Access *Validation Rule* | Önerilen *Validation Text* |
|---|---|---|---|
| `users` | Alan: `user_id` | `Like "###########"` | `User ID must be exactly 11 digits.` |
| `users` | Alan: `age` | `> 0 And <= 120` | `Age must be between 1 and 120.` |
| `users` | Alan: `gender` | `In ("Male","Female","Other")` | `Gender must be Male, Female, or Other.` |
| `workout_programs` | **Tablo Özellikleri** *(Table Properties)* | `[end_date] >= [start_date]` | `End date must be on or after start date.` |
| `program_activities` | Alan: `order_no` | `>= 1` | `Order number must be at least 1.` |
| `activity_details` | Alan: `duration_minutes` | `> 0` | `Duration must be greater than 0 minutes.` |
| `activity_details` | Alan: `intensity_rpe` | `Between 1 And 10` | `Intensity (RPE) must be between 1 and 10.` |
| `activity_details` | Alan: `heart_rate` | `> 0 And <= 250` | `Heart rate must be between 1 and 250 bpm.` |
| `meals` | Alan: `meal_type` | `In ("Breakfast","Lunch","Dinner","Snack","Other")` | `Meal type must be Breakfast, Lunch, Dinner, Snack, or Other.` |
| `meals` | Alan: `calories` | `> 0` | `Calories must be greater than 0.` |

> **MS Access Notu:** İki farklı sütunu karşılaştıran `[end_date] >= [start_date]` kuralı alan seviyesinde değil, **Tablo Özellikleri → Validation Rule** (*Property Sheet*) alanına yazılmalıdır.
