# Veritabanı Tasarımı

Bu doküman, Fitness Takibi Veritabanı Projesi'nin kavramsal (ER), mantıksal (ilişkisel şema ve 3NF normalizasyon) ve Microsoft Access uygulama seviyesindeki tasarım kararlarını içerir.

> **ER Diyagramları:** [er-diagram-tr.png](../diagrams/er-diagram-tr.png) (Türkçe) | [er-diagram-en.png](../diagrams/er-diagram-en.png) (İngilizce)

---

## 1. Kavramsal Tasarım (ER Modeli)

### 1.1 Varlıklar ve Nitelikler

| Varlık | Tür | Birincil / Kısmi Anahtar | Diğer Nitelikler |
|---|---|---|---|
| **Kullanıcı** | Güçlü Varlık | `Kimlik` *(PK)* | `Ad`, `Soyad`, `Yaş`, `Adres`, `Cinsiyet` |
| **Antrenman Programı** | Güçlü Varlık | `ProgramID` *(PK)* | `Program Adı`, `Başlangıç Tarihi`, `Bitiş Tarihi` |
| **Yemek Öğünü** | Güçlü Varlık | `ÖğünID` *(PK)* | `Öğün Türü`, `Kalori`, `Tarih` |
| **Aktivite** | Güçlü Varlık | `AktiviteID` *(PK)* | `Aktivite Adı` |
| **Program Aktivitesi** | **Zayıf Varlık** | `SıraNo` *(Kısmi Anahtar)* | *(Tanımlayıcı varlık: `Antrenman Programı`)* |
| **Aktivite Detayı** | Güçlü Varlık | `AktiviteDetayıID` *(PK)* | `Tarih`, `Yoğunluk`, `Kalp Atış Hızı`, `Süre` |

### 1.2 İlişkiler ve Kardinaliteler

| İlişki | Bağlı Varlıklar | Kardinalite | Tür / Not |
|---|---|---|---|
| **Tüketir** | `Kullanıcı` — `Yemek Öğünü` | `1 : N` | Bir kullanıcının birden fazla beslenme kaydı olabilir. |
| **Sahiptir** | `Kullanıcı` — `Antrenman Programı` | `1 : N` | Her antrenman programı tek bir kullanıcıya aittir; bir kullanıcının birden fazla programı olabilir. |
| **İçerir** | `Antrenman Programı` — `Program Aktivitesi` | `1 : N` | **Tanımlayıcı ilişki** (çift eşkenar dörtgen); `Program Aktivitesi` tarafında tam katılım (çift çizgi). |
| **Dahildir** | `Program Aktivitesi` — `Aktivite` | `N : 1` | Her program adımı katalogdaki tek bir aktiviteyi tanımlar; bir aktivite birçok program adımında kullanılabilir. |
| **Gerçekleştirilir** | `Program Aktivitesi` — `Aktivite Detayı` | `1 : N` | Bir program aktivitesi farklı tarihlerde birden fazla kez gerçekleştirilip detaylandırılabilir. |

> **Mimari Gerekçe:** Ternary ilişki yerine `Program Aktivitesi` zayıf varlığı ve `Aktivite Detayı` yapısının seçilme gerekçesi [ADR-001](./adr/001-program-aktivitesi-zayif-varlik.md) dokümanında detaylandırılmıştır.

---

## 2. 7 Adımlı ER → İlişkisel Modele Dönüşüm

1. **Adım 1 (Güçlü Varlıklar):** `Kullanıcı`, `Antrenman Programı`, `Yemek Öğünü`, `Aktivite` ve `Aktivite Detayı` için birer tablo oluşturulur ve kendi birincil anahtarları (PK) atanır.
2. **Adım 2 (Zayıf Varlıklar):** `Program Aktivitesi` için tablo oluşturulur. Sahip varlık olan `Antrenman Programı`'nın anahtarı (`ProgramID`) yabancı anahtar (FK) olarak eklenir ve kısmi anahtar (`SıraNo`) ile birleştirilerek bileşik birincil anahtar `(ProgramID, SıraNo)` oluşturulur.
3. **Adım 3 (İkili 1:1 İlişkiler):** Diyagramda `1:1` ilişki bulunmamaktadır.
4. **Adım 4 (İkili 1:N İlişkiler):** `1` tarafındaki PK, `N` tarafındaki tabloya FK olarak eklenir:
   - `Tüketir`: `Kullanıcı.Kimlik` → `Yemek Öğünü.Kimlik (FK)`
   - `Sahiptir`: `Kullanıcı.Kimlik` → `Antrenman Programı.Kimlik (FK)`
   - `Dahildir`: `Aktivite.AktiviteID` → `Program Aktivitesi.AktiviteID (FK)`
   - `Gerçekleştirilir`: `Program Aktivitesi(ProgramID, SıraNo)` → `Aktivite Detayı(ProgramID, SıraNo) (Bileşik FK)`
