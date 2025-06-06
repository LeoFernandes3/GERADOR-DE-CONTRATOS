# Empacotamento com PyInstaller

Você pode transformar este projeto em um executável (.exe) no Windows com o PyInstaller.

## 🔧 Requisitos
- Python instalado (mesma versão usada no desenvolvimento)
- Microsoft Word instalado (necessário para `docx2pdf` funcionar)

## 📦 Instale o PyInstaller
```bash
pip install pyinstaller
```

## ▶️ Gerar o Executável
No terminal/cmd, dentro da pasta do projeto, execute:

```bash
pyinstaller --onefile --noconsole app_contratos.py
```

### ⚠️ Explicações:
- `--onefile`: Gera um único `.exe`
- `--noconsole`: Oculta o terminal (útil para interfaces gráficas com tkinter)

## 📁 Saída
O executável gerado estará na pasta `dist/`:

```
dist/
└── app_contratos.exe
```

## 📌 Dicas
- Para incluir arquivos como `contrato_template.docx`, copie-os para o mesmo diretório do `.exe` ou use o modo `--add-data` do PyInstaller.
- Para evitar erros de permissão, execute o `.exe` com privilégios de administrador se necessário.

---