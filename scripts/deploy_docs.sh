#!/bin/bash
# ЖАР Docs Deploy Script
# Деплой на doc.vi-lab.eu
#
# Използване: ./scripts/deploy_docs.sh [user@server]

set -e

# Конфигурация
SERVER="${1:-root@vi-lab.eu}"
REMOTE_PATH="/var/www/doc"
LOCAL_DOCS="/home/ghost/zhar/docs/site"

echo "🔨 Building documentation..."
cd "$LOCAL_DOCS"
mkdocs build

echo "📦 Deploying to $SERVER:$REMOTE_PATH..."
rsync -avz --delete \
    --exclude '.git' \
    --exclude '*.pyc' \
    --exclude '__pycache__' \
    site/ "$SERVER:$REMOTE_PATH/"

echo "🔧 Setting permissions..."
ssh "$SERVER" "chown -R www-data:www-data $REMOTE_PATH && chmod -R 755 $REMOTE_PATH"

echo "🔄 Reloading Apache..."
ssh "$SERVER" "systemctl reload apache2"

echo "✅ Done! Site is live at https://doc.vi-lab.eu"

