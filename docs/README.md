# Documentation

## Languages

- `tr/`: Source. Documents are written in Turkish first.
- `en/`: Translated from Turkish. Synchronized with `tr/` before release.

In case of any contradiction, the `tr/` version is authoritative.

## Translation Status

The top of every file in `en/` contains:

```markdown
<!-- Source: docs/tr/<path>, synced at: <commit or date> -->
```

If `tr/` changes after this date (or commit), the `en/` file is considered obsolete.

## Documents

| Document | Turkish (`tr/` — Source) | English (`en/` — Translation) | Status |
|---|---|---|---|
| Project Overview & Roadmap | [01-proje-genel-bakis.md](./tr/01-proje-genel-bakis.md) | — | Source ready (`en/` pending) |
| Requirements & Business Rules | [02-gereksinimler.md](./tr/02-gereksinimler.md) | — | Source ready (`en/` pending) |
| Database Design (ER, 7-Step, 3NF) | [03-veritabani-tasarimi.md](./tr/03-veritabani-tasarimi.md) | — | Source ready (`en/` pending) |
| ADR-001: Program Activity Weak Entity | [001-program-aktivitesi-zayif-varlik.md](./tr/adr/001-program-aktivitesi-zayif-varlik.md) | — | Source ready (`en/` pending) |
| Data Dictionary | [04-veri-sozlugu.md](./tr/04-veri-sozlugu.md) | — | Source ready (`en/` pending) |
| Query Scenarios | [05-sorgu-senaryolari.md](./tr/05-sorgu-senaryolari.md) | — | Source ready (`en/` pending) |
| External Views | *Planned (Phase 4)* | — | Pending |

## Rules

- If code or SQL changes, the `tr/` documentation must be updated in the same PR/commit.
- `en/` is updated before release.
- Documents not yet translated might not be in the `en/` directory; this is normal.
