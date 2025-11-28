// Package lexer provides lexical analysis for ЖАР.
// Cyrillic Core Hardening 3.0.2
//
// Features:
// - Full UTF-8 support with rune iteration
// - XID identifier validation (UAX #31)
// - Bulgarian keyword recognition
// - Confusable detection (UTS #39)
package lexer

import (
	"fmt"
	"strings"
	"unicode"
	"unicode/utf8"
)

// TokenKind represents the type of a token.
type TokenKind int

const (
	// Literals
	TokenNumber TokenKind = iota
	TokenString
	TokenIdentifier
	TokenBoolean

	// Keywords
	TokenKwНека
	TokenKwПечат
	TokenKwАко
	TokenKwТогава
	TokenKwИначе
	TokenKwИначеАко
	TokenKwДокато
	TokenKwЗа
	TokenKwВ
	TokenKwФункция
	TokenKwВръщай
	TokenKwКрай
	TokenKwИ
	TokenKwИли
	TokenKwНе
	TokenKwИстина
	TokenKwЛъжа
	TokenKwКлас
	TokenKwНов
	TokenKwМоя
	TokenKwКонстанта
	TokenKwИмпортирай
	TokenKwОт
	TokenKwДо
	TokenKwПрекъсни
	TokenKwПродължи
	TokenKwОпитай
	TokenKwХвани
	TokenKwНакрая
	TokenKwНеопределено
	TokenKwНищо

	// Operators
	TokenPlus
	TokenMinus
	TokenMultiply
	TokenDivide
	TokenModulo
	TokenAssign
	TokenEqual
	TokenNotEqual
	TokenLess
	TokenLessEqual
	TokenGreater
	TokenGreaterEqual
	TokenAnd
	TokenOr
	TokenNot

	// Symbols
	TokenLParen
	TokenRParen
	TokenLBrace
	TokenRBrace
	TokenLBracket
	TokenRBracket
	TokenComma
	TokenSemicolon
	TokenColon
	TokenDot
	TokenArrow

	// Special
	TokenEOF
	TokenError
)

// Token represents a lexical token.
type Token struct {
	Kind   TokenKind
	Value  string
	Line   int
	Column int
	Offset int
}

// String returns a string representation of the token.
func (t Token) String() string {
	return fmt.Sprintf("Token{%v, %q, line=%d, col=%d}", t.Kind, t.Value, t.Line, t.Column)
}

// Keywords maps Bulgarian keywords to their token kinds.
var Keywords = map[string]TokenKind{
	"нека":        TokenKwНека,
	"печат":       TokenKwПечат,
	"покажи":      TokenKwПечат, // Alias
	"ако":         TokenKwАко,
	"когато":      TokenKwАко, // Alias
	"щом":         TokenKwАко, // Alias
	"тогава":      TokenKwТогава,
	"иначе":       TokenKwИначе,
	"инак":        TokenKwИначе,       // Alias
	"иначе_ако":   TokenKwИначеАко,
	"докато":      TokenKwДокато,
	"повтаряй":    TokenKwДокато, // Alias
	"за":          TokenKwЗа,
	"в":           TokenKwВ,
	"във":         TokenKwВ, // Alias
	"функция":     TokenKwФункция,
	"процедура":   TokenKwФункция, // Alias
	"подпрограма": TokenKwФункция, // Alias
	"връщай":      TokenKwВръщай,
	"край":        TokenKwКрай,
	"крайфункция": TokenKwКрай,
	"крайако":     TokenKwКрай,
	"крайдокато":  TokenKwКрай,
	"и":           TokenKwИ,
	"или":         TokenKwИли,
	"не":          TokenKwНе,
	"истина":      TokenKwИстина,
	"вярно":       TokenKwИстина,
	"лъжа":        TokenKwЛъжа,
	"невярно":     TokenKwЛъжа,
	"клас":        TokenKwКлас,
	"класа":       TokenKwКлас, // Alias
	"нов":         TokenKwНов,
	"моя":         TokenKwМоя,
	"себе_си":     TokenKwМоя, // Alias
	"константа":   TokenKwКонстанта,
	"импортирай":  TokenKwИмпортирай,
	"от":          TokenKwОт,
	"до":          TokenKwДо,
	"прекъсни":    TokenKwПрекъсни,
	"продължи":    TokenKwПродължи,
	"опитай":      TokenKwОпитай,
	"хвани":       TokenKwХвани,
	"накрая":      TokenKwНакрая,
	"неопределено": TokenKwНеопределено,
	"нищо":        TokenKwНищо,
}

// Lexer performs lexical analysis on ЖАР source code.
type Lexer struct {
	source []rune
	pos    int
	line   int
	column int
	errors []string
}

