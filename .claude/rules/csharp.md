---
paths:
  - "**/*.cs"
  - "**/*.csproj"
  - "**/*.sln"
  - "**/*.slnx"
  - "**/global.json"
  - "**/Directory.Build.props"
---

# C# / .NET

## Окружение

- Каждый проект самодостаточен: свой `.sln`/`.slnx` и `global.json` с зафиксированной версией SDK.
  Общий `Directory.Build.props` на уровне репозитория не создаём, чтобы проекты оставались независимыми.
- По умолчанию используй актуальный LTS-релиз .NET. Перед созданием проекта проверь `dotnet --list-sdks`,
  а если нужной версии нет, сообщи пользователю и не подменяй версию молча.
- В `.csproj`: `<Nullable>enable</Nullable>`, `<ImplicitUsings>enable</ImplicitUsings>`. Для pet-проектов дополнительно `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`.
- Пакеты NuGet — с явными версиями. Central Package Management подключай только в многопроектных решениях.

## Код

- Современный C#: file-scoped namespaces, records для DTO, `async`/`await` без `.Result` и `.Wait()`.
  Если блокирующий вызов является предметом эксперимента, отметь это явно.
- Не добавляй DI-контейнер, MediatR, репозитории и слои в маленький эксперимент. Начинай с top-level statements и минимального `Program.cs`.
- Передавай `CancellationToken` во всех async API, которые работают с I/O.
- Форматирование: `dotnet format`. Не меняй стиль массово вне текущей задачи.

## Тесты

- `xUnit` (или используемый в проекте фреймворк), `dotnet test`. Для интеграционных тестов с БД и брокерами — Testcontainers или docker-compose проекта.

## Измерения и внутренние механизмы

- Микро-benchmark только через `BenchmarkDotNet` в конфигурации **Release**, без подключённого отладчика. `[MemoryDiagnoser]` по умолчанию.
- Диагностика: `dotnet-counters`, `dotnet-trace`, `dotnet-dump`, просмотр IL и JIT asm (ILSpy, `DOTNET_JitDisasm`, BenchmarkDotNet `DisassemblyDiagnoser`).
- Сырые `BenchmarkDotNet.Artifacts/` не коммитятся. Отчёты (`*-report-github.md`, CSV) копируются в `results/` проекта.
- Методика измерений — `.claude/rules/benchmarks.md`.
