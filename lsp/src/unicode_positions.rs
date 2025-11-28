//! Unicode позиции за LSP – Cyrillic Core Hardening 3.0.2
//!
//! LSP протоколът използва UTF-16 code units за позиции.
//! Кирилицата е в BMP (Basic Multilingual Plane), така че
//! 1 кирилски символ = 1 UTF-16 code unit = 2 UTF-8 bytes.
//!
//! Този модул осигурява коректни конвертирания между:
//! - UTF-8 byte offsets (вътрешно представяне)
//! - UTF-16 code units (LSP позиции)
//! - Grapheme clusters (визуални колони)

/// Конвертира UTF-8 byte offset към UTF-16 code unit offset.
///
/// За кирилица (BMP символи): 1 code point = 1 UTF-16 code unit.
/// За символи извън BMP (напр. emoji): 1 code point = 2 UTF-16 code units.
///
/// # Arguments
///
/// * `text` - UTF-8 текст
/// * `utf8_offset` - Позиция в bytes
///
/// # Returns
///
/// UTF-16 code unit offset
pub fn utf8_offset_to_utf16(text: &str, utf8_offset: usize) -> usize {
    let prefix = &text[..utf8_offset.min(text.len())];
    prefix.encode_utf16().count()
}

/// Конвертира UTF-16 code unit offset към UTF-8 byte offset.
///
/// # Arguments
///
/// * `text` - UTF-8 текст
/// * `utf16_offset` - Позиция в UTF-16 code units
///
/// # Returns
///
/// UTF-8 byte offset
pub fn utf16_offset_to_utf8(text: &str, utf16_offset: usize) -> usize {
    let mut utf16_count = 0;
    let mut utf8_offset = 0;
    
    for ch in text.chars() {
        if utf16_count >= utf16_offset {
            break;
        }
        
        // BMP символи (включително кирилица) = 1 UTF-16 code unit
        // Non-BMP символи = 2 UTF-16 code units (surrogate pair)
        let utf16_len = ch.len_utf16();
        utf16_count += utf16_len;
        utf8_offset += ch.len_utf8();
    }
    
    utf8_offset
}

/// Конвертира колона в ред от UTF-8 chars към UTF-16 code units.
///
/// # Arguments
///
/// * `line` - Текст на реда
/// * `char_column` - Колона в chars (0-базирана)
///
/// # Returns
///
/// Колона в UTF-16 code units
pub fn char_column_to_utf16(line: &str, char_column: usize) -> usize {
    line.chars()
        .take(char_column)
        .map(|ch| ch.len_utf16())
        .sum()
}

/// Конвертира колона от UTF-16 code units към chars.
///
/// # Arguments
///
/// * `line` - Текст на реда
/// * `utf16_column` - Колона в UTF-16 code units (0-базирана)
///
/// # Returns
///
/// Колона в chars
pub fn utf16_column_to_char(line: &str, utf16_column: usize) -> usize {
    let mut utf16_count = 0;
    let mut char_count = 0;
    
    for ch in line.chars() {
        if utf16_count >= utf16_column {
            break;
        }
        utf16_count += ch.len_utf16();
        char_count += 1;
    }
    
    char_count
}

/// Намира реда и колоната за byte offset.
///
/// # Arguments
///
/// * `text` - UTF-8 текст
/// * `byte_offset` - Позиция в bytes
///
/// # Returns
///
/// (line, utf16_column) - 0-базирани
pub fn byte_offset_to_line_column(text: &str, byte_offset: usize) -> (usize, usize) {
    let mut line = 0;
    let mut line_start = 0;
    
    for (i, ch) in text.char_indices() {
        if i >= byte_offset {
            break;
        }
        if ch == '\n' {
            line += 1;
            line_start = i + 1;
        }
    }
    
    let column_text = &text[line_start..byte_offset.min(text.len())];
    let utf16_column = column_text.encode_utf16().count();
    
    (line, utf16_column)
}

/// LSP Position с коректно UTF-16 конвертиране.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct LspPosition {
    pub line: u32,
    pub character: u32, // UTF-16 code units
}

