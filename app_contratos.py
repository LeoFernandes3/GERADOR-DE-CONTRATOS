import pandas as pd
from docx import Document
from jinja2 import Template
import os
from tkinter import Tk, filedialog, messagebox
from docx2pdf import convert

def render_template(doc_path, context):
    doc = Document(doc_path)
    new_doc = Document()
    for p in doc.paragraphs:
        tpl = Template(p.text)
        txt = tpl.render(context)
        para = new_doc.add_paragraph(txt)
        para.style = p.style
    return new_doc

def main():
    root = Tk()
    root.withdraw()

    template_path = filedialog.askopenfilename(title="Selecione o template .docx")
    data_path = filedialog.askopenfilename(title="Selecione a planilha .xlsx")

    if not template_path or not data_path:
        messagebox.showerror("Erro", "Você deve selecionar um template e uma planilha.")
        return

    output_dir = filedialog.askdirectory(title="Selecione a pasta de saída")
    os.makedirs(output_dir, exist_ok=True)

    df = pd.read_excel(data_path)
    for _, row in df.iterrows():
        context = {k: str(v).strip() for k, v in row.to_dict().items()}
        name = context['SOCIO_ANTIGO_NOME'].replace(' ', '_')
        out_docx = os.path.join(output_dir, f"Contrato_{name}.docx")
        out_pdf = os.path.join(output_dir, f"Contrato_{name}.pdf")

        final_doc = render_template(template_path, context)
        final_doc.save(out_docx)

        try:
            convert(out_docx, out_pdf)
        except Exception as e:
            print("Erro ao converter PDF:", e)

    messagebox.showinfo("Concluído", "Contratos gerados com sucesso!")

if __name__ == "__main__":
    main()