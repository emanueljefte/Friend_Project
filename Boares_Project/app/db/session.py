import sqlite3
import os
from app.core.config import settings

def get_db_connection():
    conn = sqlite3.connect(settings.DATABASE_URL, check_same_thread=False)
    conn.execute('PRAGMA busy_timeout = 30000;')
    # Permite acessar os resultados como dicionários (coluna['nome']) em vez de tuplas
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    """
    Inicializa o banco de dados:
    1. Cria as pastas de dados e uploads se não existirem.
    2. Cria as tabelas de metadados e busca textual (FTS5).
    """
    os.makedirs(os.path.dirname(settings.DATABASE_URL), exist_ok=True)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL UNIQUE,
                data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Tabela Virtual FTS5
        cursor.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS busca_conteudo USING fts5(
                livro_id UNINDEXED, 
                pagina UNINDEXED, 
                texto,
                tokenize='trigram'
            )
        ''')
        
        conn.commit()
        print("Banco de Dados e tabelas FTS5 inicializados com sucesso.")
    except sqlite3.Error as e:
        print(f" Erro ao inicializar o banco de dados: {e}")
    finally:
        conn.close()