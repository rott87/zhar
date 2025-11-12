// Autocomplete for ЖАР language in CodeMirror

// Keywords for autocomplete
const ZHAR_KEYWORDS = [
    'ако', 'иначе', 'тогава', 'докато', 'за', 'в', 'функция', 'връщай',
    'край', 'нека', 'константа', 'и', 'или', 'не', 'истина', 'лъжа',
    'клас', 'нов', 'импортирай', 'от', 'когато', 'иначе', 'цяло', 'реално',
    'низ', 'булев', 'списък', 'речник', 'множество', 'кортеж', 'себе_си',
    'наследи', 'може', 'прекъсни', 'продължи', 'опитай', 'хвани', 'накрая',
    'хвърли', 'модул', 'експортирай', 'като', 'всички'
];

// Builtin functions for autocomplete
const ZHAR_BUILTINS = [
    'печат', 'Печат', 'покажи', 'вход', 'дължина', 'тип', 'низ', 'число',
    'цяло', 'реално', 'булев', 'корен', 'абсолютна', 'закръгляй', 'макс',
    'мин', 'сума', 'синус', 'косинус', 'тангенс', 'логаритъм', 'експонента',
    'степен', 'диапазон', 'сега', 'спи', 'подниз', 'индекс', 'разделяй',
    'обединяй', 'замени', 'намери', 'форматирай', 'главни', 'малки', 'почисти',
    'sin', 'cos', 'tan', 'sqrt', 'abs', 'log', 'ln', 'log10', 'exp', 'pow',
    'Цяло', 'Закръгли', 'Случайно', 'СлучайноЦяло', 'Диапазон', 'Сега', 'Спи',
    'Подниз', 'Индекс', 'Дължина'
];

// Type annotations for autocomplete
const ZHAR_TYPES = [
    'цяло', 'реално', 'низ', 'булев', 'списък', 'речник', 'множество',
    'кортеж', 'може', 'или'
];

// Complete autocomplete list
const ZHAR_AUTOCOMPLETE = [
    ...ZHAR_KEYWORDS.map(kw => ({ text: kw, type: 'keyword' })),
    ...ZHAR_BUILTINS.map(builtin => ({ text: builtin, type: 'builtin' })),
    ...ZHAR_TYPES.map(type => ({ text: type, type: 'type' }))
];

// CodeMirror autocomplete hint function
function zharHint(cm, options) {
    const cursor = cm.getCursor();
    const line = cm.getLine(cursor.line);
    const start = cursor.ch;
    const end = cursor.ch;
    
    // Find word boundaries
    let wordStart = start;
    while (wordStart > 0 && /[а-яА-Я_0-9]/.test(line[wordStart - 1])) {
        wordStart--;
    }
    
    const word = line.substring(wordStart, start);
    
    if (word.length < 1) {
        return null;
    }
    
    // Filter matches
    const matches = ZHAR_AUTOCOMPLETE.filter(item => {
        return item.text.toLowerCase().startsWith(word.toLowerCase());
    });
    
    if (matches.length === 0) {
        return null;
    }
    
    // Format completions
    const completions = matches.map(item => {
        let displayText = item.text;
        let className = 'cm-' + item.type;
        
        return {
            text: item.text,
            displayText: displayText,
            className: className,
            hint: function(cm, data, completion) {
                cm.replaceRange(completion.text, {
                    line: cursor.line,
                    ch: wordStart
                }, {
                    line: cursor.line,
                    ch: start
                });
            }
        };
    });
    
    return {
        list: completions,
        from: { line: cursor.line, ch: wordStart },
        to: { line: cursor.line, ch: start }
    };
}

// Register hint function
if (typeof CodeMirror !== 'undefined') {
    CodeMirror.registerHelper('hint', 'zhar', zharHint);
    
    // Enable autocomplete on Ctrl+Space
    CodeMirror.commands.autocomplete = function(cm) {
        CodeMirror.showHint(cm, CodeMirror.hint.zhar);
    };
}

