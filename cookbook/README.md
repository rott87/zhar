# 📖 ЖАР Cookbook

Практически примери за решаване на често срещани задачи с ЖАР.

## 📋 Съдържание

### 🌐 Web / HTTP
1. [REST API клиент](web/01-rest-client.zhar)
2. [Мини HTTP сървър](web/02-mini-server.zhar)
3. [JSON API endpoint](web/03-json-api.zhar)
4. [Web scraper](web/04-web-scraper.zhar)

### 💻 CLI инструменти
5. [CLI task manager](cli/01-task-manager.zhar)
6. [File processor](cli/02-file-processor.zhar)
7. [Config reader](cli/03-config-reader.zhar)

### 📊 Данни
8. [JSON парсиране](data/01-json-parsing.zhar)
9. [CSV обработка](data/02-csv-processing.zhar)
10. [SQLite CRUD](data/03-sqlite-crud.zhar)

### 🔐 Сигурност
11. [Хеширане на пароли](security/01-password-hashing.zhar)
12. [File checksum](security/02-file-checksum.zhar)

### 🐍 Bridges
13. [Python интеграция](bridges/01-python-bridge.zhar)
14. [NumPy данни](bridges/02-numpy-data.zhar)

### 🧮 Алгоритми
15. [Сортиране](algorithms/01-sorting.zhar)
16. [Търсене](algorithms/02-searching.zhar)
17. [Рекурсия](algorithms/03-recursion.zhar)

---

## 🚀 Бързо начало

```zhar
# Прочети всички примери в една директория
импортирай файл

за пример в файл.списък("cookbook/web")
    ако пример.завършва_с(".zhar") тогава
        печат("📄 " + пример)
    край
край
```

## 📝 Конвенции

- Всеки пример е самостоятелен и може да се стартира директно
- Коментарите обясняват всяка стъпка
- Използваме български ключови думи и имена на променливи
- Примерите са оптимизирани за четимост, не за производителност

