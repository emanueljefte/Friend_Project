from fastapi import APIRouter, Query, HTTPException, UploadFile, File
from app.services.search_service import SearchService
from app.models.search import SearchResponse 
from PIL import Image
import io
import pytesseract

router = APIRouter()

@router.get("/", response_model=SearchResponse)
async def perform_search(q: str = Query(..., min_length=3, description="Termo de busca")):

    results = SearchService.execute_query(q)
    
    if not results:
        # Retornamos uma lista vazia, mas com status 200 (OK) 
        return {
            "termo": q,
            "total_resultados": 0,
            "resultados": []
        }

    return {
        "termo": q,
        "total_resultados": len(results),
        "resultados": results
    }


@router.post("/image")
async def search_by_image(file: UploadFile = File(...)):
    # Validação básica de tipo
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="O arquivo enviado não é uma imagem válida.")

    try:
        # Ler imagem e converter para objeto PIL
        img_content = await file.read()
        img = Image.open(io.BytesIO(img_content))

        # OCR - Extração do texto
        extracted_text = pytesseract.image_to_string(img, lang='por').strip()

        if not extracted_text or len(extracted_text) < 3:
            return {
                "mensagem": "Não foi possível identificar texto suficiente na imagem.",
                "texto_extraido": extracted_text,
                "resultados": []
            }

        # Limpeza do texto para a busca (remove quebras de linha e símbolos)
        search_query = " ".join(extracted_text.split())
        
        results = SearchService.execute_query(search_query)

        return {
            "texto_extraido": search_query,
            "total": len(results),
            "resultados": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar imagem: {str(e)}")