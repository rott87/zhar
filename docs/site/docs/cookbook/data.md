# Data рецепти

## JSON

```zhar
импортирай { parse, stringify } от zhar-json

# Парсване
нека данни = parse('{"name": "Иван", "age": 30}')
печат данни["name"]

# Генериране
нека обект = {"key": "value", "list": [1, 2, 3]}
нека json = stringify(обект, indent=2)
```

## SQLite

```zhar
импортирай { Database } от zhar-sqlite

нека db = нов Database("app.db")

# Създаване на таблица
db.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE
    )
""")

# Вмъкване
db.execute("INSERT INTO users (name, email) VALUES (?, ?)", 
           ["Иван", "ivan@example.com"])

# Четене
нека users = db.query("SELECT * FROM users WHERE name = ?", ["Иван"])
за user в users
    печат user["name"] + ": " + user["email"]
край

# Затваряне
db.close()
```

## Query Builder

```zhar
импортирай { QueryBuilder } от zhar-sqlite

нека qb = нов QueryBuilder(db)

нека results = qb.table("users")
    .where("age", ">", 18)
    .orderBy("name")
    .limit(10)
    .get()
```

## CSV

```zhar
импортирай { прочети } от файлове

нека съдържание = прочети("data.csv")
нека редове = съдържание.раздели("\n")

за ред в редове[1:]  # Пропусни header
    нека колони = ред.раздели(",")
    печат колони[0] + ": " + колони[1]
край
```

