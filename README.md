# Практическая работа №2 · вариант 25

CLI для анализа и визуализации зависимостей Maven по методичке,
стр. 80–82. Пять этапов сохранены в пяти коммитах.

## Запуск

Распакуйте ZIP. Если нужна история Git, клонируйте вложенный bundle из
каталога распаковки и перейдите в созданный каталог:

```powershell
git clone -b main .\variant25.bundle variant25
cd variant25
git log --reverse --format=fuller
```

Для запуска из исходников можно перейти в каталог `source` внутри ZIP.
Установите Python 3.10, затем из корня проекта выполните:

```powershell
py -3.10 -m pip install -r requirements.txt
py -3.10 -m unittest discover -s tests -v
.\run.bat --show-config
.\run.bat --direct
.\run.bat --order
.\run.bat
```

На Linux и macOS используйте `python3.10` вместо `py -3.10` и
`sh run.sh` вместо `.\run.bat`. Переменная среды `PYTHON` позволяет
указать путь к интерпретатору. Оба скрипта запускаются из корня проекта.

## 1. YAML

- `package` — `groupId:artifactId:version` или буква A–Z в тестовом режиме.
- `repository` — HTTP(S) URL или путь к YAML относительно конфига.
- `test_mode` — `true` для локального графа, `false` для Maven.
- `ascii_tree` — печатать ли ASCII-дерево в режиме визуализации.
- `max_depth` — глубина от 0 до 250. Корень находится на глубине 0.

`--config` выбирает YAML, по умолчанию `config.yaml`.
`--show-config` печатает пять параметров в формате ключ=значение.
В копии файла по очереди задайте `package: wrong`,
`repository: file:///tmp`, `test_mode: "false"`, `ascii_tree: 1`,
`max_depth: -1`. Каждый запуск с `--show-config` завершится ошибкой
с именем соответствующего поля. Эти пять случаев есть в тестах.

## 2. Прямые зависимости

`--direct` показывает прямые зависимости выбранного пакета.
Используются HTTP и XML из стандартной библиотеки. PyYAML читает YAML.
Анализируются зависимости compile/runtime, исключаются optional.
Поддерживаются фиксированные версии, свойства, родительские POM,
обычный dependencyManagement и импорт BOM. Профили, exclusions,
варианты type/classifier, диапазоны версий, снимки с метаданными и
выбор одной версии при конфликте в графе выходят за рамки модели.
Для сравнения запускается отдельный Maven, см. [сравнение][compare].

## 3. DFS и тестовый репозиторий

```powershell
.\run.bat --config examples/diamond-config.yaml
.\run.bat --config examples/cycle-config.yaml
.\run.bat --config examples/revisit-config.yaml
```

Граф хранит общие вершины один раз. В примере diamond у B и C общий
потомок D. В cycle сохраняется ребро C → A, ветвь дерева помечена
`[cycle]`. В revisit вершина D сначала достигается через B и C на
предельной глубине, затем раскрывается по короткому пути A → D → E.

## 4. Порядок загрузки

```powershell
.\run.bat --config examples/diamond-config.yaml --order
.\run.bat --config examples/revisit-config.yaml --order
.\run.bat --config examples/cycle-config.yaml --order
```

Ожидается E, D, B, C для diamond и E, D, C, B для revisit.
Для цикла программа сообщает об отсутствии топологического порядка.
Сравнение со штатным Maven приведено [здесь][compare].

## 5. Диаграммы трёх пакетов

Без дополнительных ключей CLI создаёт `out/graph.puml`.
Для SVG укажите Java и путь к скачанному [PlantUML JAR][plantuml].
Ключ `--open` открывает SVG в браузере по умолчанию.

```powershell
.\run.bat --plantuml-jar plantuml.jar --open
.\run.bat --config examples/commons-lang3.yaml --output out/lang.puml `
  --plantuml-jar plantuml.jar --open
.\run.bat --config examples/junit.yaml --output out/junit.puml `
  --plantuml-jar plantuml.jar --open
```

Используются commons-text 1.12.0, commons-lang3 3.14.0 и JUnit 4.13.2.
Стрелка идёт от потребителя к зависимости. `[shared]` в ASCII отмечает
вершину, которая уже встречалась. См. [сравнение с Maven DOT][compare].

## Подготовка к публикации

История использует нейтрального автора. Если требуется указать своё
имя, выполните в клоне bundle следующий блок PowerShell, заменив значения:

```powershell
git config user.name "Имя Фамилия"
git config user.email "ваш-email-из-GitHub"
git config commit.gpgsign false
$amend = 'git commit --amend --no-edit --reset-author'
git rebase --root --exec $amend
git log --reverse --format=fuller
```

Создайте пустой репозиторий GitHub без начального README. Подставьте
его адрес и отправьте ветку main самостоятельно:

```powershell
git remote set-url origin https://github.com/LOGIN/REPOSITORY.git
git push -u origin main
```

[compare]: comparison/README.md
[plantuml]: https://plantuml.com/download
