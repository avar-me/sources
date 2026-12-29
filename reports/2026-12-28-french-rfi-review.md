# Разбор новых RFI av-fr / fr-av

Окончательный статус: весь раунд завершён; актуальные решения — в [french-rfi-resolutions.jsonl](2026-12-28-french-rfi-resolutions.jsonl), оставшиеся вопросы — в [french-source-recovery.md](2026-12-28-french-source-recovery.md). Ниже сохранён промежуточный разбор.
Статус: по согласованию применены 79 точечных исправлений (62 av-fr, 17 fr-av); соответствующие входящие RFI помечены fixed. Остальные предложения не применялись. Соседний multilang не изменялся. Разобраны 226 замечаний: 74 av-fr и 152 fr-av. Идентификация по article_key, не по одному word; происхождение сопоставлено по сохранённой карте французской миграции.

## Статусы

{
  "av-fr": {
    "ready": 62,
    "keep": 6,
    "needs_review": 6
  },
  "fr-av": {
    "needs_review": 79,
    "headword_review": 49,
    "ready": 17,
    "keep": 7
  }
}

- applied: согласованная локальная замена применена; в исходной сводке выше этот набор обозначен ready.
- headword_review: ошибка выбора заголовка подтверждается источником, дан вариант заголовка; перед применением сверить все значения и ссылки.
- needs_review: повреждённый источник, неоднозначная структура, заимствование либо стилистический вопрос; менять автоматически нельзя.
- keep: довод RFI не подтверждает ошибку; оставить как есть.

У 20 RFI адрес поля неточен: точная строка найдена единственным совпадением внутри той же статьи. В JSONL сохранены исходный rfi_field и проверенный resolved_field.

## Важные оговорки

- Русские омонимы во fr-av нельзя исправлять механической заменой аварского определения. Чаще надо менять французский заголовок или делить статью. Примеры: воскресение → résurrection, мука (страдание) → souffrance, судно (медицинское) → bassin de lit.
- Заимствования печь, поплавок, переключатель и прочие нельзя объявить ошибками лишь по сходству с русским. Они уже находятся в ru-av; требуется лексикографическая проверка.
- Идиоматические переводы могут не содержать французский заголовок: «лёгок на помине» → quand on parle du loup, «ему крышка» → c’en est fini de lui. Такие примеры не удалять автоматически.
- Исправления аварских примеров av-fr часто затрагивают и av-ru. Отдельные исправления (чорокаб, сверухъе) в av-ru уже применены; их нужно перенести во французский словарь, не исправляя повторно канонический источник.
- Бицат: чинить pos на adverbe, а не превращать наречный перевод в прилагательное. Гъал: чинить faux → tresse, а не удалять пояснение о женской косе.

## Источники для спорных французских форм

