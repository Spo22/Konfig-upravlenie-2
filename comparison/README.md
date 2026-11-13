# Сравнение со штатным Maven

Из корня проекта выполните в PowerShell:

```powershell
$tree = 'org.apache.maven.plugins:maven-dependency-plugin:3.8.1:tree'
$resolve = 'org.apache.maven.plugins:maven-dependency-plugin:3.8.1:resolve'
.\run.bat --order
mvn -B -f comparison/pom.xml $tree "-Dscope=runtime"
mvn -B -f comparison/pom.xml $resolve "-DincludeScope=runtime"
mvn -B -f comparison/pom.xml $tree "-Dscope=runtime" "-DoutputType=dot"
mvn -B -f comparison/pom.xml $tree "-Dscope=runtime" "-DoutputType=dot" `
  "-Ddemo.artifact=commons-lang3" "-Ddemo.version=3.14.0"
mvn -B -f comparison/pom.xml $tree "-Dscope=runtime" "-DoutputType=dot" `
  "-Ddemo.group=junit" "-Ddemo.artifact=junit" "-Ddemo.version=4.13.2"
```

## Наблюдения на Maven 3.9.9

Для commons-text 1.12.0 программа напечатала единственную строку
`org.apache.commons:commons-lang3:3.14.0`. В Maven tree порядок обхода
сверху вниз был comparison → commons-text → commons-lang3. В resolve
сначала показан commons-text, затем commons-lang3. При сравнении
транзитивной части без исследуемого пакета получаем одну и ту же строку.

Порядок CLI — топологический, потомки перечисляются до потребителя.
Дерево Maven выводит потребителя до потомков. Список resolve содержит
также прямую зависимость проекта сравнения. При выполнении resolve после
tree в журнале появилась загрузка JAR commons-lang3. Для наблюдения
загрузок в чистом кеше добавьте `-Dmaven.repo.local=<новый путь>`.
Maven загружает POM, плагины и JAR и может делать это параллельно.

Во всех трёх проверенных случаях, после удаления вершины comparison и
полей type/scope из координат Maven, рёбра совпали:

| Пакет | Рёбра |
| --- | --- |
| commons-text 1.12.0 | commons-text → commons-lang3 3.14.0 |
| commons-lang3 3.14.0 | нет рёбер |
| junit 4.13.2 | junit → hamcrest-core 1.3 |

Maven добавляет корень проекта сравнения и показывает тип и область
зависимости. В более сложных графах Maven может выбрать одну версию
артефакта по правилу ближайшего объявления. CLI сохраняет отдельные
вершины для разных версий и ограничивает обход по `max_depth`.

Источники: [механизм зависимостей Maven][mechanism], [вывод DOT][dot].

[mechanism]:
  https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html
[dot]:
  https://maven.apache.org/plugins/maven-dependency-plugin/examples/tree-mojo.html
