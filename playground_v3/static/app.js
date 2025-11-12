// ЖАР Playground v3 - JavaScript

// Initialize CodeMirror
const editorTextarea = document.getElementById('editor');
const editor = CodeMirror.fromTextArea(editorTextarea, {
    mode: 'text/x-zhar', // ЖАР language mode
    theme: 'monokai',
    lineNumbers: true,
    indentUnit: 4,
    indentWithTabs: false,
    autofocus: true,
    lineWrapping: true,
    matchBrackets: true,
    autoCloseBrackets: true,
    foldGutter: true,
    gutters: ["CodeMirror-linenumbers", "CodeMirror-foldgutter"],
    extraKeys: {
        "Ctrl-Space": function(cm) {
            CodeMirror.showHint(cm, CodeMirror.hint.zhar);
        },
        "Ctrl-Enter": function(cm) {
            if (runBtn) runBtn.click();
        },
        "Ctrl-Shift-F": function(cm) {
            if (fmtBtn) fmtBtn.click();
        }
    },
    hintOptions: {
        hint: CodeMirror.hint.zhar,
        completeSingle: false
    }
});

// Get elements
const output = document.getElementById('output');
const documentation = document.getElementById('documentation');
const errors = document.getElementById('errors');
const runBtn = document.getElementById('run-btn');
const fmtBtn = document.getElementById('fmt-btn');
const docBtn = document.getElementById('doc-btn');
const shareBtn = document.getElementById('share-btn');
const exportBtn = document.getElementById('export-btn');
const importBtn = document.getElementById('import-btn');
const typeCheckCb = document.getElementById('type-check-cb');
const exampleSelect = document.getElementById('example-select');
const clearEditorBtn = document.getElementById('clear-editor-btn');
const clearOutputBtn = document.getElementById('clear-output-btn');
const clearDocBtn = document.getElementById('clear-doc-btn');

// Examples - loaded from server
let examples = {};

// Load examples from server
fetch('/api/examples')
    .then(response => response.json())
    .then(data => {
        examples = data;
        // Update example select
        exampleSelect.innerHTML = '<option value="">Примери...</option>';
        for (const [key, example] of Object.entries(examples)) {
            const option = document.createElement('option');
            option.value = key;
            option.textContent = example.title;
            exampleSelect.appendChild(option);
        }
    })
    .catch(error => {
        console.error('Error loading examples:', error);
        // Fallback examples
        examples = {
            hello: { code: 'печат("Здравей, свят!")' },
            math: { code: 'нека a = 10\nнека b = 5\nпечат("a + b = " + (a + b))' },
            functions: { code: 'функция събирай(a, b) { връщай a + b }\nпечат("Резултат: " + събирай(10, 20))' }
        };
    });

// Load example
exampleSelect.addEventListener('change', (e) => {
    const exampleKey = e.target.value;
    const example = examples[exampleKey];
    if (example) {
        editor.setValue(example.code || example);
        // Clear previous output/errors
        output.innerHTML = '';
        errors.innerHTML = '';
        clearErrorHighlights();
    }
});

// Run code
runBtn.addEventListener('click', async () => {
    const code = editor.getValue();
    if (!code.trim()) {
        return;
    }
    
    output.innerHTML = '<div class="loading">Изпълнява се...</div>';
    errors.innerHTML = '';
    
    try {
        const response = await fetch('/api/run', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                code: code,
                type_check: typeCheckCb.checked,
            }),
        });
        
        const result = await response.json();
        
        if (result.success) {
            if (result.output) {
                output.innerHTML = `<div class="success">${escapeHtml(result.output)}</div>`;
            } else {
                output.innerHTML = '<div class="success">Кодът е изпълнен успешно (няма изход)</div>';
            }
            
            // Show type errors if any
            if (result.type_errors && result.type_errors.length > 0) {
                let errorsHtml = '<h4>Type Errors:</h4>';
                result.type_errors.forEach(err => {
                    errorsHtml += `<div class="error-item">
                        <div class="error-type">Type Error</div>
                        <div class="error-message">${escapeHtml(err.message || err.error || JSON.stringify(err))}</div>
                    </div>`;
                });
                errors.innerHTML = errorsHtml;
            }
        } else {
            output.innerHTML = `<div class="error">Грешка: ${escapeHtml(result.error)}</div>`;
            if (result.error_type) {
                errors.innerHTML = `<div class="error-item">
                    <div class="error-type">${escapeHtml(result.error_type)}</div>
                    <div class="error-message">${escapeHtml(result.error)}</div>
                </div>`;
            }
        }
    } catch (error) {
        output.innerHTML = `<div class="error">Грешка: ${escapeHtml(error.message)}</div>`;
        errors.innerHTML = `<div class="error-item">
            <div class="error-type">Network Error</div>
            <div class="error-message">${escapeHtml(error.message)}</div>
        </div>`;
    }
});

