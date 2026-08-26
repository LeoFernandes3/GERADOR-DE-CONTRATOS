#!/bin/bash
# Garagem 3D - inicia o servidor do sistema
cd "$(dirname "$0")" || exit 1
echo ""
echo "  Iniciando o sistema da Garagem 3D..."
echo "  Nao feche esta janela enquanto estiver usando o sistema."
echo ""
if command -v python3 >/dev/null 2>&1; then
  python3 servidor.py
else
  echo "  Python 3 nao encontrado. Instale em https://www.python.org/downloads/"
  read -r -p "  Aperte Enter para fechar."
fi
