#!/usr/bin/env python3
"""
ЖАР Web Calculator - Hero Project 2
Flask web приложение с ЖАР backend за изчисления.
"""

import sys
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import ЖАР components
from core.syntax.parser import parse
from core.compiler_bc import compile_program
from core.convert import convert_to_vm_tuple
from core.vm import VM

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# History storage
calculation_history = []


class CalculatorOutput:
    """Output capturer for ЖАР calculations."""
    
    def __init__(self):
        self.output_lines = []
    
    def write(self, text: str) -> None:
        if text.strip():
            self.output_lines.append(str(text).strip())
    
    def flush(self) -> None:
        pass
    
    def get_output(self) -> str:
        return '\n'.join(self.output_lines)


def execute_calculation(expression: str) -> dict:
    """Execute ЖАР calculation expression."""
    try:
        # Capture output
        output_capturer = CalculatorOutput()
        original_stdout = sys.stdout
        sys.stdout = output_capturer
        
        # Wrap expression in ЖАР code
        code = f'печат({expression})'
        
        # Parse
        ast = parse(code)
        
        # Convert and compile
        tuple_ast = convert_to_vm_tuple(ast)
        bytecode = compile_program(tuple_ast)
        
        # Execute
        vm = VM()
        vm.run(bytecode)
        
        # Restore stdout
        sys.stdout = original_stdout
        
        # Get result
        result = output_capturer.get_output()
        
        # Add to history
        calculation_history.append({
            'expression': expression,
            'result': result,
            'timestamp': str(Path(__file__).stat().st_mtime)  # Simple timestamp
        })
        
        return {
            'success': True,
            'result': result,
            'error': None
        }
    
    except Exception as e:
        sys.stdout = original_stdout if 'original_stdout' in locals() else sys.stdout
        return {
            'success': False,
            'result': None,
            'error': str(e)
        }


@app.route('/')
def index():
    """Serve calculator HTML."""
    return send_from_directory('static', 'index.html')


@app.route('/<path:path>')
def static_files(path: str):
    """Serve static files."""
    return send_from_directory('static', path)


@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    """Calculate API endpoint."""
    try:
        data = request.get_json()
        if not data or 'expression' not in data:
            return jsonify({
                'success': False,
                'error': 'No expression provided'
            }), 400
        
        expression = data.get('expression', '').strip()
        if not expression:
            return jsonify({
                'success': False,
                'error': 'Empty expression'
            }), 400
        
        result = execute_calculation(expression)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@app.route('/api/history', methods=['GET'])
def api_history():
    """Get calculation history."""
    limit = request.args.get('limit', 10, type=int)
    return jsonify({
        'success': True,
        'history': calculation_history[-limit:]
    })


@app.route('/api/clear-history', methods=['POST'])
def api_clear_history():
    """Clear calculation history."""
    global calculation_history
    calculation_history = []
    return jsonify({
        'success': True,
        'message': 'History cleared'
    })


@app.route('/api/status', methods=['GET'])
def api_status():
    """Get server status."""
    return jsonify({
        'status': 'online',
        'version': '1.0.0',
        'calculations_count': len(calculation_history)
    })


if __name__ == '__main__':
    print("🚀 ЖАР Web Calculator")
    print("📍 URL: http://localhost:5000")
    print("⚡ Ready to calculate!")
    app.run(host='0.0.0.0', port=5000, debug=True)

