# 🔥 ЖАР Programming Language

<div class="hero">
  <h2>Модерен програмен език с българска синтактика</h2>
  <p>Подходящ за обучение, прототипиране и професионална разработка.</p>
</div>

<div class="grid cards" markdown>

- :material-rocket-launch: **Бърз старт**

    ---

    Научи основите на ЖАР за 10 минути

    [:octicons-arrow-right-24: Започни](getting-started/index.md)

- :material-book-open-variant: **Спецификация**

    ---

    Пълна документация на езика

    [:octicons-arrow-right-24: Прочети](spec/index.md)

- :material-package-variant: **ZPM**

    ---

    Package manager за ЖАР модули

    [:octicons-arrow-right-24: Инсталирай](zpm/index.md)

- :material-code-tags: **Cookbook**

    ---

    Практически примери и рецепти

    [:octicons-arrow-right-24: Разгледай](cookbook/index.md)

</div>

## 🚀 Бърз пример

```zhar
# Здравей, ЖАР!
функция поздрав(име)
    печат("Здравей, " + име + "!")
край

поздрав("Свят")

# Списъци и цикли
нека числа = [1, 2, 3, 4, 5]
за число в числа прави
    печат(число * число)
край

# Класове
клас Точка
    х = 0
    у = 0
    
    функция инициализирай(себе_си, х, у)
        себе_си.х = х
        себе_си.у = у
    край
    
    функция разстояние(себе_си, друга)
        нека dx = себе_си.х - друга.х
        нека dy = себе_си.у - друга.у
        връщай (dx * dx + dy * dy) ** 0.5
    край
край

нека а = нов Точка(0, 0)
нека б = нов Точка(3, 4)
печат(а.разстояние(б))  # 5.0
```

## ✨ Характеристики

<div class="grid" markdown>

:fontawesome-solid-language: **Българска синтактика**
{ .card }

Ключови думи на български език: `функция`, `ако`, `докато`, `клас`

:material-speedometer: **Висока производителност**
{ .card }

Rust core с JIT компилация и SIMD оптимизации

:material-shield-check: **Сигурност**
{ .card }

Sandbox среда, capability-based security, Unicode защита

:material-puzzle: **Модулност**
{ .card }

ZPM package manager с версиониране и зависимости

:material-bridge: **Интеграции**
{ .card }

Python, Rust, C++ мостове за максимална гъвкавост

:material-code-braces: **IDE поддръжка**
{ .card }

LSP сървър за VS Code, Neovim и други редактори

</div>

## 📦 Инсталация

=== "Linux/macOS"

    ```bash
    curl -sSL https://install.zhar-lang.org | sh
    ```

=== "Windows"

    ```powershell
    irm https://install.zhar-lang.org/win | iex
    ```

=== "Docker"

    ```bash
    docker pull zhar-lang/zhar:latest
    docker run -it zhar-lang/zhar
    ```

=== "От изходен код"

    ```bash
    git clone https://github.com/zhar-lang/zhar.git
    cd zhar
    ./install.sh
    ```

## 🏗️ Архитектура

```mermaid
graph TB
    A[ЖАР Source Code] --> B[Lexer/Parser]
    B --> C[AST]
    C --> D{Backend}
    D --> E[Rust Core]
    D --> F[Python Core]
    D --> G[C++ Core]
    E --> H[Native Binary]
    F --> I[Interpreter]
    G --> J[WebAssembly]
```

## 🤝 Общност

- [:fontawesome-brands-discord: Discord](https://discord.gg/zhar-lang) - Чат и помощ
- [:fontawesome-brands-github: GitHub](https://github.com/zhar-lang/zhar) - Изходен код
- [:fontawesome-brands-twitter: Twitter](https://twitter.com/zhar_lang) - Новини
- [:fontawesome-brands-linkedin: LinkedIn](https://linkedin.com/company/zhar-lang) - Професионална мрежа

## 📄 Лиценз

ЖАР е open-source проект под [MIT лиценз](https://github.com/zhar-lang/zhar/blob/main/LICENSE).

