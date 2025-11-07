#!/bin/bash

# ЖАР Web Interpreter - Стартиращ скрипт
# Автоматично setup и стартиране на уеб интерпретатора

echo "🔥 ЖАР Web Interpreter - Стартиране"
echo "=================================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не е намерен. Моля инсталирайте Python 3.10+"
    exit 1
fi

echo "✅ Python намерен: $(python3 --version)"

# Check if we're in the right directory
if [ ! -f "server.py" ]; then
    echo "❌ Моля стартирайте скрипта от /web директорията"
    exit 1
fi

# Install dependencies
echo "📦 Инсталиране на зависимости..."
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
    if [ $? -eq 0 ]; then
        echo "✅ Зависимостите са инсталирани успешно"
    else
        echo "❌ Грешка при инсталиране на зависимости"
        exit 1
    fi
else
    echo "⚠️  requirements.txt не е намерен"
fi

# Check if Flask is installed
python3 -c "import flask" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ Flask е достъпен"
else
    echo "❌ Flask не е инсталиран. Опитайте: pip3 install flask flask-cors"
    exit 1
fi

# Start server
echo "🚀 Стартиране на сървъра..."
echo "📍 URL: http://localhost:5000"
echo "🛑 Спрете със Ctrl+C"
echo "=================================="

# Set Flask environment
export FLASK_ENV=development
export FLASK_DEBUG=1

# Start the server
python3 server.py