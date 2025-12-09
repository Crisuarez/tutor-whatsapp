import fitz  # pymupdf
import os

PDF_DIR = "pdfs"
SALIDA = "base_teoria.txt"

texto_total = ""

for archivo in os.listdir(PDF_DIR):
    if archivo.lower().endswith(".pdf"):
        ruta = os.path.join(PDF_DIR, archivo)
        doc = fitz.open(ruta)

        print(f"Leyendo {archivo}...")

        for page in doc:
            texto_total += page.get_text()

        doc.close()

with open(SALIDA, "w", encoding="utf-8") as f:
    f.write(texto_total)

print("\n✅ PDFs extraídos correctamente en base_teoria.txt")
