# AiSettings — общие настройки AI-клиентов

Общие правила, skills (QA, PM, разработка, аналитика, медиа) и состав MCP для **Claude Code, Codex, Freehand,
Antigravity CLI (`agy`), Qwen Code и OpenCode**. Правила лежат одним файлом, `AGENTS.md`.
Exporter собирает из общих исходников нативные конфиги клиентов, установщик показывает изменения
и не перезаписывает личные файлы. Claude marketplace доставляет те же skills и sub-agents отдельно.

> Личный проект автора. Внутренние адреса заменены плейсхолдерами (`example.com`):
> Git-хостинг, Jira DC и Confluence DC каждый подставляет у себя.

## Экспорт и установка

Нужны Python 3.11+ и macOS/Linux. Команды выполняются из клона репозитория:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
aisettings_out="$(mktemp -d)"
.venv/bin/python scripts/aisettings.py export --client all \
  --output "$aisettings_out" --servers context7 playwright
```

Exporter создаёт каталоги `claude/`, `codex/`, `freehand/`, `agy/`, `qwen/`, `opencode/`: в каждом `home/`
с файлами относительно домашнего каталога и `manifest.json` с контрольными суммами,
составом и ограничениями. Повторный экспорт даёт тот же результат и не затирает непустой каталог.
Пакеты создаются вне репозитория. Для одного клиента укажи, например, `--client qwen`.

Предпросмотр и установка правил и skills для Codex:

```bash
.venv/bin/python scripts/aisettings.py install --bundle "$aisettings_out/codex"
.venv/bin/python scripts/aisettings.py install --bundle "$aisettings_out/codex" --apply
```

`install` без `--apply` ничего не записывает. Для другого клиента замени имя каталога.
Флаг `--home /tmp/aisettings-test-home` ставит пакет в отдельный каталог для проверки.
Используются стандартные пользовательские пути; нестандартные `CODEX_HOME`, `FREEHAND_HOME` и
`XDG_CONFIG_HOME` требуют ручной адаптации расположения файлов.

MCP ставится отдельным компонентом, после проверки состава:

```bash
.venv/bin/python scripts/aisettings.py install --bundle "$aisettings_out/codex" --components mcp
.venv/bin/python scripts/aisettings.py install --bundle "$aisettings_out/codex" --components mcp --apply
```

Для Claude доступны также `--components agents commands`. По умолчанию они не устанавливаются.
Установщик не запускает клиенты или MCP-серверы и не устанавливает их зависимости.

При конфликте **весь выбранный набор остаётся без изменений**, exit code — `2`.
Существующий личный `config.toml`, `settings.json` или файл правил нужно объединить
с экспортом вручную; автоматического merge произвольных конфигов здесь нет. Чтобы поставить
только skills, используй `--components skills`. Файлы с локальными изменениями защищены
и при обновлении. Файл, который совпал с пакетом, но поставлен не установщиком, управляемым не становится.

Состояние установки хранится в `~/.local/share/aisettings/<client>.json` и содержит
пути, компоненты и хеши, без содержимого файлов. Повторная установка того же пакета ничего не меняет.
Новая версия обновляет неизменённые управляемые файлы и удаляет только устаревшие файлы
выбранных компонентов, если они не редактировались локально. Не удаляй файл состояния
между обновлениями. Запись атомарна для отдельного файла; общей транзакции на случай сбоя диска нет.

## Поддержка клиентов

Пути и форматы сверены 2026-09-07; Freehand — на CLI 0.1.4. Машинный перечень: `python3 scripts/aisettings.py clients`.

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

- Claude получает 182 skills, Codex/Qwen/Freehand — 181, agy/OpenCode — 180. Состав пересчитывается при
  экспорте и записывается в manifest. `git-guardrails-claude-code` исключён вне Claude;
  `writing-great-skills` исключён для agy/OpenCode, поскольку там не подтверждено соблюдение
  его запрета на неявный вызов. В Codex этот запрет задан `agents/openai.yaml`, Freehand читает `disable-model-invocation` из `SKILL.md`.
- У [Antigravity rules](https://antigravity.google/docs/rules-workflows) лимит 12 000 символов.
  Если baseline длиннее, `GEMINI.md` содержит инструкцию прочитать полный файл
  `~/.gemini/antigravity-cli/aisettings/AGENTS.md`. Текст не обрезается, но его загрузка
  требует чтения файла агентом; это отмечено как `bootstrap` в manifest.
- Native sub-agents и команды экспортируются только для Claude. Hooks, runtime settings,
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

В Claude Code:

```
/plugin marketplace add zeetech1012/AiSettings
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
| Skills и ресурсы | `plugins/*/skills` | Поддерживаемое подмножество и нативные пути |
| Состав MCP | `mcp/mcp.json` | JSON/TOML и поля транспорта клиента |
| Сведения о клиенте | `config/clients.json` | Пути, формат, исключения |

