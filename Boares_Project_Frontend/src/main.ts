import './style.css';
import { api } from './api';
import type { ResultadoBusca, Livro } from './types';

// Elementos do DOM
const booksList = document.querySelector<HTMLUListElement>('#booksList')!;
const resultsArea = document.querySelector<HTMLDivElement>('#resultsArea')!;
const searchInput = document.querySelector<HTMLInputElement>('#searchInput')!;
const btnSearch = document.querySelector<HTMLButtonElement>('#btnSearch')!;
const imageInput = document.querySelector<HTMLInputElement>('#imageSearch')!;
const pdfInput = document.querySelector<HTMLInputElement>('#pdfFile')!;
const btnUpload = document.querySelector<HTMLButtonElement>('#btnUpload')!;

const pdfLabelText = document.querySelector<HTMLSpanElement>('label[for="pdfFile"] span:first-child')!;
const pdfLabelSubtext = document.querySelector<HTMLSpanElement>('label[for="pdfFile"] span:last-child')!;

// Escuta a mudança no input de ficheiro
pdfInput.addEventListener('change', () => {
    const file = pdfInput.files?.[0];
    if (file) {
        pdfLabelText.innerText = "FICHEIRO SELECIONADO";
        pdfLabelText.classList.replace('text-slate-500', 'text-indigo-600');
        
        pdfLabelSubtext.innerText = file.name;
        pdfLabelSubtext.classList.replace('text-slate-400', 'font-bold');
    } else {
        pdfLabelText.innerText = "SELECIONAR PDF";
        pdfLabelSubtext.innerText = "Arraste ou clique aqui";
    }
});

/**
 * Gestão de Livros (Listagem e Delete)
 */
async function updateBooks(): Promise<void> {
    try {
        const books = await api.listBooks();
        booksList.innerHTML = books.map((book: Livro) => `
            <li class="flex justify-between items-center p-3 bg-white rounded-lg border border-gray-100 group shadow-sm mb-2">
                <span class="text-sm font-medium truncate text-gray-700 uppercase tracking-tight">${book.titulo}</span>
                <button data-id="${book.id}" class="delete-btn text-xs font-bold text-red-500 hover:text-red-700 opacity-0 group-hover:opacity-100 transition-all px-2 py-1 border border-red-200 rounded">
                    ELIMINAR
                </button>
            </li>
        `).join('');

        document.querySelectorAll('.delete-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const id = (e.currentTarget as HTMLButtonElement).dataset.id;
                if (id && confirm("Deseja eliminar este livro?")) {
                    await api.deleteBook(Number(id));
                    await updateBooks();
                }
            });
        });
    } catch (err) {
        console.error("Erro ao carregar livros:", err);
    }
}

/**
 * Upload de PDF
 */
btnUpload.addEventListener('click', async () => {
    const file = pdfInput.files?.[0];
    if (!file) return alert("Selecione um PDF.");

    const labelContainer = document.querySelector('label[for="pdfFile"]');
    labelContainer?.classList.add('border-indigo-500', 'bg-indigo-50');
    
    btnUpload.disabled = true;
    btnUpload.innerText = "... PROCESSANDO ...";

    try {
        const res = await api.uploadBook(file);
        if (res.status === 409) {
            alert("Erro: Livro já existe.");
        } else {
            alert("Sucesso: Livro indexado!");
            pdfInput.value = "";

            // RESET VISUAL
            pdfLabelText.innerText = "SELECIONAR PDF";
            pdfLabelText.classList.replace('text-indigo-600', 'text-slate-500');
            pdfLabelSubtext.innerText = "Arraste ou clique aqui";

            await updateBooks();
        }
    } catch (err) {
        alert("Erro no servidor.");
    } finally {
        btnUpload.disabled = false;
        btnUpload.innerText = "INDEXAR LIVRO";
    }
});

/**
 * Busca Textual (PLN)
 */
btnSearch.addEventListener('click', async () => {
    const q = searchInput.value;
    if (q.length < 2) return;
    
    resultsArea.innerHTML = '<div class="p-10 text-center text-indigo-600 font-bold tracking-widest">BUSCANDO NO ÍNDICE...</div>';
    
    try {
        const data = await api.search(q);
        renderResults(data.resultados);
    } catch (err) {
        resultsArea.innerHTML = '<p class="text-red-500 text-center p-10 font-bold">ERRO NA API</p>';
    }
});

/**
 * Busca por Imagem (OCR)
 */
imageInput.addEventListener('change', async (e) => {
    const file = (e.target as HTMLInputElement).files?.[0];
    if (!file) return;

    resultsArea.innerHTML = '<div class="p-10 text-center text-indigo-600 font-bold tracking-widest text-sm uppercase italic">Backend executando OCR na imagem...</div>';
    
    try {
        const data = await api.searchByImage(file);
        searchInput.value = data.texto_extraido || "";
        renderResults(data.resultados);
    } catch (err) {
        resultsArea.innerHTML = '<p class="text-red-500 p-10 text-center font-bold">ERRO NO OCR</p>';
    }
});

function renderResults(results: ResultadoBusca[]): void {
    if (results.length === 0) {
        resultsArea.innerHTML = '<div class="text-center py-20 text-gray-400 font-medium">NENHUM RESULTADO PARA ESTA CONSULTA.</div>';
        return;
    }
    
    resultsArea.innerHTML = results.map(res => `
        <div class="p-6 bg-white border-l-4 border-indigo-500 rounded-r-xl shadow-sm hover:shadow-md transition-all mb-4">
            <div class="flex justify-between items-center mb-4 border-b border-gray-100 pb-2">
                <h4 class="font-black text-gray-900 uppercase text-xs tracking-widest">${res.livro}</h4>
                <span class="text-[10px] font-bold text-white bg-indigo-600 px-3 py-1 rounded">PÁGINA ${res.pagina}</span>
            </div>
            <p class="text-gray-700 text-sm leading-relaxed font-serif">
                "...${res.trecho}..."
            </p>
        </div>
    `).join('');
}

// Início
updateBooks();