5. **Adım 5 (İkili M:N İlişkiler):** Program–Aktivite ilişkisi zaten zayıf varlık (`Program Aktivitesi`) olarak modellendiği için ek M:N ara tablo gerekmemektedir.
6. **Adım 6 (Çok Değerli Nitelikler):** Diyagramda çok değerli nitelik bulunmamaktadır.
7. **Adım 7 (N-li İlişkiler):** Diyagramda N-li ilişki bulunmamaktadır (bkz. [ADR-001](./adr/001-program-aktivitesi-zayif-varlik.md)).

---

## 3. Mantıksal Şema (İlişkisel Tablolar)

1. **`Kullanıcı`** (`Kimlik` [PK], `Ad`, `Soyad`, `Yaş`, `Adres`, `Cinsiyet`)
2. **`Antrenman Programı`** (`ProgramID` [PK], `Kimlik` [FK → `Kullanıcı.Kimlik`], `Program Adı`, `Başlangıç Tarihi`, `Bitiş Tarihi`)
3. **`Yemek Öğünü`** (`ÖğünID` [PK], `Kimlik` [FK → `Kullanıcı.Kimlik`], `Öğün Türü`, `Kalori`, `Tarih`)
4. **`Aktivite`** (`AktiviteID` [PK], `Aktivite Adı`)
5. **`Program Aktivitesi`** (`ProgramID` [PK, FK → `Antrenman Programı.ProgramID`], `SıraNo` [PK], `AktiviteID` [FK → `Aktivite.AktiviteID`])
6. **`Aktivite Detayı`** (`AktiviteDetayıID` [PK], `ProgramID` [FK], `SıraNo` [FK] → `Program Aktivitesi(ProgramID, SıraNo)`, `Tarih`, `Yoğunluk`, `Kalp Atış Hızı`, `Süre`)

### Referans Bütünlüğü (FK → PK) Özeti

| Kaynak Tablo (FK) | Hedef Tablo (PK) |
|---|---|
| `Antrenman Programı.Kimlik` | `Kullanıcı.Kimlik` |
| `Yemek Öğünü.Kimlik` | `Kullanıcı.Kimlik` |
| `Program Aktivitesi.ProgramID` | `Antrenman Programı.ProgramID` |
| `Program Aktivitesi.AktiviteID` | `Aktivite.AktiviteID` |
| `Aktivite Detayı.(ProgramID, SıraNo)` | `Program Aktivitesi.(ProgramID, SıraNo)` |

---

## 4. Normalizasyon Analizi (1NF → 2NF → 3NF → BCNF)

### 4.1 1NF (Birinci Normal Form)
- Her hücre atomik (tek) değer taşır; tekrar eden sütun grupları (ör. program içinde virgüllü aktivite listesi veya kullanıcı içinde tekrarlayan öğün alanları) yoktur.
- Her tablonun benzersiz bir birincil anahtarı vardır.
- *Not:* `Adres` alanı senaryo gereği tek bilgi olarak tutulduğundan atomik metin kabul edilmiştir; il/ilçe bazlı sorgulama gerekirse ayrıştırılabilir.

### 4.2 2NF (İkinci Normal Form)
- Tek sütunlu PK'ye sahip 5 tabloda (`Kullanıcı`, `Antrenman Programı`, `Yemek Öğünü`, `Aktivite`, `Aktivite Detayı`) kısmi bağımlılık oluşamaz.
- Bileşik PK'li `Program Aktivitesi(ProgramID, SıraNo)` tablosundaki PK dışı tek sütun olan `AktiviteID`, anahtarın tek bir parçasına değil `(ProgramID, SıraNo)` ikilisinin tamamına bağlıdır. `Program Adı` gibi yalnızca `ProgramID`'ye bağlı nitelikler bu tabloda tutulmamıştır.

### 4.3 3NF (Üçüncü Normal Form) ve BCNF
- Hiçbir tabloda PK dışındaki bir sütun, PK dışındaki başka bir sütunu belirlemez (geçişli bağımlılık yoktur):
  - `Aktivite Detayı` tablosunda `Kimlik` tutulmadığı için `AktiviteDetayıID → ProgramID → Kimlik` geçişli bağımlılığı önlenmiştir.
  - `Program Aktivitesi` tablosunda `Aktivite Adı` tutulmadığı için `(ProgramID, SıraNo) → AktiviteID → Aktivite Adı` geçişli bağımlılığı önlenmiştir.
  - `Antrenman Programı` ve `Yemek Öğünü` tablolarında kullanıcı öznitelikleri tekrar edilmez.
