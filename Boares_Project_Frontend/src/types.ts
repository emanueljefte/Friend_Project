export interface Livro {
    id: number;
    titulo: string;
    data_criacao: string;
}

export interface ResultadoBusca {
    livro: string;
    pagina: number;
    trecho: string;
}

export interface BuscaResponse {
    termo: string;
    total: number;
    resultados: ResultadoBusca[];
    texto_extraido?: string; 
}