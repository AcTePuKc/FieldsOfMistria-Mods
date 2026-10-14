# План за стабилизация и публикуване на модовете

Записан: 2026-09-03

## Release baseline на българската локализация

- Провереният локален baseline е `release/Bulgarian Localization 0.1.5-fixed.zip`.
- Работният пакет е с `version = "0.1.5"`, но съдържа четири нови, още
  непубликувани поправки на професии: Селин, Хейдън, Ландън и Олрик.
- Ако тези поправки влязат в пакет, следващата версия е `0.1.6`.
- Не се преизползва вече публикуван номер за различен ZIP, дори когато
  промените са само корекции.

## Граници между пакетите

Трите неща се поддържат и публикуват като независими модове:

1. Bulgarian Localization — само българският превод и неговите нужни assets.
2. Journal Wider — универсален layout мод; не носи превод или шрифтове.
3. Font Profiles / Font Choices — отделни шрифтови profile пакети; не добавят
   или заменят локализации.

Нито Journal Wider, нито Font Profiles се добавят в ZIP-а на Bulgarian
Localization.

## Font Profiles: правило за безопасност

- Непознат, бъдещ или външен език означава **no change**.
- Не се задава глобален fallback шрифт и не се предполага езиков код.
- Профил се добавя само след тест на glyph coverage, метрики, line wrapping и
  трите text roles за конкретния език.
- Production профилът е статичен пакет, който patch-ва само конкретен език и
  конкретните roles в `fiddle/ui/text_styles.toml`.
- Един profile preset описва независимо трите game text roles:
  `standard`, `popup_description` и `textbox`. Те могат да използват един и
  същ шрифт в прост preset или различни шрифтове според четимостта на UI,
  popup-и и диалог.
- При език без preset няма глобална подмяна. Ако Settings е бил вече отворен
  при смяна на такъв език, временната страница казва `No profile data for this
  language.`; при ново отваряне Font Profiles категория изобщо не се добавя.
- Runtime selector-ът остава тестов инструмент за live preview; не се обещава
  като надежден persistent title-screen selector при настоящия load order.

## Ред на работа

1. Довършване на Font Choices като безопасни статични profile пакети.
2. Отделен in-game тест за всеки кандидат и език.
3. Финален регресионен и coexistence тест на Journal Wider:
   - всички Journal страници и popup-и;
   - tab switching, mouse/controller и скролери;
   - чиста инсталация;
   - заедно с Bulgarian Localization, Font Profiles и AuxBag;
   - MMAPI/hook audit за конфликтни точки.
4. Добавяне на Journal Wider и Font Profiles като отделни `mods/` модули в
   repository-то, с кратък публичен README и отделни release notes.
5. Обновяване на старите POC записки: документът за Journal още описва ранния
   0.0.15 test и не трябва да се използва като release документация.
6. Разширяване на GitHub build/release workflow-а до отделни пакети за всеки
   мод.
7. Публикуване едва след изрично одобрение на QA резултатите.

## Nexus safeguards

- Първото качване на всеки мод е ръчно, за да се създаде неговата Nexus page
  и main-file Group ID.
- Всеки мод има собствен `NEXUS_MOD_ID` и `NEXUS_FILE_ID`; API key може да е
  обща repository secret.
- Workflow-ът трябва да приема изричен mod target и да валидира, че release
  asset-ът съвпада с него. Не трябва да има wildcard, който може да избере ZIP
  на друг мод.
- Един GitHub release/build job създава и качва само един мод archive.
- Преди upload се проверяват: manifest ID, version, съдържание на ZIP-а,
  SHA-256 и целевият Nexus mod ID.
- `main` не се пипа, докато текущите промени по `temp-translation` не са
  разделени, проверени и подготвени за release.