// Format code
fmtBtn.addEventListener('click', async () => {
    const code = editor.getValue();
    if (!code.trim()) {
        return;
    }
    
    try {
        const response = await fetch('/api/fmt', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code: code }),
        });
        
        const result = await response.json();
        
        if (result.success) {
            editor.setValue(result.formatted);
            output.innerHTML = '<div class="success">Кодът е форматиран успешно</div>';
        } else {
            output.innerHTML = `<div class="error">Грешка при форматиране: ${escapeHtml(result.error)}</div>`;
        }
    } catch (error) {
        output.innerHTML = `<div class="error">Грешка: ${escapeHtml(error.message)}</div>`;
    }
});

// Generate documentation
docBtn.addEventListener('click', async () => {
    const code = editor.getValue();
    if (!code.trim()) {
        return;
    }
    
    documentation.innerHTML = '<div class="loading">Генерира се документация...</div>';
    
    try {
        const response = await fetch('/api/doc', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code: code }),
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Render markdown if marked is available
            if (typeof marked !== 'undefined') {
                documentation.innerHTML = marked.parse(result.documentation);
            } else {
                documentation.innerHTML = `<pre>${escapeHtml(result.documentation)}</pre>`;
            }
        } else {
            documentation.innerHTML = `<div class="error">Грешка: ${escapeHtml(result.error)}</div>`;
        }
    } catch (error) {
        documentation.innerHTML = `<div class="error">Грешка: ${escapeHtml(error.message)}</div>`;
    }
});

// Share code
shareBtn.addEventListener('click', async () => {
    const code = editor.getValue();
    if (!code.trim()) {
        return;
    }
    
    try {
        const response = await fetch('/api/share', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code: code }),
        });
        
        const result = await response.json();
        
        if (result.success) {
            const url = `${window.location.origin}${result.url}`;
            await navigator.clipboard.writeText(url);
            output.innerHTML = '<div class="success">Линкът е копиран в клипборда!</div>';
        } else {
            output.innerHTML = `<div class="error">Грешка при споделяне: ${escapeHtml(result.error)}</div>`;
        }
    } catch (error) {
        output.innerHTML = `<div class="error">Грешка: ${escapeHtml(error.message)}</div>`;
    }
});

// Export code
exportBtn.addEventListener('click', () => {
    const code = editor.getValue();
    if (!code.trim()) {
        output.innerHTML = '<div class="error">Няма код за експорт</div>';
        return;
    }
    
    // Create blob and download
    const blob = new Blob([code], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'code.zhar';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    output.innerHTML = '<div class="success">Кодът е експортиран като code.zhar</div>';
});

// Import code
importBtn.addEventListener('click', () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.zhar,.txt';
    input.onchange = (e) => {
        const file = e.target.files[0];
        if (!file) return;
        
        const reader = new FileReader();
        reader.onload = (e) => {
            const code = e.target.result;
            editor.setValue(code);
            output.innerHTML = '<div class="success">Кодът е зареден успешно</div>';
            // Clear previous output/errors
            errors.innerHTML = '';
            clearErrorHighlights();
        };
        reader.readAsText(file);
    };
    input.click();
});

// Clear buttons
clearEditorBtn.addEventListener('click', () => {
    editor.setValue('');
});

clearOutputBtn.addEventListener('click', () => {
    output.innerHTML = '';
});

clearDocBtn.addEventListener('click', () => {
    documentation.innerHTML = '';
});

// Keyboard shortcuts are handled by CodeMirror extraKeys configuration
// Additional shortcuts can be added here if needed

// Load shared code from URL
window.addEventListener('load', () => {
    const urlParams = new URLSearchParams(window.location.search);
    const shareId = urlParams.get('id');
    
    if (shareId) {
        fetch(`/api/load/${shareId}`)
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    editor.setValue(result.code);
                }
            })
            .catch(error => {
                console.error('Error loading shared code:', error);
            });
    }
});

// Utility function to escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Error highlighting in editor
function highlightErrors(errors) {
    // Clear previous markers
    if (window.errorMarkers) {
        window.errorMarkers.forEach(marker => marker.clear());
    }
    window.errorMarkers = [];
    
    // Add markers for each error
    errors.forEach(err => {
        if (err.line) {
            const line = err.line - 1; // CodeMirror uses 0-based line numbers
            const col = err.column || 0;
            const length = err.length || 1;
            
            // Add line marker
            const marker = editor.addLineClass(line, 'background', 'error-line');
            window.errorMarkers.push({ clear: () => editor.removeLineClass(line, 'background', 'error-line') });
            
            // Add text marker if column is available
            if (col > 0) {
                const from = { line: line, ch: col - 1 };
                const to = { line: line, ch: col - 1 + length };
                const textMarker = editor.markText(from, to, {
                    className: 'error-text',
                    title: err.message || err.error || 'Error'
                });
                window.errorMarkers.push(textMarker);
            }
        }
    });
}

// Clear error highlights
function clearErrorHighlights() {
    if (window.errorMarkers) {
        window.errorMarkers.forEach(marker => marker.clear());
        window.errorMarkers = [];
    }
}

// Clear errors when editor changes
editor.on('change', () => {
    clearErrorHighlights();
    errors.innerHTML = '';
});

// Check server status on load
fetch('/api/status')
    .then(response => response.json())
    .then(result => {
        console.log('Server status:', result);
    })
    .catch(error => {
        console.error('Error checking server status:', error);
    });

