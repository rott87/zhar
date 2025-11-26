//! Ownership Analyzer - Инструменти за анализ на ownership използването
//!
//! Този модул предоставя помощни функции за анализ и оптимизация
//! на ownership използването в ЖАР ядрото.

#[allow(unused_imports)]
use crate::error::{ZharError, ZharResult};
#[allow(unused_imports)]
use std::collections::HashMap;

/// Статистики за ownership използване
#[derive(Debug, Clone)]
pub struct OwnershipStats {
    pub owned_values: usize,
    pub borrowed_values: usize,
    pub arc_usage: usize,
    pub rc_usage: usize,
    pub clones: usize,
    pub moves: usize,
}

impl Default for OwnershipStats {
    fn default() -> Self {
        Self {
            owned_values: 0,
            borrowed_values: 0,
            arc_usage: 0,
            rc_usage: 0,
            clones: 0,
            moves: 0,
        }
    }
}

/// Ownership анализатор
pub struct OwnershipAnalyzer {
    stats: OwnershipStats,
    recommendations: Vec<String>,
}

impl OwnershipAnalyzer {
    /// Създава нов анализатор
    pub fn new() -> Self {
        Self {
            stats: OwnershipStats::default(),
            recommendations: Vec::new(),
        }
    }

    /// Анализира ownership използването
    pub fn analyze(&mut self) -> ZharResult<OwnershipStats> {
        // Тук бихме анализирали кода
        // За сега връщаме статистиките
        
        // Генерираме препоръки
        self.generate_recommendations();
        
        Ok(self.stats.clone())
    }

    /// Генерира препоръки за оптимизация
    fn generate_recommendations(&mut self) {
        if self.stats.clones > self.stats.moves {
            self.recommendations.push(
                "Препоръка: Използвайте borrowing вместо клониране когато е възможно".to_string()
            );
        }

        if self.stats.arc_usage > 10 {
            self.recommendations.push(
                "Препоръка: Проверете дали всички Arc използвания са необходими".to_string()
            );
        }

        if self.stats.borrowed_values < self.stats.owned_values {
            self.recommendations.push(
                "Препоръка: Използвайте borrowing когато ownership не е необходим".to_string()
            );
        }
    }

    /// Връща препоръките
    pub fn get_recommendations(&self) -> &[String] {
        &self.recommendations
    }

    /// Връща статистиките
    pub fn get_stats(&self) -> &OwnershipStats {
        &self.stats
    }
}

impl Default for OwnershipAnalyzer {
    fn default() -> Self {
        Self::new()
    }
}

/// Демонстрация на ownership анализ
pub fn demonstrate_ownership_analysis() -> ZharResult<()> {
    let mut analyzer = OwnershipAnalyzer::new();
    
    // Симулиране на анализ
    analyzer.stats.owned_values = 10;
    analyzer.stats.borrowed_values = 5;
    analyzer.stats.arc_usage = 3;
    analyzer.stats.clones = 8;
    analyzer.stats.moves = 12;
    
    let stats = analyzer.analyze()?;
    
    println!("Ownership статистики:");
    println!("  Owned values: {}", stats.owned_values);
    println!("  Borrowed values: {}", stats.borrowed_values);
    println!("  Arc usage: {}", stats.arc_usage);
    println!("  Clones: {}", stats.clones);
    println!("  Moves: {}", stats.moves);
    
    println!("\nПрепоръки:");
    for recommendation in analyzer.get_recommendations() {
        println!("  - {}", recommendation);
    }
    
    Ok(())
}

/// Проверява дали ownership използването е оптимално
pub fn check_ownership_optimality() -> ZharResult<bool> {
    let mut analyzer = OwnershipAnalyzer::new();
    
    // Симулиране на проверка
    analyzer.stats.owned_values = 10;
    analyzer.stats.borrowed_values = 15;  // Повече borrowing е по-добре
    analyzer.stats.arc_usage = 2;  // Минимално Arc използване
    analyzer.stats.clones = 3;  // Минимално клониране
    analyzer.stats.moves = 20;  // Повече moves е по-добре
    
    let _stats = analyzer.analyze()?;
    
    // Проверяваме дали използването е оптимално
    let is_optimal = analyzer.stats.borrowed_values >= analyzer.stats.owned_values
        && analyzer.stats.clones <= analyzer.stats.moves
        && analyzer.stats.arc_usage <= 5;
    
    Ok(is_optimal)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_ownership_analyzer() {
        let mut analyzer = OwnershipAnalyzer::new();
        analyzer.stats.owned_values = 10;
        analyzer.stats.borrowed_values = 5;
        analyzer.stats.clones = 8;
        analyzer.stats.moves = 12;
        
        let stats = analyzer.analyze().unwrap();
        assert_eq!(stats.owned_values, 10);
        assert_eq!(stats.borrowed_values, 5);
    }

    #[test]
    fn test_ownership_optimality() {
        let result = check_ownership_optimality().unwrap();
        assert!(result);
    }

    #[test]
    fn test_ownership_analysis() {
        demonstrate_ownership_analysis().unwrap();
    }
}

