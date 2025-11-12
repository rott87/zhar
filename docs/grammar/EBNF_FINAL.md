# ЖАР v3 - Финален EBNF

**Версия:** v3.0.0-final  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - Референция за автогенериране на парсера

## Преглед

Този документ съдържа финализирания EBNF за ЖАР v3, който е референция за:
- Автогенериране на парсера
- Pratt parser имплементация
- Стабилни тестове

## Референция

**Файл:** `docs/grammar/grammar.ebnf`  
**Версия:** Референция v1.0  
**Статус:** ✅ Замразена като референтна версия

## Финален EBNF

```ebnf
(*
 * Formal Grammar for ЖАР (EBNF) - Final v3.0.0
 *
 * REFERENCE VERSION - FROZEN
 * ===========================
 * Версия: Референция v1.0 (Final)
 * Дата на финализиране: 2024-11-12
 * Статус: Финализирана като референтна версия за автогенериране
 *)

program = statement_list ;

statement_list = statement { statement } ;

statement = 
    | declaration
    | assignment
    | expression_statement
    | if_statement
    | while_statement
    | for_statement
    | function_definition
    | return_statement
    | print_statement
    | import_statement
    | block_statement
    ;

declaration = 
    | "нека" identifier "=" expression
    | "константа" identifier "=" expression
    ;

assignment = identifier "=" expression ;

expression_statement = expression ;

if_statement = 
    "ако" expression "тогава" statement_list 
    [ "иначе" statement_list ]
    "край" ;

while_statement = 
    "докато" expression "направи" statement_list "край" ;

for_statement = 
    "за" identifier "в" expression "направи" statement_list "край" ;

function_definition = 
    "функция" identifier "(" [ parameter_list ] ")" 
    statement_list 
    "край" ;

parameter_list = identifier { "," identifier } ;

return_statement = "връщай" [ expression ] ;

print_statement = "печат" "(" expression ")" ;

import_statement = 
    "импортирай" string_literal 
    [ "като" identifier ] ;

block_statement = "{" statement_list "}" ;

expression = 
    | assignment_expr
    | logical_or
    ;

assignment_expr = logical_or [ "=" expression ] ;

logical_or = logical_and { "или" logical_and } ;

logical_and = equality { "и" equality } ;

equality = comparison { ("==" | "!=") comparison } ;

comparison = term { ("<" | "<=" | ">" | ">=") term } ;

term = factor { ("+" | "-") factor } ;

factor = unary { ("*" | "/" | "%") unary } ;

unary = 
    | ("-" | "не" | "!") unary
    | primary
    ;

primary = 
    | literal
    | identifier
    | "(" expression ")"
    | function_call
    | index_expression
    | slice_expression
    | attribute_access
    ;

function_call = primary "(" [ argument_list ] ")" ;

argument_list = expression { "," expression } ;

index_expression = primary "[" expression "]" ;

slice_expression = primary "[" [ expression ] ":" [ expression ] [ ":" [ expression ] ] "]" ;

attribute_access = primary "." identifier ;

literal = 
    | number_literal
    | string_literal
    | boolean_literal
    | null_literal
    | list_literal
    | dict_literal
    ;

number_literal = 
    | integer_literal
    | float_literal
    ;

integer_literal = digit { digit } ;

float_literal = digit { digit } "." digit { digit } [ exponent ] ;

exponent = ("e" | "E") [ "+" | "-" ] digit { digit } ;

string_literal = 
    | '"' { string_char } '"'
    | "'" { string_char } "'"
    ;

string_char = 
    | escape_sequence
    | ? any character except '"', "'", or newline ?
    ;

escape_sequence = 
    | "\\" ("n" | "t" | "r" | "\\" | '"' | "'" | "0")
    | "\\" "u" hex_digit hex_digit hex_digit hex_digit
    ;

boolean_literal = "истина" | "лъжа" | "true" | "false" ;

null_literal = "нищо" | "null" | "None" ;

list_literal = "[" [ expression_list ] "]" ;

expression_list = expression { "," expression } ;

dict_literal = "{" [ key_value_list ] "}" ;

key_value_list = key_value_pair { "," key_value_pair } ;

key_value_pair = expression ":" expression ;

identifier = 
    | letter { letter | digit | "_" }
    | "_" { letter | digit | "_" }
    ;

letter = 
    | ? ASCII letters (a-z, A-Z) ?
    | ? Bulgarian Cyrillic letters ?
    ;

digit = "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;

hex_digit = 
    | digit
    | "a" | "b" | "c" | "d" | "e" | "f"
    | "A" | "B" | "C" | "D" | "E" | "F"
    ;

(*
 * Comments:
 * - Single-line: # comment
 * - Multi-line: (* comment *) with nesting support
 *)

comment = 
    | "#" { ? any character except newline ? }
    | "(*" { ? any character or nested comment ? } "*)"
    ;

(*
 * Whitespace:
 * - Spaces, tabs, newlines are ignored except as separators
 *)

whitespace = 
    | " "
    | "\t"
    | "\n"
    | "\r"
    | "\r\n"
    ;
```

## Бележки

1. **Assignment** - Right-associative, най-нисък приоритет
2. **Logical operators** - `или` (OR), `и` (AND)
3. **Equality** - `==`, `!=`
4. **Comparison** - `<`, `<=`, `>`, `>=`
5. **Term** - `+`, `-`
6. **Factor** - `*`, `/`, `%`
7. **Unary** - `-`, `не`, `!` (right-associative)
8. **Primary** - Literals, identifiers, parentheses, calls, indexing, attribute access

## Версия

- **EBNF Version:** v1.0 (Final)
- **ЖАР Version:** v3.0.0
- **Git Tag:** `grammar-types-v3-freeze`

