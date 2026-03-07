from pydantic import BaseModel
from typing import List

class SearchResult(BaseModel):
    livro: str
    pagina: int
    trecho: str

class SearchResponse(BaseModel):
    termo: str
    total_resultados: int
    resultados: List[SearchResult]