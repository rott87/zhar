# 🔐 REST Client с автентикация

Създаване на HTTP клиент с JWT и OAuth2 автентикация.

## Проблем

Искаме да:
- Правим заявки към защитени API-та
- Използваме JWT токени
- Автоматично обновяваме изтекли токени

## Решение

```zhar
импортирай get, post, post_json, HTTPКлиент от zhar-http
импортирай разбери, към_json от zhar-json
импортирай sha256, hmac_sha256 от zhar-crypto
импортирай info, error от zhar-logging

# ============================================================
# JWT Helper
# ============================================================

функция base64_decode(текст)
    # Base64 URL-safe декодиране
    нека padded = текст + "=" * ((4 - дължина(текст) % 4) % 4)
    връщай base64.decode(padded.замести("-", "+").замести("_", "/"))
край

функция parse_jwt(токен)
    """Разбира JWT токен (без валидация на подписа)."""
    нека части = токен.раздели(".")
    ако дължина(части) != 3 тогава
        хвърли нов Грешка("Невалиден JWT формат")
    край
    
    нека header = разбери(base64_decode(части[0]))
    нека payload = разбери(base64_decode(части[1]))
    
    връщай {
        "header": header,
        "payload": payload,
        "signature": части[2]
    }
край

функция jwt_expired(токен)
    """Проверява дали JWT е изтекъл."""
    нека parsed = parse_jwt(токен)
    нека exp = parsed["payload"]["exp"]
    нека сега = време.сега_unix()
    
    връщай сега >= exp
край

# ============================================================
# Auth Client клас
# ============================================================

клас AuthClient
    base_url = ""
    access_token = ""
    refresh_token = ""
    token_type = "Bearer"
    _client = неопределено
    
    # Callbacks
    on_token_refresh = неопределено
    on_auth_error = неопределено
    
    функция инициализирай(себе_си, base_url)
        себе_си.base_url = base_url
        себе_си._client = нов HTTPКлиент(base_url)
    край
    
    # =========================================================
    # Authentication Methods
    # =========================================================
    
    функция login(себе_си, username, password)
        """Логване с username/password."""
        info("Логване като: " + username)
        
        нека отговор = post_json(себе_си.base_url + "/auth/login", {
            "username": username,
            "password": password
        })
        
        ако отговор.успешен() тогава
            нека данни = отговор.json()
            себе_си.access_token = данни["access_token"]
            себе_си.refresh_token = данни.получи("refresh_token", "")
            себе_си.token_type = данни.получи("token_type", "Bearer")
            info("Успешно логване")
            връщай истина
        иначе
            error("Неуспешно логване: " + низ(отговор.статус_код))
            връщай лъжа
        край
    край
    
    функция login_oauth2(себе_си, client_id, client_secret, scope = "")
        """OAuth2 Client Credentials flow."""
        info("OAuth2 автентикация...")
        
        нека отговор = post(себе_си.base_url + "/oauth/token", {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
            "scope": scope
        }, заглавия = {"Content-Type": "application/x-www-form-urlencoded"})
        
        ако отговор.успешен() тогава
            нека данни = отговор.json()
            себе_си.access_token = данни["access_token"]
            себе_си.token_type = данни.получи("token_type", "Bearer")
            info("OAuth2 успешно")
            връщай истина
        иначе
            error("OAuth2 грешка: " + низ(отговор.статус_код))
            връщай лъжа
        край
    край
    
    функция refresh(себе_си)
        """Обновява access token с refresh token."""
        ако не себе_си.refresh_token тогава
            error("Няма refresh token")
            връщай лъжа
        край
        
        info("Обновяване на токен...")
        
        нека отговор = post_json(себе_си.base_url + "/auth/refresh", {
            "refresh_token": себе_си.refresh_token
        })
        
        ако отговор.успешен() тогава
            нека данни = отговор.json()
            себе_си.access_token = данни["access_token"]
            ако "refresh_token" в данни тогава
                себе_си.refresh_token = данни["refresh_token"]
            край
            info("Токенът е обновен")
            
            ако себе_си.on_token_refresh тогава
                себе_си.on_token_refresh(себе_си.access_token)
            край
            
            връщай истина
        иначе
            error("Неуспешно обновяване: " + низ(отговор.статус_код))
            
            ако себе_си.on_auth_error тогава
                себе_си.on_auth_error(отговор)
            край
            
            връщай лъжа
        край
    край
    
    функция logout(себе_си)
        """Изход от системата."""
        ако себе_си.access_token тогава
            post_json(себе_си.base_url + "/auth/logout", {
                "token": себе_си.access_token
            }, заглавия = себе_си._auth_headers())
        край
        
        себе_си.access_token = ""
        себе_си.refresh_token = ""
        info("Успешен изход")
    край
    
    # =========================================================
    # Request Methods
    # =========================================================
    
    функция _auth_headers(себе_си)
        """Връща headers с Authorization."""
        връщай {
            "Authorization": себе_си.token_type + " " + себе_си.access_token
        }
    край
    
    функция _ensure_valid_token(себе_си)
        """Проверява и обновява токена ако е нужно."""
        ако себе_си.access_token и jwt_expired(себе_си.access_token) тогава
            ако себе_си.refresh_token тогава
                себе_си.refresh()
            иначе
                error("Токенът е изтекъл и няма refresh token")
            край
        край
    край
    
    функция request(себе_си, метод, път, тяло = неопределено, заглавия = {})
        """Прави автентикирана заявка."""
        себе_си._ensure_valid_token()
        
        нека всички_заглавия = себе_си._auth_headers()
        за ключ, стойност в заглавия прави
            всички_заглавия[ключ] = стойност
        край
        
        нека отговор = себе_си._client.заявка(метод, път, тяло, всички_заглавия)
        
        # Автоматично обновяване при 401
        ако отговор.статус_код == 401 и себе_си.refresh_token тогава
            ако себе_си.refresh() тогава
                всички_заглавия = себе_си._auth_headers()
                за ключ, стойност в заглавия прави
                    всички_заглавия[ключ] = стойност
                край
                отговор = себе_си._client.заявка(метод, път, тяло, всички_заглавия)
            край
        край
        
        връщай отговор
    край
    
    функция get(себе_си, път, заглавия = {})
        връщай себе_си.request("GET", път, неопределено, заглавия)
    край
    
    функция post(себе_си, път, тяло, заглавия = {})
        връщай себе_си.request("POST", път, към_json(тяло), заглавия)
    край
    
    функция put(себе_си, път, тяло, заглавия = {})
        връщай себе_си.request("PUT", път, към_json(тяло), заглавия)
    край
    
    функция delete(себе_си, път, заглавия = {})
        връщай себе_си.request("DELETE", път, неопределено, заглавия)
    край
край

# ============================================================
# API Key Auth
# ============================================================

клас APIKeyClient
    base_url = ""
    api_key = ""
    key_header = "X-API-Key"
    _client = неопределено
    
    функция инициализирай(себе_си, base_url, api_key, key_header = "X-API-Key")
        себе_си.base_url = base_url
        себе_си.api_key = api_key
        себе_си.key_header = key_header
        себе_си._client = нов HTTPКлиент(base_url)
    край
    
    функция _auth_headers(себе_си)
        нека заглавия = {}
        заглавия[себе_си.key_header] = себе_си.api_key
        връщай заглавия
    край
    
    функция get(себе_си, път)
        връщай себе_си._client.get(път, себе_си._auth_headers())
    край
    
    функция post(себе_си, път, тяло)
        нека заглавия = себе_си._auth_headers()
        заглавия["Content-Type"] = "application/json"
        връщай себе_си._client.post(път, към_json(тяло), заглавия)
    край
край

# ============================================================
# Примерна употреба
# ============================================================

# JWT автентикация
нека client = нов AuthClient("https://api.example.com")

# Логване
ако client.login("user@example.com", "password123") тогава
    # Защитени заявки
    нека профил = client.get("/api/profile")
    печат(профил.json())
    
    # Обновяване на данни
    нека резултат = client.put("/api/profile", {
        "name": "Иван Петров"
    })
    
    # Изход
    client.logout()
край

# API Key автентикация
нека api_client = нов APIKeyClient(
    "https://api.service.com",
    "sk_live_abc123def456"
)

нека данни = api_client.get("/v1/users")
печат(данни.json())
```

## Обяснение

1. **JWT парсване** - Извличане на header и payload без библиотека
2. **Автоматично обновяване** - При 401 автоматично се опитва refresh
3. **OAuth2** - Client Credentials flow за service-to-service
4. **API Key** - Прост API key в header

## Вариации

### Basic Auth

```zhar
клас BasicAuthClient
    функция инициализирай(себе_си, base_url, username, password)
        себе_си.base_url = base_url
        себе_си.credentials = base64.encode(username + ":" + password)
    край
    
    функция _auth_headers(себе_си)
        връщай {"Authorization": "Basic " + себе_си.credentials}
    край
край
```

### Token Storage

```zhar
функция save_tokens(access, refresh)
    импортирай файлове от стандартни
    файлове.запиши(".tokens.json", към_json({
        "access_token": access,
        "refresh_token": refresh
    }))
край

функция load_tokens()
    импортирай файлове от стандартни
    ако файлове.съществува(".tokens.json") тогава
        връщай разбери(файлове.прочети(".tokens.json"))
    край
    връщай неопределено
край
```

