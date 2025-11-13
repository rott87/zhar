//! Symbol table за tracking на дефиниции и употреби в ЖАР код.
//!
//! Този модул предоставя структури за:
//! - Symbol дефиниции (функции, променливи, параметри)
//! - Symbol употреби (references)
//! - Scope management
//! - Go-to definition support

use tower_lsp::lsp_types::*;
use std::collections::HashMap;

/// Symbol информация
#[derive(Debug, Clone)]
pub struct Symbol {
    /// Име на символа
    pub name: String,
    /// Тип на символа (функция, променлива, параметър, и т.н.)
    pub kind: SymbolKind,
    /// Локация на дефиницията
    pub definition: Location,
    /// Локации на употребите
    #[allow(dead_code)]
    pub usages: Vec<Location>,
    /// Тип на символа (ако е известен)
    #[allow(dead_code)]
    pub symbol_type: Option<String>,
    /// Документация (ако има)
    #[allow(dead_code)]
    pub documentation: Option<String>,
}

/// Тип на символ
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SymbolKind {
    /// Функция
    Function,
    /// Променлива
    Variable,
    /// Параметър
    Parameter,
    /// Константа
    Constant,
    /// Клас
    Class,
    /// Модул
    Module,
}

impl From<SymbolKind> for tower_lsp::lsp_types::SymbolKind {
    fn from(kind: SymbolKind) -> Self {
        use tower_lsp::lsp_types::SymbolKind as LspSymbolKind;
        match kind {
            SymbolKind::Function => LspSymbolKind::FUNCTION,
            SymbolKind::Variable => LspSymbolKind::VARIABLE,
            SymbolKind::Parameter => LspSymbolKind::VARIABLE, // Параметрите са VARIABLE в LSP
            SymbolKind::Constant => LspSymbolKind::CONSTANT,
            SymbolKind::Class => LspSymbolKind::CLASS,
            SymbolKind::Module => LspSymbolKind::MODULE,
        }
    }
}

/// Symbol table за документ
#[derive(Debug, Default)]
pub struct SymbolTable {
    /// Символи по име
    symbols: HashMap<String, Symbol>,
    /// Символи по позиция (за quick lookup)
    symbols_by_position: HashMap<(u32, u32), String>,
}

impl SymbolTable {
    /// Създава нова symbol table
    pub fn new() -> Self {
        Self {
            symbols: HashMap::new(),
            symbols_by_position: HashMap::new(),
        }
    }
    
    /// Добавя символ
    pub fn add_symbol(&mut self, symbol: Symbol) {
        let name = symbol.name.clone();
        let position = (
            symbol.definition.range.start.line,
            symbol.definition.range.start.character,
        );
        
        self.symbols_by_position.insert(position, name.clone());
        self.symbols.insert(name, symbol);
    }
    
    /// Връща символ по име
    pub fn get_symbol(&self, name: &str) -> Option<&Symbol> {
        self.symbols.get(name)
    }
    
    /// Връща символ по позиция
    #[allow(dead_code)]
    pub fn get_symbol_at_position(&self, line: u32, column: u32) -> Option<&Symbol> {
        self.symbols_by_position
            .get(&(line, column))
            .and_then(|name| self.symbols.get(name))
    }
    
    /// Намира символ на позиция (за go-to definition)
    /// Търси идентификатор на позицията и връща неговата дефиниция
    pub fn find_symbol_at_position(&self, line: u32, column: u32) -> Option<&Symbol> {
        // Търси символ чиято дефиниция съдържа позицията
        for symbol in self.symbols.values() {
            let range = &symbol.definition.range;
            if range.start.line <= line
                && line <= range.end.line
                && range.start.character <= column
                && column <= range.end.character
            {
                return Some(symbol);
            }
        }
        None
    }
    
    /// Намира дефиницията на идентификатор на позицията
    pub fn find_definition_for_identifier(&self, name: &str, line: u32, column: u32) -> Option<&Symbol> {
        // Търси символ с това име
        if let Some(symbol) = self.symbols.get(name) {
            // Проверка дали позицията е употреба (не дефиниция)
            let def_range = &symbol.definition.range;
            if def_range.start.line != line || def_range.start.character != column {
                return Some(symbol);
            }
        }
        None
    }
    
    /// Добавя употреба на символ
    #[allow(dead_code)]
    pub fn add_usage(&mut self, name: &str, location: Location) {
        if let Some(symbol) = self.symbols.get_mut(name) {
            symbol.usages.push(location);
        }
    }
    
    /// Връща всички символи
    pub fn get_all_symbols(&self) -> Vec<&Symbol> {
        self.symbols.values().collect()
    }
    
    /// Изчиства symbol table
    #[allow(dead_code)]
    pub fn clear(&mut self) {
        self.symbols.clear();
        self.symbols_by_position.clear();
    }
}

/// Symbol extractor от AST
pub struct SymbolExtractor;

impl SymbolExtractor {
    /// Извлича символи от парсиран код
    pub fn extract_symbols(
        &self,
        uri: &str,
        parse_result: &crate::parser_bridge::ParseResult,
    ) -> SymbolTable {
        let mut table = SymbolTable::new();
        
        // Извличане на символи от parse_result
        for symbol_info in &parse_result.symbols {
            let symbol_kind = match symbol_info.kind.as_str() {
                "function" => SymbolKind::Function,
                "variable" => SymbolKind::Variable,
                "parameter" => SymbolKind::Parameter,
                "constant" => SymbolKind::Constant,
                "class" => SymbolKind::Class,
                "module" => SymbolKind::Module,
                _ => SymbolKind::Variable,
            };
            
            let location = Location {
                uri: uri.parse().unwrap_or_else(|_| tower_lsp::lsp_types::Url::parse("file:///").unwrap()),
                range: Range {
                    start: Position {
                        line: symbol_info.line.saturating_sub(1) as u32,
                        character: symbol_info.column.saturating_sub(1) as u32,
                    },
                    end: Position {
                        line: symbol_info.line.saturating_sub(1) as u32,
                        character: (symbol_info.column + symbol_info.length).saturating_sub(1) as u32,
                    },
                },
            };
            
            let symbol = Symbol {
                name: symbol_info.name.clone(),
                kind: symbol_kind,
                definition: location.clone(),
                usages: Vec::new(),
                symbol_type: symbol_info.symbol_type.clone(),
                documentation: symbol_info.documentation.clone(),
            };
            
            table.add_symbol(symbol);
        }
        
        table
    }
}


