# ЖАР Language Server - Showcase

Showcase of Bulgarian autocomplete and LSP features.

## Bulgarian Autocomplete Showcase

### Keywords Autocomplete

Type any Bulgarian keyword and get autocomplete suggestions:

```zhar
// Type "а" → see "ако" suggestion
ако x > 0 тогава
    печат("Положително")
иначе
    печат("Отрицателно")
край

// Type "ф" → see "функция" suggestion
функция сбор(а, б)
    връщай а + б
край

// Type "н" → see "нека" suggestion
нека x = 10
нека y = 20
нека резултат = сбор(x, y)
```

### Built-in Functions Autocomplete

Type function names and get autocomplete:

```zhar
// Type "п" → see "печат", "покажи" suggestions
печат("Здравей, свят!")

// Type "в" → see "вход", "въведи" suggestions
нека име = вход("Въведи име: ")

// Type "д" → see "дължина" suggestion
нека списък = [1, 2, 3]
нека дължина_списък = дължина(списък)
```

### Complete Example

```zhar
// Full example with autocomplete
функция факториел(число)
    ако число <= 1 тогава
        връщай 1
    иначе
        връщай число * факториел(число - 1)
    край
край

нека n = 5
нека резултат = факториел(n)
печат("Факториел от ", n, " е ", резултат)
```

## LSP Features

### 1. Error Diagnostics

Real-time error detection:

```zhar
нека x = 10
нека y = x + z  // Error: 'z' is not defined
```

### 2. Hover Information

Hover over keywords and functions to see documentation:

- Hover over `ако` → "Условен оператор - проверява условие"
- Hover over `печат` → "Печата стойност на конзолата"
- Hover over `функция` → "Декларира функция"

### 3. Go to Definition

Navigate to symbol definitions:

```zhar
функция пример()
    връщай 42
край

нека x = пример()  // Ctrl+Click or gd to go to definition
```

### 4. Semantic Tokens

Enhanced syntax highlighting:

- Keywords: `ако`, `функция`, `нека` (highlighted)
- Functions: `печат`, `вход` (highlighted)
- Variables: `x`, `y` (highlighted)
- Strings: `"текст"` (highlighted)
- Numbers: `10`, `3.14` (highlighted)

## VS Code Integration

1. Open VS Code
2. Install the extension
3. Open a `.zhar` file
4. Start typing Bulgarian keywords
5. See autocomplete suggestions appear!

## Neovim Integration

1. Configure Neovim with the provided config
2. Open a `.zhar` file
3. Type `i` to enter insert mode
4. Start typing Bulgarian keywords
5. Press `<C-x><C-o>` for autocomplete

## Supported Keywords

### Control Flow
- `ако` - if
- `иначе` - else
- `тогава` - then
- `докато` - while
- `за` - for
- `в` - in

### Functions
- `функция` - function
- `връщай` - return
- `край` - end

### Variables
- `нека` - let
- `константа` - const

### Logic
- `и` - and
- `или` - or
- `не` - not

### Values
- `истина` - true
- `лъжа` - false

## Demo

Try typing these in your editor:

1. Type `не` → see `нека`, `не` suggestions
2. Type `а` → see `ако` suggestion
3. Type `ф` → see `функция` suggestion
4. Type `п` → see `печат`, `покажи` suggestions

Enjoy coding in ЖАР with full Bulgarian autocomplete! 🎉

