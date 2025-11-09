#!/usr/bin/env python3
"""
ЖАР Web Interpreter Backend
Flask сървър за изпълнение на ЖАР код от уеб интерфейса
"""

import sys
from pathlib import Path
from typing import TYPE_CHECKING

# Условни imports за Flask
if TYPE_CHECKING:
    from flask import Flask, request, jsonify, send_from_directory
    from flask_cors import CORS
else:
    try:
        from flask import Flask, request, jsonify, send_from_directory
        from flask_cors import CORS
        HAS_FLASK = True
    except ImportError:
        HAS_FLASK = False
        print("Warning: Flask не е инсталиран - уеб сървърът не може да стартира")

# Add the zhar project root to path
current_dir = Path(__file__).parent
zhar_root = current_dir.parent
sys.path.insert(0, str(zhar_root))

try:
    # Import ЖАР components
    from core.syntax.parser import parse
    from core.vm import VM
    from core.compiler_bc import compile_program
    from core.convert import convert_to_vm_tuple
except ImportError as e:
    print(f"⚠️  Грешка при импорт на ЖАР компонентите: {e}")
    print("Уверете се, че стартирате от корена на проекта")

app = Flask(__name__)
CORS(app)

class WebInterpreterOutput:
    """Клас за улавяне на изхода от ЖАР програми"""
    
    def __init__(self):
        self.output_lines = []
    
    def write(self, text):
        if text.strip():  # Игнорираме празни редове
            self.output_lines.append(str(text).strip())
    
    def flush(self):
        pass
    
    def get_output(self):
        return '\n'.join(self.output_lines)

def execute_zhar_code(code):
    """
    Изпълнява ЖАР код и връща резултата
    """
    try:
        # Създаваме output capturer
        output_capturer = WebInterpreterOutput()
        original_stdout = sys.stdout
        sys.stdout = output_capturer
        
        # Parse the code
        ast = parse(code)
        
        # Convert to VM tuple format
        tuple_ast = convert_to_vm_tuple(ast)
        
        # Compile to bytecode
        bytecode = compile_program(tuple_ast)
        
        # Execute in VM
        vm = VM()
        vm.run(bytecode)
        
        # Restore stdout
        sys.stdout = original_stdout
        
        # Return success result
        return {
            'success': True,
            'output': output_capturer.get_output(),
            'error': None
        }
        
    except (SyntaxError, ValueError, TypeError, RuntimeError, ImportError) as e:
        # Restore stdout in case of error
        sys.stdout = original_stdout
        
        # Format error message
        error_message = str(e)
        if hasattr(e, '__class__'):
            error_type = e.__class__.__name__
            error_message = f"{error_type}: {error_message}"
        
        return {
            'success': False,
            'output': '',
            'error': error_message
        }

@app.route('/')
def index():
    """Serve the main web interface"""
    return send_from_directory(Path(__file__).parent, 'index.html')

@app.route('/api/execute', methods=['POST'])
def api_execute():
    """API endpoint за изпълнение на ЖАР код"""
    try:
        data = request.get_json()
        if not data or 'code' not in data:
            return jsonify({
                'success': False,
                'error': 'Няма код за изпълнение'
            }), 400
        
        code = data['code'].strip()
        if not code:
            return jsonify({
                'success': False,
                'error': 'Празен код'
            }), 400
        
        # Execute the code
        result = execute_zhar_code(code)
        
        return jsonify(result)
        
    except (ValueError, TypeError, RuntimeError) as e:
        return jsonify({
            'success': False,
            'error': f'Сървърна грешка: {str(e)}'
        }), 500

@app.route('/api/examples')
def api_examples():
    """API endpoint за получаване на примери"""
    examples = {
        'hello': {
            'title': 'Hello World',
            'description': 'Основен пример с поздрави',
            'code': '''покажи "Здравей, свят!"
покажи "Добре дошли в ЖАР!"

нека име = "програмист"
покажи "Здравей, " + име + "!"'''
        },
        'math': {
            'title': 'Математика',
            'description': 'Математически операции и пресмятания',
            'code': '''нека a = 10
нека b = 5

покажи "a = " + a
покажи "b = " + b
покажи "a + b = " + (a + b)
покажи "a - b = " + (a - b)
покажи "a * b = " + (a * b)
покажи "a / b = " + (a / b)'''
        },
        'conditions': {
            'title': 'Условия',
            'description': 'Условни конструкции и логика',
            'code': '''нека години = 25

когато години >= 18 тогава
    покажи "Пълнолетен си!"
иначе
    покажи "Все още си непълнолетен."
край'''
        }
    }
    
    return jsonify(examples)

@app.route('/api/status')
def api_status():
    """API endpoint за статус на сървъра"""
    return jsonify({
        'status': 'online',
        'version': '2.1.0',
        'interpreter': 'ЖАР Web Interpreter',
        'features': [
            'Real-time execution',
            'Bulgarian syntax',
            'Error handling',
            'Multiple examples'
        ]
    })

def run_development_server():
    """Стартира development сървъра"""
    print("🚀 Стартиране на ЖАР Web Interpreter...")
    print("📍 URL: http://localhost:5000")
    print("📝 API: http://localhost:5000/api/status")
    print("⚡ Готов за изпълнение на ЖАР код!")
    print("-" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    # Check if we can import ЖАР components
    try:
        from core.syntax.parser import parse
        print("✅ ЖАР компонентите са заредени успешно")
    except ImportError:
        print("❌ Не могат да се заредят ЖАР компонентите")
        print("Моля, стартирайте от root директорията на проекта")
        sys.exit(1)
    
    run_development_server()