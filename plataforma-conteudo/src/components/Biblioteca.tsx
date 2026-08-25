"use client";

import type { ItemBiblioteca } from "@/lib/types";
import { FORMATOS_POR_ID } from "@/lib/formats";
import { Botao } from "./ui";

export function Biblioteca({
  itens,
  aberta,
  onFechar,
  onAbrirItem,
  onRemover,
}: {
  itens: ItemBiblioteca[];
  aberta: boolean;
  onFechar: () => void;
  onAbrirItem: (item: ItemBiblioteca) => void;
  onRemover: (id: string) => void;
}) {
  if (!aberta) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div
        className="absolute inset-0 bg-black/60"
        onClick={onFechar}
        role="presentation"
      />
      <aside className="relative flex h-full w-full max-w-md flex-col border-l border-borda bg-painel">
        <header className="flex items-center justify-between border-b border-borda px-5 py-4">
          <div>
            <h2 className="text-[15px] font-semibold">Biblioteca</h2>
            <p className="text-[12px] text-suave">
              {itens.length === 0
                ? "Nada salvo ainda"
                : `${itens.length} roteiro${itens.length > 1 ? "s" : ""} salvo${itens.length > 1 ? "s" : ""} neste navegador`}
            </p>
          </div>
          <Botao variante="fantasma" tamanho="pequeno" onClick={onFechar}>
            Fechar
          </Botao>
        </header>

        <div className="flex-1 overflow-y-auto p-4">
          {itens.length === 0 ? (
            <p className="mt-8 text-center text-[13px] leading-relaxed text-suave">
              Os roteiros que você salvar aparecem aqui,
              <br />
              junto com o briefing do produto.
            </p>
          ) : (
            <ul className="space-y-2">
              {itens.map((item) => {
                const formato = FORMATOS_POR_ID[item.formatoId];
                return (
                  <li
                    key={item.id}
                    className="group flex gap-3 rounded-xl border border-borda bg-painel-alto p-3 transition-colors hover:border-suave/50"
                  >
                    {item.thumb ? (
                      // Miniatura local em base64 — next/image não agrega aqui.
                      // eslint-disable-next-line @next/next/no-img-element
                      <img
                        src={item.thumb}
                        alt=""
                        className="h-14 w-14 shrink-0 rounded-lg object-cover"
                      />
                    ) : (
                      <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-lg bg-painel text-lg">
                        {formato?.emoji ?? "📝"}
                      </div>
                    )}

                    <button
                      type="button"
                      onClick={() => onAbrirItem(item)}
                      className="min-w-0 flex-1 text-left"
                    >
                      <p className="truncate text-[13px] font-medium">{item.roteiro.titulo}</p>
                      <p className="mt-0.5 truncate text-[12px] text-suave">{item.brief.produto}</p>
                      <p className="mt-1 text-[11px] text-suave/70">
                        {formato?.nome ?? item.formatoId} · {item.modo === "ia" ? "IA" : "gravado"} ·{" "}
                        {new Date(item.criadoEm).toLocaleDateString("pt-BR")}
                      </p>
                    </button>

                    <button
                      type="button"
                      aria-label="Remover da biblioteca"
                      onClick={() => onRemover(item.id)}
                      className="h-6 w-6 shrink-0 rounded text-suave opacity-0 transition-opacity hover:bg-borda hover:text-texto group-hover:opacity-100"
                    >
                      ×
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
        </div>
      </aside>
    </div>
  );
}
