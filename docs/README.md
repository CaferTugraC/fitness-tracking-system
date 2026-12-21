# Dokümantasyon / Documentation

[Türkçe](#türkçe) | [English](#english)

---

## Türkçe

### Dil Yapısı

- `tr/`: Ana kaynak. Tüm dokümanlar önce Türkçe olarak hazırlanır.
- `en/`: Türkçe kaynaktan çevrilir ve sürüm öncesinde `tr/` ile senkronize edilir.

Herhangi bir çelişki durumunda `tr/` sürümü geçerlidir.

### Çeviri Takibi

`en/` altındaki her dosyanın en üstünde aşağıdaki bilgi satırı bulunur:

```markdown
<!-- Source: docs/tr/<yol>, synced at: <commit veya tarih> -->
```

`tr/` dosyası bu tarihten (veya commit'ten) sonra değişirse ilgili `en/` dosyası güncel kabul edilmez.

### Doküman Listesi

| Doküman | Türkçe (`tr/` — Kaynak) | İngilizce (`en/` — Çeviri) | Durum |
|---|---|---|---|
| Proje Genel Bakışı ve Yol Haritası | [01-proje-genel-bakis.md](./tr/01-proje-genel-bakis.md) | [01-project-overview.md](./en/01-project-overview.md) | Senkronize (`3e4186a`) |
| Sistem Gereksinimleri ve İş Kuralları | [02-gereksinimler.md](./tr/02-gereksinimler.md) | [02-requirements.md](./en/02-requirements.md) | Senkronize (`3e4186a`) |
| Veritabanı Tasarımı (ER, 7 Adım, 3NF) | [03-veritabani-tasarimi.md](./tr/03-veritabani-tasarimi.md) | [03-database-design.md](./en/03-database-design.md) | Senkronize (`3e4186a`) |
| ADR-001: Program Aktivitesi Zayıf Varlığı | [001-program-aktivitesi-zayif-varlik.md](./tr/adr/001-program-aktivitesi-zayif-varlik.md) | [001-program-activity-weak-entity.md](./en/adr/001-program-activity-weak-entity.md) | Senkronize (`3e4186a`) |
| Veri Sözlüğü | [04-veri-sozlugu.md](./tr/04-veri-sozlugu.md) | [04-data-dictionary.md](./en/04-data-dictionary.md) | Senkronize (`3e4186a`) |
| Sorgu Senaryoları | [05-sorgu-senaryolari.md](./tr/05-sorgu-senaryolari.md) | [05-query-scenarios.md](./en/05-query-scenarios.md) | Senkronize (`3e4186a`) |
| External Views | *İsteğe bağlı — henüz uygulanmadı (`sql/03_views.sql`)* | — | İsteğe bağlı (yapılmadı) |

### Kurallar

- Kod veya SQL değiştiğinde `tr/` dokümantasyonu aynı değişiklik seti içinde güncellenir.
- `en/` çevirileri sürüm öncesi senkronize edilir.
- Henüz çevrilmemiş dokümanların `en/` dizininde bulunmaması normaldir.

---

## English

### Languages

- `tr/`: Source. Documents are written in Turkish first.
- `en/`: Translated from Turkish and synchronized with `tr/` before release.

In case of any contradiction, the `tr/` version is authoritative.

### Translation Status

The top of every file in `en/` contains:

```markdown
<!-- Source: docs/tr/<path>, synced at: <commit or date> -->
```

If `tr/` changes after this date (or commit), the corresponding `en/` file is considered obsolete.

### Documents

| Document | Turkish (`tr/` — Source) | English (`en/` — Translation) | Status |
|---|---|---|---|
| Project Overview & Roadmap | [01-proje-genel-bakis.md](./tr/01-proje-genel-bakis.md) | [01-project-overview.md](./en/01-project-overview.md) | Synced (`3e4186a`) |
| Requirements & Business Rules | [02-gereksinimler.md](./tr/02-gereksinimler.md) | [02-requirements.md](./en/02-requirements.md) | Synced (`3e4186a`) |
| Database Design (ER, 7-Step, 3NF) | [03-veritabani-tasarimi.md](./tr/03-veritabani-tasarimi.md) | [03-database-design.md](./en/03-database-design.md) | Synced (`3e4186a`) |
| ADR-001: Program Activity Weak Entity | [001-program-aktivitesi-zayif-varlik.md](./tr/adr/001-program-aktivitesi-zayif-varlik.md) | [001-program-activity-weak-entity.md](./en/adr/001-program-activity-weak-entity.md) | Synced (`3e4186a`) |
| Data Dictionary | [04-veri-sozlugu.md](./tr/04-veri-sozlugu.md) | [04-data-dictionary.md](./en/04-data-dictionary.md) | Synced (`3e4186a`) |
| Query Scenarios | [05-sorgu-senaryolari.md](./tr/05-sorgu-senaryolari.md) | [05-query-scenarios.md](./en/05-query-scenarios.md) | Synced (`3e4186a`) |
| External Views | *Optional — not yet implemented (`sql/03_views.sql`)* | — | Optional (not implemented) |

### Rules

- If code or SQL changes, the `tr/` documentation must be updated in the same PR/commit.
- `en/` is updated before release.
- Documents not yet translated might not be in the `en/` directory; this is normal.
