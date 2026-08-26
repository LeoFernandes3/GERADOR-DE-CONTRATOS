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

---

## 🖨️ Plataforma 3D — Precificação e Orçamentos

Este repositório também contém a **Plataforma 3D**, um sistema web para calcular
preços de impressão 3D (resina e FDM) e gerar orçamentos para clientes.

- Arquivo único: [`plataforma-3d/Plataforma3D.html`](plataforma-3d/Plataforma3D.html) — basta abrir no navegador
- Sem instalação, sem servidor e funciona offline
- Documentação: [`plataforma-3d/README.md`](plataforma-3d/README.md)

