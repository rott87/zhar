package lexer

import (
	"testing"
)

func TestCyrillicIdentifiers(t *testing.T) {
	tests := []struct {
		name     string
		input    string
		expected []TokenKind
	}{
		{
			name:     "simple cyrillic identifier",
			input:    "променлива",
			expected: []TokenKind{TokenIdentifier, TokenEOF},
		},
		{
			name:     "cyrillic with underscore",
			input:    "моята_променлива",
			expected: []TokenKind{TokenIdentifier, TokenEOF},
		},
		{
			name:     "cyrillic with numbers",
			input:    "брой123",
			expected: []TokenKind{TokenIdentifier, TokenEOF},
		},
		{
			name:     "private identifier",
			input:    "_приватна",
			expected: []TokenKind{TokenIdentifier, TokenEOF},
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			lexer := NewLexer(tt.input)
			tokens := lexer.Tokenize()

			if len(tokens) != len(tt.expected) {
				t.Errorf("expected %d tokens, got %d", len(tt.expected), len(tokens))
				return
			}

			for i, token := range tokens {
				if token.Kind != tt.expected[i] {
					t.Errorf("token %d: expected kind %v, got %v", i, tt.expected[i], token.Kind)
				}
			}
		})
	}
}

func TestBulgarianKeywords(t *testing.T) {
	tests := []struct {
		input    string
		expected TokenKind
	}{
		{"нека", TokenKwНека},
		{"печат", TokenKwПечат},
		{"покажи", TokenKwПечат}, // Alias
		{"ако", TokenKwАко},
		{"когато", TokenKwАко}, // Alias
		{"иначе", TokenKwИначе},
		{"докато", TokenKwДокато},
		{"функция", TokenKwФункция},
		{"процедура", TokenKwФункция}, // Alias
		{"връщай", TokenKwВръщай},
		{"край", TokenKwКрай},
		{"и", TokenKwИ},
		{"или", TokenKwИли},
		{"не", TokenKwНе},
		{"клас", TokenKwКлас},
	}

	for _, tt := range tests {
		t.Run(tt.input, func(t *testing.T) {
			lexer := NewLexer(tt.input)
			tokens := lexer.Tokenize()

			if len(tokens) < 1 {
				t.Fatal("no tokens produced")
			}

			if tokens[0].Kind != tt.expected {
				t.Errorf("expected %v, got %v", tt.expected, tokens[0].Kind)
			}
		})
	}
}

func TestBooleanLiterals(t *testing.T) {
	tests := []struct {
		input string
		value string
	}{
		{"истина", "истина"},
		{"вярно", "вярно"},
		{"лъжа", "лъжа"},
		{"невярно", "невярно"},
	}

	for _, tt := range tests {
		t.Run(tt.input, func(t *testing.T) {
			lexer := NewLexer(tt.input)
			tokens := lexer.Tokenize()

			if tokens[0].Kind != TokenBoolean {
				t.Errorf("expected Boolean token, got %v", tokens[0].Kind)
			}
			if tokens[0].Value != tt.value {
				t.Errorf("expected value %q, got %q", tt.value, tokens[0].Value)
			}
		})
	}
}

func TestCyrillicStrings(t *testing.T) {
	input := `"Здравей, свят!"`
	lexer := NewLexer(input)
	tokens := lexer.Tokenize()

	if tokens[0].Kind != TokenString {
		t.Errorf("expected String token, got %v", tokens[0].Kind)
	}
	if tokens[0].Value != "Здравей, свят!" {
		t.Errorf("expected 'Здравей, свят!', got %q", tokens[0].Value)
	}
}

func TestCompleteProgram(t *testing.T) {
	input := `
нека име = "Иван"
нека възраст = 25

ако възраст >= 18 тогава
    печат "Пълнолетен"
иначе
    печат "Непълнолетен"
край
`

	lexer := NewLexer(input)
	tokens := lexer.Tokenize()

	if lexer.HasErrors() {
		t.Errorf("unexpected errors: %v", lexer.Errors())
	}

	// Check some key tokens
	expectedTokens := []TokenKind{
		TokenKwНека, TokenIdentifier, TokenAssign, TokenString,
		TokenKwНека, TokenIdentifier, TokenAssign, TokenNumber,
		TokenKwАко, TokenIdentifier, TokenGreaterEqual, TokenNumber, TokenKwТогава,
		TokenKwПечат, TokenString,
		TokenKwИначе,
		TokenKwПечат, TokenString,
		TokenKwКрай,
		TokenEOF,
	}

	if len(tokens) != len(expectedTokens) {
		t.Errorf("expected %d tokens, got %d", len(expectedTokens), len(tokens))
		for i, tok := range tokens {
			t.Logf("token %d: %v %q", i, tok.Kind, tok.Value)
		}
		return
	}

	for i, expected := range expectedTokens {
		if tokens[i].Kind != expected {
			t.Errorf("token %d: expected %v, got %v (%q)", i, expected, tokens[i].Kind, tokens[i].Value)
		}
	}
}

func TestUnicodeValidation(t *testing.T) {
	tests := []struct {
		name     string
		input    string
		expected bool
	}{
		{"cyrillic", "български", true},
		{"latin", "english", true},
		{"with_underscore", "моята_променлива", true},
		{"with_numbers", "идентификатор123", true},
		{"starts_with_underscore", "_приватно", true},
		{"starts_with_digit", "123начало", false},
		{"empty", "", false},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result := IsValidIdentifier(tt.input)
			if result != tt.expected {
				t.Errorf("IsValidIdentifier(%q) = %v, want %v", tt.input, result, tt.expected)
			}
		})
	}
}

func TestMixedScriptDetection(t *testing.T) {
	tests := []struct {
		input    string
		expected bool
	}{
		{"български", false},     // Only Cyrillic
		{"english", false},       // Only Latin
		{"число123", false},      // Cyrillic + digits (OK)
		{"myПроменлива", true},   // Latin + Cyrillic (mixed!)
	}

	for _, tt := range tests {
		t.Run(tt.input, func(t *testing.T) {
			result := IsMixedScript(tt.input)
			if result != tt.expected {
				t.Errorf("IsMixedScript(%q) = %v, want %v", tt.input, result, tt.expected)
			}
		})
	}
}

func TestConfusableDetection(t *testing.T) {
	// Test with Cyrillic 'а' (U+0430) that looks like Latin 'a'
	input := "dаta" // Contains Cyrillic 'а'

	if !HasConfusableChars(input) {
		t.Error("expected confusable chars to be detected")
	}

	confusables := FindConfusables(input)
	if len(confusables) != 1 {
		t.Errorf("expected 1 confusable, got %d", len(confusables))
		return
	}

	if confusables[0].Character != 'а' || confusables[0].Equivalent != 'a' {
		t.Errorf("expected 'а' -> 'a', got '%c' -> '%c'",
			confusables[0].Character, confusables[0].Equivalent)
	}
}

func TestSecurityCheck(t *testing.T) {
	tests := []struct {
		name   string
		input  string
		strict bool
		valid  bool
	}{
		{"pure_cyrillic", "променлива", false, true},
		{"pure_cyrillic_strict", "променлива", true, true},
		{"mixed_non_strict", "myПроменлива", false, true},
		{"mixed_strict", "myПроменлива", true, false},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result := CheckIdentifierSecurity(tt.input, tt.strict)
			if result.IsValid != tt.valid {
				t.Errorf("CheckIdentifierSecurity(%q, %v).IsValid = %v, want %v",
					tt.input, tt.strict, result.IsValid, tt.valid)
			}
		})
	}
}

