import json
import subprocess
import sys
from pathlib import Path

import allure
import pytest
import yaml

from aisettings import export, install
from settings_bundle import CLIENTS, ROOT, render_bundle


def skill_names(files):
    return {Path(path).parent.name for path in files if path.endswith("/SKILL.md")}


@allure.epic("AiSettings")
@allure.feature("Minimal setup")
@allure.severity(allure.severity_level.CRITICAL)
class TestCore:
    @allure.story("First run")
    @allure.title("{client}: только правила и автономный onboarding без MCP и плагинов")
    @pytest.mark.parametrize("client", CLIENTS)
    def test_default_export(self, client):
        with allure.step("Определить путь инструкций клиента"):
            profile = CLIENTS[client]
            onboarding = profile["skills"] + "/aisettings-onboarding/"
        with allure.step("Собрать пакет без дополнительных инструментов"):
            files, manifest = render_bundle(client, {})
            allure.attach(json.dumps(manifest["capabilities"]), "Состав", allure.attachment_type.JSON)
        with allure.step("Проверить минимальную поставку и встроенный сценарий"):
            assert set(files) == {profile["rules"], onboarding + "SKILL.md",
                                  onboarding + "scripts/loop_controller.py", onboarding + "plan.json"}
            assert manifest["version"] == 2
            assert manifest["capabilities"] == {"rules": "inline", "skills": 1, "mcp": 0,
                                                 "agents": 0, "commands": 0}
            text = files[onboarding + "SKILL.md"][0].decode()
            assert yaml.safe_load(text.split("---", 2)[1])["name"] == "aisettings-onboarding"
            assert "HANDOFF.md" in text and "LLM Wiki" in text

    @allure.story("Selective updates")
    @allure.title("Выборочный экспорт сохраняет чужие файлы, старые навыки и состояние управления")
    def test_update_keeps_previous_installation(self, tmp_path, servers):
        with allure.step("Установить прежний пакет с MCP и дополнительным навыком"):
            home = tmp_path / "home"
            export(tmp_path / "old", ["codex"], servers, skills=["grilling", "handoff-create"])
            old = tmp_path / "old/codex"
            manifest_path = old / "manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["version"] = 1
            manifest.pop("full")
            manifest["files"] = {p: m for p, m in manifest["files"].items()
                                 if "/aisettings-onboarding/" not in p}
            manifest_path.write_text(json.dumps(manifest))
            assert install(old, home, ["rules", "skills", "mcp"], True)["applied"]
            state = home / ".local/share/aisettings/codex.json"
            previous = json.loads(state.read_text())
            personal = home / ".agents/skills/grilling/SKILL.md"
            personal.write_text("My local adaptation")
            expected = {p: (home / p).read_bytes() for p in previous}
        with allure.step("Установить ядро, затем добавить только stop-slop"):
            for i, selection in enumerate(([], ["stop-slop"])):
                stage = tmp_path / str(i)
                export(stage, ["codex"], {}, skills=selection)
                report = install(stage / "codex", home, ["rules", "skills", "mcp"], True)
                allure.attach(json.dumps(report), "План изменений", allure.attachment_type.JSON)
                assert report["applied"]
                assert not any(row["action"] == "delete" for row in report["actions"])
        with allure.step("Убедиться, что прежние файлы и запись об установке сохранены"):
            assert {p: (home / p).read_bytes() for p in previous} == expected
            current = json.loads(state.read_text())
            assert {p: current[p] for p in previous} == previous
            assert (home / ".agents/skills/stop-slop/SKILL.md").is_file()

    @allure.story("Explicit selection")
    @allure.title("Пользователь выбирает только нужные процедуры, неподдерживаемые имена отклоняются")
    def test_selection(self):
        with allure.step("Выбрать передачу контекста и интервью"):
            selected = ["handoff-create", "handoff-resume", "grilling"]
        with allure.step("Подготовить комплект для Claude Code"):
            files, manifest = render_bundle("claude", {}, skills=selected)
        with allure.step("Сверить список и проверить отказ для неизвестного и несовместимого навыка"):
            assert skill_names(files) == {"aisettings-onboarding", *selected}
            assert manifest["capabilities"]["agents"] == manifest["capabilities"]["commands"] == 0
            for name in ("not-a-skill", "git-guardrails-claude-code"):
                with pytest.raises(ValueError, match=name):
                    render_bundle("codex", {}, skills=[name])

    @allure.story("First run")
    @allure.title("CLI без параметров выбора не подключает серверы, навыки из библиотеки или агентов")
    def test_minimal_cli(self, tmp_path):
        with allure.step("Подготовить вызов для клиента с поддержкой нативных агентов"):
            command = [sys.executable, ROOT / "scripts/aisettings.py", "export",
                       "--client", "claude", "--output", tmp_path]
        with allure.step("Экспортировать настройки с параметрами по умолчанию"):
            proc = subprocess.run(command, capture_output=True, text=True, timeout=10, check=True)
            allure.attach(proc.stdout, "Экспорт", allure.attachment_type.JSON)
        with allure.step("Сверить состав и проверить отсутствие конфигурации MCP"):
            counts = json.loads(proc.stdout)["claude"]["capabilities"]
            assert counts == {"rules": "inline", "skills": 1, "agents": 0, "commands": 0, "mcp": 0}
            assert not (tmp_path / "claude/home/.claude.json").exists()

    @allure.story("Explicit selection")
    @allure.title("Дополнительные процедуры имеют уникальные имена и актуальные предупреждения")
    def test_optional_catalog(self):
        with allure.step("Собрать список навыков, каталог и группы ограничений"):
            entries = json.loads((ROOT / "config/skill-catalog.json").read_text())["skills"]
            groups = json.loads((ROOT / "optional/compatibility.json").read_text())
            sources = list((ROOT / "plugins").glob("*/skills/*/SKILL.md"))
        with allure.step("Собрать вариант для клиента с зависимостью от конкретной среды"):
            _, manifest = render_bundle("codex", {}, skills=["canvas"])
            allure.attach(json.dumps(manifest["limitations"]), "Ограничения", allure.attachment_type.JSON)
        with allure.step("Проверить соответствие имён и адресность предупреждений"):
            catalog = {e["name"]: e["plugin"] for e in entries}
            assert len(entries) == len(catalog) == len(sources)
            assert catalog == {s.parent.name: s.parents[2].name for s in sources}
            assert all(set(g["skills"]) <= catalog.keys() for g in groups)
            assert any(line.startswith("canvas:") for line in manifest["limitations"])
            assert not any("wayfinder" in line for line in manifest["limitations"])

    @allure.story("Harness")
    @allure.title("Самостоятельный пример не закрывает задачу до проверки результата")
    def test_harness_example(self, bundle, tmp_path):
        with allure.step("Взять контроллер и план из обычного экспорта"):
            skill = bundle / "home/.agents/skills/aisettings-onboarding"
            state = tmp_path / "state.json"

            def run(action, *args, expected=0):
                proc = subprocess.run([sys.executable, skill / "scripts/loop_controller.py", action,
                                       "--state", state, *args], cwd=tmp_path, timeout=10,
                                      text=True, capture_output=True)
                allure.attach(proc.stdout, action, allure.attachment_type.JSON)
                assert proc.returncode == expected, proc.stderr
                return json.loads(proc.stdout)

        with allure.step("Попытаться завершить задачу без результата"):
            run("init", "--plan", skill / "plan.json")
            run("record", "--task", "T1", "--phase", "execute", "--exit-code", "0")
            assert run("verify", "--task", "T1")["status"] == "pending"
            assert run("close", expected=4)["verdict"] == "CLOSE-REFUSED"
        with allure.step("Создать требуемый результат и проверить его отдельной командой"):
            (tmp_path / "result.txt").write_text("ready\n")
            run("record", "--task", "T1", "--phase", "execute", "--exit-code", "0")
            assert run("verify", "--task", "T1")["status"] == "verified"
            assert run("close")["verdict"] == "CLOSED"
