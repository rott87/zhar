#!/usr/bin/env python3
"""
Проверка на coverage за critical paths модули.

Critical paths модули трябва да имат по-високо покритие (≥85%) от общото (≥80%).
"""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Tuple

# Critical paths модули с минимално покритие
CRITICAL_PATHS = {
    "core/vm": 90,  # VM е критичен за изпълнение
    "core/syntax/parser": 90,  # Parser е критичен за parsing
    "core/syntax/lexer": 90,  # Lexer е критичен за tokenization
    "core/compiler": 85,  # Compiler е критичен за компилация
    "core/optimizer": 85,  # Optimizer е критичен за производителност
    "core/bridges": 80,  # Bridges са важни за интеграция
    "core/std_loader": 85,  # Std loader е критичен за DX
    "core/convert": 85,  # Convert е критичен за преобразувания
}

def parse_coverage_xml(coverage_xml_path: Path) -> Dict[str, float]:
    """Парсира coverage.xml и връща coverage по модул."""
    try:
        tree = ET.parse(coverage_xml_path)
        root = tree.getroot()
        
        coverage_by_module = {}
        
        for package in root.findall(".//package"):
            package_name = package.get("name", "")
            
            for class_elem in package.findall(".//class"):
                class_name = class_elem.get("name", "")
                line_rate = float(class_elem.get("line-rate", 0))
                
                # Пълно име на модула
                if package_name:
                    module_name = f"{package_name}/{class_name}" if class_name else package_name
                else:
                    module_name = class_name
                
                # Ако модулът вече съществува, вземаме по-високото покритие
                if module_name in coverage_by_module:
                    coverage_by_module[module_name] = max(coverage_by_module[module_name], line_rate)
                else:
                    coverage_by_module[module_name] = line_rate
        
        # Също проверяваме package-level coverage
        for package in root.findall(".//package"):
            package_name = package.get("name", "")
            line_rate = float(package.get("line-rate", 0))
            
            if package_name and package_name not in coverage_by_module:
                coverage_by_module[package_name] = line_rate
        
        return coverage_by_module
    except Exception as e:
        print(f"Error parsing coverage.xml: {e}", file=sys.stderr)
        return {}

def check_critical_paths(
    coverage_by_module: Dict[str, float],
    min_coverage: int = 85
) -> Tuple[bool, list]:
    """Проверява critical paths модули за минимално покритие."""
    failures = []
    
    for path_pattern, required_coverage in CRITICAL_PATHS.items():
        # Намираме модули които съвпадат с pattern
        matching_modules = [
            (module, coverage)
            for module, coverage in coverage_by_module.items()
            if path_pattern in module
        ]
        
        if not matching_modules:
            # Ако няма намерени модули, проверяваме дали pattern е директория
            # и търсим всички модули в тази директория
            matching_modules = [
                (module, coverage)
                for module, coverage in coverage_by_module.items()
                if module.startswith(path_pattern.replace("/", "."))
            ]
        
        if not matching_modules:
            print(f"⚠️  Warning: No modules found for critical path: {path_pattern}")
            continue
        
        # Проверяваме средното покритие на всички модули в critical path
        avg_coverage = sum(coverage for _, coverage in matching_modules) / len(matching_modules)
        avg_coverage_pct = avg_coverage * 100
        
        if avg_coverage_pct < required_coverage:
            failures.append({
                "path": path_pattern,
                "required": required_coverage,
                "actual": avg_coverage_pct,
                "modules": matching_modules
            })
        else:
            print(f"✅ {path_pattern}: {avg_coverage_pct:.1f}% (required: {required_coverage}%)")
    
    return len(failures) == 0, failures

def main():
    parser = argparse.ArgumentParser(
        description="Check critical paths coverage"
    )
    parser.add_argument(
        "--coverage-xml",
        type=Path,
        default=Path("coverage.xml"),
        help="Path to coverage.xml file"
    )
    parser.add_argument(
        "--min-coverage",
        type=int,
        default=85,
        help="Minimum coverage percentage for critical paths (default: 85)"
    )
    
    args = parser.parse_args()
    
    if not args.coverage_xml.exists():
        print(f"Error: Coverage file not found: {args.coverage_xml}", file=sys.stderr)
        sys.exit(1)
    
    print(f"📊 Checking critical paths coverage...")
    print(f"   Coverage file: {args.coverage_xml}")
    print(f"   Minimum coverage: {args.min_coverage}%")
    print()
    
    # Парсиране на coverage
    coverage_by_module = parse_coverage_xml(args.coverage_xml)
    
    if not coverage_by_module:
        print("Error: Could not parse coverage data", file=sys.stderr)
        sys.exit(1)
    
    print(f"Found {len(coverage_by_module)} modules")
    print()
    
    # Проверка на critical paths
    passed, failures = check_critical_paths(coverage_by_module, args.min_coverage)
    
    if failures:
        print()
        print("❌ Critical paths coverage failures:")
        print()
        for failure in failures:
            print(f"  {failure['path']}:")
            print(f"    Required: {failure['required']}%")
            print(f"    Actual: {failure['actual']:.1f}%")
            print(f"    Modules: {len(failure['modules'])}")
            for module, coverage in failure['modules'][:3]:  # Показваме първите 3
                print(f"      - {module}: {coverage*100:.1f}%")
            if len(failure['modules']) > 3:
                print(f"      ... and {len(failure['modules']) - 3} more")
            print()
        
        sys.exit(1)
    else:
        print()
        print("✅ All critical paths meet coverage requirements!")
        sys.exit(0)

if __name__ == "__main__":
    main()

