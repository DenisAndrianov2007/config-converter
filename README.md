# README.md

## Конвертер учебного конфигурационного языка в YAML

### Описание проекта
Инструмент командной строки для преобразования текста из учебного конфигурационного языка в YAML формат.

### Особенности языка
- **Числа**: шестнадцатеричные числа в формате `0[xX][0-9a-fA-F]+`
- **Словари**: `dict(имя = значение, имя = значение, ...)`
- **Имена**: идентификаторы `[a-zA-Z][_a-zA-Z0-9]*`
- **Значения**: числа или словари
- **Константы**: объявление `имя = значение;` и использование `$[имя]`

### Установка и запуск

#### Требования
- Python 3.7+
- PyYAML

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск
python config_converter.py -o output.yaml < input.config
```

Или с использованием стандартного ввода:
```bash
echo "dict(port = 0x1388)" | python config_converter.py -o config.yaml
```

### Примеры использования

#### Пример 1: Простая конфигурация
**Входной файл (`server.config`)**:
```plaintext
max_conn = 0x64;
timeout = 0x3E8;

dict(
    server = dict(
        max_connections = $[max_conn],
        timeout_ms = $[timeout],
        port = 0x1F90
    )
)
```

**Запуск**:
```bash
python config_converter.py -o server.yaml < server.config
```

**Выходной файл (`server.yaml`)**:
```yaml
server:
  max_connections: 100
  timeout_ms: 1000
  port: 8080
```

#### Пример 2: Конфигурация IoT устройства
**Входной файл (`thermostat.config`)**:
```plaintext
poll_interval = 0x3E8;
target_temp = 0x1A0;

dict(
    device = dict(
        id = 0x1234,
        mode = 0x1
    ),
    sensors = dict(
        temperature = dict(
            interval = $[poll_interval],
            target = $[target_temp]
        )
    )
)
```

### Структура проекта
```
config-converter/
├── config_converter.py    # Основной модуль
├── tests.py              # Тесты
├── requirements.txt      # Зависимости
├── examples/            # Примеры конфигураций
│   ├── server.config
│   └── thermostat.config
├── README.md            # Документация
└── .gitignore
```

### Тестирование
```bash
# Запуск всех тестов
python -m pytest tests.py -v

# Запуск конкретного теста
python -m pytest tests.py::TestConfigLanguage::test_hex_numbers -v
```

### Обработка ошибок
Инструмент обнаруживает следующие ошибки:
- Синтаксические ошибки в формате
- Неопределенные константы
- Неправильный формат чисел
- Несогласованные скобки и кавычки

Пример сообщения об ошибке:
```
Ошибка синтаксиса (позиция 42): Ожидалось число, словарь или ссылка на константу
```

### Сборка и публикация

#### 1. Создание репозитория
```bash
git init
git add .
git commit -m "Initial commit: Config converter tool"
```

#### 2. Настройка удаленного репозитория
```bash
# Для GitHub
git remote add origin https://github.com/ваш-логин/config-converter.git
git branch -M main
git push -u origin main

# Для GitLab
git remote add origin https://gitlab.com/ваш-логин/config-converter.git
git branch -M main
git push -u origin main
```

#### 3. Требования к публикации
- [x] Весь исходный код опубликован
- [x] README.md в формате Markdown
- [x] Примеры конфигураций
- [x] Инструкции по использованию
- [x] Тестовые случаи

### Разработка

#### Структура кода
```python
class Lexer:           # Лексический анализатор
    TOKEN_PATTERNS = [
        ('HEX_NUMBER', r'0[xX][0-9a-fA-F]+'),
        ('IDENTIFIER', r'[a-zA-Z][_a-zA-Z0-9]*'),
        # ... другие токены
    ]

class Parser:          # Синтаксический анализатор
    def parse(self):   # Основной метод парсинга
    def parse_dict(self):  # Парсинг словарей
    def parse_value(self): # Парсинг значений

class ParseError(Exception):  # Обработка ошибок
```

#### Расширение функциональности
Для добавления новых возможностей в язык:
1. Добавьте новый паттерн токена в `Lexer.TOKEN_PATTERNS`
2. Добавьте метод парсинга в класс `Parser`
3. Обновите тесты в `tests.py`

### Лицензия
MIT License

---

### Ссылки
- [GitHub репозиторий](https://github.com/ваш-логин/config-converter)
- [Документация PyYAML](https://pyyaml.org/)
- [Python argparse документация](https://docs.python.org/3/library/argparse.html)

### Вклад в проект
Для внесения изменений:
1. Форкните репозиторий
2. Создайте ветку для новой функции
3. Добавьте тесты
4. Отправьте pull request

### Поддержка
Для сообщений об ошибках создайте issue в репозитории проекта.