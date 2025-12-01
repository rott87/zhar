# Web рецепти

## Mini Web API

```zhar
импортирай { HttpServer, Response } от zhar-http-server
импортирай { stringify } от zhar-json

нека сървър = нов HttpServer()

сървър.GET("/api/health", (req) =>
    връщай Response.json({"status": "OK"})
край)

сървър.POST("/api/data", (req) =>
    нека данни = req.json()
    # Обработка...
    връщай Response.json({"received": данни})
край)

сървър.listen(8080)
```

## REST Client

```zhar
импортирай { GET, POST } от zhar-http

# С JWT
нека headers = {"Authorization": "Bearer " + token}
нека отговор = GET("https://api.example.com/data", headers)

# OAuth2
нека token_response = POST("https://auth.example.com/token", {
    "grant_type": "client_credentials",
    "client_id": "...",
    "client_secret": "..."
})
```

## Worker Queue

```zhar
клас Job
    функция нов(тип, данни)
        моя.тип = тип
        моя.данни = данни
        моя.статус = "pending"
    край
край

клас Queue
    функция нов()
        моя.jobs = []
    край
    
    функция enqueue(job)
        моя.jobs.добави(job)
    край
    
    функция process()
        докато моя.jobs.дължина() > 0
            нека job = моя.jobs[0]
            моя.jobs.изтрий(0)
            # Обработка...
        край
    край
край
```

## Web GUI

```zhar
импортирай { HttpServer } от zhar-http-server

нека сървър = нов HttpServer()

сървър.GET("/", (req) =>
    връщай Response.html("""
    <!DOCTYPE html>
    <html>
    <head><title>ЖАР App</title></head>
    <body>
        <h1>Здравей, ЖАР!</h1>
    </body>
    </html>
    """)
край)

сървър.listen(8080)
```