- [CNRTL: touloupe](https://www.cnrtl.fr/definition/touloupe): TLFi даёт женский род, но отмечает мужские формы в переводах с русского.
- [Larousse: bolchevik](https://www.larousse.fr/dictionnaires/french-english/bolchevik/9942): существительное употребляется в обоих родах.
- [CNRTL: chanteur](https://www.cnrtl.fr/definition/chanteur): фиксирует связь с maître-chanteur; в современном заголовке яснее maître chanteur, чем требовать значение «певец».

## Все решения

### av-fr #001 — адаб

RFI: RFI-avfr-731a9668ab9b; article_key: `адаб#0#0`; строка: 199; статус: **applied**.

Поле RFI: `senses[0].examples[2].fr`; фактическое поле: `senses[0].examples[2].fr`.

Сейчас: `impolitesse, impolivette, manières grossières, manque de tact; effronterie, goujaterie, cynisme`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[2].fr`: `"impolitesse, impolivette, manières grossières, manque de tact; effronterie, goujaterie, cynisme"` → `"impolitesse, manières grossières, manque de tact; effronterie, goujaterie, cynisme"`

### av-fr #002 — архивалъул

RFI: RFI-avfr-504beb02adcd; article_key: `архивалъул#0#0`; строка: 620; статус: **applied**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `архивалъулалъул баянал`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[0].av`: `"архивалъулалъул баянал"` → `"архивалъул баянал"`

### av-fr #003 — багӏа-бакараб

RFI: RFI-avfr-7ecb777e27d1; article_key: `багӏа-бакараб#0#0`; строка: 861; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `gueule rouge`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"gueule rouge"` → `"visage rouge"`

### av-fr #004 — бакӏ

RFI: RFI-avfr-a4c0b054e0e3; article_key: `бакӏ#0#0`; строка: 1120; статус: **keep**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `lourdement`

бакӏ в исходнике — наречие «тяжело, грузно», и av-fr уже помечен adverbe. lourdement допустимо; менять на прилагательное на основании примеров нельзя.


### av-fr #005 — балугълъи

RFI: RFI-avfr-17ee6477097e; article_key: `балугълъи#0#0`; строка: 1195; статус: **applied**.

Поле RFI: `examples[1].av`; фактическое поле: `senses[1].examples[1].av`.

Сейчас: `вас балугълъилъиялъул хӏурматалда данделъун рукӏана`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[1].av`: `"вас балугълъилъиялъул хӏурматалда данделъун рукӏана"` → `"вас балугълъиялъул хӏурматалда данделъун рукӏана"`

### av-fr #006 — бассаризабизе

RFI: RFI-avfr-8b2e2d83f3ef; article_key: `бассаризабизе#0#0`; строка: 1315; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `notre soldat a tiré à la mitrailleuse sur l'ennemi`

Возможна потеря длительности/интенсивности; нужно согласовать точную формулировку примера по русскому и аварскому исходнику.


### av-fr #007 — батӏалъизе

RFI: RFI-avfr-a9ae5b63c684; article_key: `батӏалъизе#0#0`; строка: 1341; статус: **applied**.

Поле RFI: `senses[0].examples[2].fr`; фактическое поле: `senses[0].examples[2].fr`.

Сейчас: `une vaches s'est détachée du troupeau`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[2].fr`: `"une vaches s'est détachée du troupeau"` → `"une vache s'est détachée du troupeau"`

### av-fr #008 — бацӏцӏалъизе

RFI: RFI-avfr-32979fb263e7; article_key: `бацӏцӏалъизе#0#0`; строка: 1499; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `se nettoyer, s'épurer, s' purifier, devenir propre ou plus propre; se laver`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"se nettoyer, s'épurer, s' purifier, devenir propre ou plus propre; se laver"` → `"se nettoyer, s'épurer, se purifier, devenir propre ou plus propre; se laver"`

### av-fr #009 — башлихъ

RFI: RFI-avfr-0771f5995d19; article_key: `башлихъ#0#0`; строка: 1559; статус: **applied**.

Поле RFI: `examples[1].fr`; фактическое поле: `senses[0].examples[1].fr`.

Сейчас: `mettre un bachtchlyk`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[1].fr`: `"mettre un bachtchlyk"` → `"mettre un bachlyk"`

### av-fr #010 — бекӏ

RFI: RFI-avfr-e91c1047a707; article_key: `бекӏ#0#0`; строка: 1695; статус: **applied**.

Поле RFI: `senses[1].examples[2].fr`; фактическое поле: `senses[1].examples[2].fr`.

Сейчас: `grains de maïs de la taille d'un osnet`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[2].fr`: `"grains de maïs de la taille d'un osnet"` → `"grains de maïs de la taille d'un osselet"`

### av-fr #011 — бесаризе

RFI: RFI-avfr-21c29a8c9cc8; article_key: `бесаризе#0#0`; строка: 1843; статус: **applied**.

Поле RFI: `examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `la cruche fuit, s'infiltre`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"la cruche fuit, s'infiltre"` → `"la cruche fuit"`

### av-fr #012 — бетӏер

RFI: RFI-avfr-dbd8a1355d87; article_key: `бетӏер#0#0`; строка: 1886; статус: **applied**.

Поле RFI: `senses[0].examples[50].fr`; фактическое поле: `senses[0].examples[48].fr`.

Сейчас: `il a perdu la tête; il a une case moins une; il n'a pas tous ses inuksuits`

Убрать бессмысленное inuksuits и повреждённую идиому case moins une.

- `senses[0].examples[48].fr`: `"il a perdu la tête; il a une case moins une; il n'a pas tous ses inuksuits"` → `"il a perdu la tête; il lui manque une case; il n’a pas toute sa tête"`

### av-fr #013 — бицат

RFI: RFI-avfr-e2560bad4b80; article_key: `бицат#0#0`; строка: 2348; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `épaissement; massivement`

бицат — наречие в av-ru. Ошибочна метка adjectif, а не обязательное наречное значение перевода.

- `pos`: `"adjectif"` → `"adverbe"`

### av-fr #014 — большевичка

RFI: RFI-avfr-9e8bc226e594; article_key: `большевичка#0#0`; строка: 2511; статус: **keep**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `bolchévique`

bolchévique может обозначать мужчину и женщину; отсутствие отдельного женского окончания не является ошибкой перевода. При желании можно уточнить артиклем une.


### av-fr #015 — гургинлъизе

RFI: RFI-avfr-66aaf958e59c; article_key: `гургинлъизе#0#0`; строка: 3928; статус: **applied**.

Поле RFI: `senses[1].examples[1].av`; фактическое поле: `senses[1].examples[1].av`.

Сейчас: `кьаралъиялъ гургинлълъун руго бачал`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[1].av`: `"кьаралъиялъ гургинлълъун руго бачал"` → `"кьаралъиялъ гургинлъун руго бачал"`

### av-fr #016 — гъал

RFI: RFI-avfr-f3cc5af8dadf; article_key: `гъал#0#0`; строка: 4057; статус: **applied**.

Поле RFI: `senses[0].comment`; фактическое поле: `senses[0].comment`.

Сейчас: `féminin`

Источник: коса женская, а не сельскохозяйственная faux. Комментарий féminin сам по себе относится к женской косе и удалять его как причину ошибки нельзя.

- `senses[0].text`: `"faux"` → `"tresse"`

### av-fr #017 — гъобго

RFI: RFI-avfr-494441f21400; article_key: `гъобго#0#0`; строка: 4358; статус: **keep**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `le même, la même, le même`

Повтор соответствует трём русским родовым вариантам «тот же, та же, то же». Стилистическое сокращение возможно, но смысловой ошибки не доказывает.


### av-fr #018 — гьетӏарухъан

RFI: RFI-avfr-0d9117a3fc8d; article_key: `гьетӏарухъан#0#0`; строка: 4988; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `гьетӏарухъаасул унти — таваккал гьечӏолъи`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"гьетӏарухъаасул унти — таваккал гьечӏолъи"` → `"гьетӏарухъанасул унти — таваккал гьечӏолъи"`

### av-fr #019 — гьоко-оцал

RFI: RFI-avfr-12d56d78302b; article_key: `гьоко-оцал#0#0`; строка: 5120; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `charette et deux bœufs`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"charette et deux bœufs"` → `"charrette et deux bœufs"`

### av-fr #020 — гьуэр

RFI: RFI-avfr-e54d5dfc063f; article_key: `гьуэр#0#0`; строка: 5286; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `léger`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"léger"` → `"poumon"`

### av-fr #021 — гӏехьелаб

RFI: RFI-avfr-13ffbc52b295; article_key: `гӏехьелаб#0#0`; строка: 5922; статус: **applied**.

Поле RFI: `senses[0].examples[1].fr`; фактическое поле: `senses[0].examples[1].fr`.

Сейчас: `bliers gras`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[1].fr`: `"bliers gras"` → `"béliers gras"`

### av-fr #022 — гӏурччинлъизабизе

RFI: RFI-avfr-63f60b56a487; article_key: `гӏурччинлъизабизе#0#0`; строка: 6266; статус: **keep**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `la robe est devenue verte à cause de l'herbe`

Смена синтаксической конструкции не меняет смысла: трава сделала платье зелёным = платье стало зелёным из-за травы.


### av-fr #023 — диктант

RFI: RFI-avfr-153511897a12; article_key: `диктант#0#0`; строка: 6650; статус: **applied**.

Поле RFI: `senses[0].examples[2].av`; фактическое поле: `senses[0].examples[2].av`.

Сейчас: `диктант алъе щуйил ккана`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[2].av`: `"диктант алъе щуйил ккана"` → `"диктанталъе щуйил ккана"`

### av-fr #024 — жен-жедизе

RFI: RFI-avfr-d62adfdcc651; article_key: `жен-жедизе#0#0`; строка: 7037; статус: **applied**.

Поле RFI: `examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `мун гьанив щвй жен-жедулев?`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"мун гьанив щвй жен-жедулев?"` → `"мун гьанив щай жен-жедулев?"`

### av-fr #025 — квасул

RFI: RFI-avfr-762ba283f8a3; article_key: `квасул#0#0`; строка: 8262; статус: **applied**.

Поле RFI: `senses[1].examples[0].fr`; фактическое поле: `senses[1].examples[0].fr`.

Сейчас: `fil de laine, fil de laine, laine`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[0].fr`: `"fil de laine, fil de laine, laine"` → `"fil de laine, laine"`

### av-fr #026 — квегӏав

RFI: RFI-avfr-793c74342439; article_key: `квегӏав#0#0`; строка: 8299; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `gauchère`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"gauchère"` → `"gaucher"`

### av-fr #027 — комендатура

RFI: RFI-avfr-9c471684fe9a; article_key: `комендатура#0#0`; строка: 8646; статус: **applied**.

Поле RFI: `senses[0].examples[1].fr`; фактическое поле: `senses[0].examples[1].fr`.

Сейчас: `commandantur de la ville`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[1].fr`: `"commandantur de la ville"` → `"commandanture de la ville"`

### av-fr #028 — кьенкӏезе

RFI: RFI-avfr-6a7530995324; article_key: `кьенкӏезе#0#0`; строка: 9812; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `voyant la puissance du tremblement de terre, les gens clquaient de la langue avec étonnement`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"voyant la puissance du tremblement de terre, les gens clquaient de la langue avec étonnement"` → `"voyant la puissance du tremblement de terre, les gens claquaient de la langue avec étonnement"`

### av-fr #029 — кӏкӏарадул

RFI: RFI-avfr-da13e9f557cb; article_key: `кӏкӏарадул#0#0`; строка: 10357; статус: **applied**.

Поле RFI: `senses[1].examples[0].fr`; фактическое поле: `senses[1].examples[0].fr`.

Сейчас: `bourdonnement de moustique, the or buzz de moustique`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[0].fr`: `"bourdonnement de moustique, the or buzz de moustique"` → `"bourdonnement de moustique"`

### av-fr #030 — лабаллъизе

RFI: RFI-avfr-628207a31828; article_key: `лабаллъизе#0#0`; строка: 10548; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `le champ labouré devenait incliné`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"le champ labouré devenait incliné"` → `"le champ labouré est incliné"`

### av-fr #031 — лага

RFI: RFI-avfr-1dce958ef097; article_key: `лага#0#0`; строка: 10561; статус: **needs_review**.

Поле RFI: `senses[2].text`; фактическое поле: `senses[2].text`.

Сейчас: `croissance; grandir de bonheur, de joie, de kiff`

kiff передаёт источник «кайф». Можно стилистически заменить на euphorie и отдельно исправить смешение определения и идиомы; это не однозначная опечатка.


### av-fr #032 — лебалаб

RFI: RFI-avfr-33c6fc93a01d; article_key: `лебалаб#0#0`; строка: 10693; статус: **applied**.

Поле RFI: `examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `лебалаб в вас`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"лебалаб в вас"` → `"лебалав вас"`

### av-fr #033 — мажлис

RFI: RFI-avfr-b9349d72e014; article_key: `мажлис#0#0`; строка: 11280; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `мажлисалда рукӏана ниж`

Исходное значение здесь «собеседование», поэтому требование заменить entretien на собрание не подтверждается. Можно уточнить nous étions à un entretien, но это редактура.


### av-fr #034 — машгьураб

RFI: RFI-avfr-2de183bbabad; article_key: `машгьураб#0#0`; строка: 11724; статус: **applied**.

Поле RFI: `senses[0].examples[4].fr`; фактическое поле: `senses[0].examples[4].fr`.

Сейчас: `gens braves; bonnes gens`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[4].fr`: `"gens braves; bonnes gens"` → `"gens célèbres; gens renommés"`

### av-fr #035 — моцӏица

RFI: RFI-avfr-3c9dc15b4edf; article_key: `моцӏица#0#0`; строка: 12123; статус: **applied**.

Поле RFI: `examples[1].av`; фактическое поле: `senses[0].examples[1].av`.

Сейчас: `тӏубараб моцӏицаица`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[1].av`: `"тӏубараб моцӏицаица"` → `"тӏубараб моцӏица"`

### av-fr #036 — моцӏу

RFI: RFI-avfr-21987ef3dd01; article_key: `моцӏу#0#0`; строка: 12129; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `traits de la vache`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"traits de la vache"` → `"trayons de la vache"`

### av-fr #037 — нус

RFI: RFI-avfr-1b98ac0ef65f; article_key: `нус#2#0`; строка: 12832; статус: **applied**.

Поле RFI: `examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `la seconde belle-sœur`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"la seconde belle-sœur"` → `"la seconde belle-fille"`

### av-fr #038 — пекарь

RFI: RFI-avfr-d045f71a7297; article_key: `пекарь#0#0`; строка: 13478; статус: **applied**.

Поле RFI: `senses[0].comment`; фактическое поле: `senses[0].comment`.

Сейчас: `ched béjoulev tchi`

Восстановить аварское пояснение из канонического av-ru вместо латинской транслитерации, явно указав язык.

- `senses[0].comment`: `"ched béjoulev tchi"` → `"чед бежулев чи"`
- `senses[0].comment_lang`: `null` → `"av"`

### av-fr #039 — прибор

RFI: RFI-avfr-5685938e825b; article_key: `прибор#0#0`; строка: 13825; статус: **applied**.

Поле RFI: `senses[0].comment`; фактическое поле: `senses[0].comment`.

Сейчас: `alat`

Восстановить аварское пояснение из канонического av-ru вместо латинской транслитерации, явно указав язык.

- `senses[0].comment`: `"alat"` → `"алат"`
- `senses[0].comment_lang`: `null` → `"av"`

### av-fr #040 — протез

RFI: RFI-avfr-fcf7d941f29b; article_key: `протез#0#0`; строка: 13933; статус: **applied**.

Поле RFI: `senses[0].examples[3].av`; фактическое поле: `senses[0].examples[3].av`.

Сейчас: `квералъе протез гьабизе гьабизе`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[3].av`: `"квералъе протез гьабизе гьабизе"` → `"квералъе протез гьабизе"`

### av-fr #041 — рагӏукъаб

RFI: RFI-avfr-81b0043afb63; article_key: `рагӏукъаб#0#0`; строка: 14158; статус: **applied**.

Поле RFI: `examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `personne taciturne, taciturne`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"personne taciturne, taciturne"` → `"personne taciturne"`

### av-fr #042 — ракъдаллъи

RFI: RFI-avfr-dbdc2c97b1e2; article_key: `ракъдаллъи#1#0`; строка: 14269; статус: **applied**.

Поле RFI: `senses[2].examples[1].av`; фактическое поле: `senses[2].examples[1].av`.

Сейчас: `ракъдаллъиялда данде къеркьй`

Контекст и исходная статья подтверждают точечную замену.

- `senses[2].examples[1].av`: `"ракъдаллъиялда данде къеркьй"` → `"ракъдаллъиялда данде къеркьей"`

### av-fr #043 — рецӏцӏ

RFI: RFI-avfr-4e8fc06fbd45; article_key: `рецӏцӏ#0#0`; строка: 15007; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `se suppurer — en parlant d'une blessure`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"se suppurer — en parlant d'une blessure"` → `"suppurer — en parlant d'une blessure"`

### av-fr #044 — речӏчӏухъан

RFI: RFI-avfr-c154be91c308; article_key: `речӏчӏухъан#0#0`; строка: 15044; статус: **applied**.

Поле RFI: `examples[2].av`; фактическое поле: `senses[0].examples[2].av`.

Сейчас: `речӏчӏухъаасул махщел`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[2].av`: `"речӏчӏухъаасул махщел"` → `"речӏчӏухъанасул махщел"`

### av-fr #045 — рифма

RFI: RFI-avfr-e98c29b991eb; article_key: `рифма#0#0`; строка: 15144; статус: **applied**.

Поле RFI: `senses[0].examples[3].fr`; фактическое поле: `senses[0].examples[3].fr`.

Сейчас: `poème rymé`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[3].fr`: `"poème rymé"` → `"poème rimé"`

### av-fr #046 — рохъдокьераб

RFI: RFI-avfr-f24d5d9b007a; article_key: `рохъдокьераб#0#0`; строка: 15309; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `tissu couleur cendré`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"tissu couleur cendré"` → `"tissu cendré"`

### av-fr #047 — сверухъе

RFI: RFI-avfr-ef8e69ad3004; article_key: `сверухъе#0#0`; строка: 15774; статус: **applied**.

Поле RFI: `examples[7].av`; фактическое поле: `senses[0].examples[7].av`.

Сейчас: `сверухъйе чиго вихьулев вукӏинчӏо`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[7].av`: `"сверухъйе чиго вихьулев вукӏинчӏо"` → `"сверухъе чиго вихьулев вукӏинчӏо"`

### av-fr #048 — секретарь

RFI: RFI-avfr-b080a0d03b27; article_key: `секретарь#0#0`; строка: 15815; статус: **applied**.

Поле RFI: `examples[5].av`; фактическое поле: `senses[0].examples[5].av`.

Сейчас: `секретарарасул хъулухъ`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[5].av`: `"секретарарасул хъулухъ"` → `"секретарасул хъулухъ"`

### av-fr #049 — сериялъул

RFI: RFI-avfr-32c2ac95508c; article_key: `сериялъул#0#0`; строка: 15891; статус: **applied**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `ункъо сериялъулъул фильм`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[0].av`: `"ункъо сериялъулъул фильм"` → `"ункъо сериялъул фильм"`

### av-fr #050 — сихӏирлъизе

RFI: RFI-avfr-ef7162a5c33a; article_key: `сихӏирлъизе#0#0`; строка: 16027; статус: **applied**.

Поле RFI: `examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `le voisin a ruse, a fait preuve de ruse`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"le voisin a ruse, a fait preuve de ruse"` → `"le voisin a rusé, a fait preuve de ruse"`

### av-fr #051 — скважина

RFI: RFI-avfr-d34e3d70401c; article_key: `скважина#0#0`; строка: 16058; статус: **applied**.

Поле RFI: `senses[0].examples[1].fr`; фактическое поле: `senses[0].examples[1].fr`.

Сейчас: `forer un forage`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[1].fr`: `"forer un forage"` → `"effectuer un forage"`

### av-fr #052 — союзниклъиялъул

RFI: RFI-avfr-f4bdc3615759; article_key: `союзниклъиялъул#0#0`; строка: 16228; статус: **applied**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `союзниклъиялъулялъул гьоркьоблъи`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[0].av`: `"союзниклъиялъулялъул гьоркьоблъи"` → `"союзниклъиялъул гьоркьоблъи"`

### av-fr #053 — тарихазулаб

RFI: RFI-avfr-413a0b00e646; article_key: `тарихазулаб#0#0`; строка: 16709; статус: **keep**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `numérique`

Исходная статья прямо даёт «цифровой». У тарих есть значение «цифра», подтверждённое примерами гӏараб тарихал. numérique сохраняем.


### av-fr #054 — тахта

RFI: RFI-avfr-7c385bd3ff85; article_key: `тахта#0#0`; строка: 16758; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `merluchon de prix`

Мерлушка ошибочно стала рыбой merluchon. Переводить через peau d’agneau; перед заменой сверить весь пример и квалификаторы.


### av-fr #055 — телефонограмма

RFI: RFI-avfr-a515f17b0a9e; article_key: `телефонограмма#0#0`; строка: 16818; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `envoyer un télégramme`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"envoyer un télégramme"` → `"envoyer un téléphonogramme"`

### av-fr #056 — тӏадчӏезабизе

RFI: RFI-avfr-614963b08e32; article_key: `тӏадчӏезабизе#0#0`; строка: 17360; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `établir, établir; prouver, prouver quelque chose`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"établir, établir; prouver, prouver quelque chose"` → `"établir; prouver quelque chose"`

### av-fr #057 — тӏимугъ

RFI: RFI-avfr-920ff690c161; article_key: `тӏимугъ#0#0`; строка: 17655; статус: **keep**.

Поле RFI: `examples[1].fr`; фактическое поле: `senses[0].examples[1].fr`.

Сейчас: `mettre un touloupe`

TLFi приводит женский род, но отмечает также засвидетельствованные мужские touloup/touloupe в переводах с русского. Категоричное требование checker-а неверно; унификация — отдельная редакционная задача.


### av-fr #058 — унтизе

RFI: RFI-avfr-cec1e77cd0f1; article_key: `унтизе#0#0`; строка: 18060; статус: **needs_review**.

Поле RFI: `senses[1].examples[3].av`; фактическое поле: `senses[0].examples[3].av`.

Сейчас: `унтб ххвел гьабизе`

В тексте «унтб ххвел» повреждены оба компонента, не только унтб. Нужно восстановление по исходной странице, а не угадывание одной буквы.


### av-fr #059 — фермерлъиялъул

RFI: RFI-avfr-b307642b20cb; article_key: `фермерлъиялъул#0#0`; строка: 18201; статус: **applied**.

Поле RFI: `examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `фермерлъиялъулялъул магӏишат`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[0].av`: `"фермерлъиялъулялъул магӏишат"` → `"фермерлъиялъул магӏишат"`

### av-fr #060 — флотилия

RFI: RFI-avfr-7ceab3edd59a; article_key: `флотилия#0#0`; строка: 18258; статус: **applied**.

Поле RFI: `senses[0].examples[2].fr`; фактическое поле: `senses[0].examples[2].fr`.

Сейчас: `flotille de voiliers`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[2].fr`: `"flotille de voiliers"` → `"flottille de voiliers"`

### av-fr #061 — хала-чӏалатаб

RFI: RFI-avfr-9d3744be97a4; article_key: `хала-чӏалатаб#0#0`; строка: 18471; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `visage allonge`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"visage allonge"` → `"visage allongé"`

### av-fr #062 — хулиганлъи

RFI: RFI-avfr-87e62a01b95c; article_key: `хулиганлъи#0#0`; строка: 18920; статус: **applied**.

Поле RFI: `examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `petite hooliganisme, tapage nocturne`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"petite hooliganisme, tapage nocturne"` → `"petit hooliganisme, tapage nocturne"`

### av-fr #063 — хур

RFI: RFI-avfr-848a84559c81; article_key: `хур#0#0`; строка: 18950; статус: **applied**.

Поле RFI: `senses[1].examples[1].fr`; фактическое поле: `senses[1].examples[1].fr`.

Сейчас: `bien qu'ils aient un champ, ils ont faim, bien qu'ils aient une maison, ils have froid`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[1].fr`: `"bien qu'ils aient un champ, ils ont faim, bien qu'ils aient une maison, ils have froid"` → `"bien qu'ils aient un champ, ils ont faim, bien qu'ils aient une maison, ils ont froid"`

### av-fr #064 — хъат

RFI: RFI-avfr-304bcd3974ce; article_key: `хъат#0#0`; строка: 19145; статус: **needs_review**.

Поле RFI: `senses[0].comment`; фактическое поле: `senses[0].comment`.

Сейчас: `par exemple fortification`

Французский перевод воспроизводит ошибочный русский comment «например укрепление». Проверять av-ru по печати; не удалять вслепую и не править только французский.


### av-fr #065 — хъугъузе

RFI: RFI-avfr-b87a02357121; article_key: `хъугъузе#0#0`; строка: 19466; статус: **applied**.

Поле RFI: `examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `le couvercle du coffre n'est pas fermée hermétiquement`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"le couvercle du coffre n'est pas fermée hermétiquement"` → `"le couvercle du coffre n'est pas fermé hermétiquement"`

### av-fr #066 — хъудизе

RFI: RFI-avfr-6e5f1917363c; article_key: `хъудизе#0#0`; строка: 19471; статус: **applied**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `vrombir, gronder, vrombir, gronder, vrombir`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].text`: `"vrombir, gronder, vrombir, gronder, vrombir"` → `"vrombir, gronder"`

### av-fr #067 — хъутмаччугӏа

RFI: RFI-avfr-2c116e8a472c; article_key: `хъутмаччугӏа#0#0`; строка: 19533; статус: **applied**.

Поле RFI: `pos`; фактическое поле: `pos`.

Сейчас: `verbe`

Отсылочная статья существительного с падежными и множественными формами, не инфинитив.

- `pos`: `"verbe"` → `"nom"`
- `form`: `"infinitif"` → `"nominatif"`

### av-fr #068 — хъухъазе

RFI: RFI-avfr-7a8d5bead2f6; article_key: `хъухъазе#0#0`; строка: 19546; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `цӏул хъухъаазе`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"цӏул хъухъаазе"` → `"цӏул хъухъазе"`

### av-fr #069 — цедер

RFI: RFI-avfr-45aae9ea885a; article_key: `цедер#0#0`; строка: 20532; статус: **applied**.

Поле RFI: `examples[1].fr`; фактическое поле: `senses[0].examples[1].fr`.

Сейчас: `d'une empan`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[1].fr`: `"d'une empan"` → `"d'un empan"`

### av-fr #070 — чорокаб

RFI: RFI-avfr-e1b4f95991ae; article_key: `чорокаб#0#0`; строка: 21420; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `чорокаб чорокаб ретӏел`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"чорокаб чорокаб ретӏел"` → `"чорокаб ретӏел"`

### av-fr #071 — чӏар-чӏахӏ

RFI: RFI-avfr-aa399aefe1e4; article_key: `чӏар-чӏахӏ#0#0`; строка: 21704; статус: **applied**.

Поле RFI: `senses[0].comment`; фактическое поле: `senses[0].comment`.

Сейчас: `toute`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].comment`: `"toute"` → `"de toutes sortes"`

### av-fr #072 — чӏвазе

RFI: RFI-avfr-d8de57933a64; article_key: `чӏвазе#0#0`; строка: 21746; статус: **applied**.

Поле RFI: `senses[21].examples[3].fr`; фактическое поле: `senses[21].examples[39].fr`.

Сейчас: `le cheval a ruer`

Контекст и исходная статья подтверждают точечную замену.

- `senses[21].examples[39].fr`: `"le cheval a ruer"` → `"le cheval a rué"`

### av-fr #073 — щущазабизе

RFI: RFI-avfr-1ba0f002efe8; article_key: `щущазабизе#0#0`; строка: 22479; статус: **applied**.

Поле RFI: `senses[3].examples[0].av`; фактическое поле: `senses[3].examples[0].av`.

Сейчас: `хъала щущазабабизе`

Контекст и исходная статья подтверждают точечную замену.

- `senses[3].examples[0].av`: `"хъала щущазабабизе"` → `"хъала щущазабизе"`

### av-fr #074 — эхе-эхеде

RFI: RFI-avfr-5550a06cb804; article_key: `эхе-эхеде#0#0`; строка: 22670; статус: **applied**.

Поле RFI: `senses[0].examples[2].fr`; фактическое поле: `senses[0].examples[2].fr`.

Сейчас: `se déchirer en lambeaux`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[2].fr`: `"se déchirer en lambeaux"` → `"se démener"`

### fr-av #001 — acclimater

RFI: RFI-frav-7563df8c8ab0; article_key: `acclimater#0#1`; строка: 25703; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `ригьин гьабичӏого цадахъ рукӏун лъимер гьабизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #002 — arriver en roulant

RFI: RFI-frav-df90d6095823; article_key: `arriver en roulant#0#0`; строка: 25744; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `чирмакъали аскӏобегӏан гиризе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #003 — arts plastiques

RFI: RFI-frav-361e039ffb50; article_key: `arts plastiques#0#0`; строка: 10762; статус: **needs_review**.

Поле RFI: `labels`; фактическое поле: `labels`.

Сейчас: `["préposition"]`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #004 — aspirer

RFI: RFI-frav-05f77ab0d36f; article_key: `aspirer#0#1`; строка: 33850; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `пашманлъизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #005 — avec

RFI: RFI-frav-793f14607a3e; article_key: `avec#0#0`; строка: 31582; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `предлог`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #006 — banc de poêle

RFI: RFI-frav-140928270523; article_key: `banc de poêle#0#0`; строка: 22561; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `печь`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #007 — bannissement

RFI: RFI-frav-e0909979dc78; article_key: `bannissement#0#0`; строка: 6614; статус: **headword_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `кӏиго сон тӏубай`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **période de deux ans; deuxième anniversaire**.

### fr-av #008 — bannissement

RFI: RFI-frav-efb917024e22; article_key: `bannissement#0#0`; строка: 6614; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `кӏиго сон`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **période de deux ans; deuxième anniversaire**.

### fr-av #009 — basculer

RFI: RFI-frav-cb0ab5df4b57; article_key: `basculer#0#0`; строка: 21997; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `тӏаделъизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #010 — bavarder

RFI: RFI-frav-99c8b2754161; article_key: `bavarder#1#0`; строка: 1991; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `хӏатӏал хьвагӏезаризе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #011 — belles-lettres

RFI: RFI-frav-7e6f83487233; article_key: `belles-lettres#0#0`; строка: 1407; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `беллетрист`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **auteur de fiction; romancier**.

### fr-av #012 — chanteur

RFI: RFI-frav-4e3fda90ed32; article_key: `chanteur#0#1`; строка: 37482; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `щивниги хӏинкъизавулев, лъиениги хӏинкъаби кьолев чи`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **maître chanteur**.

### fr-av #013 — chaud

RFI: RFI-frav-f1db29a7ffc2; article_key: `chaud#0#2`; строка: 33505; статус: **needs_review**.

Поле RFI: `senses[1].examples[2].fr`; фактическое поле: `senses[1].examples[2].fr`.

Сейчас: `une sinécure`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #014 — chic; élégant

RFI: RFI-frav-7870769c6c23; article_key: `chic; élégant#0#0`; строка: 37748; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `цӏакъ берицинаб сурат`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"цӏакъ берицинаб сурат"` → `"цӏакъ берцинаб сурат"`

### fr-av #015 — chloruré

RFI: RFI-frav-40e3bba0b533; article_key: `chloruré#0#0`; строка: 36296; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `кванил цӏам`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #016 — chuchoter

RFI: RFI-frav-f73d03145745; article_key: `chuchoter#0#6`; строка: 37647; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `однократный глагол к шептать`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #017 — châssis

RFI: RFI-frav-f9b1462f0d35; article_key: `châssis#1#0`; строка: 14187; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ложа`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **loge**.

### fr-av #018 — cinématographique

RFI: RFI-frav-33d3dc34258e; article_key: `cinématographique#0#0`; строка: 12090; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `кинематографа-лъул(аб)`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"кинематографа-лъул(аб)"` → `"кинематографалъул(аб)"`

### fr-av #019 — colline; tertre

RFI: RFI-frav-5440956d25df; article_key: `colline; tertre#0#0`; строка: 5985; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `гьитӏинаб шкаф`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #020 — combien

RFI: RFI-frav-bfbd483fc09b; article_key: `combien#0#0`; строка: 25002; статус: **keep**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `comment le saurais-je !`

Идиома «почём я знаю» закономерно переведена comment le saurais-je. Буквального combien во французской идиоме не требуется.


### fr-av #021 — commutateur

RFI: RFI-frav-d05a0f8b13c7; article_key: `commutateur#0#0`; строка: 21994; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `переключатель`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #022 — comparution

RFI: RFI-frav-90e3ca253363; article_key: `comparution#0#0`; строка: 38802; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `вачӏин (ячӏин), рачӏин`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #023 — conciliateur

RFI: RFI-frav-a97144a662d0; article_key: `conciliateur#0#2`; строка: 31694; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `маслихӏатчилъи-ялъулаб`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"маслихӏатчилъи-ялъулаб"` → `"маслихӏатчилъиялъулаб"`

### fr-av #024 — couronné

RFI: RFI-frav-18fda94db333; article_key: `couronné#0#0`; строка: 12943; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `бищун аслияб (кӏвар бугеб)`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #025 — couvercle

RFI: RFI-frav-325700df0b0a; article_key: `couvercle#0#0`; строка: 13432; статус: **keep**.

Поле RFI: `senses[0].examples[1].av`; фактическое поле: `senses[0].examples[1].av`.

Сейчас: `гьаниб досул ишги лъугӏизе буго!`

«Ему крышка» — идиома источника, c’en est fini de lui передаёт её значение. Не удалять только потому, что перевод не содержит couvercle.


### fr-av #026 — critiquer vivement

RFI: RFI-frav-2eed457e75e1; article_key: `critiquer vivement#0#0`; строка: 26516; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ххезе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #027 — curseur

RFI: RFI-frav-37b35abfe923; article_key: `curseur#0#0`; строка: 24076; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `хъерщеро, хъурщулев жо`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #028 — datcha

RFI: RFI-frav-1ac6221e4fe7; article_key: `datcha#1#0`; строка: 6485; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `кьей`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **action de donner; ration**.

### fr-av #029 — de camp

RFI: RFI-frav-be4782b4fa82; article_key: `de camp#0#1`; строка: 33205; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `таборалъул цыганал, къокъаялдаса цыганал`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #030 — de cuir de yuft

RFI: RFI-frav-68e42f5ef217; article_key: `de cuir de yuft#0#0`; строка: 38880; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `хӏораб; хӏорго хутӏараб`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **stérile; qui ne vêle pas**.

### fr-av #031 — de cœur

RFI: RFI-frav-a5565a4554d5; article_key: `de cœur#1#0`; строка: 36978; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `багӏараб`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #032 — de filature

RFI: RFI-frav-cb513938c762; article_key: `de filature#0#0`; строка: 27422; статус: **needs_review**.

Поле RFI: `senses[0].precomment`; фактическое поле: `senses[0].precomment`.

Сейчас: `koun (ancienne unité monétaire)`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #033 — de grève

RFI: RFI-frav-552641ff6e3b; article_key: `de grève#0#1`; строка: 32524; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `скачкаялъул комитет`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"скачкаялъул комитет"` → `"стачкаялъул комитет"`

### fr-av #034 — de membre

RFI: RFI-frav-07891d5f852f; article_key: `de membre#0#0`; строка: 37301; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `член-лъиялъул билет`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"член-лъиялъул билет"` → `"членлъиялъул билет"`

### fr-av #035 — de quatre heures

RFI: RFI-frav-798811fd49d4; article_key: `de quatre heures#0#0`; строка: 37178; статус: **applied**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `сагӏат унъоялда унеб поезд`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].examples[0].av`: `"сагӏат унъоялда унеб поезд"` → `"сагӏат ункъоялда унеб поезд"`

### fr-av #036 — de six ans

RFI: RFI-frav-d73fc7666829; article_key: `de six ans#0#0`; строка: 37709; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `анлъго сонилаб план`

