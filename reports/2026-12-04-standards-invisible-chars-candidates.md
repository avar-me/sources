# Кандидаты: управляющие и невидимые символы — 4 декабря 2026

1044 вхождений (кандидаты для ручной проверки, не подтверждённые ошибки).
Файл: `2026-12-04-standards-invisible-chars-candidates.json`. Данные: коммит `dac7aba`.

| Символ | Вхождений | Где |
|---|---:|---|
| U+200C (ZWNJ) | 598 | `avar-telegram-articles.jsonl` 535, `avar-telegram-monolingual.jsonl` 62, `avar-telegram-parallel.jsonl` 1 |
| U+00AD (мягкий перенос) | 223 | `avar-telegram-articles.jsonl` 197, `avar-telegram-monolingual.jsonl` 23, `avar-proverbs-orosib.jsonl` 1, `de-av.jsonl` 1, `hakikat.jsonl` 1 |
| U+0002 (STX) | 197 | `hakikat.jsonl` 192, `avar-telegram-articles.jsonl` 4, `avar-telegram-monolingual.jsonl` 1 |
| U+200B (нулевой пробел) | 25 | `ru-av.orosib.jsonl` 20, `av-ru.orosib.jsonl` 2, `avar-proverbs-orosib.jsonl` 2, `avar-telegram-monolingual.jsonl` 1 |
| U+FEFF (BOM) | 1 | `avar-telegram-articles.jsonl` 1 |

## Заметки

* **U+0002 (197 вхождений: 192 в `hakikat`, 5 в статьях Telegram).** Символ стоит внутри слов (`гьабу␂на`, `бай␂бихьана`) — похоже на артефакт переноса
  при извлечении текста. Для каждого места дано склеенное слово (`joined_word`, определено для 193 вхождений) и его частота в корпусе
  (`joined_word_corpus_frequency`): у 86 из 193 склеенное слово встречается в корпусе. Если частота 0, смотрите контекст вручную.
* **U+200C (ZWNJ) в статьях Telegram.** Часто стоит рядом со знаками ударения в учебных публикациях (`ри‌'кӏкӏадаб`). Возможно, это
  сознательное форматирование; решение за вами.
* **U+00AD (мягкий перенос).** Остатки копирования текста с переносами (`представите­лями`), по смыслу безвредны, но мешают поиску.
* Строка `context` содержит сам символ, он может не отображаться.
