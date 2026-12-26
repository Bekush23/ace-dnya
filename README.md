# Эйс дня / Ace of the Day

Ежедневная викторина про киберспорт Counter-Strike на русском и английском. Семь заданий в день, одинаковых для всех, 25 секунд на каждое: назови про-игрока, которого не вспомнят другие. Чем реже ответ, тем больше очков: 10, 25 или 50. Новые задания в 00:00 по Москве.

*A daily Counter-Strike quiz in Russian and English. Seven tasks a day, 25 seconds each: name the CS pro nobody else remembers.*

Играть / Play: https://bekush23.github.io/ace-dnya/ (русский), https://bekush23.github.io/ace-dnya/en/ (English)

Второй режим, «Кто в дыму?» (*Who's in the smoke?*): один загаданный про-игрок в день, 8 попыток и подсказки по стране, команде и мейджорам. Третий режим, «Трансферы» (*Transfers*): карьера про-игрока открывается по одной команде, чем раньше узнаешь, тем больше очков.

Без сервера и регистрации. Результаты, серия и коллекция хранятся только в браузере игрока.

## Как собрать

Нужен Python 3.9 или новее, без дополнительных пакетов.

    python3 build.py                              # index.html и en/index.html
    python3 -m http.server                        # посмотреть на http://localhost:8000
    node --test test/*.test.js                    # проверки логики, нужен Node.js

Правь файлы в `src/`, а не `index.html`: он собирается из них.

| Что | Где |
|---|---|
| Тексты интерфейса | `src/i18n/ru.json`, `src/i18n/en.json` |
| Формулировки заданий | `data/templates.py` |
| Цвета | `src/theme.js`: `result` для редкости в «7 раундах», `answer` для верно, близко, мимо в «Дыме» и «Трансферах» |
| Правила, подбор ников, задания дня | `src/core.js` |
| «Кто в дыму?»: правила и экран | `src/smoke.js`, `src/smoke-ui.js` |
| «Трансферы»: правила и экран | `src/transfers.js`, `src/transfers-ui.js` |
| Поле ника с подсказками для обоих | `src/picker.js` |
| Итог дня, статистика: счёт и экран | `src/stats.js`, `src/stats-ui.js` |
| Кого и в какой день загадывают | `data/schedule.py` |
| Что уже было загадано | `data/past.json`, пишет `tools/freeze.py` |
| Карьеры с датами | `data/careers.py`, названия команд: `data/load_teams.py` |
| Карточки режимов в меню | `src/modes.json` и `MODES` в `src/index.src.html` |
| 3D-сцена и звук | `src/scene3d.js`, `src/sound.js` |

База заданий пересобирается так: `cd data && python3 build_db.py`, потом `python3 build.py`. Первый запуск скачает страницы со статистикой мейджоров через API Liquipedia. Файл `data/prompt_ids.json` не удалять: по нему открываются старые сохранения и вызовы. Задания с пометкой `z` в базе больше не выпадают, они нужны старым партиям и вызовам.

Перед правкой базы запусти `python3 tools/freeze.py`: он запомнит прошедшие дни и сегодняшний, и они не изменятся. Порядок загаданных игроков лежит в `data/smoke_order.json` и `data/transfers_order.json`. Составить его заново, не трогая замороженные дни: `python3 build_db.py --replan`. Если между заморозкой и публикацией наступил новый день, повтори оба шага.

Картинки для ссылок (`python3 tools/og.py`) и браузерные проверки в `test/*.py` требуют Playwright и Chrome. Все режимы подряд, меню и кнопку «Назад» проверяет `test/nav.py`.

## Как опубликовать обновление

    ./tools/publish.sh "Что изменилось"

Соберёт игру, прогонит проверки логики, сохранит изменения и отправит их на сайт. Если проверка не прошла, ничего не отправится.

## Данные и лицензии

- **База игры** (`data/*.json` и её копия внутри `index.html`, `en/index.html`) сделана из материалов [Liquipedia Counter-Strike](https://liquipedia.net/counterstrike/Main_Page). Данные отобраны и переработаны. База распространяется по лицензии [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/): указывай источник и сохраняй лицензию.
- Редкость ответов оценочная, это расчёт игры, а не данные Liquipedia.
- [three.js](https://threejs.org/): MIT, `vendor/three.LICENSE`.
- Шрифты Golos Text и Rubik Spray Paint: SIL Open Font License, `vendor/fonts/*-OFL.txt`.

Фанатский проект, не связан с Valve, Liquipedia и командами.
