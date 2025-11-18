//! Code analysis и tooling за LSP.
//!
//! Този модул предоставя:
//! - Анализ на кода (complexity, metrics)
//! - Refactoring suggestions
//! - Code quality checks
//! - Performance hints

use crate::parser_bridge::ParseResult;

/// Code metrics за документ
#[derive(Debug, Clone)]
pub struct CodeMetrics {
    /// Брой функции
    pub function_count: usize,
    /// Брой променливи
    pub variable_count: usize,
    /// Брой редове код
    pub lines_of_code: usize,
    /// Cyclomatic complexity (средна)
    pub average_complexity: f64,
    /// Брой коментари
    pub comment_count: usize,
}

/// Code analyzer
pub struct CodeAnalyzer;

impl CodeAnalyzer {
    /// Създава нов code analyzer
    pub fn new() -> Self {
        Self
    }
    
    /// Анализира код и връща metrics
    pub fn analyze(&self, parse_result: &ParseResult, text: &str) -> CodeMetrics {
        let function_count = parse_result.symbols.iter()
            .filter(|s| s.kind == "function")
            .count();
        
        let variable_count = parse_result.symbols.iter()
            .filter(|s| s.kind == "variable" || s.kind == "parameter")
            .count();
        
        let lines_of_code = text.lines()
            .filter(|line| !line.trim().is_empty() && !line.trim_start().starts_with('#'))
            .count();
        
        let comment_count = text.lines()
            .filter(|line| line.trim_start().starts_with('#'))
            .count();
        
        // Проста оценка на complexity (брой if/while/for)
        let complexity_indicators = text.matches("ако").count()
            + text.matches("докато").count()
            + text.matches("за").count();
        
        let average_complexity = if function_count > 0 {
            complexity_indicators as f64 / function_count as f64
        } else {
            0.0
        };
        
        CodeMetrics {
            function_count,
            variable_count,
            lines_of_code,
            average_complexity,
            comment_count,
        }
    }
    
    /// Генерира suggestions за подобрение на кода
    pub fn generate_suggestions(&self, metrics: &CodeMetrics) -> Vec<String> {
        let mut suggestions = Vec::new();
        
        // Проверка за висок complexity
        if metrics.average_complexity > 5.0 {
            suggestions.push(
                "Висок цикломатичен complexity - помисли за рефакториране на функциите".to_string()
            );
        }
        
        // Проверка за липсващи коментари
        let comment_ratio = if metrics.lines_of_code > 0 {
            metrics.comment_count as f64 / metrics.lines_of_code as f64
        } else {
            0.0
        };
        
        if comment_ratio < 0.1 && metrics.lines_of_code > 50 {
            suggestions.push(
                "Малко коментари - добави документация за по-сложните функции".to_string()
            );
        }
        
        // Проверка за дълги функции (ако имаме информация)
        if metrics.function_count > 0 {
            let avg_lines_per_function = metrics.lines_of_code as f64 / metrics.function_count as f64;
            if avg_lines_per_function > 50.0 {
                suggestions.push(
                    "Функциите са твърде дълги - помисли за разделяне на по-малки функции".to_string()
                );
            }
        }
        
        suggestions
    }
}

impl Default for CodeAnalyzer {
    fn default() -> Self {
        Self::new()
    }
}

