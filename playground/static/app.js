// ЖАР Playground JavaScript

const editor = document.getElementById('editor');
const output = document.getElementById('output');
const runBtn = document.getElementById('run-btn');
const formatBtn = document.getElementById('format-btn');
const shareBtn = document.getElementById('share-btn');
const clearBtn = document.getElementById('clear-btn');
const exampleSelect = document.getElementById('example-select');

// Examples
const examples = {
    hello: 'печат "Здравей, свят!"',
    functions: `функция сбор(а, б)
    връщай а + б
край

печат сбор(10, 20)`,
    loops: `нека сума = 0
за i от 1 до 10
    нека сума = сума + i
край
печат "Сума:", сума`,
    math: `нека x = 10
нека y = 20
печат "Сума:", x + y
печат "Произведение:", x * y`,
};

// Load example
exampleSelect.addEventListener('change', (e) => {
    const example = examples[e.target.value];
    if (example) {
        editor.value = example;
    }
});

// Run code
runBtn.addEventListener('click', async () => {
    const code = editor.value;
    if (!code.trim()) {
        return;
    }
    
    output.innerHTML = '<div class="loading">Изпълнява се...</div>';
    
    try {
        const response = await fetch('/api/run', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code }),
        });
        
        const result = await response.json();
        
        if (result.success) {
            output.innerHTML = `<div class="success">${result.output}</div>`;
        } else {
            output.innerHTML = `<div class="error">${result.error}</div>`;
        }
    } catch (error) {
        output.innerHTML = `<div class="error">Грешка: ${error.message}</div>`;
    }
});

// Format code
formatBtn.addEventListener('click', async () => {
    const code = editor.value;
    if (!code.trim()) {
        return;
    }
    
    try {
        const response = await fetch('/api/format', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code }),
        });
        
        const result = await response.json();
        
        if (result.success) {
            editor.value = result.formatted;
        } else {
            alert(`Грешка при форматиране: ${result.error}`);
        }
    } catch (error) {
        alert(`Грешка: ${error.message}`);
    }
});

// Share code
shareBtn.addEventListener('click', async () => {
    const code = editor.value;
    if (!code.trim()) {
        return;
    }
    
    try {
        const response = await fetch('/api/share', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code }),
        });
        
        const result = await response.json();
        
        if (result.success) {
            const url = `${window.location.origin}/?id=${result.id}`;
            navigator.clipboard.writeText(url);
            alert('Линкът е копиран в клипборда!');
        } else {
            alert(`Грешка при споделяне: ${result.error}`);
        }
    } catch (error) {
        alert(`Грешка: ${error.message}`);
    }
});

// Clear output
clearBtn.addEventListener('click', () => {
    output.innerHTML = '';
});

