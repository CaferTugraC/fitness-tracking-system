# Fitness Takibi Sistemi

[English](./README.md) | **Türkçe**

Kullanıcı profillerini, kişisel antrenman programlarını, sıralı antrenman aktivitelerini, egzersiz gerçekleştirme kayıtlarını ve beslenme kayıtlarını yönetmek için tasarlanmış, **Microsoft Access (`.accdb`)** tabanlı ilişkisel veritabanı uygulaması.

> **Proje Durumu:** Aktif geliştirme aşamasında (Çekirdek MS Access şeması, örnek veriler, kurulum betiği ve sorgu senaryoları tamamlandı; sıradaki adım kullanıcı arayüzü).

---

## Özellikler

- **Kullanıcı Yönetimi:** Kullanıcı profillerini (kimlik, ad, soyad, adres, yaş, cinsiyet) saklama ve yönetme.
- **Kişisel Antrenman Programları:** Başlangıç ve bitiş tarihleriyle kullanıcıya özel antrenman programları oluşturma ve yönetme.
- **Aktivite Kataloğu ve Sıralı Programlar:** Yeniden kullanılabilir bir aktivite kataloğu tutma ve her antrenman programı için sıralı aktivite listeleri tanımlama.
- **Antrenman Gerçekleştirme Takibi:** Tamamlanan program aktivitelerini tarih, süre, yoğunluk ve kalp atış hızı bilgileriyle kaydetme; aynı program aktivitesinin farklı zamanlarda tekrar kaydedilmesini destekleme.
- **Beslenme Takibi:** Öğün türü, kalori alımı ve tarih bilgileriyle günlük beslenme kayıtlarını tutma.
- **External Views ve Kullanıcı Arayüzü:** *(Planlandı)* Rol/ekran odaklı SQL görünümleri ve `.accdb` veritabanına doğrudan bağlanan bir kullanıcı arayüzü.

---

## Teknoloji Yığını

- **Veritabanı:** Microsoft Access (`.accdb`, ACE/Jet SQL)
- **Şema Tasarımı:** Varlık-İlişki (ER) modellemesi, **3NF / BCNF** seviyesinde normalizasyon
- **Uygulama Arayüzü:** *Belirlenecek*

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
│   ├── 03_views.sql        # İsteğe bağlı (arayüzle birlikte)
│   └── queries/            # Senaryo ve doğrulama sorguları (select, update, delete)
└── src/                    # Uygulama kaynak kodları (Planlandı)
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
- *Uygulama yığını netleştiğinde ek çalışma zamanı/arayüz gereksinimleri buraya eklenecektir.*

### Veritabanı Kurulumu

1. `database/fitness-tracking-system.accdb` konumunda boş bir Microsoft Access veritabanı oluşturun (Git tarafından yoksayılır).
2. Microsoft Access'i kapatıp proje kök dizininden kurulum betiğini çalıştırın:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode Rebuild -CleanQueries
   ```
   Bu komut sırasıyla `sql/00_drop_tables.sql` ve `sql/01_create_tables.sql` dosyalarını çalıştırır, 10 MS Access *Validation Rule* kuralını uygular, `sql/02_seed_data.sql` verilerini yükler ve tüm `-- @query:` sorgularını sıralı olarak Access Sorgular paneline kaydeder.
   *(İsteğe bağlı olarak `sql/` içindeki her komut MS Access SQL Görünümünden el ile tek tek de çalıştırılabilir.)*

### Uygulamayı Çalıştırma

*Uygulama arayüzü geliştirme fazında çalıştırma adımları eklenecektir.*

---

## Yol Haritası

- [x] Kavramsal ER tasarımı, ilişkisel şema dönüşümü ve 3NF/BCNF doğrulaması
- [x] Temel Türkçe dokümantasyon (`docs/tr/`) ve ADR-001
- [x] Veri sözlüğü, SQL adlandırma ve kısıt kararlarının netleştirilmesi
- [x] Çekirdek MS Access SQL betikleri (`00_drop_tables.sql`, `01_create_tables.sql`, `02_seed_data.sql`), `scripts/build_db.ps1` ve `.accdb` kurulumu
- [x] Sorgu senaryoları (`sql/queries/`)
- [ ] Kullanıcı arayüzü (`src/`) ve isteğe bağlı External Views (`sql/03_views.sql`, arayüzde çok tablolu `JOIN` soyutlaması ve bakım kolaylığı için önerilir)
- [ ] İngilizce dokümantasyon senkronizasyonu (`docs/en/`)

---

## Lisans

Bu proje [MIT Lisansı](./LICENSE) ile lisanslanmıştır.
