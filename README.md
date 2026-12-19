# Paschalion

[![CI](https://github.com/sergree/paschalion/actions/workflows/ci.yml/badge.svg)](https://github.com/sergree/paschalion/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/paschalion?label=PyPI)](https://pypi.org/project/paschalion/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-18514a)](https://github.com/sergree/paschalion/blob/main/pyproject.toml)
[![MIT](https://img.shields.io/badge/License-MIT-993b26)](https://github.com/sergree/paschalion/blob/main/LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25426026.svg)](https://doi.org/10.5281/zenodo.25426026)

[Узнать дату Пасхи](https://sergree.github.io/paschalion/) | [English](https://github.com/sergree/paschalion/blob/main/README.en.md)

> Даты Пасхи до конца времён

Когда начнётся Великий пост? На какой день придётся Троица? Paschalion рассчитывает православную Пасху и связанные с ней праздники и посты по александрийской пасхалии. Работает без сторонних зависимостей.

## Установка

```sh
python -m pip install paschalion
```

Нужен Python 3.10 или новее. Для установки из копии репозитория выполните `python -m pip install .`.

## Пример

```python
from paschalion import easter, moveable

pascha = easter(2027)
print(pascha.julian)  # 2027-04-19, старый стиль
print(pascha.gregorian)  # 2027-05-02, новый стиль
print(pascha.key)  # Ъ

days = moveable(2027)
print(days.lent_start.to_gregorian())  # 2027-03-15
print(days.pentecost.to_gregorian())  # 2027-06-20
```

`pascha.julian` и `pascha.gregorian` дают дату одной и той же Пасхи по старому и новому стилю. `JulianDate` и `GregorianDate` поддерживают `plus_days(n)`, `weekday()` и преобразование между календарями. Метод `to_date()` возвращает гражданскую дату типа `datetime.date` в пределах 1-9999 годов.

## Командная строка

Если у вас есть [uv](https://docs.astral.sh/uv/), запустить команду можно без отдельной установки пакета.

```sh
uvx paschalion 2027
```

После установки через pip команда доступна напрямую.

```console
$ paschalion 2027
Пасха 2027
  старый стиль  19 апреля 2027
  новый стиль   2 мая 2027
  от Адама      7535
  круг солнца   3
  вруцелето     3
  круг луны     11
  основание     4
  епакта        17
  ключ границ   Ъ
```

```sh
paschalion 2027 --moveable
paschalion 2026 2027 2028 --json
python -m paschalion 2027 --lang en
```

`--json` возвращает объект для одного года и массив для нескольких. При `--moveable` поле `moveable` содержит даты по старому стилю в формате `[год, месяц, день]`.

## Подвижные дни

`moveable(year)` возвращает даты юлианского календаря. Для Петрова поста указаны обе границы включительно.

| Поле | Событие | Дней от Пасхи |
| --- | --- | ---: |
| `triodion_start` | Неделя о мытаре и фарисее | -70 |
| `meatfare` | Неделя мясопустная | -56 |
| `cheesefare` | Прощёное воскресенье | -49 |
| `lent_start` | Начало Великого поста | -48 |
| `palm_sunday` | Вход Господень в Иерусалим | -7 |
| `pascha` | Пасха Христова | 0 |
| `midfeast` | Преполовение Пятидесятницы | +24 |
| `ascension` | Вознесение Господне | +39 |
| `pentecost` | День Святой Троицы | +49 |
| `all_saints` | Неделя всех святых | +56 |
| `apostles_fast_start` | Начало Петрова поста | +57 |
| `apostles_fast_end` | Последний день Петрова поста | 28 июня ст. ст. |

## Пасхалия и Типикон

Из `easter(year)` можно получить год от Адама (`from_adam`), круг солнца (`circle_of_sun`), вруцелето (`vruceleto`), круг луны (`circle_of_moon`), основание (`foundation`), епакту (`epact`) и ключ границ (`key`). Каждая из 35 букв ключа соответствует одной возможной дате Пасхи от 22 марта до 25 апреля по старому стилю.

В тестах есть [таблица за 1997-2472 годы](https://github.com/sergree/paschalion/blob/main/tests/data/typikon_2002.csv). Шесть пасхальных величин во всех 476 строках сверены со сканом Типикона 2002 года. [Как проходила сверка и почему индикт проверяется отдельно](https://github.com/sergree/paschalion/blob/main/tests/data/SOURCES.md).

## До конца времён?

Paschalion рассчитывает Пасху по александрийской пасхалии для любого года нашей эры, даже после 9999-го. По старому стилю даты Пасхи повторяются каждые 532 года. При переводе на новый стиль пакет учитывает разницу между календарями. Она составляет 13 дней на Пасху 2027 года и 14 дней на Пасху 2100 года.

В прошлом дату Пасхи могли определять по другим правилам. Даты на будущее верны, пока Церковь следует александрийской пасхалии.

## Сравнение с python-dateutil

| Что можно получить | Paschalion | [dateutil.easter](https://dateutil.readthedocs.io/en/stable/easter.html) с `EASTER_ORTHODOX` |
| --- | --- | --- |
| Дата Пасхи по новому стилю | Любой год от 1 | 1583-4099 по документации |
| Пасха 2027 года | 2 мая | 2 мая |
| Даты по старому и новому стилю | Обе за один вызов | Только по новому стилю |
| Даты праздников и постов | `moveable(year)` | Нужно вычислить отдельно |
| Величины из пасхалии Типикона | Шесть величин, включая ключ границ | Нет |

[Сверка за 1583-4099 годы](https://github.com/sergree/paschalion/blob/main/tools/verify.py) показала, что даты Пасхи совпали во всех 2517 случаях.

## Проверка и разработка

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run python -m pytest
uv run --with python-dateutil tools/verify.py
uv run tools/build_demo.py --check
```

Для проверки браузерного кода нужен Node.js. Без `--check` сайт собирается одним Python. Для просмотра запустите локальный сервер.

```sh
uv run python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Откройте [русскую](http://127.0.0.1:8000/) или [английскую](http://127.0.0.1:8000/en/) страницу.

[История изменений](https://github.com/sergree/paschalion/blob/main/CHANGELOG.md) | [Как цитировать](https://github.com/sergree/paschalion/blob/main/CITATION.cff) | [Лицензия MIT](https://github.com/sergree/paschalion/blob/main/LICENSE)
