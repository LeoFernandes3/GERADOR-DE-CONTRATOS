# 📝 Gerador Automático de Contratos
Aplicação em Python com interface gráfica para gerar contratos personalizados em lote, a partir de um modelo Word (.docx) e dados organizados em uma planilha Excel (.xlsx). Ideal para empresas, escritórios jurídicos, contadores e quem precisa produzir documentos padronizados de forma rápida e segura.
🚀 Funcionalidades
✅ Substituição automática de variáveis no contrato ({{NOME_CLIENTE}}, {{VALOR}}, etc.)
✅ Leitura de dados de uma planilha .xlsx
✅ Geração de arquivos .docx e conversão para .pdf
✅ Interface simples com menus para selecionar arquivos (GUI com tkinter)
✅ Pronto para ser empacotado como .exe com PyInstaller

A aplicação gera automaticamente contratos personalizados para cada linha da planilha.
🛠 Tecnologias:
Python
tkinter (GUI)
pandas (manipulação de planilhas)
jinja2 (template engine)
python-docx (manipulação de .docx)
docx2pdf (conversão para PDF – exige Microsoft Word)
