#!/usr/bin/env python3
"""
ЖАР Playground v3 - Web IDE демо с run/fmt/doc API върху стабилно ядро v3.

Provides:
- Run API: Execute ЖАР code using stable core v3
- Fmt API: Format ЖАР code
- Doc API: Generate documentation from code
- Type checking: Integration with type system v3
"""
from __future__ import annotations

import sys
import io
import json
import traceback
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

try:
    from flask import Flask, request, jsonify, send_from_directory
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    Flask = None
    jsonify = None
    send_from_directory = None
    CORS = None

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import ЖАР core components
from core.syntax.parser import Parser, parse
from core.syntax.lexer import tokenize
from core.compiler_bc import compile_program
from core.convert import convert_to_vm_tuple
from core.vm import VM
from core.typecheck_v3 import typecheck_v3
from core.syntax.ast import Program


if FLASK_AVAILABLE:
    app = Flask(__name__, static_folder='static', template_folder='templates')
    CORS(app)
    
    # In-memory storage for shared code
    shared_code: Dict[str, Dict[str, Any]] = {}
    
    
    class PlaygroundOutput:
        """Output capturer for ЖАР code execution."""
        
        def __init__(self):
            self.output_lines: List[str] = []
            self.error_lines: List[str] = []
        
        def write(self, text: str) -> None:
            """Write output."""
            if text.strip():
                self.output_lines.append(str(text).strip())
        
        def flush(self) -> None:
            """Flush output."""
            pass
        
        def get_output(self) -> str:
            """Get captured output."""
            return '\n'.join(self.output_lines)
        
        def get_errors(self) -> str:
            """Get captured errors."""
            return '\n'.join(self.error_lines)
    
    
    def execute_code(code: str, enable_type_check: bool = False) -> Dict[str, Any]:
        """Execute ЖАР code using stable core v3."""
        try:
            # Capture stdout
            output_capturer = PlaygroundOutput()
            original_stdout = sys.stdout
            sys.stdout = output_capturer
            
            # Parse code
            try:
                ast = parse(code)
            except Exception as e:
                sys.stdout = original_stdout
                return {
                    'success': False,
                    'output': '',
                    'error': f'Parse error: {str(e)}',
                    'error_type': 'ParseError',
                    'traceback': traceback.format_exc() if app.debug else None,
                }
            
            # Type checking (optional)
            type_errors = []
            if enable_type_check:
                try:
                    type_errors = typecheck_v3(ast, strict_mode=False, file_path=None, use_bulgarian=True)
                except Exception as e:
                    # Type checking errors are non-fatal
                    type_errors = [{'error': str(e), 'error_type': 'TypeCheckError'}]
            
            # Convert to VM tuple format
            try:
                tuple_ast = convert_to_vm_tuple(ast)
            except Exception as e:
                sys.stdout = original_stdout
                return {
                    'success': False,
                    'output': '',
                    'error': f'Conversion error: {str(e)}',
                    'error_type': 'ConversionError',
                    'traceback': traceback.format_exc() if app.debug else None,
                }
            
            # Compile to bytecode
            try:
                bytecode = compile_program(tuple_ast)
            except Exception as e:
                sys.stdout = original_stdout
                return {
                    'success': False,
                    'output': '',
                    'error': f'Compilation error: {str(e)}',
                    'error_type': 'CompilationError',
                    'traceback': traceback.format_exc() if app.debug else None,
                }
            
            # Execute in VM
            try:
                vm = VM()
                vm.run(bytecode)
            except Exception as e:
                sys.stdout = original_stdout
                return {
                    'success': False,
                    'output': output_capturer.get_output(),
                    'error': f'Runtime error: {str(e)}',
                    'error_type': 'RuntimeError',
                    'traceback': traceback.format_exc() if app.debug else None,
                }
            
            # Restore stdout
            sys.stdout = original_stdout
            
            # Format type errors for JSON serialization
            type_errors_json = []
            if type_errors:
                for err in type_errors:
                    if hasattr(err, 'message'):
                        # TypecheckError object
                        type_errors_json.append({
                            'message': err.message,
                            'error_type': err.error_type,
                            'line': err.line,
                            'column': err.column,
                            'suggestion': err.suggestion,
                        })
                    else:
                        # Dictionary or other format
                        type_errors_json.append({
                            'message': err.get('message', err.get('error', str(err))),
                            'error_type': err.get('error_type', 'TypeCheckError'),
                            'line': err.get('line'),
                            'column': err.get('column'),
                            'suggestion': err.get('suggestion'),
                        })
            
            # Return success result
            return {
                'success': True,
                'output': output_capturer.get_output(),
                'error': None,
                'type_errors': type_errors_json if type_errors_json else None,
            }
        
        except Exception as e:
            sys.stdout = original_stdout if 'original_stdout' in locals() else sys.stdout
            return {
                'success': False,
                'output': '',
                'error': f'Unexpected error: {str(e)}',
                'error_type': 'UnexpectedError',
                'traceback': traceback.format_exc() if app.debug else None,
            }
    
    
    def format_code(code: str) -> Dict[str, Any]:
        """Format ЖАР code."""
        if parse is None:
            return {
                'success': False,
                'formatted': code,
                'error': 'ЖАР core components not available. Make sure you\'re running from the project root.',
                'error_type': 'ImportError',
            }
        
        try:
            # Use advanced formatter
            try:
                from .formatter import ZharFormatter
                
                formatter = ZharFormatter(indent_size=4)
                formatted_code = formatter.format(code)
                
                return {
                    'success': True,
                    'formatted': formatted_code,
                    'error': None,
                }
            except ImportError:
                # Fallback to basic formatting if formatter not available
                pass
        
        except Exception as e:
            # Fallback to basic formatting
            pass
        
        # Basic formatting fallback
        try:
            # Basic formatting: normalize whitespace and indentation
            lines = code.splitlines()
            formatted_lines = []
            indent_level = 0
            indent_size = 4
            
            for line in lines:
                # Strip trailing whitespace
                clean_line = line.rstrip()
                
                # Skip empty lines
                if not clean_line:
                    formatted_lines.append('')
                    continue
                
                # Calculate indentation
                stripped = clean_line.lstrip()
                
                # Adjust indent level based on keywords
                if stripped.startswith(('край', 'иначе', 'иначе ако')):
                    indent_level = max(0, indent_level - 1)
                
                # Apply indentation
                formatted_line = ' ' * (indent_level * indent_size) + stripped
                formatted_lines.append(formatted_line)
                
                # Increase indent level for block keywords
                if stripped.startswith(('ако', 'докато', 'за', 'функция', 'клас')):
                    indent_level += 1
            
            # Join lines
            formatted_code = '\n'.join(formatted_lines)
            
            # Add newline at end if not present
            if formatted_code and not formatted_code.endswith('\n'):
                formatted_code += '\n'
            
            return {
                'success': True,
                'formatted': formatted_code,
                'error': None,
            }
        except Exception as e2:
            return {
                'success': False,
                'formatted': code,
                'error': f'Formatting error: {str(e2)}',
                'error_type': 'FormatError',
            }
    
    
    def generate_documentation(code: str) -> Dict[str, Any]:
        """Generate documentation from ЖАР code."""
        if parse is None:
            return {
                'success': False,
                'documentation': '',
                'elements': [],
                'error': 'ЖАР core components not available. Make sure you\'re running from the project root.',
                'error_type': 'ImportError',
            }
        
        try:
            # Parse code
            ast = parse(code)
            
            # Extract documentation elements
            doc_elements = []
            
            # Extract functions and classes
            if isinstance(ast, Program):
                # Program has 'body' attribute
                for stmt in ast.body:
                    if isinstance(stmt, Function):
                        # Function
                        func_name = stmt.name
                        params = stmt.params
                        return_type = stmt.return_type
                        
                        # Format parameters
                        param_list = []
                        for p in params:
                            if Parameter is not None and isinstance(p, Parameter):
                                param_info = {
                                    'name': p.name,
                                    'type': p.type_annotation.type_name if p.type_annotation and hasattr(p.type_annotation, 'type_name') else None,
                                }
                            else:
                                # Fallback for string parameters or other types
                                if hasattr(p, 'name'):
                                    param_info = {
                                        'name': p.name,
                                        'type': None,
                                    }
                                else:
                                    param_info = {
                                        'name': str(p),
                                        'type': None,
                                    }
                            param_list.append(param_info)
                        
                        doc_elements.append({
                            'type': 'function',
                            'name': func_name,
                            'params': param_list,
                            'return_type': return_type.type_name if return_type and hasattr(return_type, 'type_name') else None,
                            'line': stmt.line if hasattr(stmt, 'line') else 0,
                            'description': f'Function {func_name}',
                        })
                    
                    elif Class is not None and isinstance(stmt, Class):
                        # Class
                        class_name = stmt.name
                        fields = stmt.fields
                        methods = stmt.methods
                        base_class = stmt.base_class
                        
                        # Format fields
                        field_list = []
                        for f in fields:
                            if Field is not None and isinstance(f, Field):
                                field_info = {
                                    'name': f.name,
                                    'type': f.type_annotation.type_name if f.type_annotation and hasattr(f.type_annotation, 'type_name') else None,
                                }
                            else:
                                if hasattr(f, 'name'):
                                    field_info = {
                                        'name': f.name,
                                        'type': None,
                                    }
                                else:
                                    field_info = {
                                        'name': str(f),
                                        'type': None,
                                    }
                            field_list.append(field_info)
                        
                        # Format methods
                        method_list = []
                        for m in methods:
                            if Function is not None and isinstance(m, Function):
                                method_info = {
                                    'name': m.name,
                                    'params': len(m.params) if hasattr(m, 'params') else 0,
                                    'return_type': m.return_type.type_name if m.return_type and hasattr(m.return_type, 'type_name') else None,
                                }
                            else:
                                if hasattr(m, 'name'):
                                    method_info = {
                                        'name': m.name,
                                        'params': 0,
                                        'return_type': None,
                                    }
                                else:
                                    method_info = {
                                        'name': str(m),
                                        'params': 0,
                                        'return_type': None,
                                    }
                            method_list.append(method_info)
                        
                        doc_elements.append({
                            'type': 'class',
                            'name': class_name,
                            'fields': field_list,
                            'methods': method_list,
                            'base_class': base_class,
                            'line': stmt.line if hasattr(stmt, 'line') else 0,
                            'description': f'Class {class_name}',
                        })
            
            # Generate markdown documentation
            markdown_docs = []
            markdown_docs.append('# ЖАР Code Documentation\n')
            markdown_docs.append(f'Generated: {datetime.utcnow().isoformat()}Z\n')
            
            if doc_elements:
                # Functions
                functions = [e for e in doc_elements if e['type'] == 'function']
                if functions:
                    markdown_docs.append('## Functions\n\n')
                    for func in functions:
                        markdown_docs.append(f"### {func['name']}\n\n")
                        if func['params']:
                            markdown_docs.append('**Parameters:**\n')
                            for param in func['params']:
                                markdown_docs.append(f"- `{param['name']}`: {param['type'] or 'Any'}\n")
                        if func.get('return_type'):
                            markdown_docs.append(f"**Returns:** `{func['return_type']}`\n\n")
                        markdown_docs.append('---\n\n')
                
                # Classes
                classes = [e for e in doc_elements if e['type'] == 'class']
                if classes:
                    markdown_docs.append('## Classes\n\n')
                    for cls in classes:
                        markdown_docs.append(f"### {cls['name']}\n\n")
                        if cls['fields']:
                            markdown_docs.append('**Fields:**\n')
                            for field in cls['fields']:
                                markdown_docs.append(f"- `{field['name']}`: {field['type'] or 'Any'}\n")
                        if cls.get('base_class'):
                            markdown_docs.append(f"**Extends:** `{cls['base_class']}`\n\n")
                        if cls['methods']:
                            markdown_docs.append('**Methods:**\n')
                            for method in cls['methods']:
                                params_str = f"({method.get('params', 0)} параметри)"
                                return_str = f" -> {method.get('return_type', 'void')}" if method.get('return_type') else ""
                                markdown_docs.append(f"- `{method['name']}({params_str}){return_str}`\n")
                        markdown_docs.append('---\n\n')
            else:
                markdown_docs.append('No documentation elements found.\n')
            
            documentation = ''.join(markdown_docs)
            
            return {
                'success': True,
                'documentation': documentation,
                'elements': doc_elements,
                'error': None,
            }
        
        except Exception as e:
            return {
                'success': False,
                'documentation': '',
                'elements': [],
                'error': f'Documentation generation error: {str(e)}',
                'error_type': 'DocError',
            }
    
    
    @app.route('/')
    def index():
        """Serve playground HTML."""
        return send_from_directory('static', 'index.html')
    
    
    @app.route('/<path:path>')
    def static_files(path: str):
        """Serve static files."""
        return send_from_directory('static', path)
    
    
    @app.route('/api/run', methods=['POST'])
    def api_run():
        """Run API: Execute ЖАР code."""
        try:
            data = request.get_json()
            if not data or 'code' not in data:
                return jsonify({
                    'success': False,
                    'error': 'No code provided',
                }), 400
            
            code = data.get('code', '').strip()
            if not code:
                return jsonify({
                    'success': False,
                    'error': 'Empty code',
                }), 400
            
            enable_type_check = data.get('type_check', False)
            
            # Execute code
            result = execute_code(code, enable_type_check=enable_type_check)
            
            return jsonify(result)
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Server error: {str(e)}',
                'error_type': 'ServerError',
            }), 500
    
    
    @app.route('/api/fmt', methods=['POST'])
    def api_fmt():
        """Fmt API: Format ЖАР code."""
        try:
            data = request.get_json()
            if not data or 'code' not in data:
                return jsonify({
                    'success': False,
                    'error': 'No code provided',
                }), 400
            
            code = data.get('code', '')
            
            # Format code
            result = format_code(code)
            
            return jsonify(result)
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Server error: {str(e)}',
                'error_type': 'ServerError',
            }), 500
    
    
    @app.route('/api/doc', methods=['POST'])
    def api_doc():
        """Doc API: Generate documentation from ЖАР code."""
        try:
            data = request.get_json()
            if not data or 'code' not in data:
                return jsonify({
                    'success': False,
                    'error': 'No code provided',
                }), 400
            
            code = data.get('code', '')
            
            # Generate documentation
            result = generate_documentation(code)
            
            return jsonify(result)
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Server error: {str(e)}',
                'error_type': 'ServerError',
            }), 500
    
    
    @app.route('/api/share', methods=['POST'])
    def api_share():
        """Share API: Share code and return shareable link."""
        try:
            data = request.get_json()
            if not data or 'code' not in data:
                return jsonify({
                    'success': False,
                    'error': 'No code provided',
                }), 400
            
            code = data.get('code', '')
            
            # Generate share ID
            import hashlib
            share_id = hashlib.md5(code.encode()).hexdigest()[:8]
            
            # Store code
            shared_code[share_id] = {
                'code': code,
                'created_at': datetime.utcnow().isoformat(),
            }
            
            return jsonify({
                'success': True,
                'id': share_id,
                'url': f'/share/{share_id}',
            })
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Server error: {str(e)}',
                'error_type': 'ServerError',
            }), 500
    
    
    @app.route('/api/load/<share_id>', methods=['GET'])
    def api_load(share_id: str):
        """Load shared code."""
        if share_id not in shared_code:
            return jsonify({
                'success': False,
                'error': 'Share ID not found',
            }), 404
        
        return jsonify({
            'success': True,
            'code': shared_code[share_id]['code'],
        })
    
    
    @app.route('/api/examples', methods=['GET'])
    def api_examples():
        """Get code examples."""
        examples = {
            'hello': {
                'title': 'Hello World',
                'description': 'Основен пример с поздрави',
                'code': '''печат("Здравей, свят!")
печат("Добре дошли в ЖАР!")''',
            },
            'math': {
                'title': 'Математика',
                'description': 'Математически операции',
                'code': '''нека a = 10
нека b = 5

печат("a + b = " + (a + b))
печат("a - b = " + (a - b))
печат("a * b = " + (a * b))
печат("a / b = " + (a / b))''',
            },
            'functions': {
                'title': 'Функции',
                'description': 'Дефиниране на функции',
                'code': '''функция събирай(a: цяло, b: цяло) -> цяло {
    връщай a + b
}

нека резултат = събирай(10, 20)
печат("Резултат: " + резултат)''',
            },
            'classes': {
                'title': 'Класове',
                'description': 'Дефиниране на класове',
                'code': '''клас Точка {
    функция нов(x: цяло, y: цяло) {
        нека this.x = x
        нека this.y = y
    }
    
    функция разстояние(друга: Точка) -> реално {
        връщай корен((this.x - друга.x) ^ 2 + (this.y - друга.y) ^ 2)
    }
}

нека точка1 = нов Точка(0, 0)
нека точка2 = нов Точка(3, 4)
печат("Разстояние: " + точка1.разстояние(точка2))''',
            },
            'conditions': {
                'title': 'Условия',
                'description': 'Условни конструкции',
                'code': '''нека години = 25

ако години >= 18 тогава
    печат("Пълнолетен си!")
иначе
    печат("Все още си непълнолетен.")
край''',
            },
            'loops': {
                'title': 'Цикли',
                'description': 'Цикли и итерации',
                'code': '''нека сума = 0
за i от 1 до 10 {
    нека сума = сума + i
}
печат("Сума: " + сума)

нека числа = [1, 2, 3, 4, 5]
за число в числа {
    печат("Число: " + число)
}''',
            },
            'collections': {
                'title': 'Колекции',
                'description': 'Работа с списъци и речници',
                'code': '''нека списък = [1, 2, 3, 4, 5]
печат("Дължина: " + дължина(списък))
печат("Първи елемент: " + списък[0])

нека речник = {"име": "ЖАР", "версия": "3.0"}
печат("Име: " + речник["име"])
печат("Версия: " + речник["версия"])''',
            },
        }
        
        return jsonify(examples)
    
    
    @app.route('/api/status', methods=['GET'])
    def api_status():
        """Get server status."""
        # Count examples
        examples_dir = Path(__file__).parent.parent / 'examples' / 'working'
        example_count = len(list(examples_dir.rglob('*.zhar'))) if examples_dir.exists() else 0
        
        return jsonify({
            'status': 'online',
            'version': '3.0.0',
            'features': [
                'Run API',
                'Fmt API',
                'Doc API',
                'Type checking',
                'Code sharing',
                'Example testing',
            ],
            'examples_count': example_count
        })
    
    @app.route('/api/examples/list', methods=['GET'])
    def api_list_examples():
        """API endpoint за списък на примерите."""
        try:
            examples_dir = Path(__file__).parent.parent / 'examples' / 'working'
            
            if not examples_dir.exists():
                return jsonify({
                    'success': False,
                    'error': 'Examples directory not found',
                    'examples': []
                })
            
            examples = []
            for file_path in sorted(examples_dir.rglob('*.zhar')):
                rel_path = file_path.relative_to(examples_dir)
                examples.append({
                    'path': str(rel_path),
                    'full_path': str(file_path),
                    'name': file_path.name,
                    'category': str(rel_path.parent) if rel_path.parent != Path('.') else 'root'
                })
            
            return jsonify({
                'success': True,
                'total': len(examples),
                'examples': examples
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }), 500
    
    @app.route('/api/examples/test', methods=['POST'])
    def api_test_examples():
        """API endpoint за тестване на примери."""
        try:
            from playground_v3.test_examples import test_all_examples
            
            examples_dir = Path(__file__).parent.parent / 'examples' / 'working'
            summary = test_all_examples(examples_dir)
            
            return jsonify({
                'success': True,
                'summary': summary
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }), 500
    
    @app.route('/api/examples/test/<path:example_path>', methods=['POST'])
    def api_test_single_example(example_path: str):
        """API endpoint за тестване на един пример."""
        try:
            from playground_v3.test_examples import test_example
            
            examples_dir = Path(__file__).parent.parent / 'examples' / 'working'
            file_path = examples_dir / example_path
            
            if not file_path.exists():
                return jsonify({
                    'success': False,
                    'error': f'Example file not found: {example_path}'
                }), 404
            
            result = test_example(file_path)
            return jsonify({
                'success': True,
                'result': result
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }), 500
    
    
    def run_server(host: str = '0.0.0.0', port: int = 8080, debug: bool = False):
        """Run playground server."""
        print("🚀 ЖАР Playground v3")
        print(f"📍 URL: http://{host}:{port}")
        print(f"📝 API: http://{host}:{port}/api/status")
        print("⚡ Ready to execute ЖАР code!")
        print("-" * 50)
        
        app.run(host=host, port=port, debug=debug)
    
    
    if __name__ == '__main__':
        run_server(debug=True)
else:
    # Fallback if Flask is not available
    def run_server(*args, **kwargs):
        """Fallback server runner."""
        print("Error: Flask is required for playground server. Install with: pip install flask flask-cors")
        sys.exit(1)