Личная роль, секреты и настройки конкретного инстанса остаются на рабочей станции.

## Что внутри

```
AGENTS.md                        ← единственный файл правил; роль каждый добавляет у себя
config/clients.json              ← нативные пути и ограничения клиентов
scripts/aisettings.py            ← export / install / clients
scripts/settings_bundle.py       ← преобразование rules, skills и MCP
tests/                          ← проверки переносимости и сохранности личных файлов
claude/settings.json             ← шаблон: effortLevel, allowlist, hooks-гардрейлы, marketplaces, плагины
.claude-plugin/marketplace.json  ← этот репозиторий = Claude-marketplace `ai-settings`
plugins/qa/                      ← плагин: skills + sub-agents
  skills/    Процедуры с состоянием: doc-sync (confluence, реестр страниц)
             service-issue (jira · xray, модель типов и ловушки инстанса)
             Контекст и диагностика: service-doc · occams-razor · code-to-wiki-docs
             kaspresso-single-test-diagnostician · obsidian-vault
             Тестовая документация и тест-менеджмент: test-documentation · zephyr
             Требования и анализ: skill-system-analyst · stakeholder-requirements-gathering ·
             data-quality-audit · grilling
             Utils: git-guardrails-claude-code · write-a-skill · writing-great-skills · stop-slop
  agents/    project-researcher · go-service-explorer · frontend-contract-miner ·
             swagger-to-pydantic · repo-security-auditor · link-integrity-validator · scrum-master
plugins/pm/                      ← плагин: PM-линия (добавлена 2026-08-21, обезличена 2026-08-31)
  skills/    Atlassian: jira-expert · confluence-expert · atlassian-admin · atlassian-templates
             Delivery: pm-skills (router) · scrum-master · senior-pm · agent-harness
             Comms: team-communications · meeting-analyzer
  commands/  /cs:pm · /cs:pm-loop · /cs:grill-pm · /cs:harness
  agents/    cs-pm-orchestrator · harness-runner
plugins/dev/                     ← инженерные workflows, handoff, настройка клиентов, тексты
plugins/analytics/               ← EDA, метрики, когорты, A/B, отчёты
plugins/media/                   ← HyperFrames: видео, анимация, аудио
mcp/                             ← шаблон состава MCP (mcp.json) + что подставить лично (README.md)
```

Срез самостоятельных skills от **2026-11-30**:

| Плагин | Версия | Skills | Состав |
|---|---|---|---|
| `qa` | 0.16.1 | 61 | тестирование, контракты, Allure, Xray и Zephyr, документация, DevTools и codegraph |
| `pm` | 0.2.0 | 14 | Atlassian, delivery, коммуникации и cs-оркестрация |
| `dev` | 0.1.1 | 56 | инженерные workflows, handoff, настройки клиентов и тексты |
| `analytics` | 0.1.0 | 29 | EDA, метрики, сегментация, отчёты и проверка анализа |
| `media` | 0.1.1 | 22 | HyperFrames: видео, анимация, аудио и медиа |

