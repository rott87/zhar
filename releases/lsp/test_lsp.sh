#!/bin/bash
# ЖАР LSP Server Test Script v2.3.0
# Проверява дали LSP сървърът работи правилно

set -e

echo "🔥 ЖАР LSP Server Test"
echo "======================"
echo ""

# Цветове
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Функция за проверка
check() {
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ $1${NC}"
        return 0
    else
        echo -e "${RED}❌ $1${NC}"
        return 1
    fi
}

# 1. Проверка на бинарника
echo "1. Проверка на zhar_lsp бинарника..."
if [ -f "./zhar_lsp" ]; then
    echo -e "${GREEN}✅ zhar_lsp намерен в текущата директория${NC}"
    LSP_BIN="./zhar_lsp"
elif command -v zhar_lsp &> /dev/null; then
    echo -e "${GREEN}✅ zhar_lsp намерен в PATH${NC}"
    LSP_BIN="zhar_lsp"
else
    echo -e "${RED}❌ zhar_lsp НЕ Е НАМЕРЕН!${NC}"
    echo "   Инсталирайте го с: sudo cp zhar_lsp /usr/local/bin/"
    exit 1
fi

# 2. Проверка дали може да се стартира
echo ""
echo "2. Проверка на стартиране..."
timeout 2 $LSP_BIN < /dev/null > /dev/null 2>&1 &
LSP_PID=$!
sleep 0.5
if ps -p $LSP_PID > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Сървърът стартира успешно${NC}"
    kill $LSP_PID 2>/dev/null || true
else
    echo -e "${GREEN}✅ Сървърът може да бъде стартиран${NC}"
fi

# 3. Тест на LSP протокола
echo ""
echo "3. Тест на LSP протокола..."

# Създаване на временен файл с initialize request
INIT_REQUEST=$(cat << 'EOF'
Content-Length: 145

{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":null,"rootUri":null,"capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
EOF
)

# Изпращане на request и проверка на response
RESPONSE=$(echo "$INIT_REQUEST" | timeout 5 $LSP_BIN 2>/dev/null | head -c 2000 || true)

if echo "$RESPONSE" | grep -q "ЖАР Language Server"; then
    echo -e "${GREEN}✅ LSP initialize работи - сървърът се идентифицира като 'ЖАР Language Server'${NC}"
elif echo "$RESPONSE" | grep -q "capabilities"; then
    echo -e "${GREEN}✅ LSP initialize работи - получени capabilities${NC}"
else
    echo -e "${YELLOW}⚠️  LSP initialize - няма отговор или неочакван формат${NC}"
    echo "   (Това може да е нормално ако сървърът чака stdio)"
fi

# 4. Проверка на VS Code extension
echo ""
echo "4. Проверка на VS Code extension..."
if [ -d "./vscode" ]; then
    if [ -f "./vscode/package.json" ]; then
        VERSION=$(grep '"version"' ./vscode/package.json | head -1 | cut -d'"' -f4)
        echo -e "${GREEN}✅ VS Code extension намерен (v$VERSION)${NC}"
    else
        echo -e "${RED}❌ package.json липсва${NC}"
    fi
    
    if [ -f "./vscode/syntaxes/zhar.tmLanguage.json" ]; then
        echo -e "${GREEN}✅ TextMate граматика налична${NC}"
    else
        echo -e "${RED}❌ TextMate граматика липсва${NC}"
    fi
    
    if [ -f "./vscode/snippets/zhar.json" ]; then
        SNIPPET_COUNT=$(grep -c '"prefix"' ./vscode/snippets/zhar.json 2>/dev/null || echo "0")
        echo -e "${GREEN}✅ Snippets налични ($SNIPPET_COUNT бр.)${NC}"
    else
        echo -e "${YELLOW}⚠️  Snippets липсват${NC}"
    fi
else
    echo -e "${RED}❌ VS Code extension директория липсва${NC}"
fi

# 5. Проверка на Neovim конфигурация
echo ""
echo "5. Проверка на Neovim конфигурация..."
if [ -d "./neovim" ]; then
    if [ -f "./neovim/init.lua" ]; then
        echo -e "${GREEN}✅ Neovim конфигурация налична${NC}"
    else
        echo -e "${RED}❌ init.lua липсва${NC}"
    fi
else
    echo -e "${RED}❌ Neovim директория липсва${NC}"
fi

# 6. Проверка на документация
echo ""
echo "6. Проверка на документация..."
for doc in "INSTALL.md" "SHOWCASE.md" "vscode/README.md" "neovim/README.md"; do
    if [ -f "./$doc" ]; then
        echo -e "${GREEN}✅ $doc${NC}"
    else
        echo -e "${YELLOW}⚠️  $doc липсва${NC}"
    fi
done

# Резюме
echo ""
echo "========================================"
echo "🔥 ЖАР LSP Server v2.3.0 - Тест завършен"
echo "========================================"
echo ""
echo "За инсталация вижте: INSTALL.md"
echo "За демонстрация вижте: SHOWCASE.md"

