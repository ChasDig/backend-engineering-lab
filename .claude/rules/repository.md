# Структура и сопровождение репозитория

## Карта каталогов

| Каталог | Что хранится |
| --- | --- |
| `python/<topic>/<slug>/` | Проекты на Python |
| `csharp/<topic>/<slug>/` | Проекты на C# / .NET |
| `cross-language/<topic>/<slug>/` | Один сценарий на Python и C#: подкаталоги `python/`, `csharp/`, общий `README.md` |
| `architecture/<slug>/` | Архитектурные исследования и упражнения по проектированию, ADR, диаграммы |
| `infrastructure/<slug>/` | Переиспользуемые стенды: docker-compose для PostgreSQL, Kafka, RabbitMQ, observability |
| `research/` | `ideas.md`, `questions.md`, `knowledge-base.md`, то есть знания без кода |
| `articles/drafts/`, `articles/published/` | Статьи и посты |
| `templates/` | Шаблоны README для проектов и статей |
| `docs/` | `roadmap.md`, `learning-log.md`, `technology-map.md`, `experiment-workflow.md` |
| `docs/me/` | Личные заметки пользователя. Claude читает их, но редактирует только по просьбе |

Тип проекта (experiment / benchmark / pet-project) указывается в метаданных README, а не определяется местом хранения.
Поэтому подкаталогов `experiments/` внутри языковых каталогов нет.

## Именование

- Каталоги и файлы документации: `kebab-case`, латиница, без дат и номеров: `python/async/event-loop-latency/`.
- `<topic>` выбирай из списка: `async`, `messaging`, `databases`, `distributed-systems`, `observability`, `performance`,
  `internals`, `web`, `testing`, `security`. Новый topic добавляй только по согласованию и затем обнови этот список.
- Topic-каталог создаётся вместе с первым проектом. Пустые каталоги «на будущее» не создавай.
- Черновик статьи: `articles/drafts/<slug>.md`. Опубликованная статья: `articles/published/YYYY-MM-<slug>.md`.

## Метаданные проекта

Вторая строка каждого `README.md` проекта (сразу после заголовка) содержит блок:

```markdown
> **Тип:** experiment | **Статус:** in-progress | **Начат:** 2026-12-09 | **Обновлён:** 2026-12-09
> **Стек:** Python 3.14, asyncio
```

Статусы: `planned` → `in-progress` → `done`, а также `paused` и `abandoned`.
Для `paused` и `abandoned` в README указывается причина. Проект в статусе `done` обязан иметь заполненные Results и Conclusions.

## Матрица обновления навигации

| Событие | Что обновить |
| --- | --- |
| Создан проект | Каталог проектов в корневом `README.md`, статус идеи в `research/ideas.md`, при новой технологии — `docs/technology-map.md` |
| Изменился статус проекта | Метаданные проекта и строку в корневом `README.md` |
| Эксперимент завершён | `research/knowledge-base.md` (краткий вывод со ссылкой), `docs/learning-log.md`, при необходимости `docs/technology-map.md` |
| Возник открытый вопрос | `research/questions.md` |
| Статья опубликована | Перенос из `drafts/` в `published/`, ссылка на публикацию, ссылка из README проекта |

## Значимые изменения (только после согласования)

Перемещение и переименование проектов, новый topic или верхнеуровневый каталог, удаление файлов,
изменение шаблонов и правил в `.claude/`. Перед перемещением ищи входящие ссылки (`grep -rn "<old-path>"`) и обновляй их.

## Признаки беспорядка

Проект без README или без статуса. `done` без результатов. Код вне структуры `<area>/<topic>/<slug>`.
Дублирующиеся выводы в нескольких документах (источник истины — README проекта, остальные документы ссылаются на него).
Артефакты сборки, логи, дампы и `.env` в Git. Битые относительные ссылки.
