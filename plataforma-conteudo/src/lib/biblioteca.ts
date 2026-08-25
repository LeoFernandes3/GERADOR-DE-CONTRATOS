"use client";

import type { ItemBiblioteca } from "./types";

const CHAVE = "plataforma-conteudo:biblioteca:v1";
const LIMITE = 60;

export function carregarBiblioteca(): ItemBiblioteca[] {
  try {
    const bruto = localStorage.getItem(CHAVE);
    if (!bruto) return [];
    const dados = JSON.parse(bruto);
    return Array.isArray(dados) ? (dados as ItemBiblioteca[]) : [];
  } catch {
    return [];
  }
}

function gravar(itens: ItemBiblioteca[]): ItemBiblioteca[] {
  try {
    localStorage.setItem(CHAVE, JSON.stringify(itens));
  } catch {
    // Quota estourada: derruba as miniaturas dos mais antigos e tenta de novo.
    try {
      const enxuto = itens.map((i, idx) => (idx > 8 ? { ...i, thumb: undefined } : i));
      localStorage.setItem(CHAVE, JSON.stringify(enxuto));
      return enxuto;
    } catch {
      // Desiste em silêncio: a biblioteca é conveniência, não fonte da verdade.
    }
  }
  return itens;
}

export function salvarNaBiblioteca(item: ItemBiblioteca): ItemBiblioteca[] {
  const itens = [item, ...carregarBiblioteca().filter((i) => i.id !== item.id)].slice(0, LIMITE);
  return gravar(itens);
}

export function removerDaBiblioteca(id: string): ItemBiblioteca[] {
  return gravar(carregarBiblioteca().filter((i) => i.id !== id));
}

export function novoId(): string {
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
}
