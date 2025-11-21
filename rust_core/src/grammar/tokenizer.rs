//! Zero-copy tokenizer with &str/Bytes scanning
//!
//! This module provides a high-performance tokenizer that uses zero-copy
//! string scanning with #[inline] optimizations.

use crate::bulgarian_support::BulgarianKeywords;
use crate::grammar::errors::{Span, GrammarError};
use crate::unicode_utils::{normalize_to_nfc, is_unicode_identifier_start, is_unicode_identifier_continue};
#[cfg(feature = "grammar")]
use bytes::Bytes;
use std::str;

// Conditional type alias for Bytes to avoid lifetime issues
#[allow(dead_code)]
#[cfg(feature = "grammar")]
type BytesType = Bytes;
#[allow(dead_code)]
#[cfg(not(feature = "grammar"))]
type BytesType = ();

/// Token kind enumeration
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TokenKind {
    // Keywords
    If,
    Else,
    ElseIf,
    Then,
    While,
    For,
    In,
    Func,
    Return,
    End,
    Let,
    Const,
    Print,
    
    // Operators
    Plus,
    Minus,
    Multiply,
    Divide,
    Modulo,
    Equals,
    NotEquals,
    LessThan,
    GreaterThan,
    LessThanOrEqual,
    GreaterThanOrEqual,
    And,
    Or,
    Not,
    
    // Literals
    Number,
    String,
    Boolean,
    Null,
    
    // Identifiers
    Identifier,
    
    // Punctuation
    LeftParen,
    RightParen,
    LeftBrace,
    RightBrace,
    LeftBracket,
    RightBracket,
    Comma,
    Semicolon,
    Colon,
    Dot,
    
    // Special
    Eof,
    Error,
}

/// Token with span information
#[derive(Debug, Clone)]
pub struct Token {
    pub kind: TokenKind,
    pub span: Span,
    pub value: String,
}

impl Token {
    /// Create new token
    #[inline]
    pub fn new(kind: TokenKind, span: Span, value: String) -> Self {
        Self { kind, span, value }
    }
    
    /// Create EOF token
    #[inline]
    pub fn eof(span: Span) -> Self {
        Self {
            kind: TokenKind::Eof,
            span,
            value: String::new(),
        }
    }
}

/// Zero-copy tokenizer with &str/Bytes scanning
pub struct Tokenizer<'a> {
    source: &'a str,
    #[cfg(feature = "grammar")]
    bytes: BytesType,
    position: usize,
    line: usize,
    column: usize,
    keywords: BulgarianKeywords,
}

impl<'a> Tokenizer<'a> {
    /// Create new tokenizer
    #[inline]
    pub fn new(source: &'a str) -> Self {
        Self {
            source,
            #[cfg(feature = "grammar")]
            bytes: Bytes::copy_from_slice(source.as_bytes()),
            position: 0,
            line: 1,
            column: 1,
            keywords: BulgarianKeywords::new(),
        }
    }
    
    /// Tokenize source code
    pub fn tokenize(&mut self) -> Result<Vec<Token>, GrammarError> {
        let mut tokens = Vec::new();
        
        while !self.is_at_end() {
            let _start_pos = self.position;
            let start_line = self.line;
            let start_col = self.column;
            
            let token = self.next_token()?;
            let span = Span::new(start_line, start_col, self.line, self.column);
            
            tokens.push(Token::new(token.kind, span, token.value));
        }
        
        // Add EOF token
        let eof_span = Span::new(self.line, self.column, self.line, self.column);
        tokens.push(Token::eof(eof_span));
        
        Ok(tokens)
    }
    