Имена и происхождение — в `config/skill-catalog.json`. Архивные процедуры Huly/Docmost,
plugin-кэши, локальные реестры страниц, данные Jira и резервные копии в поставку не входят.
`jira-vault-sync/config/queue.json` и `hw-firmware-release/release.example.json` — примеры,
их параметры нужно заменить перед применением.

Skills, привязанные к runtime (`canvas`, `sdk`, `create-hook`, `statusline` и настройки клиента),
сохранены как установлены; их экспорт не подтверждает наличие нужных API в каждом клиенте.
В частности, пути `.cursor` и пакет `@cursor/sdk` требуют соответствующего runtime.
Внешние CLI, MCP, providers и зависимости скриптов устанавливаются отдельно.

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
| Meetily | локальный AI-протокол встреч (Whisper.cpp + суммаризация, данные не уходят в облако) | https://github.com/Zackriya-Solutions/meetily |

### Self-hosted инфраструктура

| Сервис | Роль | Источник |
|---|---|---|
| Allure | отчёты | https://github.com/allure-framework/allure2 · docker: https://github.com/fescobar/allure-docker-service |

### Skills — открытый стандарт

- **Этот репозиторий** = каталоги `qa`, `pm`, `dev`, `analytics`, `media`; доставка через exporter или Claude marketplace.
- Открытый стандарт **Agent Skills** — папка-скилл с `SKILL.md`; свой skill добавляется папкой в `plugins/<плагин>/skills/` через pull request.
- Сторонние Claude-плагины (handoff, understand-anything и т.п.) — через `/plugin marketplace add <repo-url>`.

Проверенные сторонние наборы:

| Набор | Что это | Источник |
|---|---|---|
| mattpocock/skills | каталог инженерных workflow-skills (`tdd`, `grill-me`, `prototype`, `to-issues`, `writing-*`…) | https://github.com/mattpocock/skills |
| stop-slop | вычищает из прозы AI-клише — для доков, статей, баг-репортов | https://github.com/hardikpandya/stop-slop |
| Anthropic-Cybersecurity-Skills | security-skills с привязкой к MITRE ATT&CK / NIST; Apache-2.0 | https://github.com/mukul975/Anthropic-Cybersecurity-Skills |
| claude-handoff | `/handoff:create` · `/handoff:resume` — передача контекста между сессиями через `HANDOFF.md` | https://github.com/willseltzer/claude-handoff |
| zhoujie-claude-skills | `skill-system-analyst`: анализ системы «сначала карта, потом главы», доказательства файл:строка | https://github.com/zjfls/zhoujie-claude-skills |
| data-analytics-skills | требования и качество данных в `qa`, остальные 29 skills в `analytics` | https://github.com/nimrodfisher/data-analytics-skills |
| NaCl | методология BA → SA → разработка на графе Neo4j; skills связаны и по одному не работают, взяты две идеи | https://github.com/ITSalt/NaCl |

Паттерн **LLM-Wiki** (двухдеревная база знаний: ingest/query/lint поверх markdown вместо RAG) —
первоисточник: gist Карпаты https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f

### Оригиналы и командные адаптации

Неизменённый внешний skill подключаем из одного источника на клиент: либо нативный
плагин, либо выбранный skill из upstream, но не оба. В `plugins/*/skills` уже есть
копии, в том числе адаптированные под командные правила. Они не обновляются вслед
за upstream автоматически. Перед заменой сравни содержимое и ресурсы: например,
у `handoff-resume` нужно сохранить правило одного локального `HANDOFF.md`.
LLM-Wiki — ссылка на метод и правила работы, не устанавливаемый пакет.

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
- Новый skill = папка в `plugins/<каталог>/skills/`; exporter обнаружит её сам.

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
