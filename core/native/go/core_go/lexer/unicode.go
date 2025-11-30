// Package lexer provides Unicode-aware lexical analysis for ЖАР.
// Cyrillic Core Hardening 3.0.2
package lexer

import (
	"unicode"
)

// Script represents a Unicode script.
type Script int

const (
	ScriptCommon Script = iota
	ScriptLatin
	ScriptCyrillic
	ScriptOther
)

// IsCyrillic returns true if the rune is in a Cyrillic Unicode block.
func IsCyrillic(r rune) bool {
	return (r >= 0x0400 && r <= 0x04FF) || // Cyrillic
		(r >= 0x0500 && r <= 0x052F) || // Cyrillic Supplement
		(r >= 0x2DE0 && r <= 0x2DFF) || // Cyrillic Extended-A
		(r >= 0xA640 && r <= 0xA69F) || // Cyrillic Extended-B
		(r >= 0x1C80 && r <= 0x1C8F) // Cyrillic Extended-C
}

// IsLatinLetter returns true if the rune is a Latin letter.
func IsLatinLetter(r rune) bool {
	return (r >= 'A' && r <= 'Z') ||
		(r >= 'a' && r <= 'z') ||
		(r >= 0x00C0 && r <= 0x024F) // Latin Extended
}

// GetScript returns the script of a rune.
func GetScript(r rune) Script {
	if IsCyrillic(r) {
		return ScriptCyrillic
	}
	if IsLatinLetter(r) {
		return ScriptLatin
	}
	if unicode.IsDigit(r) || r == '_' {
		return ScriptCommon
	}
	return ScriptOther
}

// IsXIDStart returns true if the rune can start an identifier (UAX #31).
func IsXIDStart(r rune) bool {
	if r == '_' {
		return true
	}
	return unicode.IsLetter(r)
}

// IsXIDContinue returns true if the rune can continue an identifier (UAX #31).
func IsXIDContinue(r rune) bool {
	if r == '_' {
		return true
	}
	if unicode.IsLetter(r) || unicode.IsDigit(r) {
		return true
	}
	// Combining marks (Mn, Mc)
	if unicode.Is(unicode.Mn, r) || unicode.Is(unicode.Mc, r) {
		return true
	}
	return false
}

// IsValidIdentifier checks if a string is a valid identifier.
func IsValidIdentifier(s string) bool {
	if len(s) == 0 {
		return false
	}

	runes := []rune(s)

	// First character must be XID_Start
	if !IsXIDStart(runes[0]) {
		return false
	}

	// Rest must be XID_Continue
	for _, r := range runes[1:] {
		if !IsXIDContinue(r) {
			return false
		}
	}

	return true
}

// IsMixedScript checks if a string mixes different scripts (e.g., Cyrillic + Latin).
func IsMixedScript(s string) bool {
	hasCyrillic := false
	hasLatin := false

	for _, r := range s {
		script := GetScript(r)
		if script == ScriptCyrillic {
			hasCyrillic = true
		} else if script == ScriptLatin {
			hasLatin = true
		}
	}

	return hasCyrillic && hasLatin
}

// CyrillicToLatinConfusables maps Cyrillic characters to their Latin lookalikes.
var CyrillicToLatinConfusables = map[rune]rune{
	// Lowercase
	'а': 'a', // U+0430 -> U+0061
	'с': 'c', // U+0441 -> U+0063
	'е': 'e', // U+0435 -> U+0065
	'і': 'i', // U+0456 -> U+0069 (Ukrainian)
	'о': 'o', // U+043E -> U+006F
	'р': 'p', // U+0440 -> U+0070
	'х': 'x', // U+0445 -> U+0078
	'у': 'y', // U+0443 -> U+0079
	'ј': 'j', // U+0458 -> U+006A (Serbian)
	'ѕ': 's', // U+0455 -> U+0073 (Macedonian)
	// Uppercase
	'А': 'A', // U+0410 -> U+0041
	'В': 'B', // U+0412 -> U+0042
	'С': 'C', // U+0421 -> U+0043
	'Е': 'E', // U+0415 -> U+0045
	'Н': 'H', // U+041D -> U+0048
	'І': 'I', // U+0406 -> U+0049 (Ukrainian)
	'К': 'K', // U+041A -> U+004B
	'М': 'M', // U+041C -> U+004D
	'О': 'O', // U+041E -> U+004F
	'Р': 'P', // U+0420 -> U+0050
	'Т': 'T', // U+0422 -> U+0054
	'Х': 'X', // U+0425 -> U+0058
}

// IsConfusable returns true if the rune is a confusable character.
func IsConfusable(r rune) bool {
	_, ok := CyrillicToLatinConfusables[r]
	return ok
}

// HasConfusableChars checks if a string contains confusable characters.
func HasConfusableChars(s string) bool {
	for _, r := range s {
		if IsConfusable(r) {
			return true
		}
	}
	return false
}

// ConfusableInfo contains information about a confusable character.
type ConfusableInfo struct {
	Position   int
	Character  rune
	Script     Script
	Equivalent rune
}

// FindConfusables finds all confusable characters in a string.
func FindConfusables(s string) []ConfusableInfo {
	var result []ConfusableInfo

	for i, r := range s {
		if equiv, ok := CyrillicToLatinConfusables[r]; ok {
			result = append(result, ConfusableInfo{
				Position:   i,
				Character:  r,
				Script:     ScriptCyrillic,
				Equivalent: equiv,
			})
		}
	}

	return result
}

// SecurityCheckResult contains the result of an identifier security check.
type SecurityCheckResult struct {
	IsValid       bool
	Warning       string
	IsMixedScript bool
	Confusables   []ConfusableInfo
}

// CheckIdentifierSecurity performs security checks on an identifier.
// In strict mode, mixed script identifiers are rejected.
// Pure Cyrillic or pure Latin identifiers are always allowed (confusables
// are only a risk when scripts are mixed).
func CheckIdentifierSecurity(s string, strict bool) SecurityCheckResult {
	valid := IsValidIdentifier(s)
	mixed := IsMixedScript(s)
	confusables := FindConfusables(s)

	var warning string
	if len(confusables) > 0 && mixed {
		warning = "Внимание: идентификаторът съдържа confusable символи"
	}

	isValid := valid
	// In strict mode, only reject mixed script identifiers
	// Pure Cyrillic with confusables is OK (e.g., "променлива" has 'р', 'о', 'е', 'а')
	if strict && mixed {
		isValid = false
	}

	return SecurityCheckResult{
		IsValid:       isValid,
		Warning:       warning,
		IsMixedScript: mixed,
		Confusables:   confusables,
	}
}

