# Backend Engineering Lab

Личная инженерная лаборатория backend-разработчика (Python, C#): эксперименты, benchmark, pet-проекты,
разбор внутренних механизмов технологий и подготовка технических статей.

Принципы: **воспроизводимость** (любой результат можно повторить по README), **честные данные** (только реальные измерения),
**минимальная сложность** (эксперимент проверяет одну гипотезу и не притворяется production-кодом).

## Структура

| Каталог | Назначение |
| --- | --- |
| [`python/`](python/) | Проекты на Python: `python/<topic>/<project>/` |
| [`csharp/`](csharp/) | Проекты на C# / .NET: `csharp/<topic>/<project>/` |
| [`cross-language/`](cross-language/) | Один сценарий, реализованный на Python и C#, для сравнения |
| [`architecture/`](architecture/) | Архитектурные исследования, ADR, упражнения по проектированию |
| [`infrastructure/`](infrastructure/) | Переиспользуемые стенды: PostgreSQL, брокеры, observability |
| [`research/`](research/) | [Идеи](research/ideas.md), [вопросы](research/questions.md), [база знаний](research/knowledge-base.md) |
| [`articles/`](articles/) | Черновики и опубликованные статьи |
| [`templates/`](templates/) | Шаблоны README для проектов и статей |
| [`docs/`](docs/) | [Roadmap](docs/roadmap.md), [журнал обучения](docs/learning-log.md), [карта технологий](docs/technology-map.md), [процесс эксперимента](docs/experiment-workflow.md) |

Topic — тематический раздел: `async`, `messaging`, `databases`, `distributed-systems`, `observability`, `performance`,
`internals`, `web`, `testing`, `security`. Тип проекта (experiment / benchmark / pet-project) указан в его README.
Полные соглашения — в [`.claude/rules/repository.md`](.claude/rules/repository.md).

## Каталог проектов

| Проект | Тип | Статус | Стек | Кратко |
| --- | --- | --- | --- | --- |
| [lost-update-read-committed](python/databases/lost-update-read-committed/) | experiment | planned | Python, psycopg, PostgreSQL | Lost update на `READ COMMITTED` и 4 способа защиты |

Статусы: `planned` → `in-progress` → `done`, а также `paused` и `abandoned`.

## Как создать новый эксперимент

С Claude Code (рекомендуется):

```text
/create-experiment как размер пула соединений влияет на p99 latency asyncpg
```

Claude проверит дубли, поможет сформулировать гипотезу и методику, согласует план и только после этого создаст каталог и README.

Вручную:

1. Выбрать путь `<area>/<topic>/<project-slug>/` (kebab-case).
2. Скопировать нужный шаблон в `README.md` проекта и заполнить метаданные.
3. Добавить строку в каталог проектов выше.

## Шаблоны

| Шаблон | Когда использовать |
| --- | --- |
| [`templates/experiment.md`](templates/experiment.md) | Проверка гипотезы или изучение механизма: 12 разделов от Goal до References |
| [`templates/benchmark.md`](templates/benchmark.md) | Сравнение производительности решений |
| [`templates/pet-project.md`](templates/pet-project.md) | Небольшая работающая система |
| [`templates/article.md`](templates/article.md) | Статья или пост по результатам исследования |

## Работа с Claude Code

Конфигурация лежит в репозитории и действует только для этого проекта:

| Компонент | Назначение |
| --- | --- |
| [`CLAUDE.md`](CLAUDE.md) | Роли Claude, принципы, процесс эксперимента, правила Git |
| [`.claude/rules/`](.claude/rules/) | Контекстные правила: Python, C#, эксперименты, документация, benchmark, структура репозитория. Подгружаются по путям файлов |
| [`.claude/skills/`](.claude/skills/) | Сценарии, запускаемые через `/имя` |
| [`.claude/agents/`](.claude/agents/) | `repository-auditor` (read-only аудит) и `researcher` (сбор теории из первоисточников) |
| [`.claude/settings.json`](.claude/settings.json) | Безопасные разрешения: read-only git разрешён, commit/push/удаление — с подтверждением, чтение `.env` запрещено |

Skills:

| Команда | Что делает |
| --- | --- |
| `/create-experiment <вопрос>` | Вопрос → теория → гипотеза → методика → согласование → каркас |
| `/create-pet-project <идея>` | Требования, MVP, архитектура → согласование → запускаемый каркас |
| `/create-benchmark <что сравниваем>` | Методика и harness для измерений без выдуманных цифр |
| `/analyze-experiment <путь>` | Статистика, проверка гипотезы, выводы, обновление базы знаний |
| `/prepare-article <путь> [habr\|telegram]` | Черновик статьи или поста с фактчекингом |
| `/repository-audit` | Отчёт о состоянии репозитория: Critical / Warning / Suggestion |
| `/suggest-research-ideas [направление]` | 3–5 обоснованных идей для следующих исследований |

Личные настройки (`.claude/settings.local.json`, `CLAUDE.local.md`) в Git не попадают.
