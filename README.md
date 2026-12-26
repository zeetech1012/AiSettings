# AiSettings: как работать с AI от первой задачи до следующей сессии

Открой этот репозиторий в своём AI-клиенте и напиши:

> Прочитай README.md и AGENTS.md. Помоги мне настроить работу с AI на одной моей задаче.
> Задавай по одному вопросу. До моего подтверждения ничего не меняй.

Для начала достаточно чата с доступом к этим двум файлам. Устанавливать плагины, подключать
трекер или переносить заметки в другой редактор не нужно. Если агент не видит репозиторий,
передай ему [общие правила](AGENTS.md) и раздел «Первая задача» ниже.

**Результат:** в новой сессии ты можешь продолжить работу, не пересказывая предыдущий разговор.
В LLM Wiki останется решение с источником, в `HANDOFF.md` следующий шаг, а в результате
проверки будет видно, что на самом деле получилось.

[Первая задача](#первая-задача) · [Что подключить](#что-подключить) · [Установка](#экспорт-и-установка) · [Библиотека](#библиотека-по-выбору)

<!-- onboarding:start -->
## Первая задача

Инструкция для агента. Веди пользователя по одной реальной задаче. Не выдавай всю анкету
сразу. Чтение и предложения не требуют изменения настроек. До записи покажи пути, изменения
и способ проверки, дождись согласия. Не ставь сторонние инструменты автоматически.

1. **Осмотр.** Определи клиент и доступные инструкции. Проверь, нет ли уже правил, базы знаний
   и навыков с тем же назначением. Не читай секреты. Если видишь только чат, работай с тем,
   что предоставил пользователь. Не сообщай об установке, которую не выполнял.
2. **Короткое интервью.** Начни с «Какую задачу ты регулярно объясняешь AI заново?».
   По одному уточни желаемый результат, границы доступа и место для долговременных знаний.
   Пропускай известное. Предлагай ответ на каждый вопрос и жди решения пользователя.
3. **Персональные правила.** Покажи короткий проект инструкции: роль, язык, допустимые действия,
   обязательная проверка. Например: «Помоги редактору проверять факты. Отвечай по-русски.
   Для каждой цифры приводи источник. Не публикуй без моего подтверждения». Общее оставь в
   личных правилах, команды и ограничения конкретной работы в проектных. Не заменяй имеющийся файл.
4. **LLM Wiki.** Согласуй отдельную папку знаний. Начни с одной записи по реальному источнику.
   Пример: в рабочем разделе `release-check` сохрани решение «Срок считаем по рабочим дням»,
   основание, дату, ссылку и отметку о проверке. Добавь ссылку в `index.md` и одну датированную
   строку в `log.md` (ingest). По вопросу «Почему срок такой?» найди ответ от индекса и покажи
   источник (query). Проверь ссылку и нет ли другой формулы для этого же срока (lint).
   Если запись не разрешена, покажи черновик в чате. Личные заметки не публикуй.
5. **Grilling.** Выясни самое дорогое допущение до начала работы. Например, для расчёта срока:
   «Учитываем праздники по календарю заказчика? Предлагаю да, это его срок приёмки».
   Не выдумывай календарь. Согласуй, чем проверим результат и что оставим без изменений.
6. **Harness.** Назови результат, независимую проверку и предел попыток. Для примера со сроком
   пересчитай известный интервал по согласованному календарю. Сравни с эталоном пользователя.
   Не подменяй проверку сообщением агента «готово». При расхождении проверь причину, измени
   подход. После двух неудач покажи расхождение человеку. Не ослабляй критерий.
7. **Передача.** Предложи сохранить один локальный `HANDOFF.md` в корне рабочего проекта вне Git.
   Укажи цель, ветку и HEAD при наличии Git, принятые решения, путь к результату, что проверено,
   что не сработало и первый следующий шаг. Не копируй в него вики или переписку.
8. **Новая сессия.** Дай пользователю фразу: «Прочитай HANDOFF.md, сверь текущее состояние,
   найди основание решения в вики и назови следующий шаг». В новой сессии проверь, удалось
   ли продолжить без пересказа. Если проверки ещё не было, так и скажи.

### Пример harness без внешних сервисов

Для тренировки есть план с одной задачей: записать в `result.txt` одну строку `ready`.
Контроллер сам проверит файл. Сначала покажи пользователю команду из `plan.json`: контроллер
выполняет её в shell. Используй только проверенный план и собственный файл состояния.
Запускай после согласования из корня клона AiSettings либо из каталога установленного
`aisettings-onboarding`. Нужны Python 3 и bash или zsh.

```bash
(
  set -eu
  controller="$PWD/scripts/loop_controller.py"
  plan="$PWD/plan.json"
  if [ -f "$PWD/config/onboarding-plan.json" ]; then
    controller="$PWD/plugins/pm/skills/agent-harness/scripts/loop_controller.py"
    plan="$PWD/config/onboarding-plan.json"
  fi
  work=$(mktemp -d)
  cd "$work"
  echo "Учебные файлы: $work"
  run() { python3 "$controller" "$1" --state state.json "${@:2}"; }
  run init --plan "$plan"
  run next
  printf 'ready\n' > result.txt
  run record --task T1 --phase execute --exit-code 0
  run verify --task T1
  run close
)
```

Проверь поля JSON: `"status": "verified"` и `"verdict": "CLOSED"`. Для отрицательной проверки повтори весь
пример с `draft` вместо `ready`. Ожидается `CLOSE-REFUSED` и код 4 на шаге `close`.
Сам по себе код 0 от `record` или `verify` ещё не означает, что задача выполнена.
Учебный пример не подтверждает результат реальной работы.

## Что подключить

Предлагай только то, что решает задачу пользователя. Сначала объясни пользу, затем покажи
источник, как подключить и как проверить. Если уже есть подходящая версия, не ставь вторую.

Статусы относятся к практике автора или указанной адаптации, а не ко всем возможностям проекта:
**✅ Использую** в работе · **🟡 Изучаю** экспериментально · **📚 Рекомендую изучить** без заявления о личном опыте.

| Когда пригодится | Что выбрать и как проверить |
|---|---|
| ✅ Использую: не объяснять решения заново | [LLM Wiki Карпаты](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) описывает метод. Установка не нужна. 📚 [Практическое руководство на Habr](https://habr.com/ru/articles/1031970/). Проверь, что ответ из вики содержит ссылку на источник. |
| ✅ Использую: передать задачу другой сессии | Для Claude Code см. [Claude Handoff](https://github.com/willseltzer/claude-handoff#install), команды `/handoff:create` и `/handoff:resume`. Альтернатива в AiSettings: `--skills handoff-create handoff-resume`. Адаптация сверяет ветку и хранит один `HANDOFF.md` вне истории Git. Попроси другую сессию назвать следующий шаг. |
| ✅ Использую: уточнить задачу до реализации | [Matt Pocock Skills](https://github.com/mattpocock/skills) предлагает `grilling`, `tdd`, `prototype` и другие процедуры. Выбери нужные по инструкции автора или `--skills grilling` в AiSettings. Наша версия задаёт один вопрос и ждёт; оригинал может объединять вопросы. Попробуй на неоднозначном требовании. |
| ✅ Использую: редактировать текст | [Stop Slop](https://github.com/hardikpandya/stop-slop) или `--skills stop-slop` с русскими правилами. Дай черновик и сравни факты, цифры и тон до и после правки. |
| ✅ Использую: не читать весь проект | [Codegraph](https://github.com/colbymchenry/codegraph): установи по инструкции автора, проиндексируй проект через `codegraph init`. Попроси найти вызовы функции и сверь один из них с исходником. |
| 🟡 Изучаю: сжать длинный контекст | [pxpipe](https://github.com/teamchong/pxpipe) передаёт текст в виде изображений. Начни с **Offline export** на искусственных данных. Сравни расход токенов и точность чисел, путей и JSON. Если нужна посимвольная точность, оставь исходный текст. |
| 📚 Рекомендую изучить: улучшить интерфейс | [Emil Kowalski Skills](https://github.com/emilkowalski/skills) для разбора UI: начни с `ask-emil`. [Astryx](https://github.com/meta/astryx) для компонентов: собери одну форму по Getting Started. [Awesome Design MD](https://github.com/VoltAgent/awesome-design-md) для примеров правил оформления: опиши свои отступы и типографику и проверь на двух экранах. |
| 📚 Рекомендую изучить: защитить код и секреты | [Gitleaks](https://github.com/gitleaks/gitleaks) для поиска секретов до публикации. [Semgrep](https://github.com/semgrep/semgrep) для статических проверок кода. Установи нужный CLI по инструкции автора, проверь версию и локальную проверку на учебном примере. Не передавай секреты в чат. |

<!-- onboarding:end -->

## Экспорт и установка

Чтобы повторять сценарий в других проектах, установи ядро: общие правила и один skill
`aisettings-onboarding` с учебным планом и контроллером. По умолчанию нет серверов MCP,
дополнительных skills, команд или sub-agents. Установщик не запускает клиент и не скачивает плагины.

Пример для Codex из корня клона. Нужны macOS/Linux и Python 3.11+. Для другого клиента замени
`codex` на `claude`, `freehand`, `agy`, `qwen` или `opencode`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
client=codex
out=$(mktemp -d)
.venv/bin/python scripts/aisettings.py export --client "$client" --output "$out"
.venv/bin/python scripts/aisettings.py install --bundle "$out/$client"
```

Последняя команда показывает план без записи. Сверь пути и `conflicts`. Если изменения подходят:

```bash
.venv/bin/python scripts/aisettings.py install --bundle "$out/$client" --apply
```

Для проверки в отдельном каталоге добавь `--home "$(mktemp -d)"` к `install --apply`.
В новой сессии попроси: «Пройди со мной aisettings-onboarding». Если клиент не распознаёт
имя, укажи `aisettings-onboarding/SKILL.md` в его каталоге skills из таблицы ниже.

### Добавить только выбранные навыки

Например, для интервью и передачи контекста без замены личных правил:

```bash
extra=$(mktemp -d)
.venv/bin/python scripts/aisettings.py export --client "$client" --output "$extra" \
  --skills grilling handoff-create handoff-resume
.venv/bin/python scripts/aisettings.py install --bundle "$extra/$client" --components skills
```

После проверки повтори последнюю команду с `--apply`. Нужен свежий каталог вне репозитория
для каждого экспорта. `--skills` добавляет к onboarding только перечисленные процедуры с их ресурсами.
Имена смотри в [каталоге](config/skill-catalog.json). При неизвестном или несовместимом имени
экспорт остановится до записи. Зависимости от других процедур проверяй по описанию и `limitations`.

- `--client all` собирает отдельный пакет для каждого клиента. Состав и контрольные суммы
  находятся в `manifest.json`, файлы в `home/` относительно пользовательского каталога.
- `export --servers context7 playwright` добавляет выбранные серверы. `--mcp-source` задаёт
  свой JSON. MCP ставится только через `install --components mcp` после проверки параметров.
  [Описание серверов и форматов](mcp/README.md).
- `export --full` вместо `--skills` добавляет всю совместимую библиотеку, шаблон MCP и для
  Claude нативные команды и агентов. Для последних нужны `--components agents commands`.
  Это режим совместимости, не рекомендация устанавливать всё.
- При конфликте выбранный набор не меняется, код возврата 2. Установщик не заменяет личные
  файлы, локальные изменения или symlink. При совпадении личного файла с пакетом он не берёт
  его под управление. При нестандартных `CODEX_HOME`, `FREEHAND_HOME` или `XDG_CONFIG_HOME`
  перед применением проверь пути вручную.

### Уже установлена полная версия

Обнови сначала сам установщик. Новые пакеты используют `manifest` версии 2: старый установщик
их отклонит. Новый читает и версию 1. Ядро и выборочные обновления сохраняют файлы вне выбора,
включая установленные ранее навыки и их записи в `~/.local/share/aisettings/<client>.json`.
Не удаляй этот файл состояния: в нём пути, компоненты и хеши, без содержимого файлов.

**Только для полного пакета** установщик может предложить `delete` для устаревших управляемых
файлов выбранных компонентов. Проверь список до `--apply`. Изменённые локально файлы защищены.
Запись атомарна для каждого файла, общей транзакции при сбое диска нет.

## Поддержка клиентов

Пути для каждого клиента: `.venv/bin/python scripts/aisettings.py clients`. Поддержка Freehand проверялась на CLI 0.1.4.

| Клиент | Глобальные rules | Каталог skills | MCP |
|---|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` | `~/.claude/skills` | `~/.claude.json`: `mcpServers`, `type` |
| Codex | `~/.codex/AGENTS.md` | `~/.agents/skills` | `~/.codex/config.toml`: `mcp_servers` |
| Freehand | `~/.freehand/AGENTS.md` | `~/.freehand/skills` | `~/.freehand/config.json`: `mcp_servers` (JSON), `command` или `url` |
| agy | `~/.gemini/GEMINI.md` | `~/.gemini/antigravity-cli/skills` | `~/.gemini/config/mcp_config.json`: `serverUrl` |
| Qwen Code | `~/.qwen/QWEN.md` | `~/.qwen/skills` | `~/.qwen/settings.json`: `httpUrl` |
| OpenCode | `~/.config/opencode/AGENTS.md` | `~/.config/opencode/skills` | `~/.config/opencode/opencode.json`: `mcp`, `local`/`remote` |

Источники форматов: [Claude MCP](https://code.claude.com/docs/en/mcp),
[Codex skills](https://developers.openai.com/codex/skills),
[Codex MCP](https://developers.openai.com/codex/mcp),
[agy CLI skills](https://www.antigravity.google/docs/cli/plugins/),
[agy MCP](https://www.antigravity.google/docs/cli/mcp/),
[Qwen configuration](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/),
[OpenCode skills](https://opencode.ai/docs/skills/),
[OpenCode rules](https://opencode.ai/docs/rules/),
[OpenCode MCP](https://opencode.ai/docs/mcp-servers/).

Пределы поддержки:

- По умолчанию каждый клиент получает один onboarding. При `--full` к нему добавляются
  182 навыка для Claude, 181 для Codex/Qwen/Freehand или 180 для agy/OpenCode. `git-guardrails-claude-code` исключён вне Claude;
  `writing-great-skills` исключён для agy/OpenCode, поскольку там не подтверждено соблюдение
  его запрета на неявный вызов. В Codex этот запрет задан `agents/openai.yaml`, Freehand читает `disable-model-invocation` из `SKILL.md`.
- У [Antigravity rules](https://antigravity.google/docs/rules-workflows) лимит 12 000 символов.
  Если baseline длиннее, `GEMINI.md` содержит инструкцию прочитать полный файл
  `~/.gemini/antigravity-cli/aisettings/AGENTS.md`. Текст не обрезается, но его загрузка
  требует чтения файла агентом; это отмечено как `bootstrap` в manifest.
- Нативные агенты и команды доступны только для Claude при `--full`. Hooks, runtime settings,
  permissions и сторонние plugins на другие клиенты не переводятся. `claude/settings.json`
  остаётся отдельным шаблоном, exporter его не устанавливает.
- Подтверждены структура пакетов и преобразование MCP. Выполнение всех workflows на каждом
  клиенте не проверено: `context: fork`, названия инструментов и делегирование зависят от
  runtime. Пути `~/.claude/skills` в поставляемых ресурсах заменяются на каталог выбранного клиента.
- Некоторые клиенты дополнительно читают skills из `.claude` и `.agents`. Не устанавливай
  одинаковый каталог несколько раз; при уже доступных skills можно выбрать только `rules mcp`.
  Исключение skill из экспорта не запрещает клиенту обнаружить другую установленную копию.

Для Freehand используй `export --client freehand`. Если `~/.freehand/AGENTS.md` уже ссылается
на личный профиль, не заменяй ссылку. Если `config.json` уже есть, перенеси в его
`mcp_servers` только нужные записи из пакета, сохранив модель и остальные настройки.
Проверь обнаружение через `freehand skills` и `freehand mcp list`, а ответ конкретного сервера —
через `freehand mcp tools <имя>`. Новая сессия получит обновлённый каталог.

Новый клиент добавляется записью в `config/clients.json`; новый MCP-формат — отдельной
веткой адаптера в `scripts/settings_bundle.py` и проверкой транспорта в `tests/test_mcp.py`.

## Claude marketplace

Для Claude Code есть другой способ получить дополнительные навыки. Добавь marketplace:

```
/plugin marketplace add zeetech1012/AiSettings
```

Затем выполни только команду для нужного плагина:

```
/plugin install qa@ai-settings
/plugin install pm@ai-settings
/plugin install dev@ai-settings
/plugin install analytics@ai-settings
/plugin install media@ai-settings
```

Для Claude выбери один способ доставки skills: marketplace или прямую установку exporter'ом.
При marketplace-установке rules и MCP можно взять из экспорта отдельно.

## Как это устроено

Канонические исходники общие для всех клиентов:

| Что | Источник | Адаптация |
|---|---|---|
| Командные правила | `AGENTS.md` | Нативный файл инструкций клиента |
| Первый запуск | Раздел «Первая задача» с рекомендациями, `config/onboarding-plan.json` и `loop_controller.py` | `aisettings-onboarding` |
| Дополнительные skills | `plugins/*/skills` | `--skills` или `--full` и нативные пути |
| Состав MCP | `mcp/mcp.json` | JSON/TOML и поля транспорта клиента |
| Сведения о клиенте | `config/clients.json` | Пути, формат, исключения |

Личная роль, секреты и настройки конкретного инстанса остаются на рабочей станции.

## Библиотека по выбору

В библиотеке 182 процедуры. Проверка 26.12.2026: имена и описания сопоставлены с `SKILL.md`
в пяти плагинах. Это проверка состава, не запуск всех процедур. У 23 навыков отключён неявный
вызов, 58 содержат файлы Python, shell или JavaScript. Перед запуском изучи их зависимости.

| Плагин | Skills | Когда смотреть |
|---|---:|---|
| `qa` | 61 | Тестирование, отчётность, документация и правила QA в [test-documentation](plugins/qa/skills/test-documentation/SKILL.md) |
| `pm` | 14 | Управление проектами, трекеры и расширенный [agent-harness](plugins/pm/skills/agent-harness/SKILL.md) |
| `dev` | 56 | Проектирование, ревью, handoff и клиентские настройки |
| `analytics` | 29 | Анализ данных, отчётность, проверка метрик |
| `media` | 22 | HyperFrames, видео, анимация и субтитры |

Имена и источники: [skill-catalog.json](config/skill-catalog.json). `local` обозначает локальную
копию, а не авторство. Лицензии и происхождение см. в [NOTICE](NOTICE). Исходники остаются
в `plugins/`, чтобы работал Claude marketplace. Ограничения выбора из [optional/compatibility.json](optional/compatibility.json)
экспортируются в `limitations`. В том числе:

- `design-an-interface`, `qa`, `request-refactor-plan` и `ubiquitous-language` помечены авторами
  как устаревшие. Имя `qa` здесь означает отдельный skill, не весь плагин. `grill-me` вызывает `grilling`.
- У десяти процедур есть привязки к `.cursor` или `@cursor/sdk`. Название клиента в описании
  не гарантирует, что пути, API или инструменты будут работать в другом клиенте.
- Из 347 разных имён в 18 доменных манифестах `agent-harness` с библиотекой совпадают 17.
  Для первой задачи используй автономный пример выше. Для своего процесса проверь каждый путь,
  команду и критерий успеха. Не запускай непроверенные команды из чужого плана.
- Проектные шаблоны, включая `jira-vault-sync/config/queue.json` и `hw-firmware-release/release.example.json`,
  требуют замены примеров на локальные параметры. Реестры, токены и рабочие данные не публикуй.

В `brag` не поставляются музыкальные файлы без точных условий распространения: выбрать
лицензированный трек через `media-use` или передать свой. Телеметрия `media-use` по умолчанию
отключена; для подключения своего проекта PostHog задать `MEDIA_USE_TELEMETRY_KEY`.

## Три корзины (что здесь, чего здесь нет)

| Корзина | Где живёт |
|---|---|
| 🟢 Общее (правила, skills, состав MCP) | **этот репозиторий** → экспорт для клиента |
| 🟡 Стек-специфичное (проектные `CLAUDE.md`, узкие skills) | в репозитории проекта |
| 🔴 Личное (токены, ключи, пути, личная база знаний) | `settings.local.json` / ENV — **не сюда** |

## Open-source стек (что скачать)

Ссылки на upstream. Секретов здесь нет, их подставляешь локально.

### MCP-серверы (состав — `mcp/`)

| Сервер | Пакет / бинарь | Источник |
|---|---|---|
| `codegraph` | бинарь `codegraph` | https://github.com/colbymchenry/codegraph |
| `context7` | `@upstash/context7-mcp` (npx) | https://github.com/upstash/context7 |
| `playwright` | `@playwright/mcp` (npx) | https://github.com/microsoft/playwright-mcp |
| `learn-go-with-tests` | HTTP (GitBook) | https://github.com/quii/learn-go-with-tests |
| `jira` | `mcp-atlassian` (uvx): Jira DC + Confluence DC по PAT | https://github.com/sooperset/mcp-atlassian |
| `obsidian` | плагин Obsidian «Local REST API with MCP» (v4+, HTTPS :27124, endpoint `/mcp/`) | https://github.com/coddingtonbear/obsidian-local-rest-api |
| `gradle` (опц.) | `gradle-mcp` (uv) | локальный сервер — путь в `mcp/README.md` |
| `allure` (опц.) | `mcp-allure` (uv) | локальный сервер — путь в `mcp/README.md` |
| `idea` / `pycharm` (опц.) | встроенный MCP-сервер JetBrains IDE (HTTP `127.0.0.1`) | https://www.jetbrains.com/help/idea/mcp-server.html |

### Инструменты рабочей станции

| Инструмент | Назначение | Источник |
|---|---|---|
| gitleaks | секреты в git-истории/дереве | https://github.com/gitleaks/gitleaks |
| semgrep (CE) | SAST (Go/Kotlin/Swift) | https://github.com/semgrep/semgrep |
| OWASP ZAP | DAST (baseline / api-scan) | https://github.com/zaproxy/zaproxy |
| garak (NVIDIA) | red-teaming LLM: prompt injection, jailbreak, утечки | https://github.com/NVIDIA/garak |
| Docker Engine | контейнеры | https://github.com/moby/moby |
| Obsidian | личная база знаний | https://obsidian.md (проприетарный, free) |

### Self-hosted инфраструктура

| Сервис | Роль | Источник |
|---|---|---|
| Allure | отчёты | https://github.com/allure-framework/allure2 · docker: https://github.com/fescobar/allure-docker-service |

### Skills — открытый стандарт

- **Этот репозиторий** = каталоги `qa`, `pm`, `dev`, `analytics`, `media`; доставка через exporter или Claude marketplace.
- Открытый стандарт **Agent Skills** — папка-скилл с `SKILL.md`; свой skill добавляется папкой в `plugins/<плагин>/skills/` через pull request.
- Сторонние Claude-плагины (handoff, understand-anything и т.п.) — через `/plugin marketplace add <repo-url>`.

Дополнительные источники библиотеки: [skill-system-analyst](https://github.com/zjfls/zhoujie-claude-skills),
[data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills), [NaCl](https://github.com/ITSalt/NaCl).

### Оригиналы и командные адаптации

Неизменённый внешний skill подключаем из одного источника на клиент: либо нативный
плагин, либо выбранный skill из upstream, но не оба. В `plugins/*/skills` уже есть
копии, в том числе адаптированные под командные правила. Они не обновляются вслед
за upstream автоматически. Перед заменой сравни содержимое и ресурсы: например,
у `handoff-resume` нужно сохранить правило одного локального `HANDOFF.md`.
У Matt Pocock тоже есть `handoff`: оригинал сохраняет передачу во временном каталоге ОС,
[наша версия](plugins/dev/skills/handoff/SKILL.md) использует корень проекта. Не ставь обе.
Для `wayfinder` мы перенесли карты решений из трекера в рабочий слой вики. В трекер
попадает только работа, которую пользователь решил выполнить.

**Ponytail для Freehand, Codex и Claude Code (по желанию).** Оригинал —
[DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail). AiSettings хранит
ссылку на upstream и проверенный commit (submodule), а не копию prompt. В обычный экспорт
Ponytail не входит. Чтобы подключить только один skill, из корня постоянного клона выполни:

```bash
git submodule update --init -- upstream/ponytail
for skill_home in "${FREEHAND_HOME:-$HOME/.freehand}/skills" "$HOME/.agents/skills" "$HOME/.claude/skills"; do
  mkdir -p "$skill_home"
  if [ ! -e "$skill_home/ponytail" ] && [ ! -L "$skill_home/ponytail" ]; then
    ln -s "$PWD/optional/ponytail" "$skill_home/ponytail"
  fi
done
```

Существующий skill не заменяется. Если полный плагин уже включён в Claude Code, выполни
`claude plugin disable ponytail@ponytail --scope user`; в Codex выставь `enabled = false`
в существующей секции `[plugins."ponytail@ponytail"]` в `~/.codex/config.toml`.
В новой сессии используй `/ponytail` в Freehand или Claude Code, `$ponytail` в Codex.
Адаптер читает оригинал локально: `disable-model-invocation: true` запрещает неявный вызов
в Freehand и Claude Code, `agents/openai.yaml` задаёт `allow_implicit_invocation: false`
для Codex. Остальные skills и hooks плагина не подключаются. Не перемещай клон, пока
на него ссылаются клиенты.

Dependabot настроен еженедельно предлагать обновление указателя submodule через PR.
Сравни изменения в `skills/ponytail/SKILL.md` и `LICENSE` до слияния: коммит
upstream может измениться, даже если сам skill не менялся. После получения обновлений
AiSettings повтори `git submodule update --init -- upstream/ponytail`, чтобы локальный
skill соответствовал проверенному коммиту. Эта проверка не отслеживает старые копии
Matt Pocock или handoff в `plugins/`.

## Обновления

- Обнови клон, создай новый каталог экспорта, повтори предпросмотр и `install --apply` с прежними
  `--components`. Правь `AGENTS.md` и skills в репозитории: сгенерированные файлы следующий экспорт пересоздаст.
- Для Claude marketplace сохраняется штатное обновление плагинов; rules и MCP обновляются отдельно.
- Для нового дополнительного skill нужна папка в `plugins/<каталог>/skills/` и запись в каталоге. В ядро он не попадёт.

## Проверка изменений

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q --alluredir=allure-results
```

Это component-тесты инструмента настройки: эквивалентные разбиения по транспортам/клиентам,
негативные входные данные и переходы состояний установки. Проверяются TOML/JSON round trip,
повторяемость, preview, обновление, конфликты, целостность bundle и границы записи.
GitHub Actions запускает набор и сохраняет Allure results. Живые MCP endpoints и LLM не вызываются.

## Лицензия

MIT — см. [LICENSE](LICENSE). Сторонние skills сохраняют свои лицензии (в том числе MIT и Apache-2.0); происхождение —
в [NOTICE](NOTICE), лицензии — в каталогах skills.
