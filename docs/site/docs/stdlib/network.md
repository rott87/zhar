# мрежа

HTTP клиент и мрежови операции.

## HTTP заявки

```zhar
импортирай { GET, POST, PUT, DELETE } от мрежа/http

# GET
нека отговор = GET("https://api.example.com/data")
печат отговор.статус     # 200
печат отговор.body       # JSON низ

# POST
нека резултат = POST("https://api.example.com/users", {
    "име": "Иван",
    "email": "ivan@example.com"
})

# С headers
нека auth_response = GET("https://api.example.com/secure", {
    headers: {
        "Authorization": "Bearer token123"
    }
})
```

## HTTP отговор

```zhar
отговор.статус      # 200, 404, 500...
отговор.body        # Тяло като низ
отговор.headers     # Речник с headers
отговор.json()      # Парснато JSON
отговор.успешен()   # истина ако 2xx
```

## JSON API

```zhar
импортирай { GET } от мрежа/http
импортирай { parse } от json

нека отговор = GET("https://api.example.com/users")
нека потребители = parse(отговор.body)

за потребител в потребители
    печат потребител["име"]
край
```

## Async (experimental)

```zhar
импортирай { async_GET } от мрежа/http

асинхронна функция извлечи_данни()
    нека отговор = изчакай async_GET("https://api.example.com/data")
    връщай отговор.json()
край
```

## WebSocket (experimental)

```zhar
импортирай { WebSocket } от мрежа

нека ws = WebSocket("wss://echo.websocket.org")
ws.при_съобщение((данни) =>
    печат "Получено: " + данни
край)
ws.изпрати("Здравей!")
```