анлъго и заголовок — шесть лет. Французский quinquennal противоречит им. В русском источнике пример тоже требует отдельной сверки.

- `senses[0].examples[0].fr`: `"plan quinquennal"` → `"plan de six ans"`

### fr-av #037 — devenir

RFI: RFI-frav-33c81bb9813d; article_key: `devenir#3#0`; строка: 32517; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `къаркъала, чорхол рекъей, лага`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **constitution physique; stature**.

### fr-av #038 — difficile

RFI: RFI-frav-6443d5916a1a; article_key: `difficile#1#0`; строка: 34124; статус: **needs_review**.

Поле RFI: `labels`; фактическое поле: `labels`.

Сейчас: `["adverbe"]`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #039 — dimanche

RFI: RFI-frav-281ae4af370e; article_key: `dimanche#0#0`; строка: 3978; статус: **headword_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `цӏилъи, рухӏ речӏчӏи, чӏаголъи`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **résurrection; renaissance**.

### fr-av #040 — dimanche

RFI: RFI-frav-3c713ea47df3; article_key: `dimanche#0#0`; строка: 3978; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `цӏидасан рухӏ лъей (хун хадуб)`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **résurrection; renaissance**.

### fr-av #041 — divorcer

RFI: RFI-frav-e016ce06a7d3; article_key: `divorcer#0#0`; строка: 27875; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `къинлъарун гӏемерлъизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #042 — débris

RFI: RFI-frav-f46d31c1e6ce; article_key: `débris#0#0`; строка: 18674; статус: **needs_review**.

