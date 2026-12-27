# Tabletopia Studio · 0.2.0

Create original tabletop miniatures, dice, tokens, scenery and boards with Codex and local Blender. Start with a description, your reference images or a model you can use. Choose a digital asset, a physical print or both. No hosted service or project library is required.

## Install from GitHub

Open Codex with access to this repository. Send the following request for the standalone skill.

```text
$skill-installer Install https://github.com/TimBokarev/tabletopia-studio/tree/main/skills/tabletopia-studio
```

## Install from a ZIP

1. Unzip the package. Review the instructions and scripts in `skills/tabletopia-studio`.
2. Open your own project in Codex. Copy the whole `tabletopia-studio` folder **inside** `skills` into `.agents/skills/` in that project. The resulting path is `.agents/skills/tabletopia-studio/SKILL.md`. To use it across projects, use `~/.agents/skills/` instead. Keep a backup of any previous installation.
3. Start a new chat. Type `$tabletopia-studio`. If it does not appear, restart Codex. For local generation install Blender (example tested with 4.3.2). The validator also runs separately with Python 3.9+ and no extra packages.

You can also ask Codex to do the copying. Attach the ZIP or give its local path.

> Inspect the attached Tabletopia Studio archive. Install skills/tabletopia-studio in this project's .agents/skills directory. Preserve any previous version. Check for Blender, then tell me what is available.

## First project

> $tabletopia-studio Create a 40 mm owl courier with brass goggles and a blue satchel. Make it stand on its feet. Show the front, back and overhead views. Give me the animated GLB, four interaction clips, a bow on successful delivery and a clip list. Also make a separate 80 mm one-piece STL and report the checks before slicing.

## Установка и первый запрос

Распакуйте архив. Откройте в Codex рабочую папку своего проекта. Передайте путь к распакованному пакету и попросите установить скилл.

> Изучи пакет Tabletopia Studio. Скопируй папку skills/tabletopia-studio целиком в .agents/skills/ этого проекта. Сохрани предыдущую версию, если она есть. Проверь доступность Blender.

Откройте новый чат. Если скилл не появился, перезапустите Codex. Для создания моделей нужен Blender. Пример проверен в версии 4.3.2. Для отдельной проверки GLB подходит Python 3.9 или новее.

> $tabletopia-studio Сделай фигурку лисёнка-почтальона с большой сумкой, высота 40 мм, без подставки. Покажи со всех сторон. Для Tabletopia нужны четыре базовых движения, поклон при доставке письма и таблица клипов. Для печати подготовь отдельный STL высотой 80 мм.

## Test locally

Run from the root of the unpacked package. Replace `blender` with its executable path when necessary. Use a new destination each time.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/tabletopia-studio/scripts/owl.py -- owl-game game
python3 skills/tabletopia-studio/scripts/tt_motion.py owl-game/owl.glb
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/tabletopia-studio/scripts/owl.py -- owl-print print
```

The example writes an editable Blender scene, a static GLB, an animated GLB and a clip list in game mode. The example includes four base actions and one custom delivery action. Clips.md and Events.json show which events the game must trigger. Print mode makes a separate 80 mm STL, reimports it and checks shell connectivity, winding and height. The owl is a small working example. Codex authors a new model or adapts a copy for other designs. Results depend on the input and require review. Check in your actual game client and slicer before release.

The root `plugin.json` also allows packaging as a skills-only plugin. [Codex skills](https://developers.openai.com/codex/skills/) · [Plugin packaging](https://developers.openai.com/plugins/build/plugins)
