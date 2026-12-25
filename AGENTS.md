# РУБЕЖ 45: правила для агента

Полный мастер-пакет по графике и звуку: [ART_MASTER_PROMPT.md](ART_MASTER_PROMPT.md). Правила боя: [GAME_RULES.md](GAME_RULES.md). Что сделано: [PROGRESS.md](PROGRESS.md).

## Коротко
1. Этапы Г0–Г8 идут по одному. После каждого: тесты, скриншоты, коммит, остановка и вопрос владельцу.
2. Запрещено: свастика, руны СС, нацистский орёл, череп, лозунги, портреты реальных людей, логотипы, водяные знаки. У Германии только чёрно-белый балочный крест, в интерфейсе «Германия».
3. Модель подключается через `model` в `data/units/*.tres` или `data/buildings/*.tres`. Код боя (`scripts/sim`) из-за графики не меняется. Нет файла: игра показывает серый ящик и не падает.
4. `data/art/assets.json` хранит статус всех 110 объектов: `нет`, `картинка`, `одобрено`, `3D`, `в игре`. Поле `approved` ставит только владелец.
5. Платные API без согласия владельца не использовать. Ключи только в переменных среды.
6. Каждый чужой файл и каждый генератор записан в `assets/LICENSES.csv`.
7. 1 единица = 1 метр, вперёд = −Z, начало координат на земле.
8. Тексты интерфейса только в `data/text.json`: `[русский, английский]`.

## Устройство
| Папка | Что там |
|---|---|
| `scripts/sim` | правила: `battle.gd`, карта, бот. Ничего не знает об экране, шлёт сигнал `ev` |
| `scripts/view` | картинка и звук: слушает `ev` |
| `scripts/ui`, `scripts/game.gd`, `scripts/main.gd` | HUD, управление, меню |
| `tools/blender` | модели строятся скриптами Blender (`bpy`) |
| `tools/textures.py`, `tools/sounds.py`, `tools/map_04.py` | текстуры, звуки (основа: записи CC0 из npm), карта |
| `scripts/ui/menu.gd`, `scripts/ui/profile.gd` | главное меню; прогресс игрока: деньги, опыт, звания, покупки, миссии |
| `tools/make_meta.py` | пишет `data/generals.json`, `data/shop.json`, `data/missions.json` |
| `tools/maps.py`, `tools/blender/places.py` | карты 01–03, 05–10 (рельеф, предметы, свет, погода) и модели для них |
| `tools/make_defs.py` | пишет `data/units` и `data/buildings` всех трёх армий, кроме уже настроенных |

## Команды
```bash
godot --headless --path . --import
godot --headless --path . -s tests/check_scripts.gd                    # все скрипты собираются
godot --headless --path . -s tests/run_tests.gd -- rules=1 matches=0   # правила
godot --headless --path . res://tests/test_ui.tscn                     # мышь, клавиши, пальцы
godot --headless --path . res://tests/test_clicks.tscn                 # каждая кнопка нажимается по-настоящему
godot --headless --path . res://tests/test_smooth.tscn                 # ровное движение при 30 и 60 FPS, панели не перекрываются
godot --headless --path . res://tests/test_menu.tscn                   # меню: всё помещается, все кнопки нажимаются
godot --headless --path . res://tests/test_meta.tscn                   # карты, миссии, цели, магазин, звания, генералы
godot --headless --path . -s tests/test_drive.gd -- map=map_08         # танки доезжают до цели
godot --headless --path . -s tests/run_tests.gd -- rules=0 matches=1 mission=3   # бот играет миссию; map=map_05 pair=1 gens=1
tests/run_matches.sh 3 4 1 0                                           # 12 матчей бота: 0 СССР–Германия, 1 США–Германия, 2 СССР–США
tools/shot.sh 1600x900 shot=$PWD/build/a.png t=60 "cam=0,0,45,90" q=2  # снимок без видеокарты
tools/shot.sh 1600x900 menu=home,shop:camo,generals:usa rich=1 q=1 shot=$PWD/build/m.png   # страницы меню
tools/export.sh                                                        # Windows и Android
```
Модели: `tools/build_tanks.sh`, `tools/build_soldiers.sh`, `tools/build_buildings.sh`, `tools/build_city.sh`.
