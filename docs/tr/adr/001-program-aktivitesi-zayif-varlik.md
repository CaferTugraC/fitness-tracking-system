# ADR-001: Ternary İlişki Yerine `Program Aktivitesi` Zayıf Varlığı ve `Aktivite Detayı` Kullanımı

- **Durum:** Kabul Edildi
- **Tarih:** 2026-11-27

## Bağlam

Proje senaryosuna göre:
- Her antrenman programı tek bir kullanıcıya atanır (`Kullanıcı 1:N Antrenman Programı`).
- Her antrenman programı belirli bir sırada gerçekleştirilecek aktivitelerin listesini içerir (`Antrenman Programı M:N Aktivite`, `SıraNo`).
- Kullanıcılar antrenman programlarında bulunan aktiviteleri gerçekleştirir; her gerçekleştirme için `Tarih`, `Süre`, `Yoğunluk` ve `Kalp Atış Hızı` kaydedilir.

İlk tasarımda `Kullanıcı`, `Antrenman Programı` ve `Aktivite` arasında ternary bir `Gerçekleştirir` ilişkisi değerlendirilmiştir. Ancak bu modelde üç kritik yapısal sorun tespit edilmiştir:

1. **Sahiplik çakışması (gereksiz döngü):** `Antrenman Programı` zaten tek bir `Kullanıcı`'ya bağlı olduğu için, `Gerçekleştirir` ilişkisine `Kullanıcı`'yı tekrar bağlamak bir kullanıcının başka bir kullanıcıya ait programı gerçekleştirmiş gibi kaydedilmesine engel olamaz.
2. **Program içeriğinin atlanması:** `Gerçekleştirir` doğrudan `Antrenman Programı` ve `Aktivite` varlıklarına bağlandığı için, ilgili programın `İçerir` listesinde bulunmayan bir aktivite o program altında yapılmış gibi kaydedilebilir.
3. **Tekrarlanabilirlik ve 3NF ihlali:** ER modelinde bir ilişki aynı varlık kümesi arasında ikinci kez tekrarlanamaz (aynı programdaki aynı aktivitenin farklı günlerde tekrar yapılması engellenir). İlişkisel tabloda hem `ProgramID` hem `Kimlik` tutulması ise `ProgramID → Kimlik` geçişli bağımlılığı yaratarak 3NF'yi bozar.

## Karar

1. `Antrenman Programı` ile `Aktivite` arasındaki sıralı içerik ilişkisi, `Antrenman Programı`'na bağlı **`Program Aktivitesi`** adlı **zayıf varlık** (`PK = (ProgramID, SıraNo)`, `FK = AktiviteID`) olarak modellenmiştir.
2. Gerçekleştirme olayları, `Program Aktivitesi` ile `1:N` ilişkili ayrı bir **`Aktivite Detayı`** varlığı (`PK = AktiviteDetayıID`, bileşik `FK = (ProgramID, SıraNo)`) olarak modellenmiştir.
3. `Aktivite Detayı` ile `Kullanıcı` arasında doğrudan ikinci bir ilişki kurulmamıştır; kullanıcı bilgisi `Aktivite Detayı → Program Aktivitesi → Antrenman Programı → Kullanıcı` tek yönlü zinciri üzerinden kesin olarak belirlenir.

## Sonuçlar

### Olumlu Sonuçlar
- **Yapısal veri bütünlüğü:** Programda bulunmayan bir aktivitenin gerçekleştirilmesi ve başka kullanıcının programıyla çelişen kayıt üretilmesi, ek tetikleyiciye gerek kalmadan doğrudan PK/FK kısıtlarıyla engellenir.
- **Tekrar yapılabilirlik:** Aynı program aktivitesi farklı tarihlerde (hatta aynı gün içinde) birden fazla kez kaydedilebilir.
- **Aynı hareketin programda tekrarlanabilmesi:** Bileşik PK `(ProgramID, SıraNo)` olduğu için aynı aktivite (ör. Koşu) bir programda farklı sıralarda birden fazla kez yer alabilir.
- **Tam 3NF / BCNF uyumu:** Gereksiz `Kimlik` tekrarı ve geçişli bağımlılık ortadan kalkar.

### Dikkat Edilmesi Gerekenler
- Bir kullanıcının tüm egzersiz geçmişini listelemek için `Aktivite Detayı`, `Program Aktivitesi` ve `Antrenman Programı` tabloları birleştirilir (`JOIN`); bu sorgular Faz 4'te kullanıcı arayüzüyle birlikte isteğe bağlı **External Views** kullanılarak sadeleştirilebilir.
- Oturum açan kullanıcının yalnızca kendi `ProgramID`'sine kayıt göndermesi uygulama katmanında (yetkilendirme) ayrıca doğrulanır.