    /// Get next token
    #[inline]
    fn next_token(&mut self) -> Result<Token, GrammarError> {
        self.skip_whitespace();
        
        if self.is_at_end() {
            return Ok(Token::eof(Span::new(self.line, self.column, self.line, self.column)));
        }
        
        let start_pos = self.position;
        let start_line = self.line;
        let start_col = self.column;
        
        let ch = self.advance();
        
        let kind = match ch {
            '+' => TokenKind::Plus,
            '-' => TokenKind::Minus,
            '*' => TokenKind::Multiply,
            '/' => {
                if self.peek() == '/' {
                    // Comment
                    self.skip_comment();
                    return self.next_token();
                }
                TokenKind::Divide
            }
            '%' => TokenKind::Modulo,
            '#' => {
                // Comment до края на реда
                self.skip_comment();
                return self.next_token();
            }
            '(' => {
                // Проверяваме за (* коментар *)
                if self.peek() == '*' {
                    self.skip_block_comment()?;
                    return self.next_token();
                }
                TokenKind::LeftParen
            }
            '=' => {
                if self.peek() == '=' {
                    self.advance();
                    TokenKind::Equals
                } else {
                    TokenKind::Equals
                }
            }
            '!' => {
                if self.peek() == '=' {
                    self.advance();
                    TokenKind::NotEquals
                } else {
                    TokenKind::Not
                }
            }
            '<' => {
                if self.peek() == '=' {
                    self.advance();
                    TokenKind::LessThanOrEqual
                } else {
                    TokenKind::LessThan
                }
            }
            '>' => {
                if self.peek() == '=' {
                    self.advance();
                    TokenKind::GreaterThanOrEqual
                } else {
                    TokenKind::GreaterThan
                }
            }
            ')' => TokenKind::RightParen,
            '{' => TokenKind::LeftBrace,
            '}' => TokenKind::RightBrace,
            '[' => TokenKind::LeftBracket,
            ']' => TokenKind::RightBracket,
            ',' => TokenKind::Comma,
            ';' => TokenKind::Semicolon,
            ':' => TokenKind::Colon,
            '.' => TokenKind::Dot,
            '"' => return self.string(),
            '0'..='9' => return self.number(),
            // Unicode-осведомена проверка за идентификатори
            // Не разчитаме на isalpha/isalnum - използваме собствени Unicode функции
            ch if is_unicode_identifier_start(ch) => return self.identifier_or_keyword(),
            _ => {
                return Err(GrammarError::unexpected_char(
                    ch,
                    Span::new(start_line, start_col, self.line, self.column),
                ));
            }
        };
        
        let value = self.source[start_pos..self.position].to_string();
        let span = Span::new(start_line, start_col, self.line, self.column);
        
        Ok(Token::new(kind, span, value))
    }
    
    /// Scan identifier or keyword
    /// 
    /// Не разчита на isalpha/isalnum - използва Unicode функции.
    /// Поддържа NFC нормализация и фразови ключови думи.
    #[inline]
    fn identifier_or_keyword(&mut self) -> Result<Token, GrammarError> {
        let start_pos = self.position;
        let start_line = self.line;
        let start_col = self.column;
        
        // Четем идентификатор използвайки Unicode функции
        // Не разчитаме на is_alphanumeric() - използваме is_unicode_identifier_continue()
        while !self.is_at_end() {
            let ch = self.peek_char();
            if is_unicode_identifier_continue(ch) {
                self.advance();
            } else {
                break;
            }
        }
        
        let value = self.source[start_pos..self.position].to_string();
        
        // Нормализирай до NFC преди проверка за ключова дума
        let normalized_value = normalize_to_nfc(&value);
        
        // Check if it's a keyword (използвай нормализираната стойност)
        let kind = if self.keywords.is_keyword(&normalized_value) {
            match normalized_value.as_str() {
                "ако" => TokenKind::If,
                "иначе" => TokenKind::Else,
                "иначе_ако" => TokenKind::ElseIf,
                "тогава" => TokenKind::Then,
                "докато" => TokenKind::While,
                "за" => TokenKind::For,
                "в" => TokenKind::In,
                "функция" => TokenKind::Func,
                "връщай" => TokenKind::Return,
                "дай" => TokenKind::Return,  // Синоним на връщай
                "край" => TokenKind::End,
                "нека" => TokenKind::Let,
                "променлива" => TokenKind::Let,  // Синоним на нека
                "константа" => TokenKind::Const,
                "печат" => TokenKind::Print,
                _ => TokenKind::Identifier,
            }
        } else {
            TokenKind::Identifier
        };
        
        let span = Span::new(start_line, start_col, self.line, self.column);
        Ok(Token::new(kind, span, value))
    }
    
    /// Scan number literal
    #[inline]
    fn number(&mut self) -> Result<Token, GrammarError> {
        let start_pos = self.position - 1;
        let start_line = self.line;
        let start_col = self.column - 1;
        
        while self.is_digit() {
            self.advance();
        }
        
        // Optional decimal point
        if self.peek() == '.' && self.is_digit_at(1) {
            self.advance(); // consume '.'
            while self.is_digit() {
                self.advance();
            }
        }
        
        let value = self.source[start_pos..self.position].to_string();
        let span = Span::new(start_line, start_col, self.line, self.column);
        
        Ok(Token::new(TokenKind::Number, span, value))
    }
    
