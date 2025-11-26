//! Golden Tests за Rust Core
//!
//! Тези тестове тестват golden файловете от examples/golden/ и examples/working/golden/
//! за да гарантират че Rust core парсва и изпълнява правилно всички примери.

#![cfg(feature = "grammar")]

use std::fs;
use std::path::{Path, PathBuf};
use zhar_core::grammar::{Tokenizer, Parser};

/// Намира всички golden .zhar файлове
fn find_golden_files() -> Vec<PathBuf> {
    let mut golden_files = Vec::new();
    
    // Намираме root директорията на проекта
    // CARGO_MANIFEST_DIR е rust_core/, така че родителят е project root
    let manifest_dir = Path::new(env!("CARGO_MANIFEST_DIR"));
    let project_root = manifest_dir.parent().unwrap_or(Path::new(".."));
    
    // Проверяваме examples/golden/
    let examples_golden = project_root.join("examples").join("golden");
    println!("Търся в: {}", examples_golden.display());
    if examples_golden.exists() {
        if let Ok(entries) = fs::read_dir(&examples_golden) {
            for entry in entries.flatten() {
                let path = entry.path();
                if path.extension().and_then(|s| s.to_str()) == Some("zhar") {
                    golden_files.push(path);
                }
            }
        }
    }
    
    // Проверяваме examples/working/golden/
    let working_golden = project_root.join("examples").join("working").join("golden");
    println!("Търся в: {}", working_golden.display());
    if working_golden.exists() {
        if let Ok(entries) = fs::read_dir(&working_golden) {
            for entry in entries.flatten() {
                let path = entry.path();
                if path.extension().and_then(|s| s.to_str()) == Some("zhar") {
                    golden_files.push(path);
                }
            }
        }
    }
    
    golden_files.sort();
    golden_files
}

/// Тест че golden файл може да се парсва
fn test_golden_file_parses(golden_file: &Path) -> Result<(), String> {
    let source = fs::read_to_string(golden_file)
        .map_err(|e| format!("Не може да се прочете файл {}: {}", golden_file.display(), e))?;
    
    // Tokenize
    let mut tokenizer = Tokenizer::new(&source);
    let tokens = tokenizer.tokenize()
        .map_err(|e| format!("Tokenization грешка в {}: {:?}", golden_file.display(), e))?;
    
    // Parse
    let mut parser = Parser::new(&tokens);
    match parser.parse() {
        Ok(_ast) => {
            println!("✅ {} - парсира успешно", golden_file.display());
            Ok(())
        }
        Err(e) => {
            Err(format!("Parse грешка в {}: {:?}", golden_file.display(), e))
        }
    }
}

#[test]
fn test_all_golden_files_parse() {
    let golden_files = find_golden_files();
    
    assert!(!golden_files.is_empty(), "Не са намерени golden файлове");
    
    println!("Намерени {} golden файла", golden_files.len());
    
    let mut passed = 0;
    let mut failed = 0;
    let mut errors = Vec::new();
    
    for golden_file in &golden_files {
        match test_golden_file_parses(golden_file) {
            Ok(()) => passed += 1,
            Err(e) => {
                failed += 1;
                errors.push(format!("{}: {}", golden_file.display(), e));
            }
        }
    }
    
    println!("\nРезултати:");
    println!("  Успешни: {}", passed);
    println!("  Провалени: {}", failed);
    
    if !errors.is_empty() {
        println!("\nГрешки:");
        for error in &errors {
            println!("  {}", error);
        }
    }
    
    assert_eq!(failed, 0, "Някои golden файлове не се парсват успешно");
}

#[test]
fn test_golden_files_count() {
    let golden_files = find_golden_files();
    let count = golden_files.len();
    
    println!("Общо golden файлове: {}", count);
    
    // Очакваме поне 50 golden файла според документацията
    assert!(count >= 50, 
        "Очакваме поне 50 golden файла, намерени са {}", count);
}

