import fitz
import pytesseract
from PIL import Image
import io
import os
from app.db.session import get_db_connection

# Se estiver no Windows, aponte o caminho do executável:
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class PDFService:
    @staticmethod
    def process_and_index(file_path: str, book_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        doc = None
        
        try:
            doc = fitz.open(file_path)

            batch_size = 50
            for num_pagina in range(len(doc)):
                pagina = doc.load_page(num_pagina)
                
                # Tentar extração nativa (Rápida)
                texto = pagina.get_text("text").strip()
                
                # Utilizamos o OCR se a página estiver vazia
                if not texto:
                    # Verifica se há imagens na página antes de processar OCR
                    if pagina.get_images(full=True):
                        texto = PDFService._perform_ocr(pagina)
                        texto = f"[Conteúdo via OCR]: {texto}"
                
                texto_limpo = texto.replace('\x00', '')
                
                if texto_limpo.strip():
                    cursor.execute(
                        "INSERT INTO busca_conteudo (livro_id, pagina, texto) VALUES (?, ?, ?)",
                        (book_id, num_pagina + 1, texto_limpo)
                    )
                
                if (num_pagina + 1) % batch_size == 0:
                    conn.commit()
            
            conn.commit()
            print(f"Livro ID {book_id} indexado (Texto + OCR).")
            
        finally:
            if doc: doc.close()
            conn.close()
            if os.path.exists(file_path):
                os.remove(file_path)

    @staticmethod
    def _perform_ocr(pagina) -> str:
        # Renderiza a página como uma imagem (pixmap)
        # Aumentar o matriz (zoom) melhora a precisão do OCR
        pix = pagina.get_pixmap(matrix=fitz.Matrix(2, 2)) 
        img_data = pix.tobytes("png")
        img = Image.open(io.BytesIO(img_data))
        
        # Executa o OCR 
        return pytesseract.image_to_string(img, lang='por')