    /// Scan string literal
    #[inline]
    fn string(&mut self) -> Result<Token, GrammarError> {
        let start_pos = self.position;
        let start_line = self.line;
        let start_col = self.column;
        
        while self.peek() != '"' && !self.is_at_end() {
            if self.peek() == '\n' {
                self.line += 1;
                self.column = 1;
            }
            self.advance();
        }
        
        if self.is_at_end() {
            return Err(GrammarError::unterminated_string(
                Span::new(start_line, start_col, self.line, self.column),
            ));
        }
        
        // Consume closing quote
        self.advance();
        
        let value = self.source[start_pos..self.position - 1].to_string();
        let span = Span::new(start_line, start_col, self.line, self.column);
        
        Ok(Token::new(TokenKind::String, span, value))
    }
    
    /// Skip whitespace
    #[inline]
    fn skip_whitespace(&mut self) {
        while !self.is_at_end() {
            match self.peek_char() {
                ' ' | '\r' | '\t' => {
                    self.advance();
                }
                '\n' => {
                    self.line += 1;
                    self.column = 1;
                    self.advance();
                }
                _ => break,
            }
        }
    }
    
    /// Skip comment (до края на реда)
    #[inline]
    fn skip_comment(&mut self) {
        while self.peek() != '\n' && !self.is_at_end() {
            self.advance();
        }
    }
    
    /// Skip block comment (* ... *)
    #[inline]
    fn skip_block_comment(&mut self) -> Result<(), GrammarError> {
        // Вече сме на (*, трябва да консумираме * и да търсим *)
        self.advance(); // консумираме *
        
        while !self.is_at_end() {
            if self.peek() == '*' {
                self.advance();
                if self.peek() == ')' {
                    self.advance(); // консумираме )
                    return Ok(());
                }
            } else {
                if self.peek() == '\n' {
                    self.line += 1;
                    self.column = 1;
                }
                self.advance();
            }
        }
        
        Err(GrammarError::unterminated_comment(
            Span::new(self.line, self.column, self.line, self.column),
        ))
    }
    
    /// Check if at end
    #[inline]
    fn is_at_end(&self) -> bool {
        #[cfg(feature = "grammar")]
        {
            self.position >= self.bytes.len()
        }
        #[cfg(not(feature = "grammar"))]
        {
            self.position >= self.source.len()
        }
    }
    
    /// Advance position
    #[inline]
    fn advance(&mut self) -> char {
        if self.is_at_end() {
            return '\0';
        }
        
        let ch = self.peek_char();
        self.position += ch.len_utf8();
        self.column += 1;
        ch
    }
    
    /// Peek next character
    #[inline]
    fn peek(&self) -> char {
        self.peek_at(0)
    }
    
    /// Peek character at offset
    #[inline]
    fn peek_at(&self, offset: usize) -> char {
        #[cfg(feature = "grammar")]
        let is_at_end = self.position + offset >= self.bytes.len();
        #[cfg(not(feature = "grammar"))]
        let is_at_end = self.position + offset >= self.source.len();
        if is_at_end {
            return '\0';
        }
        
        #[cfg(feature = "grammar")]
        {
            let byte = self.bytes[self.position + offset];
            char::from(byte)
        }
        #[cfg(not(feature = "grammar"))]
        {
            self.source.chars().nth(self.position + offset).unwrap_or('\0')
        }
    }
    
    /// Peek character (UTF-8 aware)
    #[inline]
    fn peek_char(&self) -> char {
        if self.is_at_end() {
            return '\0';
        }
        
        // Use source string for UTF-8 safety
        let remaining = &self.source[self.position..];
        remaining.chars().next().unwrap_or('\0')
    }
    
    /// Check if character is digit
    /// 
    /// Забележка: За Unicode цифри, използвай char::is_numeric()
    /// За сега поддържаме само ASCII цифри за числа
    #[inline]
    fn is_digit(&self) -> bool {
        !self.is_at_end() && self.peek_char().is_ascii_digit()
    }
    
    /// Check if character at offset is digit
    #[inline]
    fn is_digit_at(&self, offset: usize) -> bool {
        let ch = self.peek_at(offset);
        ch.is_ascii_digit()
    }
    
    // Забележка: is_alphanumeric() и is_bulgarian_char() са премахнати
    // Използваме unicode_utils::is_unicode_identifier_continue() вместо това
}