// NewLexer creates a new lexer for the given source code.
func NewLexer(source string) *Lexer {
	return &Lexer{
		source: []rune(source), // Convert to runes for proper Unicode iteration
		pos:    0,
		line:   1,
		column: 1,
		errors: nil,
	}
}

// Tokenize tokenizes the entire source and returns all tokens.
func (l *Lexer) Tokenize() []Token {
	var tokens []Token

	for {
		token := l.NextToken()
		tokens = append(tokens, token)
		if token.Kind == TokenEOF || token.Kind == TokenError {
			break
		}
	}

	return tokens
}

// NextToken returns the next token from the source.
func (l *Lexer) NextToken() Token {
	l.skipWhitespaceAndComments()

	if l.isAtEnd() {
		return l.makeToken(TokenEOF, "")
	}

	r := l.current()
	startLine := l.line
	startColumn := l.column
	startOffset := l.pos

	// Numbers
	if unicode.IsDigit(r) {
		return l.scanNumber()
	}

	// Strings
	if r == '"' || r == '\'' {
		return l.scanString(r)
	}

	// Identifiers and keywords (using XID properties)
	if IsXIDStart(r) {
		return l.scanIdentifier()
	}

	// Single-character tokens
	l.advance()

	switch r {
	case '+':
		return l.makeTokenAt(TokenPlus, "+", startLine, startColumn, startOffset)
	case '-':
		if l.match('>') {
			return l.makeTokenAt(TokenArrow, "->", startLine, startColumn, startOffset)
		}
		return l.makeTokenAt(TokenMinus, "-", startLine, startColumn, startOffset)
	case '*':
		return l.makeTokenAt(TokenMultiply, "*", startLine, startColumn, startOffset)
	case '/':
		return l.makeTokenAt(TokenDivide, "/", startLine, startColumn, startOffset)
	case '%':
		return l.makeTokenAt(TokenModulo, "%", startLine, startColumn, startOffset)
	case '=':
		if l.match('=') {
			return l.makeTokenAt(TokenEqual, "==", startLine, startColumn, startOffset)
		}
		return l.makeTokenAt(TokenAssign, "=", startLine, startColumn, startOffset)
	case '!':
		if l.match('=') {
			return l.makeTokenAt(TokenNotEqual, "!=", startLine, startColumn, startOffset)
		}
		return l.makeTokenAt(TokenNot, "!", startLine, startColumn, startOffset)
	case '<':
		if l.match('=') {
			return l.makeTokenAt(TokenLessEqual, "<=", startLine, startColumn, startOffset)
		}
		return l.makeTokenAt(TokenLess, "<", startLine, startColumn, startOffset)
	case '>':
		if l.match('=') {
			return l.makeTokenAt(TokenGreaterEqual, ">=", startLine, startColumn, startOffset)
		}
		return l.makeTokenAt(TokenGreater, ">", startLine, startColumn, startOffset)
	case '&':
		if l.match('&') {
			return l.makeTokenAt(TokenAnd, "&&", startLine, startColumn, startOffset)
		}
	case '|':
		if l.match('|') {
			return l.makeTokenAt(TokenOr, "||", startLine, startColumn, startOffset)
		}
	case '(':
		return l.makeTokenAt(TokenLParen, "(", startLine, startColumn, startOffset)
	case ')':
		return l.makeTokenAt(TokenRParen, ")", startLine, startColumn, startOffset)
	case '{':
		return l.makeTokenAt(TokenLBrace, "{", startLine, startColumn, startOffset)
	case '}':
		return l.makeTokenAt(TokenRBrace, "}", startLine, startColumn, startOffset)
	case '[':
		return l.makeTokenAt(TokenLBracket, "[", startLine, startColumn, startOffset)
	case ']':
		return l.makeTokenAt(TokenRBracket, "]", startLine, startColumn, startOffset)
	case ',':
		return l.makeTokenAt(TokenComma, ",", startLine, startColumn, startOffset)
	case ';':
		return l.makeTokenAt(TokenSemicolon, ";", startLine, startColumn, startOffset)
	case ':':
		return l.makeTokenAt(TokenColon, ":", startLine, startColumn, startOffset)
	case '.':
		return l.makeTokenAt(TokenDot, ".", startLine, startColumn, startOffset)
	}

	// Unknown character
	l.errors = append(l.errors, fmt.Sprintf("Непознат символ '%c' на ред %d, колона %d", r, startLine, startColumn))
	return l.makeTokenAt(TokenError, string(r), startLine, startColumn, startOffset)
}

