# Fitness Takibi Sistemi

Kullanıcı profillerini, kişisel antrenman programlarını, sıralı antrenman aktivitelerini, egzersiz gerçekleştirme kayıtlarını ve beslenme kayıtlarını yönetmek için tasarlanmış, **Microsoft Access (`.accdb`)** tabanlı ilişkisel veritabanı uygulaması.

> **Proje Durumu:** Aktif geliştirme aşamasında (Veritabanı tasarımı ve dokümantasyon fazı).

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
├── sql/                    # Veritabanı betikleri için tek kaynak
│   ├── 00_drop_tables.sql
│   ├── 01_create_tables.sql
│   ├── 02_seed_data.sql
│   ├── 03_views.sql        # Planlandı
│   └── queries/            # Senaryo ve doğrulama sorguları (Planlandı)
└── src/                    # Uygulama kaynak kodları (Planlandı)
```

---

## Dokümantasyon

Tüm mimari belgeler, gereksinimler, veritabanı tasarımı, normalizasyon analizi ve Mimari Karar Kayıtları (ADR) [`docs/`](./docs/README.md) dizininde yer alır.

- Dokümantasyon Dizini ve Çeviri Kuralları: [docs/README.md](./docs/README.md)

---

## Başlangıç

### Gereksinimler

- Microsoft Access (veya `.accdb` bağlantısı için Microsoft Access Database Engine)
- *Uygulama yığını netleştiğinde ek çalışma zamanı/arayüz gereksinimleri buraya eklenecektir.*

### Veritabanı Kurulumu

1. Yeni bir Microsoft Access veritabanı (`.accdb`) oluşturun.
2. Çekirdek SQL betiklerini sırasıyla çalıştırın:
   1. `sql/01_create_tables.sql` — Tabloları ve referans bütünlüğü kısıtlarını oluşturur.
   2. `sql/02_seed_data.sql` — Başlangıç örnek verilerini ekler.
   3. `sql/03_views.sql` — External Views tanımlarını oluşturur *(planlandı)*.

### Uygulamayı Çalıştırma

*Uygulama arayüzü geliştirme fazında çalıştırma adımları eklenecektir.*

---

## Yol Haritası

- [x] Kavramsal ER tasarımı, ilişkisel şema dönüşümü ve 3NF/BCNF doğrulaması
- [x] Temel Türkçe dokümantasyon (`docs/tr/`) ve ADR-001
- [x] Veri sözlüğü, SQL adlandırma ve kısıt kararlarının netleştirilmesi
- [ ] Çekirdek MS Access SQL betikleri (`01_create_tables.sql`, `02_seed_data.sql`) ve `.accdb` kurulumu
- [ ] Sorgu senaryoları (`sql/queries/`)
- [ ] External Views (`sql/03_views.sql`)
- [ ] Kullanıcı arayüzü (`src/`)
- [ ] İngilizce dokümantasyon senkronizasyonu (`docs/en/`)

---

## Lisans

Bu proje [MIT Lisansı](./LICENSE) ile lisanslanmıştır.
