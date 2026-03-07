import type { Livro, BuscaResponse } from './types';

const API_BASE = "http://localhost:8000/api/v1";

export const api = {
    async listBooks(): Promise<Livro[]> {
        const res = await fetch(`${API_BASE}/books/`);
        return res.json();
    },

    async uploadBook(file: File): Promise<Response> {
        const formData = new FormData();
        formData.append('file', file);
        return fetch(`${API_BASE}/books/`, { method: 'POST', body: formData });
    },

    async deleteBook(id: number): Promise<Response> {
        return fetch(`${API_BASE}/books/${id}`, { method: 'DELETE' });
    },

    async search(query: string): Promise<BuscaResponse> {
        const res = await fetch(`${API_BASE}/search/?q=${encodeURIComponent(query)}`);
        return res.json();
    },

    async searchByImage(file: File): Promise<BuscaResponse> {
        const formData = new FormData();
        formData.append('file', file);
        const res = await fetch(`${API_BASE}/search/image`, { method: 'POST', body: formData });
        return res.json();
    }
};