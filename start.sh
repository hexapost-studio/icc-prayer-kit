#!/bin/bash
cd "$(dirname "$0")"

# Check Node.js
if ! command -v node &>/dev/null; then
  echo "⚠  Node.js est requis. Téléchargez-le sur https://nodejs.org"
  if command -v open &>/dev/null; then open "https://nodejs.org"; fi
  exit 1
fi

# Install deps if needed
if [ ! -d "node_modules" ]; then
  echo "📦 Installation des dépendances (une seule fois)..."
  npm install --silent
fi

# Check API key
if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo ""
  echo "⚠  Clé API manquante."
  echo "   Définis-la avec : export ANTHROPIC_API_KEY=\"sk-ant-...\""
  echo "   Ou ajoute-la dans ton ~/.zshrc / ~/.bash_profile"
  echo ""
fi

# Open browser after 2s
if command -v open &>/dev/null; then
  (sleep 2 && open "http://localhost:3000") &
elif command -v xdg-open &>/dev/null; then
  (sleep 2 && xdg-open "http://localhost:3000") &
fi

echo ""
echo "🙏 ICC Prayer Kit"
echo "──────────────────────────────"
echo "   Dashboard  → http://localhost:3000/"
echo "──────────────────────────────"
echo ""

node server.js
