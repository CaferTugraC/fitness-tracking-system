# Scripts

[Türkçe](#türkçe) | [English](#english)

---

## Türkçe

Bu dizin, `sql/` altındaki betikleri tek kaynak alarak Microsoft Access (`.accdb`) veritabanını kuran ve senkronize eden `build_db.ps1` PowerShell aracını içerir.

> [!IMPORTANT]
> **Komutları çalıştırmadan önce Microsoft Access'i tamamen kapatın.**
> Veritabanı Access içinde açıkken oluşan `.laccdb` kilit dosyası nedeniyle betik veritabanına erişemez veya yazma hatası verir.

### Ön Koşullar

- Windows üzerinde Microsoft Access (veya `DAO.DBEngine.120` sağlayan Microsoft Access Database Engine)
- `database/fitness-tracking-system.accdb` dosyası *(yoksa `-Mode Rebuild` onu klasörüyle birlikte otomatik oluşturur; diğer modlar mevcut dosya ister)*
- Komutlar proje kök dizininden (`VTYS-Fitness`) çalıştırılır

### Sık Kullanılan Komutlar (Kopyala-Yapıştır)

**1. Veritabanını sıfırdan kur ve tüm kayıtlı sorguları senkronize et (en sık kullanılan):**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode Rebuild -CleanQueries
```

*Tabloları sıfırlar (`00_drop_tables.sql`), 6 tabloyu oluşturur (`01_create_tables.sql`), 10 `Validation Rule` kuralını uygular, 38 başlangıç verisini yükler (`02_seed_data.sql`) ve 60 kayıtlı sorguyu (`QueryDefs`) Access Sorgular paneline kaydeder.*

**2. Tablolara ve verilere dokunmadan yalnızca kayıtlı sorguları güncelle:**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode SaveQueries -CleanQueries
```

**3. Yalnızca eksik başlangıç verilerini ekle (mevcut verileri korur):**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode SeedOnly
```

**4. Yalnızca 10 MS Access `Validation Rule` kuralını uygula:**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode ApplyRules
```

### Parametre Özeti

| Parametre | Açıklama |
|---|---|
| `-Mode Rebuild` | Tabloları silip yeniden oluşturur, doğrulama kurallarını uygular ve başlangıç verilerini yükler. |
| `-Mode SaveQueries` | `sql/` ve `sql/queries/` içindeki `-- @query:` etiketli tüm sorguları `.accdb` içine kaydeder. |
| `-Mode SeedOnly` | Var olan satırları atlayarak yalnızca eksik başlangıç kayıtlarını ekler. |
| `-Mode ApplyRules` | Mevcut tablolara 10 alan/tablo doğrulama kuralını uygular. |
| `-CleanQueries` | Kayıt öncesi mevcut sistem dışı kayıtlı sorguları temizler. |
| `-DbPath <yol>` | Varsayılan `database/fitness-tracking-system.accdb` yerine özel bir `.accdb` yolu belirtir. |

---

## English

This directory contains `build_db.ps1`, a PowerShell automation script that builds and synchronizes the Microsoft Access (`.accdb`) database using the files in `sql/` as the single source of truth.

> [!IMPORTANT]
> **Close Microsoft Access completely before running any script command.**
> While the database is open in Access, its `.laccdb` lock file prevents the script from accessing or modifying the database.

### Prerequisites

- Microsoft Access on Windows (or Microsoft Access Database Engine providing `DAO.DBEngine.120`)
- The `database/fitness-tracking-system.accdb` file *(if missing, `-Mode Rebuild` creates it together with its folder; other modes require an existing file)*
- Run all commands from the repository root (`VTYS-Fitness`)

### Common Commands (Copy & Paste)

**1. Rebuild the database from scratch and sync all saved queries (most common):**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode Rebuild -CleanQueries
```

*Drops existing tables (`00_drop_tables.sql`), creates all 6 tables (`01_create_tables.sql`), applies all 10 MS Access Validation Rules, loads 38 seed rows (`02_seed_data.sql`), and registers all 60 saved queries (`QueryDefs`) in Access.*

**2. Update saved queries only (keeps existing tables and data untouched):**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode SaveQueries -CleanQueries
```

**3. Insert missing seed rows only (preserves existing data):**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode SeedOnly
```

**4. Apply the 10 MS Access Validation Rules only:**

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode ApplyRules
```

### Parameters

| Parameter | Description |
|---|---|
| `-Mode Rebuild` | Drops and recreates all tables, applies Validation Rules, and loads seed data. |
| `-Mode SaveQueries` | Registers all `-- @query:` statements from `sql/` and `sql/queries/` as Access `QueryDefs`. |
| `-Mode SeedOnly` | Inserts only missing seed rows while skipping existing primary keys. |
| `-Mode ApplyRules` | Applies the 10 field/table Validation Rules to existing tables. |
| `-CleanQueries` | Deletes existing non-system saved queries before syncing. |
| `-DbPath <path>` | Overrides the default `database/fitness-tracking-system.accdb` target path. |
