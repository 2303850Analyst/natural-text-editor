# Natural Text Editor

Codex Skill для содержательной и языковой редактуры русскоязычных и англоязычных текстов. Убирает канцелярит, повторы, шаблонные формулировки и слабую аргументацию, сохраняя факты, терминологию, цитаты и источники.

**Developed by [Sychikov Vladimir](https://github.com/2303850Analyst).**

This project is publicly available as a contribution to the open-source and Codex community. Community contributions, feedback, and improvements are welcome.

## Возможности

- 60 редакторских паттернов с пояснениями и примерами.
- Профили научного, технического, делового и авторского текста.
- Проверка чисел, ссылок, формул, цитат и кода локальным Python-скриптом.
- Пять режимов редактирования, контроль качества и набор регрессионных тестов.

## Установка

Требования: Codex с поддержкой Skills; Python 3.9+ для автоматических проверок. Внешние Python-зависимости не нужны.

Для установки:

```bash
git clone https://github.com/2303850Analyst/natural-text-editor.git ~/.agents/skills/natural-text-editor
```

PowerShell:

```powershell
git clone https://github.com/2303850Analyst/natural-text-editor.git "$HOME\.agents\skills\natural-text-editor"
```

Альтернативно скопируйте папку `natural-text-editor` с файлом `SKILL.md` в `~/.agents/skills/`. Для использования только в одном проекте поместите её в `.agents/skills/` в корне проекта.

## Использование

В Codex:

```text
$natural-text-editor
Обработай document.md в режиме deep.
Жанр: научно-аналитический. Сохрани факты, термины, числа и ссылки.
Сохрани результат отдельно от оригинала.
```

| Режим | Назначение |
| --- | --- |
| `audit` | Анализ без изменения текста |
| `light` | Локальная языковая редактура |
| `edit` | Комплексная редактура (по умолчанию) |
| `deep` | Перестройка композиции и логики изложения |
| `voice` | Адаптация к предоставленным авторским образцам |

## Локальные проверки

Из корня репозитория:

```bash
python scripts/text_audit.py audit draft.md
python scripts/text_audit.py compare draft.md draft.edited.md
python -m unittest discover -s tests -v
```

Скрипт сравнения возвращает `0` при отсутствии расхождений защищённых токенов, `2` при расхождениях и `1` при ошибке чтения. Он не заменяет проверку смысла и достоверности.

## Структура

```text
SKILL.md
agents/openai.yaml
references/
  editorial-patterns.md
  genre-profiles.md
  quality-gates.md
  research.md
scripts/text_audit.py
tests/
  editorial-cases.md
  test_text_audit.py
```

## Ограничения и статус

Версия 1.0.0. Инструмент редактирует стиль, а не определяет авторство текста и не проверяет заимствования по внешним базам. Проценты оригинальности и результаты ИИ-детекторов не гарантируются. Независимое сравнение качества с коммерческими редакторами пока не проведено. При использовании в академической работе необходимо соблюдать правила организации по авторству, цитированию и раскрытию применения ИИ.

Научные и практические источники собраны в [references/research.md](references/research.md).

## Contributing

Pull requests and issues are welcome. You can contribute editorial patterns, language and genre profiles, test cases, bug fixes, or documentation improvements. Please include examples and relevant tests with proposed changes.

- [Open an issue](https://github.com/2303850Analyst/natural-text-editor/issues/new)
- [Submit a pull request](https://github.com/2303850Analyst/natural-text-editor/pulls)

Contributions are subject to the repository's [license](LICENSE).