func (l *Lexer) scanNumber() Token {
	startLine := l.line
	startColumn := l.column
	startOffset := l.pos

	var value strings.Builder
	hasDot := false

	for !l.isAtEnd() {
		r := l.current()
		if unicode.IsDigit(r) {
			value.WriteRune(r)
			l.advance()
		} else if r == '.' && !hasDot {
			value.WriteRune(r)
			hasDot = true
			l.advance()
		} else {
			break
		}
	}

	return l.makeTokenAt(TokenNumber, value.String(), startLine, startColumn, startOffset)
}

func (l *Lexer) scanString(quote rune) Token {
	startLine := l.line
	startColumn := l.column
	startOffset := l.pos

	l.advance() // Skip opening quote

	var value strings.Builder

	for !l.isAtEnd() && l.current() != quote {
		r := l.current()
		if r == '\\' && !l.isAtEnd() {
			l.advance()
			escaped := l.current()
			switch escaped {
			case 'n':
				value.WriteRune('\n')
			case 't':
				value.WriteRune('\t')
			case 'r':
				value.WriteRune('\r')
			case '\\':
				value.WriteRune('\\')
			case '"':
				value.WriteRune('"')
			case '\'':
				value.WriteRune('\'')
			default:
				value.WriteRune(escaped)
			}
			l.advance()
		} else if r == '\n' {
			l.line++
			l.column = 1
			value.WriteRune(r)
			l.advance()
		} else {
			value.WriteRune(r)
			l.advance()
		}
	}

	if l.isAtEnd() {
		l.errors = append(l.errors, fmt.Sprintf("Незатворен string на ред %d", startLine))
		return l.makeTokenAt(TokenError, value.String(), startLine, startColumn, startOffset)
	}

	l.advance() // Skip closing quote
	return l.makeTokenAt(TokenString, value.String(), startLine, startColumn, startOffset)
}

func (l *Lexer) scanIdentifier() Token {
	startLine := l.line
	startColumn := l.column
	startOffset := l.pos

	var value strings.Builder

	// First character (must be XID_Start)
	value.WriteRune(l.current())
	l.advance()

	// Continue with XID_Continue characters
	for !l.isAtEnd() && IsXIDContinue(l.current()) {
		value.WriteRune(l.current())
		l.advance()
	}

	text := value.String()

	// Check for keywords
	if kind, ok := Keywords[text]; ok {
		// Special case for boolean keywords
		if kind == TokenKwИстина || kind == TokenKwЛъжа {
			return l.makeTokenAt(TokenBoolean, text, startLine, startColumn, startOffset)
		}
		return l.makeTokenAt(kind, text, startLine, startColumn, startOffset)
	}

	return l.makeTokenAt(TokenIdentifier, text, startLine, startColumn, startOffset)
}

func (l *Lexer) skipWhitespaceAndComments() {
	for !l.isAtEnd() {
		r := l.current()

		if r == ' ' || r == '\t' || r == '\r' {
			l.advance()
		} else if r == '\n' {
			l.line++
			l.column = 1
			l.pos++
		} else if r == '#' {
			// Line comment
			for !l.isAtEnd() && l.current() != '\n' {
				l.advance()
			}
		} else {
			break
		}
	}
}

func (l *Lexer) isAtEnd() bool {
	return l.pos >= len(l.source)
}

func (l *Lexer) current() rune {
	if l.isAtEnd() {
		return 0
	}
	return l.source[l.pos]
}

func (l *Lexer) advance() {
	if !l.isAtEnd() {
		l.pos++
		l.column++
	}
}

func (l *Lexer) match(expected rune) bool {
	if l.isAtEnd() || l.current() != expected {
		return false
	}
	l.advance()
	return true
}

func (l *Lexer) makeToken(kind TokenKind, value string) Token {
	return Token{
		Kind:   kind,
		Value:  value,
		Line:   l.line,
		Column: l.column,
		Offset: l.pos,
	}
}

func (l *Lexer) makeTokenAt(kind TokenKind, value string, line, column, offset int) Token {
	return Token{
		Kind:   kind,
		Value:  value,
		Line:   line,
		Column: column,
		Offset: offset,
	}
}

// Errors returns any errors encountered during lexing.
func (l *Lexer) Errors() []string {
	return l.errors
}

// HasErrors returns true if any errors occurred during lexing.
func (l *Lexer) HasErrors() bool {
	return len(l.errors) > 0
}

// ByteOffsetToRuneOffset converts a byte offset to a rune offset.
func ByteOffsetToRuneOffset(s string, byteOffset int) int {
	return utf8.RuneCountInString(s[:byteOffset])
}

// RuneOffsetToByteOffset converts a rune offset to a byte offset.
func RuneOffsetToByteOffset(s string, runeOffset int) int {
	offset := 0
	for i := 0; i < runeOffset && offset < len(s); i++ {
		_, size := utf8.DecodeRuneInString(s[offset:])
		offset += size
	}
	return offset
}