Поле RFI: `senses[0].precomment`; фактическое поле: `senses[0].precomment`.

Сейчас: `sundulnig`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #043 — défendre; être distant

RFI: RFI-frav-aea1738e501b; article_key: `défendre; être distant#2#0`; строка: 20979; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ахиралде щвезегӏан вахъун чӏезе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **rester debout**.

### fr-av #044 — démodé

RFI: RFI-frav-9c04e215ebca; article_key: `démodé#0#2`; строка: 32477; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `херав чиясул гӏадаб, херасда релълъарав`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **qui ressemble à un vieillard**.

### fr-av #045 — dénouement

RFI: RFI-frav-143c02941c4d; article_key: `dénouement#0#0`; строка: 8625; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `бухьин`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #046 — détruire; supprimer

RFI: RFI-frav-96e77aa17ea6; article_key: `détruire; supprimer#0#0`; строка: 10562; статус: **needs_review**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `кӏкӏара`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #047 — entomologique

RFI: RFI-frav-babf1d585b0f; article_key: `entomologique#0#0`; строка: 38574; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `этномологияб, энтомологиялъулаб`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"этномологияб, энтомологиялъулаб"` → `"энтомологияб, энтомологиялъулаб"`

### fr-av #048 — environ

RFI: RFI-frav-f257be8df750; article_key: `environ#0#1`; строка: 25855; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `лъикӏ, мисалияб куцалъ`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #049 — escroc

