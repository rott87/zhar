// CodeMirror mode for ЖАР language
(function(mod) {
  if (typeof exports == "object" && typeof module == "object") // CommonJS
    mod(require("../../lib/codemirror"));
  else if (typeof define == "function" && define.amd) // AMD
    define(["../../lib/codemirror"], mod);
  else // Plain browser env
    mod(CodeMirror);
})(function(CodeMirror) {
"use strict";

CodeMirror.defineMode("zhar", function(config, parserConfig) {
  // Keywords
  var keywords = {
    "ако": true, "иначе": true, "тогава": true, "докато": true,
    "за": true, "в": true, "функция": true, "връщай": true,
    "край": true, "нека": true, "константа": true, "и": true,
    "или": true, "не": true, "истина": true, "лъжа": true,
    "клас": true, "нов": true, "импортирай": true, "от": true,
    "когато": true, "тогава": true, "иначе": true,
    "цяло": true, "реално": true, "низ": true, "булев": true,
    "списък": true, "речник": true, "множество": true, "кортеж": true,
    "себе_си": true, "наследи": true, "може": true, "или": true
  };

  // Built-in functions
  var builtins = {
    "печат": true, "покажи": true, "вход": true, "дължина": true,
    "тип": true, "низ": true, "число": true, "цяло": true,
    "реално": true, "булев": true, "корен": true, "абсолютна": true,
    "закръгляй": true, "макс": true, "мин": true, "сума": true
  };

  // Operators
  var operators = /[+\-*/%=<>!&|^~?:]/;

  // String delimiters
  var stringDelimiters = /["'`]/;

  function tokenBase(stream, state) {
    // Whitespace
    if (stream.eatSpace()) return null;

    // Comments
    if (stream.match(/\/\//)) {
      stream.skipToEnd();
      return "comment";
    }
    if (stream.match(/\/\*/)) {
      state.tokenize = tokenComment;
      return tokenComment(stream, state);
    }

    // Strings
    if (stream.match(stringDelimiters)) {
      state.tokenize = tokenString;
      return tokenString(stream, state);
    }

    // Numbers
    if (stream.match(/^\d+(\.\d+)?/)) return "number";

    // Identifiers and keywords
    if (stream.match(/^[а-яА-Я_][а-яА-Я_0-9]*/)) {
      var word = stream.current();
      if (keywords.hasOwnProperty(word)) return "keyword";
      if (builtins.hasOwnProperty(word)) return "builtin";
      return "variable";
    }

    // Operators
    if (stream.match(operators)) return "operator";

    // Punctuation
    if (stream.match(/[{}()[\].,;]/)) return "punctuation";

    // Unknown
    stream.next();
    return null;
  }

  function tokenString(stream, state) {
    var escaped = false;
    while (!stream.eol()) {
      if (!escaped && stream.match(stringDelimiters)) {
        state.tokenize = tokenBase;
        return "string";
      }
      escaped = !escaped && stream.peek() == "\\";
      stream.next();
    }
    return "string";
  }

  function tokenComment(stream, state) {
    var maybeEnd = false;
    while (!stream.eol()) {
      if (maybeEnd && stream.match(/\*\//)) {
        state.tokenize = tokenBase;
        break;
      }
      maybeEnd = stream.peek() == "*";
      stream.next();
    }
    return "comment";
  }

  return {
    startState: function() {
      return {
        tokenize: tokenBase,
        indentLevel: 0
      };
    },

    token: function(stream, state) {
      if (stream.eatSpace()) return null;
      var style = state.tokenize(stream, state);
      return style;
    },

    indent: function(state, textAfter) {
      var indentUnit = config.indentUnit || 4;
      var indentLevel = state.indentLevel || 0;
      
      // Increase indent for block keywords
      if (textAfter.match(/^(ако|докато|за|функция|клас|иначе)/)) {
        return (indentLevel + 1) * indentUnit;
      }
      
      // Decrease indent for end keywords
      if (textAfter.match(/^(край|иначе)/)) {
        return Math.max(0, (indentLevel - 1) * indentUnit);
      }
      
      return indentLevel * indentUnit;
    }
  };
});

CodeMirror.defineMIME("text/x-zhar", "zhar");

});

