from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File, status
from typing import List
import os
import uuid
import sqlite3
from app.db.session import get_db_connection
from app.services.pdf_service import PDFService
from app.core.config import settings

router = APIRouter()

@router.post("/", status_code=status.HTTP_202_ACCEPTED)
async def upload_book(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Apenas ficheiros PDF são permitidos.")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Verificação prévia de duplicata
        cursor.execute("SELECT id FROM livros WHERE titulo = ?", (file.filename,))
        if cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, 
                detail=f"O livro '{file.filename}' já existe no sistema."
            )

        cursor.execute("INSERT INTO livros (titulo) VALUES (?)", (file.filename,))
        book_id = cursor.lastrowid
        conn.commit()
        
    except sqlite3.IntegrityError:
        # Caso ocorra uma condição de corrida entre a verificação e a inserção
        raise HTTPException(status_code=409, detail="Erro de integridade: Livro já cadastrado.")
    finally:
        conn.close()

    # Salvar ficheiro temporário
    file_ext = os.path.splitext(file.filename)[1]
    temp_filename = f"{book_id}_{uuid.uuid4().hex}{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, temp_filename)
    
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Disparar processamento pesado (Texto + OCR) em background
    background_tasks.add_task(PDFService.process_and_index, file_path, book_id)

    return {"id": book_id, "mensagem": "Upload concluído. O livro está sendo indexado."}

@router.get("/", response_model=List[dict])
async def list_books():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, titulo, data_criacao FROM livros ORDER BY data_criacao DESC")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Verifica existência
        cursor.execute("SELECT id FROM livros WHERE id = ?", (book_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Livro não encontrado")

        cursor.execute("DELETE FROM busca_conteudo WHERE livro_id = ?", (book_id,))
        cursor.execute("DELETE FROM livros WHERE id = ?", (book_id,))
        conn.commit()
    finally:
        conn.close()