RFI: RFI-frav-fee4540c13dc; article_key: `escroc#0#2`; строка: 8373; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `макруяб, хӏиллаяб, хӏилларекӏкӏалъулаб; хиянатаб, жуликӏасулаб`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **frauduleux; d’escroc**.

### fr-av #050 — excréments

RFI: RFI-frav-b8b5c1517179; article_key: `excréments#0#0`; строка: 24323; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `цохӏо нухалъ къинлъун гьарурал тӏанчӏи`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #051 — exporter

RFI: RFI-frav-9ff8b69f4fee; article_key: `exporter#0#0`; строка: 4587; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `лъимал шагьаралдаса къватӏире раччизе (раччун щвезаризе)`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #052 — exporter

RFI: RFI-frav-c6e49efd2c4e; article_key: `exporter#1#0`; строка: 4617; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `сунданиги гъорлъ чучазабизе, гиргидизабизе, бехъерхъизе, хъублъизабизе, щибниги бахинабизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #053 — expressionniste

RFI: RFI-frav-bd984202fc54; article_key: `expressionniste#0#2`; строка: 38366; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `экспрессионизма-лъул(аб), экспрессионистасул(аб)`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"экспрессионизма-лъул(аб), экспрессионистасул(аб)"` → `"экспрессионизмалъул(аб), экспрессионистасул(аб)"`

