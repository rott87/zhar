# Style Guide

## Python

- PEP 8
- Type hints
- 100 символа на ред
- Black форматиране

```python
def parse_expression(tokens: list[Token]) -> Expression:
    """Парсва израз."""
    ...
```

## Rust

- rustfmt
- clippy без warnings

```rust
/// Парсва ЖАР код.
pub fn parse(source: &str) -> Result<Ast, Error> {
    ...
}
```

## ЖАР

```zhar
# Български ключови думи
функция изчисли_площ(ширина, височина)
    връщай ширина * височина
край

# Смислени имена
нека общ_брой = 0
```

## Git Commits

```
<тип>(<обхват>): <описание>

feat(parser): добавена lambda поддръжка
fix(lexer): коригиран Unicode parsing
docs(readme): обновени инструкции
```

Типове: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

