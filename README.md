# Конвертер учебного конфигурационного языка в YAML

## Описание проекта
Инструмент командной строки для преобразования текста из учебного конфигурационного языка в YAML формат.

## Особенности языка
- **Числа**: шестнадцатеричные числа в формате `0[xX][0-9a-fA-F]+`
- **Словари**: `dict(имя = значение, имя = значение, ...)`
- **Имена**: идентификаторы `[a-zA-Z][_a-zA-Z0-9]*`
- **Значения**: числа или словари
- **Константы**: объявление `имя = значение;` и использование `$[имя]`

## Установка и запуск

### Требования
- Python 3.7+
- PyYAML

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск
python config_converter.py -o output.yaml < input.config
Или с использованием стандартного ввода:

bash
echo "dict(port = 0x1388)" | python config_converter.py -o config.yaml
Примеры использования
Пример 1: Конфигурация сетевого сервера
Входной файл (examples/server.config):

plaintext
max_connections = 0x64;
port = 0x1F90;
timeout = 0x3E8;
buffer_size = 0x4000;

dict(
    server = dict(
        max_connections = $[max_connections],
        listen_port = $[port],
        settings = dict(
            timeout_ms = $[timeout],
            buffer_size = $[buffer_size],
            keepalive = 0x1,
            tls_enabled = 0x0
        )
    ),
    logging = dict(
        level = 0x2,
        file = dict(
            max_size = 0x100000,
            backup_count = 0xA
        )
    ),
    database = dict(
        pool_size = 0xA,
        timeout = 0x1F4,
        retries = 0x3
    )
)
Запуск:

bash
python config_converter.py -o server.yaml < examples/server.config
Выходной файл (server.yaml):

yaml
server:
  max_connections: 100
  listen_port: 8080
  settings:
    timeout_ms: 1000
    buffer_size: 16384
    keepalive: 1
    tls_enabled: 0
logging:
  level: 2
  file:
    max_size: 1048576
    backup_count: 10
database:
  pool_size: 10
  timeout: 500
  retries: 3
Пример 2: Конфигурация IoT устройства
Входной файл (examples/thermostat_fixed.config):

plaintext
// Конфигурация умного термостата
sensor_poll_interval = 0x3E8;
temp_threshold = 0x1A4;
hysteresis = 0x10;

dict(
    device = dict(
        device_id = 0x12345678,
        firmware_version = 0x102,
        mode = 0x1
    ),
    sensors = dict(
        temperature = dict(
            poll_interval = $[sensor_poll_interval],
            threshold = $[temp_threshold],
            hysteresis = $[hysteresis]
        ),
        humidity = dict(
            poll_interval = $[sensor_poll_interval],
            max_value = 0x64
        )
    ),
    network = dict(
        wifi = dict(
            ssid = 0x1,
            retry_count = 0x3,
            timeout = 0x1388
        ),
        mqtt = dict(
            broker_ip = 0xC0A80101,
            port = 0x2328,
            keepalive = 0x3C
        )
    ),
    schedule = dict(
        workday = dict(
            morning_temp = 0x1B8,
            day_temp = 0x1A0,
            night_temp = 0x190
        ),
        weekend = dict(
            day_temp = 0x1A8,
            night_temp = 0x190
        )
    )
)
Структура проекта
text
config-converter/
├── config_converter.py    # Основной модуль
├── tests.py              # Тесты
├── requirements.txt      # Зависимости
├── examples/            # Примеры конфигураций
│   ├── server.config
│   └── thermostat_fixed.config
├── README.md            # Документация
└── .gitignore
Тестирование
bash
# Запуск всех тестов
python -m pytest tests.py -v

# Запуск конкретного теста
python -m pytest tests.py::TestConfigLanguage::test_hex_numbers -v
Обработка ошибок
Инструмент обнаруживает следующие ошибки:

Синтаксические ошибки в формате

Неопределенные константы

Неправильный формат чисел

Несогласованные скобки и кавычки

Пример сообщения об ошибке:

text
Ошибка синтаксиса (позиция 42): Ожидалось число, словарь или ссылка на константу
Сборка и публикация
1. Создание репозитория
bash
git init
git add .
git commit -m "Initial commit: Config converter tool"
2. Настройка удаленного репозитория
bash
# Для GitHub
git remote add origin https://github.com/DenisAndrianov2007/config-converter.git
git branch -M main
git push -u origin main
3. Требования к публикации
Весь исходный код опубликован

README.md в формате Markdown

Примеры конфигураций

Инструкции по использованию

Тестовые случаи

Разработка
Структура кода
python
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
Расширение функциональности
Для добавления новых возможностей в язык:

Добавьте новый паттерн токена в Lexer.TOKEN_PATTERNS

Добавьте метод парсинга в класс Parser

Обновите тесты в tests.py

Лицензия
MIT License

Ссылки
GitHub репозиторий

Документация PyYAML

Python argparse документация

Вклад в проект
Для внесения изменений:

Форкните репозиторий

Создайте ветку для новой функции

Добавьте тесты

Отправьте pull request

Поддержка
Для сообщений об ошибках создайте issue в репозитории проекта.
