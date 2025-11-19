// Auto-generated from keywords.yaml
// DO NOT EDIT MANUALLY

use std::collections::HashMap;

impl BulgarianKeywords {
    pub fn new() -> Self {
        let mut keywords = HashMap::new();

        keywords.insert("ако".to_string(), "KW_IF".to_string());
        keywords.insert("когато".to_string(), "KW_IF".to_string());  // алтернатива на ако
        keywords.insert("щом".to_string(), "KW_IF".to_string());  // алтернатива на ако
        keywords.insert("иначе".to_string(), "KW_ELSE".to_string());
        keywords.insert("инак".to_string(), "KW_ELSE".to_string());  // алтернатива на иначе
        keywords.insert("другояче".to_string(), "KW_ELSE".to_string());  // алтернатива на иначе
        keywords.insert("иначе_ако".to_string(), "KW_ELIF".to_string());
        keywords.insert("тогава".to_string(), "KW_THEN".to_string());
        keywords.insert("докато".to_string(), "KW_WHILE".to_string());
        keywords.insert("повтаряй".to_string(), "KW_WHILE".to_string());  // алтернатива на докато
        keywords.insert("за".to_string(), "KW_FOR".to_string());
        keywords.insert("в".to_string(), "KW_IN".to_string());
        keywords.insert("във".to_string(), "KW_IN".to_string());  // алтернатива на в
        keywords.insert("функция".to_string(), "KW_FUNC".to_string());
        keywords.insert("процедура".to_string(), "KW_FUNC".to_string());  // алтернатива на функция
        keywords.insert("подпрограма".to_string(), "KW_FUNC".to_string());  // алтернатива на функция
        keywords.insert("метод".to_string(), "KW_METHOD".to_string());
        keywords.insert("връщай".to_string(), "KW_RETURN".to_string());
        keywords.insert("край".to_string(), "KW_END".to_string());
        keywords.insert("и".to_string(), "KW_AND".to_string());
        keywords.insert("или".to_string(), "KW_OR".to_string());
        keywords.insert("не".to_string(), "KW_NOT".to_string());
        keywords.insert("цикъл".to_string(), "KW_LOOP".to_string());
        keywords.insert("от".to_string(), "KW_FROM".to_string());
        keywords.insert("до".to_string(), "KW_TO".to_string());
        keywords.insert("със_стъпка".to_string(), "KW_STEP".to_string());
        keywords.insert("всеки".to_string(), "KW_EACH".to_string());
        keywords.insert("клас".to_string(), "KW_CLASS".to_string());
        keywords.insert("класа".to_string(), "KW_CLASS".to_string());  // алтернатива на клас
        keywords.insert("видимост".to_string(), "KW_VISIBILITY".to_string());
        keywords.insert("наследи".to_string(), "KW_INHERIT".to_string());
        keywords.insert("нов".to_string(), "KW_NEW".to_string());
        keywords.insert("себе_си".to_string(), "KW_SELF".to_string());
        keywords.insert("нека".to_string(), "KW_LET".to_string());
        keywords.insert("стойност".to_string(), "KW_VAL".to_string());
        keywords.insert("константа".to_string(), "KW_CONST".to_string());
        keywords.insert("статична".to_string(), "KW_STATIC".to_string());
        keywords.insert("публичен".to_string(), "KW_PUBLIC".to_string());
        keywords.insert("частен".to_string(), "KW_PRIVATE".to_string());
        keywords.insert("защитен".to_string(), "KW_PROTECTED".to_string());
        keywords.insert("истина".to_string(), "KW_TRUE".to_string());
        keywords.insert("лъжа".to_string(), "KW_FALSE".to_string());
        keywords.insert("неопределено".to_string(), "KW_NULL".to_string());
        keywords.insert("нищо".to_string(), "KW_NONE".to_string());
        keywords.insert("празно".to_string(), "KW_EMPTY".to_string());
        keywords.insert("прекъсни".to_string(), "KW_BREAK".to_string());
        keywords.insert("продължи".to_string(), "KW_CONTINUE".to_string());
        keywords.insert("излез".to_string(), "KW_EXIT".to_string());
        keywords.insert("спри".to_string(), "KW_STOP".to_string());
        keywords.insert("опитай".to_string(), "KW_TRY".to_string());
        keywords.insert("хвани".to_string(), "KW_CATCH".to_string());
        keywords.insert("накрая".to_string(), "KW_FINALLY".to_string());
        keywords.insert("хвърли".to_string(), "KW_THROW".to_string());
        keywords.insert("модул".to_string(), "KW_MODULE".to_string());
        keywords.insert("импортирай".to_string(), "KW_IMPORT".to_string());
        keywords.insert("като".to_string(), "KW_AS".to_string());
        keywords.insert("всички".to_string(), "KW_ALL".to_string());
        keywords.insert("експортирай".to_string(), "KW_EXPORT".to_string());
        keywords.insert("цяло".to_string(), "KW_INT".to_string());
        keywords.insert("реално".to_string(), "KW_FLOAT".to_string());
        keywords.insert("низ".to_string(), "KW_STRING".to_string());
        keywords.insert("булев".to_string(), "KW_BOOL".to_string());
        keywords.insert("списък".to_string(), "KW_LIST".to_string());
        keywords.insert("речник".to_string(), "KW_DICT".to_string());
        keywords.insert("множество".to_string(), "KW_SET".to_string());
        keywords.insert("кортеж".to_string(), "KW_TUPLE".to_string());
        keywords.insert("обект".to_string(), "KW_OBJECT".to_string());
        keywords.insert("печат".to_string(), "KW_PRINT".to_string());
        keywords.insert("Печат".to_string(), "KW_PRINT".to_string());  // алтернатива на печат
        keywords.insert("изпиши".to_string(), "KW_PRINT".to_string());  // алтернатива на печат
        keywords.insert("покажи".to_string(), "KW_SHOW".to_string());
        keywords.insert("прочети".to_string(), "KW_READ".to_string());
        keywords.insert("запиши".to_string(), "KW_WRITE".to_string());
        keywords.insert("кажи".to_string(), "KW_ASSERT".to_string());
        keywords.insert("провери".to_string(), "KW_TEST".to_string());
        keywords.insert("валидирай".to_string(), "KW_VALIDATE".to_string());
        keywords.insert("крайфункция".to_string(), "KW_ENDFUNC".to_string());
        keywords.insert("крайако".to_string(), "KW_ENDIF".to_string());
        keywords.insert("крайдокато".to_string(), "KW_ENDWHILE".to_string());
        keywords.insert("краймодул".to_string(), "KW_ENDMODULE".to_string());

        Self {
            keywords,
            // Word operators и unicode symbols ще бъдат имплементирани в бъдеща версия
            // Планирано за v2.3.0: генериране от отделни таблици за по-добра поддръжка
            word_operators: HashMap::new(),
            unicode_symbols: HashMap::new(),
        }
    }
}
