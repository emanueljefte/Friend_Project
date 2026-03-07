import requests
import time
import os

# Configurações
BASE_URL = "http://127.0.0.1:8000/api/v1"
PDF_TESTE = "teste_integrado.pdf" # Certifique-se de ter um PDF com este nome ou mude aqui

def testar_fluxo_completo():
    print("🔍 Iniciando testes de integração...")

    # 1. Verificar se o servidor está online
    try:
        requests.get("http://127.0.0.1:8000/docs")
    except requests.exceptions.ConnectionError:
        print("❌ Erro: O servidor não está rodando. Execute 'uvicorn app.main:app' primeiro.")
        return

    # 2. Testar Upload
    if not os.path.exists(PDF_TESTE):
        print(f"⚠️  Aviso: Ficheiro '{PDF_TESTE}' não encontrado para teste. Pulando upload.")
    else:
        print(f"📤 Enviando '{PDF_TESTE}'...")
        with open(PDF_TESTE, "rb") as f:
            files = {"file": (PDF_TESTE, f, "application/pdf")}
            response = requests.post(f"{BASE_URL}/books/", files=files)
            
        if response.status_code == 202:
            print("✅ Upload aceite! Aguardando 5 segundos para indexação...")
            time.sleep(5) # Tempo para o BackgroundTask processar
        else:
            print(f"❌ Erro no Upload: {response.text}")

    # 3. Testar Pesquisa
    # Vamos pesquisar por um termo comum que provavelmente existe no seu PDF
    termo = "mentalidade" 
    print(f"🔎 Pesquisando por: '{termo}'...")
    
    response = requests.get(f"{BASE_URL}/search/", params={"q": termo})
    
    if response.status_code == 200:
        dados = response.json()
        print(f"✅ Busca concluída. Resultados encontrados: {dados['total_resultados']}")
        
        for i, res in enumerate(dados['resultados'][:3]): # Mostrar os 3 primeiros
            print(f"  {i+1}. Livro: {res['livro']} | Pág: {res['pagina']}")
            print(f"     Trecho: {res['trecho']}")
    else:
        print(f"❌ Erro na Pesquisa: {response.text}")

    # 4. Verificar Pastas
    print("\n📁 Verificando estrutura de pastas no servidor...")
    if os.path.exists("data/biblioteca.db"):
        print("✅ Banco de dados 'data/biblioteca.db' existe.")
    if os.path.exists("data/uploads"):
        print("✅ Pasta 'data/uploads' existe.")

if __name__ == "__main__":
    testar_fluxo_completo()