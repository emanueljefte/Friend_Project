from app.db.session import get_db_connection
from typing import List, Dict

class SearchService:
    @staticmethod
    def execute_query(term: str) -> List[Dict]:
        """
        Realiza a busca textual e retorna resultados formatados.
        """
        conn = get_db_connection()
        cursor = conn.cursor()

        clean_term = term.replace('"', '').replace("'", "").strip()
        
        # A função snippet() é do FTS5:
        # 1. 'busca_conteudo' -> Tabela
        # 2. '2' -> Índice da coluna 'texto' (livro_id=0, pagina=1, texto=2)
        # 3. '<b>', '</b>' -> Tags para destacar o termo
        # 4. '...' -> Indicador de texto omitido
        # 5. '120' -> Número aproximado de palavras no snippet
        query = '''
            SELECT 
                l.titulo, 
                b.pagina, 
                snippet(busca_conteudo, 2, '<b>', '</b>', '...', 120) as trecho,
                rank
            FROM busca_conteudo b
            JOIN livros l ON l.id = b.livro_id
            WHERE busca_conteudo MATCH ?
            ORDER BY rank 
            LIMIT 20
        '''
        
        try:
            cursor.execute(query, (clean_term,))
            rows = cursor.fetchall()
            
            # Formatamos os dados para o modelo Pydantic esperado pelo endpoint
            results = []
            for row in rows:
                results.append({
                    "livro": row["titulo"],
                    "pagina": row["pagina"],
                    # Limpamos quebras de linha excessivas para o JSON ficar limpo
                    "trecho": row["trecho"].replace('\n', ' ').strip()
                })
            
            return results
            
        except Exception as e:
            print(f"Erro na busca: {e}")
            return []
        finally:
            conn.close()