impl LspPosition {
    /// Създава позиция от ред и char колона.
    pub fn from_line_char(line: usize, char_column: usize, line_text: &str) -> Self {
        let utf16_column = char_column_to_utf16(line_text, char_column);
        Self {
            line: line as u32,
            character: utf16_column as u32,
        }
    }
    
    /// Създава позиция от byte offset в текст.
    pub fn from_byte_offset(text: &str, byte_offset: usize) -> Self {
        let (line, utf16_column) = byte_offset_to_line_column(text, byte_offset);
        Self {
            line: line as u32,
            character: utf16_column as u32,
        }
    }
    
    /// Конвертира към tower_lsp Position.
    pub fn to_lsp_position(self) -> tower_lsp::lsp_types::Position {
        tower_lsp::lsp_types::Position {
            line: self.line,
            character: self.character,
        }
    }
}

/// LSP Range с коректно UTF-16 конвертиране.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct LspRange {
    pub start: LspPosition,
    pub end: LspPosition,
}

impl LspRange {
    /// Създава range от byte offsets.
    pub fn from_byte_offsets(text: &str, start_offset: usize, end_offset: usize) -> Self {
        Self {
            start: LspPosition::from_byte_offset(text, start_offset),
            end: LspPosition::from_byte_offset(text, end_offset),
        }
    }
    
    /// Конвертира към tower_lsp Range.
    pub fn to_lsp_range(self) -> tower_lsp::lsp_types::Range {
        tower_lsp::lsp_types::Range {
            start: self.start.to_lsp_position(),
            end: self.end.to_lsp_position(),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_cyrillic_utf16_conversion() {
        let text = "нека";  // 4 Cyrillic chars = 4 UTF-16 code units = 8 UTF-8 bytes
        
        // Each Cyrillic char is 2 UTF-8 bytes but 1 UTF-16 code unit
        assert_eq!(utf8_offset_to_utf16(text, 0), 0);
        assert_eq!(utf8_offset_to_utf16(text, 2), 1);  // After 'н'
        assert_eq!(utf8_offset_to_utf16(text, 4), 2);  // After 'е'
        assert_eq!(utf8_offset_to_utf16(text, 6), 3);  // After 'к'
        assert_eq!(utf8_offset_to_utf16(text, 8), 4);  // After 'а'
    }

    #[test]
    fn test_utf16_to_utf8_conversion() {
        let text = "нека";
        
        assert_eq!(utf16_offset_to_utf8(text, 0), 0);
        assert_eq!(utf16_offset_to_utf8(text, 1), 2);
        assert_eq!(utf16_offset_to_utf8(text, 2), 4);
        assert_eq!(utf16_offset_to_utf8(text, 3), 6);
        assert_eq!(utf16_offset_to_utf8(text, 4), 8);
    }

    #[test]
    fn test_mixed_ascii_cyrillic() {
        let text = "let нека = 1";  // Mixed ASCII and Cyrillic
        
        // "let " = 4 UTF-16 code units = 4 UTF-8 bytes
        // "нека" = 4 UTF-16 code units = 8 UTF-8 bytes
        // " = 1" = 4 UTF-16 code units = 4 UTF-8 bytes
        
        assert_eq!(utf8_offset_to_utf16(text, 4), 4);   // After "let "
        assert_eq!(utf8_offset_to_utf16(text, 12), 8);  // After "нека"
    }

    #[test]
    fn test_lsp_position_from_byte_offset() {
        let text = "нека x = 1\nпечат x";
        
        // Line 0: "нека x = 1"
        // Line 1: "печат x"
        
        let pos = LspPosition::from_byte_offset(text, 0);
        assert_eq!(pos.line, 0);
        assert_eq!(pos.character, 0);
        
        // After first line + newline (8 + 6 = 14 UTF-8 bytes for "нека x = 1\n")
        let pos2 = LspPosition::from_byte_offset(text, 11); // Start of "печат"
        assert_eq!(pos2.line, 1);
        assert_eq!(pos2.character, 0);
    }
}