- Tüm fonksiyonel bağımlılıkların belirleyicileri süper anahtar olduğundan şema aynı zamanda **BCNF** düzeyindedir.

| Tablo | PK | 1NF | 2NF | 3NF | BCNF |
|---|---|---:|---:|---:|---:|
| `Kullanıcı` | `Kimlik` | ✓ | ✓ | ✓ | ✓ |
| `Antrenman Programı` | `ProgramID` | ✓ | ✓ | ✓ | ✓ |
| `Yemek Öğünü` | `ÖğünID` | ✓ | ✓ | ✓ | ✓ |
| `Aktivite` | `AktiviteID` | ✓ | ✓ | ✓ | ✓ |
| `Program Aktivitesi` | `(ProgramID, SıraNo)` | ✓ | ✓ | ✓ | ✓ |
| `Aktivite Detayı` | `AktiviteDetayıID` | ✓ | ✓ | ✓ | ✓ |

---

## 5. External Views

> **Durum:** Hâlâ **isteğe bağlıdır** ve **henüz uygulanmamıştır** (`sql/03_views.sql` oluşturulmamıştır). Temel veritabanı ve kullanıcı arayüzü işlevleri için zorunlu değildir; ileride arayüzde çok tablolu `JOIN` sorgularını soyutlamak, veri erişimini sadeleştirmek ve bakım kolaylığı sağlamak amacıyla eklenebilir.

---

## 6. Microsoft Access (`.accdb`) Platform Kısıtları ve Uygulama Notları

SQL betikleri ve veri doğrulama mimarisi hazırlanırken MS Access (ACE/Jet SQL) motorunun aşağıdaki teknik sınırları ve kuralları gözetilir:

1. **Silme politikaları (`ON DELETE`):** MS Access yalnızca `RESTRICT` (varsayılan) ve `ON DELETE CASCADE` destekler; `ON DELETE SET NULL` ve `ON DELETE SET DEFAULT` desteklemez. Bu projede veri bütünlüğünü korumak amacıyla tüm ilişkilerde bilinçli olarak **`RESTRICT`** seçilmiştir.
2. **`CHECK` kısıtları:** MS Access standart SQL görünümü (ANSI-89), `CREATE TABLE` içinde `CHECK (...)` ifadesini desteklemez. Bu nedenle değer aralığı ve kategori kısıtları (`intensity_rpe` `1–10`, `> 0`, `meal_type` listesi, `end_date >= start_date`) [04-veri-sozlugu.md](./04-veri-sozlugu.md) içinde tanımlanır; Access tablo doğrulama kuralları (*Validation Rule*) ve uygulama katmanında zorlanır.
3. **`CREATE TRIGGER` kısıtı:** MS Access standart SQL `CREATE TRIGGER` sözdizimini desteklemez. Çok tablolu kurallar (ör. `activity_details.activity_date` değerinin ilgili programın `start_date`–`end_date` aralığında olması) uygulama katmanında doğrulanır.
4. **32-bit `LONG` sınırı:** MS Access'te `LONG` en fazla 32-bit işaretli tamsayı (~2,14 milyar) saklayabildiğinden, uzun kullanıcı kimlik numaralarında taşmayı önlemek için `users.user_id` alanı `TEXT(20)` olarak tanımlanmıştır.
5. **Tarih tipi ve sabitleri:** MS Access tarih ve tarih-saat için tek tip olarak `DATETIME` kullanır; SQL ifadelerinde tarih sabitleri `#YYYY-MM-DD#` formatında yazılır.
6. **Tek satırlı `INSERT` ve parantezli `JOIN`:** Her kayıt ayrı `INSERT INTO ... VALUES (...);` ifadesi ile yazılır; 3 ve daha fazla tablolu `JOIN` ifadeleri iç içe parantezlerle kurulur.
7. **Tablo bağımlılık sırası ve örnek veri:** `01_create_tables.sql` içinde tablolar ebeveynden alt tablolara doğru sıralanır (`users` / `activities` → `workout_programs` / `meals` → `program_activities` → `activity_details`). `02_seed_data.sql`, silme senaryoları test edildiğinde dahi tüm tablolarda anlamlı veri kalacak şekilde yeterli sayıda örnek kayıt içerir.