### fr-av #054 — faire signe

RFI: RFI-frav-ae3fea6e2650; article_key: `faire signe#0#0`; строка: 14714; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `кӏанцӏизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #055 — farine

RFI: RFI-frav-911f026a5703; article_key: `farine#1#0`; строка: 15527; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `гӏазаб, гӏакъуба`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **tourment; souffrance**.

### fr-av #056 — flotteur

RFI: RFI-frav-f2f2657011c8; article_key: `flotteur#0#0`; строка: 24481; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `поплавок`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #057 — fondement; pilier

RFI: RFI-frav-4f120e37a88d; article_key: `fondement; pilier#0#0`; строка: 35336; статус: **needs_review**.

Поле RFI: `senses[3].text`; фактическое поле: `senses[3].text`.

Сейчас: `тӏорахь`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #058 — gardien de la paix; garde

RFI: RFI-frav-6117129fb81f; article_key: `gardien de la paix; garde#0#0`; строка: 5545; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `гвардиялъулав`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **garde; membre de la Garde**.

### fr-av #059 — gardienne

RFI: RFI-frav-fcd5042503c1; article_key: `gardienne#0#0`; строка: 31477; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `смотрительница`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #060 — golfe

RFI: RFI-frav-015b7e811310; article_key: `golfe#0#0`; строка: 9159; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `залив`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #061 — grand

RFI: RFI-frav-0d432c062514; article_key: `grand#0#0`; строка: 2016; статус: **needs_review**.

Поле RFI: `senses[3].text`; фактическое поле: `senses[3].text`.

Сейчас: `буртӏинкилищ`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #062 — grande route; chaussée

RFI: RFI-frav-076ac8c04d0f; article_key: `grande route; chaussée#2#0`; строка: 2007; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `рукъалъул кӏудияв, хъизамалъул бетӏер`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **chef de famille**.

### fr-av #063 — il est temps

RFI: RFI-frav-d91947b378e3; article_key: `il est temps#1#0`; строка: 24542; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `цӏакъ гьитӏинаб каратӏ (масала, тӏомолъан гӏетӏ бачӏунеб каратӏ), гӏетӏукаратӏ`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **pore**.

### fr-av #064 — imposant

RFI: RFI-frav-8fbd4739db9e; article_key: `imposant#0#1`; строка: 10953; статус: **needs_review**.

Поле RFI: `labels`; фактическое поле: `labels`.

Сейчас: `["adverbe"]`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #065 — incitatif

RFI: RFI-frav-a348eb9c5b20; article_key: `incitatif#0#0`; строка: 22976; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `побудительный залог`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #066 — inonder

RFI: RFI-frav-dc11ef3fd64e; article_key: `inonder#1#0`; строка: 9928; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `бакизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #067 — isba; chaumière

RFI: RFI-frav-18c1b241efcf; article_key: `isba; chaumière#0#0`; строка: 10514; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `рокъоб ккараб къватӏиб бицине`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #068 — jeter çà et là

RFI: RFI-frav-ebd8aefbe197; article_key: `jeter çà et là#0#0`; строка: 21765; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `рехизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #069 — lapereau

RFI: RFI-frav-0b640f691a02; article_key: `lapereau#0#0`; строка: 8929; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `матӏуялъ речӏчӏизабулеб бакъул нур`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **reflet lumineux; tache de lumière**.

### fr-av #070 — latéral

RFI: RFI-frav-e2b56e8a2179; article_key: `latéral#0#0`; строка: 1955; статус: **needs_review**.

Поле RFI: `senses[0].examples[1].av`; фактическое поле: `senses[0].examples[1].av`.

Сейчас: `кьижизе, вегизе вахъине`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #071 — lenteur bureaucratique; tracasserie

RFI: RFI-frav-d404685ee3af; article_key: `lenteur bureaucratique; tracasserie#2#0`; строка: 3829; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `руччабазда хадув лъугьун вукӏунев чи`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **coureur de jupons**.

### fr-av #072 — lezguinka

RFI: RFI-frav-9effc12f983f; article_key: `lezguinka#1#0`; строка: 13863; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `лезгияй`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **femme lezguienne**.

### fr-av #073 — linguistique

RFI: RFI-frav-e9cce63504fe; article_key: `linguistique#0#5`; строка: 38846; статус: **needs_review**.

Поле RFI: `senses[0].labels[0]`; фактическое поле: `senses[0].labels[0]`.

Сейчас: `anatomie`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #074 — lobe (d'oreille)

RFI: RFI-frav-fecde2ffa4d4; article_key: `lobe (d'oreille)#1#0`; строка: 15470; статус: **applied**.

Поле RFI: `senses[0].precomment`; фактическое поле: `senses[0].precomment`.

Сейчас: `soupe de poisson`

В источнике (уха) — родительный падеж ухо; soupe de poisson — ошибка омонимии.

- `senses[0].precomment`: `"soupe de poisson"` → `"de l’oreille"`

### fr-av #075 — locataire; fermier

RFI: RFI-frav-dc90f3acb67f; article_key: `locataire; fermier#0#0`; строка: 33141; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `сурат бахъулев чи`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #076 — léger; facile

RFI: RFI-frav-ad389b6d346e; article_key: `léger; facile#0#0`; строка: 13820; статус: **keep**.

Поле RFI: `senses[6].examples[4].av`; фактическое поле: `senses[6].examples[4].av`.

Сейчас: `бицунаго (цӏар бахъарабго) тӏаде щвана`

«Лёгок на помине» закономерно передаётся quand on parle du loup. Это словарный пример-идиома, а не ошибка соответствия.


### fr-av #077 — maigrir

RFI: RFI-frav-210b7e9e9478; article_key: `maigrir#0#1`; строка: 18704; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `лъим дагьлъизе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **devenir moins profond; baisser de niveau**.

### fr-av #078 — maladroit

RFI: RFI-frav-b3d264656b5e; article_key: `maladroit#0#1`; строка: 17277; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ургъун бахъичӏеб, тӏабигӏияб, хӏакъикъияб`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #079 — mante religieuse

RFI: RFI-frav-1b7042b254e9; article_key: `mante religieuse#1#0`; строка: 1904; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `тӏад чӏун какал ралев чи, какал разе хьвадулев чи`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **personne qui prie; pèlerin**.

### fr-av #080 — mauvais

RFI: RFI-frav-1ceb50c5e405; article_key: `mauvais#0#2`; строка: 18029; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `лайикъав чи`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #081 — membre

RFI: RFI-frav-6f1bc60a24cf; article_key: `membre#0#0`; строка: 37290; статус: **needs_review**.

Поле RFI: `senses[2].examples[0].av`; фактическое поле: `senses[2].examples[0].av`.

Сейчас: `предложения-лъул член`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #082 — mensonge

RFI: RFI-frav-d7c655e60d0d; article_key: `mensonge#0#2`; строка: 17643; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `par tous les moyens`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #083 — motif; occasion

RFI: RFI-frav-d93774830442; article_key: `motif; occasion#1#0`; строка: 23052; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `квелъ`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **rênes; bride**.

### fr-av #084 — moule perlière

RFI: RFI-frav-ad4a8b491e18; article_key: `moule perlière#2#0`; строка: 8223; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `туберкулез`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #085 — moulure

RFI: RFI-frav-c6145055a43c; article_key: `moulure#0#0`; строка: 24362; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ххин`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **mouture**.

### fr-av #086 — mûrir

RFI: RFI-frav-fcbadfc8af8a; article_key: `mûrir#2#0`; строка: 24746; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `жиндир заманалда гьабизе кӏвезе; хадуб гъезе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **avoir le temps de; réussir à faire à temps**.

### fr-av #087 — nappe aquifère

RFI: RFI-frav-ab60a0b4b58d; article_key: `nappe aquifère#0#0`; строка: 3603; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `лъимбачч, лъим баччулев чи`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **porteur d’eau**.

### fr-av #088 — navire

RFI: RFI-frav-bf8d5ce6518a; article_key: `navire#2#0`; строка: 32945; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `унтаразе бусалъе кьолеб горшок`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **bassin de lit**.

### fr-av #089 — non combattant

RFI: RFI-frav-e7096a2220cb; article_key: `non combattant#2#0`; строка: 17893; статус: **headword_review**.

Поле RFI: `senses[0].precomment`; фактическое поле: `senses[0].precomment`.

Сейчас: `sur la forêt`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **impropre au bois d’œuvre**.

### fr-av #090 — nouvelle; petit message

