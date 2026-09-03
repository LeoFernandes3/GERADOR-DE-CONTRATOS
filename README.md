# Gerador Automático de Contratos `.docx` e `.pdf`

Este repositório fornece uma ferramenta simples em Python com interface gráfica para geração automatizada de contratos personalizados, com base em templates Word e planilhas Excel.

## 🛠 Tecnologias Utilizadas
- Python 3.8+
- tkinter (GUI)
- pandas
- python-docx
- jinja2
- docx2pdf

## 📄 Funcionalidades
- Substituição de variáveis em um modelo `.docx`
- Leitura de dados a partir de uma planilha `.xlsx`
- Geração automática de `.docx` e conversão para `.pdf`
- Interface gráfica simples para usuários não técnicos

## 📦 Instalação

```bash
pip install pandas openpyxl python-docx jinja2 docx2pdf
```

> Para usar a conversão para PDF, o **Microsoft Word precisa estar instalado** no sistema.

## ▶️ Como Usar

1. Execute o script `app_contratos.py`:
```bash
python app_contratos.py
```

2. Selecione:
   - O arquivo `.docx` de template com variáveis (exemplo em `/assets/`)
   - A planilha `.xlsx` com os dados
   - A pasta onde deseja salvar os contratos

3. Os contratos personalizados serão gerados automaticamente em `.docx` e `.pdf`.

## 📂 Estrutura do Projeto

```
.
├── app_contratos.py
├── README.md
└── assets
    └── contrato_template_exemplo.docx
```

## ✅ Exemplo de Variáveis no Template

Use chaves duplas no `.docx` como:

```
{{SOCIO_ANTIGO_NOME}}, {{CAPITAL_SOCIAL}}, {{DATA_CONTRATO}}, etc.
```

## 📧 Contato

Projeto mantido para fins educacionais e empresariais.  
Desenvolvido por [Seu Nome ou Empresa].

---

## 🖨️ Garagem 3D (G3D) — Gestão da loja

Este repositório também contém o sistema da **Garagem 3D**: precificação de impressão 3D
(resina e FDM), orçamentos, pedidos, clientes, controle de estoque e fluxo de caixa.

- **Interface:** [`garagem-3d/GaragemG3D.html`](garagem-3d/GaragemG3D.html) — abre no navegador, funciona offline
- **Backend:** [`garagem-3d/servidor.py`](garagem-3d/servidor.py) — API REST + banco SQLite, em Python puro (sem instalar dependências)
- **Documentação:** [`garagem-3d/README.md`](garagem-3d/README.md)

```bash
cd garagem-3d && python servidor.py     # http://localhost:8000
```
