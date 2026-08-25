"use client";

import { useState } from "react";
import type { Roteiro, Modo } from "@/lib/types";
import { FORMATOS_POR_ID } from "@/lib/formats";
import { roteiroParaTexto, promptsParaTexto, baixarTexto, nomeDeArquivo } from "@/lib/exportar";
import { Botao, BotaoCopiar, Aviso, Carregando } from "./ui";

const AJUSTES_RAPIDOS = [
  "Troca o gancho por um mais forte",
  "Deixa mais curto e mais direto",
  "Tom mais bem-humorado",
  "Menos vendedor, mais conversa",
  "Mais concreto: números e tempo",
  "Refaz o CTA",
];

function Bloco({ rotulo, children }: { rotulo: string; children: React.ReactNode }) {
  return (
    <div className="grid gap-1 sm:grid-cols-[92px_1fr] sm:gap-3">
      <span className="pt-px text-[11px] font-semibold uppercase tracking-wide text-suave">{rotulo}</span>
      <div className="text-[13.5px] leading-relaxed">{children}</div>
    </div>
  );
}

export function PainelRoteiro({
  roteiro,
  modo,
  onRefinar,
  refinando,
  erro,
  onSalvar,
  salvo,
}: {
  roteiro: Roteiro;
  modo: Modo;
  onRefinar: (pedido: string) => void;
  refinando: boolean;
  erro: string;
  onSalvar: () => void;
  salvo: boolean;
}) {
  const [pedido, setPedido] = useState("");
  const formato = FORMATOS_POR_ID[roteiro.formatoId];
  const textoCompleto = roteiroParaTexto(roteiro, modo);
  const prompts = promptsParaTexto(roteiro);

  function enviar(texto: string) {
    if (!texto.trim() || refinando) return;
    onRefinar(texto.trim());
    setPedido("");
  }

  return (
    <div className="space-y-5 surgir">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-lg font-semibold leading-tight">{roteiro.titulo}</h2>
          <p className="mt-1 text-[13px] text-suave">
            {formato ? `${formato.emoji} ${formato.nome}` : roteiro.formatoId} · {roteiro.duracaoTotal} ·{" "}
            {roteiro.estilo} · {modo === "ia" ? "gerado por IA" : "gravado"}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <BotaoCopiar texto={textoCompleto} rotulo="Copiar roteiro" />
          {prompts && <BotaoCopiar texto={prompts} rotulo="Copiar só os prompts" />}
          <Botao variante="secundario" tamanho="pequeno" onClick={() => baixarTexto(nomeDeArquivo(roteiro), textoCompleto)}>
            Baixar .txt
          </Botao>
          <Botao variante={salvo ? "fantasma" : "secundario"} tamanho="pequeno" onClick={onSalvar} disabled={salvo}>
            {salvo ? "Salvo ✓" : "Salvar na biblioteca"}
          </Botao>
        </div>
      </div>

      <ol className="space-y-3">
        {roteiro.cenas.map((cena) => (
          <li key={cena.numero} className="rounded-xl border border-borda bg-painel-alto p-4">
            <div className="mb-3 flex items-center gap-2.5">
              <span className="flex h-6 w-6 items-center justify-center rounded-md bg-marca/15 text-[12px] font-semibold text-marca-suave">
                {cena.numero}
              </span>
              <span className="text-[13px] font-semibold">{cena.nome}</span>
              <span className="rounded-md border border-borda bg-painel px-1.5 py-0.5 font-mono text-[11px] text-suave">
                {cena.timestamp}
              </span>
            </div>

            <div className="space-y-2.5">
              <Bloco rotulo={modo === "ia" ? "Cena" : "Imagem"}>
                <span className="text-suave">{cena.acaoVisual}</span>
              </Bloco>

              <Bloco rotulo="Narração">
                <span className="border-l-2 border-marca/40 pl-2.5 italic">&ldquo;{cena.narracao}&rdquo;</span>
              </Bloco>

              {cena.textoNaTela && (
                <Bloco rotulo="Na tela">
                  <span className="rounded-md bg-painel px-2 py-1 font-medium">{cena.textoNaTela}</span>
                </Bloco>
              )}

              {cena.corte && (
                <Bloco rotulo="Corte">
                  <span className="text-suave">{cena.corte}</span>
                </Bloco>
              )}

              {cena.promptIA && (
                <div className="mt-3 rounded-lg border border-borda bg-painel p-3">
                  <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="text-[11px] font-semibold uppercase tracking-wide text-marca-suave">
                      Prompt de geração
                    </span>
                    <BotaoCopiar
                      texto={cena.movimentoCamera ? `${cena.promptIA}, ${cena.movimentoCamera}` : cena.promptIA}
                      variante="fantasma"
                    />
                  </div>
                  <p className="font-mono text-[12px] leading-relaxed text-suave">{cena.promptIA}</p>
                  {cena.movimentoCamera && (
                    <p className="mt-2 text-[12px] text-suave">
                      <span className="text-texto">Câmera:</span> {cena.movimentoCamera}
                    </p>
                  )}
                </div>
              )}
            </div>
          </li>
        ))}
      </ol>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-borda bg-painel-alto p-4">
          <h3 className="mb-2 text-[13px] font-semibold">Ganchos alternativos para testar</h3>
          <ul className="space-y-2">
            {roteiro.ganchosAlternativos.map((g, i) => (
              <li key={i} className="flex items-start gap-2 text-[13px] leading-snug">
                <span className="mt-0.5 text-suave">{i + 1}.</span>
                <span className="flex-1 italic">&ldquo;{g}&rdquo;</span>
                <BotaoCopiar texto={g} rotulo="Copiar" variante="fantasma" />
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-xl border border-borda bg-painel-alto p-4">
          <div className="mb-2 flex items-center justify-between">
            <h3 className="text-[13px] font-semibold">Legenda do post</h3>
            <BotaoCopiar
              texto={`${roteiro.legenda}\n\n${roteiro.hashtags.map((h) => (h.startsWith("#") ? h : `#${h}`)).join(" ")}`}
              variante="fantasma"
            />
          </div>
          <p className="whitespace-pre-line text-[13px] leading-relaxed">{roteiro.legenda}</p>
          <p className="mt-2 text-[12px] text-marca-suave">
            {roteiro.hashtags.map((h) => (h.startsWith("#") ? h : `#${h}`)).join(" ")}
          </p>
          <p className="mt-3 border-t border-borda pt-2.5 text-[12px] text-suave">
            <span className="text-texto">Trilha:</span> {roteiro.trilhaSugerida}
          </p>
        </div>

        <div className="rounded-xl border border-borda bg-painel-alto p-4">
          <h3 className="mb-2 text-[13px] font-semibold">
            {modo === "ia" ? "Checklist de geração" : "Checklist de gravação"}
          </h3>
          <ul className="space-y-1.5">
            {roteiro.checklistDeGravacao.map((c, i) => (
              <li key={i} className="flex items-start gap-2 text-[13px] leading-snug text-suave">
                <span className="mt-1 h-3 w-3 shrink-0 rounded border border-suave/50" />
                {c}
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-xl border border-borda bg-painel-alto p-4">
          <h3 className="mb-2 text-[13px] font-semibold">Por que esse roteiro funciona</h3>
          <p className="text-[13px] leading-relaxed text-suave">{roteiro.porQueFunciona}</p>
        </div>
      </div>

      <div className="rounded-xl border border-borda bg-painel p-4">
        <h3 className="mb-2.5 text-[13px] font-semibold">Não ficou do jeito que você queria?</h3>
        <div className="mb-3 flex flex-wrap gap-1.5">
          {AJUSTES_RAPIDOS.map((a) => (
            <button
              key={a}
              type="button"
              disabled={refinando}
              onClick={() => enviar(a)}
              className="rounded-lg border border-borda bg-painel-alto px-2.5 py-1.5 text-[12px] text-suave transition-colors hover:border-suave/50 hover:text-texto disabled:opacity-40"
            >
              {a}
            </button>
          ))}
        </div>
        <div className="flex gap-2">
          <input
            value={pedido}
            onChange={(e) => setPedido(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && enviar(pedido)}
            disabled={refinando}
            placeholder="Ou escreva o ajuste: 'tira a parte do teste e alonga a transformação'"
            className="flex-1 rounded-xl border border-borda bg-painel-alto px-3.5 py-2.5 text-sm outline-none placeholder:text-suave/50 focus:border-marca/60 disabled:opacity-50"
          />
          <Botao onClick={() => enviar(pedido)} disabled={refinando || !pedido.trim()}>
            {refinando ? "Ajustando..." : "Ajustar"}
          </Botao>
        </div>
        {refinando && (
          <div className="mt-3">
            <Carregando texto="Reescrevendo o roteiro com o ajuste" />
          </div>
        )}
        <div className="mt-3">
          <Aviso texto={erro} />
        </div>
      </div>
    </div>
  );
}
