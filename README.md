# Репозиторий учебных практических работ

## Структура

```text
repository/
├── src/
│   ├── prac_1/
│   │   ├── smf/
│   │   └── task_1/
│   └── prac_2/
│       └── config_translator/
├── materials/
│   ├── prac_1/
│   │   └── README.md
│   └── prac_2/
│       └── README.md
├── README.md
└── .gitignore
```

## Практические проекты

Практическая работа №1 находится в `src/prac_1/`:

- `task_1/` содержит эмулятор файловой системы и консольных команд;
- `smf/` содержит примеры и сценарии работы с комментариями.

Практическая работа №2 находится в `src/prac_2/config_translator/` и реализует транслятор учебного конфигурационного языка в TOML.

## Запуск первой практической работы

Из корня репозитория:

```bash
./run.sh
```

Запуск со стартовым сценарием:

```bash
./run.sh --script src/prac_1/task_1/scripts/demo.txt
```

Можно использовать shell-модуль напрямую:

```bash
python3 -m src.prac_1.task_1.main
```

## Запуск транслятора

```bash
python3 src/prac_2/config_translator/main.py < \
    src/prac_2/config_translator/examples/web_server/config.txt
```

Или как пакет:

```bash
python3 -m src.prac_2.config_translator.main < \
    src/prac_2/config_translator/examples/web_server/config.txt
```

## Тесты

Первая практика:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest \
    src/prac_1/task_1/tests/test_shell.py -v
```

Практика №2:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
    -s src/prac_2/config_translator/tests -v
```

Дополнительные описания находятся в папке `materials/`.
