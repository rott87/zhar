#!/usr/bin/env python3
"""
ЖАР Playground server.

Provides:
- Code execution API
- Code formatting API
- Code sharing API
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys
import io
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.lexer import Lexer
from core.parser import Parser
from core.compiler import compile_to_vm
from core.convert import convert_to_vm_tuple
from core.vm import VM

app = Flask(__name__, static_folder='static')
CORS(app)

# In-memory storage for shared code
shared_code = {}


@app.route('/')
def index():
    """Serve playground HTML."""
    return send_from_directory('static', 'index.html')


@app.route('/<path:path>')
def static_files(path):
    """Serve static files."""
    return send_from_directory('static', path)


@app.route('/api/run', methods=['POST'])
def run_code():
    """Execute ЖАР code."""
    data = request.json
    code = data.get('code', '')
    
    if not code:
        return jsonify({'success': False, 'error': 'No code provided'}), 400
    
    try:
        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = captured_output = io.StringIO()
        
        # Parse and execute
        lexer = Lexer(code)
        parser = Parser(lexer.tokenize())
        prog = parser.parse()
        tuple_ast = convert_to_vm_tuple(prog)
        bytecode = compile_to_vm(tuple_ast)
        vm = VM()
        vm.run_module(bytecode)
        
        # Get output
        output = captured_output.getvalue()
        sys.stdout = old_stdout
        
        return jsonify({'success': True, 'output': output})
    except Exception as e:
        sys.stdout = old_stdout
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/format', methods=['POST'])
def format_code():
    """Format ЖАР code."""
    data = request.json
    code = data.get('code', '')
    
    if not code:
        return jsonify({'success': False, 'error': 'No code provided'}), 400
    
    try:
        # TODO: Implement code formatting
        # For now, just return the code as-is
        return jsonify({'success': True, 'formatted': code})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/share', methods=['POST'])
def share_code():
    """Share ЖАР code and return shareable link."""
    data = request.json
    code = data.get('code', '')
    
    if not code:
        return jsonify({'success': False, 'error': 'No code provided'}), 400
    
    try:
        # Generate share ID
        import hashlib
        share_id = hashlib.md5(code.encode()).hexdigest()[:8]
        
        # Store code
        shared_code[share_id] = code
        
        return jsonify({'success': True, 'id': share_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/load/<share_id>', methods=['GET'])
def load_shared(share_id):
    """Load shared code."""
    if share_id not in shared_code:
        return jsonify({'success': False, 'error': 'Share ID not found'}), 404
    
    return jsonify({'success': True, 'code': shared_code[share_id]})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)