RFI: RFI-frav-ba92065fb115; article_key: `nouvelle; petit message#0#0`; строка: 2990; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `араб бакӏ лъачӏого, тӏагӏине`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #091 — nuisible

RFI: RFI-frav-cd05d4a230cc; article_key: `nuisible#0#0`; строка: 4236; статус: **needs_review**.

Поле RFI: `labels`; фактическое поле: `labels`.

Сейчас: `["adverbe"]`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #092 — nécessaire

RFI: RFI-frav-be38500386ce; article_key: `nécessaire#2#0`; строка: 15922; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `тӏад`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **au-dessus de; sur**.

### fr-av #093 — oto-

RFI: RFI-frav-b0ecee70e3f9; article_key: `oto-#0#0`; строка: 20732; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `“от” – алъул бакӏалда хӏалтӏизабула: 1) “й” – ялда цебе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #094 — ovin; de mouton

RFI: RFI-frav-49d49d13e5fa; article_key: `ovin; de mouton#0#0`; строка: 1036; статус: **keep**.

Поле RFI: `senses[2].examples[1].av`; фактическое поле: `senses[2].examples[1].av`.

Сейчас: `инжит гьавизе, гӏазаб чӏамизабизе, мутӏигӏ гьавизе`

Идиома источника «согнуть в бараний рог» относится к бараний и корректно передана mener la vie dure. Отсутствие mouton во французском переводе не требует удаления.


### fr-av #095 — panser

RFI: RFI-frav-190cb633e22c; article_key: `panser#0#0`; строка: 21823; статус: **needs_review**.

Поле RFI: `senses[3].text`; фактическое поле: `senses[3].text`.

Сейчас: `цӏидасан хьухьине`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #096 — pardonner

RFI: RFI-frav-a2ecdf98ee26; article_key: `pardonner#0#1`; строка: 27387; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `къо-мех лъикӏ!`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **au revoir !**.

### fr-av #097 — permanente

RFI: RFI-frav-3e4bb3303ad1; article_key: `permanente#0#1`; строка: 22467; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `прерманент гьабизе`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"прерманент гьабизе"` → `"перманент гьабизе"`

### fr-av #098 — plaisant; badin

RFI: RFI-frav-3f2cdfe0d8f6; article_key: `plaisant; badin#0#0`; строка: 38109; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `махасара-хочӏалъулаб къагӏидаялъ кӏалъай`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"махасара-хочӏалъулаб къагӏидаялъ кӏалъай"` → `"махсара-хочӏалъулаб къагӏидаялъ кӏалъай"`

### fr-av #099 — plancher

RFI: RFI-frav-cb83acaa2e67; article_key: `plancher#2#0`; строка: 24036; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `бихьинлъи-цӏулъи, жинс`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **sexe; genre**.

### fr-av #100 — plomber

RFI: RFI-frav-c99c541273cc; article_key: `plomber#0#1`; строка: 22852; статус: **applied**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `къайиялда плома базе`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].av`: `"къайиялда плома базе"` → `"къайиялда пломба базе"`

### fr-av #101 — plus de

RFI: RFI-frav-ae56e384de9d; article_key: `plus de#0#0`; строка: 30386; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `тӏадехунисел хӏакимзабаздасан`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #102 — prospection géologique

RFI: RFI-frav-1d8602b75600; article_key: `prospection géologique#0#0`; строка: 5593; статус: **needs_review**.

Поле RFI: `senses[0].precomment`; фактическое поле: `senses[0].precomment`.

Сейчас: `qui sont la nuit`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #103 — prouvabilité

RFI: RFI-frav-1c8c9f880fe0; article_key: `prouvabilité#0#0`; строка: 7328; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `хӏужжабаздалъун чӏезабизе кӏолеб букӏинн`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"хӏужжабаздалъун чӏезабизе кӏолеб букӏинн"` → `"хӏужжабаздалъун чӏезабизе кӏолеб букӏин"`

### fr-av #104 — prétendre

RFI: RFI-frav-677178d3f744; article_key: `prétendre#1#0`; строка: 26135; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `къан ине (жибго)`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **se refermer**.

### fr-av #105 — pâturage

RFI: RFI-frav-dc8257b3909f; article_key: `pâturage#0#0`; строка: 4644; статус: **needs_review**.

Поле RFI: `senses[0].precomment`; фактическое поле: `senses[0].precomment`.

Сейчас: `selon le verbe expulser`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #106 — quandtième

RFI: RFI-frav-29769f173b1f; article_key: `quandtième#0#0`; строка: 6684; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ункъоялда анцӏабилеб`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **quatre-vingt-dixième**.

### fr-av #107 — quatre-vingtième

RFI: RFI-frav-6e51d008f31d; article_key: `quatre-vingtième#0#0`; строка: 4080; статус: **keep**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ункъоабилеб`

ункъоабилеб = восьмидесятый; четвёртый = ункъабилеб. Оба словаря av-ru и ru-av подтверждают исходное соответствие. Не вводить предложенную checker-ом форму.


### fr-av #108 — quatriemement / quatre-centièm

RFI: RFI-frav-f76aa407df4c; article_key: `quatriemement / quatre-centièm#0#0`; строка: 37172; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ункънусабилеб`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **quatre-centième**.

### fr-av #109 — raccommodeuse

RFI: RFI-frav-a1603549d3f0; article_key: `raccommodeuse#0#0`; строка: 38035; статус: **applied**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `шушун (щватаби ва гь.ц.) къачӏалей угӏадан`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].text`: `"шушун (щватаби ва гь.ц.) къачӏалей угӏадан"` → `"шушун (щватаби ва гь.ц.) къачӏалей гӏадан"`

### fr-av #110 — rebelle; insurgé

RFI: RFI-frav-253d8ef74342; article_key: `rebelle; insurgé#0#0`; строка: 2400; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `бунтчи, бунтарь, гъалмагъирл багъаризабурав чи`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #111 — recueil de chansons

RFI: RFI-frav-5ec3aec503a4; article_key: `recueil de chansons#0#0`; строка: 22505; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `кучӏдузул автор, композитор`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #112 — recueil de chansons

RFI: RFI-frav-a41fed5d040a; article_key: `recueil de chansons#0#0`; строка: 22505; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `кечӏ ахӏарав (ахӏулев) чи`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #113 — rotatif

RFI: RFI-frav-8d0947fc03a3; article_key: `rotatif#0#2`; строка: 29656; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `ротационная машина`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #114 — rubéole

RFI: RFI-frav-c25922714bb9; article_key: `rubéole#0#0`; строка: 13168; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `краснуха`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #115 — régler; accorder

RFI: RFI-frav-acbe759b6f86; article_key: `régler; accorder#1#0`; строка: 16625; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `базе, разе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **construire; bâtir**.

### fr-av #116 — réunion éclair

RFI: RFI-frav-cd2b4184ae39; article_key: `réunion éclair#0#0`; строка: 13983; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `къокъаб баян хъван, тӏибитӏизабулеб тӏамач`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #117 — s'aguerrir

RFI: RFI-frav-4c2e6a125aa9; article_key: `s'aguerrir#0#0`; строка: 19058; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `культурияб рукӏа-рахъиналда, гӏамал-хасияталда, хьвада-чӏвадиялда ругьунлъизе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **se dégrossir; se civiliser**.

### fr-av #118 — s'approcher

RFI: RFI-frav-3369af07aba2; article_key: `s'approcher#0#5`; строка: 23709; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `бадиб магӏу хулана`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #119 — s'envoler

RFI: RFI-frav-fe6aaf6b6700; article_key: `s'envoler#0#10`; строка: 23523; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `кьвагьизе, кьвагьиялъ биххизе, жагъаллъизе, хвезе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **exploser; être victime d’une explosion**.

### fr-av #120 — s'expliquer

RFI: RFI-frav-23c422181ef6; article_key: `s'expliquer#0#1`; строка: 19192; статус: **keep**.

Поле RFI: `senses[1].examples[1].av`; фактическое поле: `senses[1].examples[1].av`.

Сейчас: `рокьи ккун букӏиналъе мукӏурлъизе`

«Объясниться в любви» — идиоматическое значение исходного объясниться, допустимый пример. Не удалять только из-за отсутствия s’expliquer в переводе.


### fr-av #121 — s'émerveiller; s'étonner

RFI: RFI-frav-4209875590b5; article_key: `s'émerveiller; s'étonner#0#0`; строка: 6417; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `давать`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #122 — schwa

RFI: RFI-frav-e9ad784b601d; article_key: `schwa#0#0`; строка: 37565; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `родительный падеж, дательный падеж и так далее от шов`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #123 — sculpture

RFI: RFI-frav-55330b1641dc; article_key: `sculpture#0#0`; строка: 27206; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `лъилниги рахъ кколев чи, лъиениги квербакъи гьабулев чи`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #124 — se cotiser

