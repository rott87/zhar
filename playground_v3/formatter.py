#!/usr/bin/env python3
"""
Advanced code formatter for ЖАР.

Supports:
- Intelligent indentation
- Block keyword detection
- Whitespace normalization
- Operator spacing
- Line break management
"""
from __future__ import annotations

import re
from typing import List, Tuple, Optional
from core.syntax.parser import parse
from core.syntax.ast import Program, Stmt, Function, Class, If, While, For, Assign, ExprStmt


class ZharFormatter:
    """Advanced formatter for ЖАР code."""
    
    def __init__(self, indent_size: int = 4):
        """Initialize formatter."""
        self.indent_size = indent_size
        
        # Block keywords that increase indentation
        self.block_keywords = {'ако', 'докато', 'за', 'функция', 'клас', 'когато'}
        
        # End keywords that decrease indentation
        self.end_keywords = {'край', 'иначе'}
    
    def format(self, code: str) -> str:
        """Format ЖАР code."""
        try:
            # Parse code to validate syntax
            ast = parse(code)
            
            # Format using AST
            return self._format_from_ast(ast, code)
        
        except Exception:
            # Fallback to line-based formatting if parsing fails
            return self._format_lines(code)
    
    def _format_from_ast(self, ast: Program, original_code: str) -> str:
        """Format code from AST."""
        # For now, use line-based formatting
        # In the future, we can implement AST-based formatting
        return self._format_lines(original_code)
    
    def _format_lines(self, code: str) -> str:
        """Format code line by line."""
        lines = code.split('\n')
        formatted_lines = []
        indent_level = 0
        
        for i, line in enumerate(lines):
            # Strip trailing whitespace
            clean_line = line.rstrip()
            
            # Skip empty lines (but preserve them)
            if not clean_line:
                formatted_lines.append('')
                continue
            
            # Strip leading whitespace
            stripped = clean_line.lstrip()
            
            # Calculate current indentation
            current_indent = len(clean_line) - len(stripped)
            
            # Adjust indent level based on keywords
            # Check if line starts with end keyword
            if self._starts_with_keyword(stripped, self.end_keywords):
                indent_level = max(0, indent_level - 1)
            
            # Apply formatting to line
            formatted_line = self._format_line(stripped, indent_level)
            formatted_lines.append(formatted_line)
            
            # Increase indent level for block keywords
            if self._starts_with_keyword(stripped, self.block_keywords):
                # Check if it's not an else-if pattern
                if not (stripped.startswith('иначе') and 'ако' in stripped):
                    indent_level += 1
        
        # Join lines
        formatted_code = '\n'.join(formatted_lines)
        
        # Add newline at end if not present
        if formatted_code and not formatted_code.endswith('\n'):
            formatted_code += '\n'
        
        return formatted_code
    
    def _format_line(self, line: str, indent_level: int) -> str:
        """Format a single line."""
        # Apply indentation
        indented = ' ' * (indent_level * self.indent_size)
        
        # Format operators (add spaces around operators)
        formatted = self._format_operators(line)
        
        # Format assignments (add spaces around =)
        formatted = self._format_assignments(formatted)
        
        # Format function calls (normalize spacing)
        formatted = self._format_function_calls(formatted)
        
        # Format collections (normalize spacing)
        formatted = self._format_collections(formatted)
        
        return indented + formatted
    
    def _format_operators(self, line: str) -> str:
        """Format operators with proper spacing."""
        # Operators that should have spaces around them
        operators = ['+', '-', '*', '/', '%', '==', '!=', '<=', '>=', '<', '>', 'и', 'или']
        
        # Add spaces around operators
        for op in operators:
            # Avoid double spacing
            line = re.sub(rf'\s*{re.escape(op)}\s*', f' {op} ', line)
        
        # Remove extra spaces
        line = re.sub(r'\s+', ' ', line)
        
        return line.strip()
    
    def _format_assignments(self, line: str) -> str:
        """Format assignments with proper spacing."""
        # Add spaces around = (but not ==)
        line = re.sub(r'(?<!=)=(?!=)', ' = ', line)
        
        # Remove extra spaces
        line = re.sub(r'\s+', ' ', line)
        
        return line.strip()
    
    def _format_function_calls(self, line: str) -> str:
        """Format function calls with proper spacing."""
        # Normalize spacing in function calls: func( args ) -> func(args)
        line = re.sub(r'(\w+)\s*\(\s*', r'\1(', line)
        line = re.sub(r'\s*\)', ')', line)
        line = re.sub(r',\s*', ', ', line)
        
        return line
    
    def _format_collections(self, line: str) -> str:
        """Format collections with proper spacing."""
        # Normalize spacing in lists: [ 1, 2, 3 ] -> [1, 2, 3]
        line = re.sub(r'\[\s*', '[', line)
        line = re.sub(r'\s*\]', ']', line)
        
        # Normalize spacing in dicts: { key: value } -> {key: value}
        line = re.sub(r'\{\s*', '{', line)
        line = re.sub(r'\s*\}', '}', line)
        line = re.sub(r':\s*', ': ', line)
        
        return line
    
    def _starts_with_keyword(self, line: str, keywords: set) -> bool:
        """Check if line starts with any keyword."""
        for keyword in keywords:
            if line.startswith(keyword):
                # Check if it's a complete word (not part of another word)
                if len(line) == len(keyword) or not line[len(keyword):len(keyword)+1].isalnum():
                    return True
        return False