RFI: RFI-frav-b2f0c90ef492; article_key: `se cotiser#0#0`; строка: 30142; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `гъоркье кӏанцӏизе, щвартӏан гӏодове кӏанцӏизе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **sauter en bas**.

### fr-av #125 — se mettre en marche

RFI: RFI-frav-66233d27d010; article_key: `se mettre en marche#0#2`; строка: 34080; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `ракӏ гурхӏизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #126 — se préparer

RFI: RFI-frav-2c03f39f5ef0; article_key: `se préparer#0#2`; строка: 15844; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `гӏураб къадаралда хӏадур гьабизе, данде гьабизе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **préparer en quantité suffisante; amasser**.

### fr-av #127 — se ravitailler

RFI: RFI-frav-501441042a37; article_key: `se ravitailler#0#0`; строка: 24492; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `дагьабги кӏодолъизе, дагьабги цӏубазе, цӏезе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **grossir; se remplir**.

### fr-av #128 — se regrouper

RFI: RFI-frav-df8b065bc107; article_key: `se regrouper#0#0`; строка: 21863; статус: **keep**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `цӏидасан группаби лъугьине; группабазде рикьизе (риххизе)`

Перегруппироваться может означать перераспределиться по группам, а не только объединиться; противопоставление checker-а слишком категорично.


### fr-av #129 — serrure

RFI: RFI-frav-dc3ddaa466cd; article_key: `serrure#1#0`; строка: 9273; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `хъала, щулалъи`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **château; forteresse; solidité**.

### fr-av #130 — sexuel

RFI: RFI-frav-340e1baf07f2; article_key: `sexuel#1#0`; строка: 24155; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `чӏабар бацӏцӏунеб (чурулеб) тряпка (чӏорто), рукъ бацӏцӏунеб жо`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #131 — soixantard

RFI: RFI-frav-57433ece3481; article_key: `soixantard#0#0`; строка: 37701; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `шестидесятник`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #132 — sous-jacent

RFI: RFI-frav-fb4bf1920d47; article_key: `sous-jacent#0#0`; строка: 23369; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ургьибеги унеб, нахъеги бачӏунеб борохь`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **qui se trouve sous une souche**.

### fr-av #133 — soutien de famille

RFI: RFI-frav-ff85745d6520; article_key: `soutien de famille#0#1`; строка: 12911; статус: **needs_review**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `керен кьун чияр лъимер хахулей гӏадан, чияр лъимералъе каранзул рахь кьолей чӏужу`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #134 — stable

RFI: RFI-frav-d5eb48da5d0c; article_key: `stable#0#1`; строка: 35338; статус: **needs_review**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `чӏара-хьарал,`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #135 — super; formidable

RFI: RFI-frav-a7eba257aea4; article_key: `super; formidable#2#0`; строка: 10182; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ворчӏами! салам!`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **salut !; bonjour !**.

### fr-av #136 — sur-

RFI: RFI-frav-b20c4352a30f; article_key: `sur-#0#0`; строка: 3216; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `е, ю, я хӏарпазда цебе взприставкаялъул бакӏалда хъвалеб`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #137 — suspendu

RFI: RFI-frav-3e2f5f1a85ac; article_key: `suspendu#0#1`; строка: 15760; статус: **needs_review**.

Поле RFI: `senses[0].examples[0].av`; фактическое поле: `senses[0].examples[0].av`.

Сейчас: `даларал кьунсрул`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #138 — séparatiste

RFI: RFI-frav-1c06e3c017f1; article_key: `séparatiste#0#0`; строка: 30659; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `сепаратияб; цогидаздаса тӏун; батӏа кӏанцӏун гьабураб`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **séparé; fait à part**.

### fr-av #139 — titulaire

RFI: RFI-frav-859905593c39; article_key: `titulaire#0#0`; строка: 33643; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `титулалъулаб`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **de titre**.

### fr-av #140 — ton

RFI: RFI-frav-06162e947d75; article_key: `ton#0#0`; строка: 33345; статус: **needs_review**.

Поле RFI: `labels`; фактическое поле: `labels`.

Сейчас: `["pronom", "pronom possessif", "pluriel"]`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #141 — tournoyer

RFI: RFI-frav-1c73586eca57; article_key: `tournoyer#0#0`; строка: 13386; статус: **needs_review**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `цӏумалъ накӏкӏазда`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #142 — trouble-fête

RFI: RFI-frav-5751bf118fa4; article_key: `trouble-fête#0#0`; строка: 10022; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `рагӏа-ракьанде ккараб бакӏ, рикӏкӏадаб провинция (культурияб централдаса батӏа тӏураб), тохаб бакӏ`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **coin perdu; province reculée**.

### fr-av #143 — trépasser

RFI: RFI-frav-14beaea122d6; article_key: `trépasser#0#0`; строка: 25033; статус: **needs_review**.

Поле RFI: `senses[1].examples[0].av`; фактическое поле: `senses[1].examples[0].av`.

Сейчас: `бугелда, щваралда гӏей гьабун чӏезе; хӏаракатчилъи гьоркьоб къотӏизабизе, лъугӏизабизе`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #144 — vaporisateur

RFI: RFI-frav-a6e48c523846; article_key: `vaporisateur#0#0`; строка: 28796; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `распылитель`

Слово совпадает с русским, но уже присутствует в аварском поле ru-av. Одной кириллицы/русского происхождения недостаточно для отказа от заимствования. Проверить аварское употребление; не придумывать новый перевод.


### fr-av #145 — verre à liqueur

RFI: RFI-frav-997f31a7828a; article_key: `verre à liqueur#1#0`; строка: 32711; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `гъуни, гохӏ`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **pile; tas**.

### fr-av #146 — vider

RFI: RFI-frav-da69499402aa; article_key: `vider#0#5`; строка: 24922; статус: **needs_review**.

Поле RFI: `senses[0].examples[1].av`; фактическое поле: `senses[0].examples[1].av`.

Сейчас: `чӏугӏа`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #147 — village

RFI: RFI-frav-23a81fcf8acd; article_key: `village#0#1`; строка: 30578; статус: **needs_review**.

Поле RFI: `senses[0].examples[1].av`; фактическое поле: `senses[0].examples[1].av`.

Сейчас: `бакӏ гуреб бакӏалде; санагӏалъи гьечӏеб, заман гуреб мехалъ`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #148 — virage; demi-tour

RFI: RFI-frav-96fc150a1c54; article_key: `virage; demi-tour#0#0`; строка: 27915; статус: **needs_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `ричӏи, тӏибитӏи, бичи`

Нужно разобрать состав статьи, идиомы или повреждённый исходник. Подозрение checker-а не является готовой заменой; полные контексты приложены.


### fr-av #149 — écru

RFI: RFI-frav-17ab1f17cc54; article_key: `écru#0#0`; строка: 16851; статус: **applied**.

Поле RFI: `senses[0].examples[0].fr`; фактическое поле: `senses[0].examples[0].fr`.

Сейчас: `toile écue`

Контекст и исходная статья подтверждают точечную замену.

- `senses[0].examples[0].fr`: `"toile écue"` → `"toile écrue"`

### fr-av #150 — électromécanique

RFI: RFI-frav-51d2380a3882; article_key: `électromécanique#0#1`; строка: 38468; статус: **applied**.

Поле RFI: `senses[1].text`; фактическое поле: `senses[1].text`.

Сейчас: `электоомеханикаялъул(аб)`

Контекст и исходная статья подтверждают точечную замену.

- `senses[1].text`: `"электоомеханикаялъул(аб)"` → `"электромеханикаялъул(аб)"`

### fr-av #151 — évaluer

RFI: RFI-frav-dfd52525474e; article_key: `évaluer#0#0`; строка: 16770; статус: **headword_review**.

Поле RFI: `senses[0].text`; фактическое поле: `senses[0].text`.

Сейчас: `багьа цӏикӏкӏинабизе`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **majorer le prix de**.

### fr-av #152 — être chauffé; se noyer

RFI: RFI-frav-8ba3f0c5c85d; article_key: `être chauffé; se noyer#1#0`; строка: 33771; статус: **headword_review**.

Поле RFI: `word`; фактическое поле: `word`.

Сейчас: `être chauffé; se noyer`

Аварское определение и русский источник указывают на другой французский заголовок. Предлагается переименовать/разделить статью с проверкой всех значений и ссылок; аварский перевод не подменять под ошибочный заголовок.

Предложение заголовка: **être chauffé**.

## Второй раунд применён

После содержательного разбора применены ещё 95 RFI в 92 исходных статьях, включая разделение 28 статей. Исторические статусы в первоначальном разборе выше сохраняют ход ревью; актуальные статусы и новые article_key — в JSONL и round2-decisions.jsonl.
