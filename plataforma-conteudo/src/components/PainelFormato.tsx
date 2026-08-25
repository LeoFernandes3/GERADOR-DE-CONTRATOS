"use client";

import { FORMATOS, FORMATOS_POR_ID } from "@/lib/formats";
import type { Brief, Modo } from "@/lib/types";
import { Botao, Aviso, Carregando } from "./ui";

const DURACOES = ["15-25s", "20-30s", "25-35s", "30-40s", "35-50s"];

export function PainelFormato({
  brief,
  formatoId,
  setFormatoId,
  modo,
  setModo,
  duracao,
  setDuracao,
  instrucoes,
  setInstrucoes,
  onGerar,
  gerando,
  erro,
}: {
  brief: Brief;
  formatoId: string;
  setFormatoId: (id: string) => void;
  modo: Modo;
  setModo: (m: Modo) => void;
  duracao: string;
  setDuracao: (d: string) => void;
  instrucoes: string;
  setInstrucoes: (i: string) => void;
  onGerar: () => void;
  gerando: boolean;
  erro: string;
}) {
  const selecionado = FORMATOS_POR_ID[formatoId];

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-borda bg-painel-alto p-4">
        <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h3 className="text-sm font-semibold">{brief.produto}</h3>
          <span className="text-[12px] text-suave">
            {brief.categoria} · {brief.marketplace}
          </span>
        </div>
        <p className="mt-2 text-[13px] leading-relaxed text-suave">
          <span className="text-texto">O problema:</span> {brief.problemaQueResolve}
        </p>
        {brief.momentosVisuais.length > 0 && (
          <p className="mt-2 text-[13px] leading-relaxed text-suave">
            <span className="text-texto">Rende em vídeo:</span> {brief.momentosVisuais.join(" · ")}
          </p>
        )}
      </div>

      {brief.angulosSugeridos.length > 0 && (
        <div>
          <h3 className="mb-2 text-[13px] font-medium text-suave">
            Ângulos que a leitura do material sugeriu — clique para usar
          </h3>
          <div className="grid gap-2 sm:grid-cols-3">
            {brief.angulosSugeridos.map((a, i) => {
              const f = FORMATOS_POR_ID[a.formatoId];
              const ativo = formatoId === a.formatoId;
              return (
                <button
                  key={i}
                  type="button"
                  onClick={() => setFormatoId(a.formatoId)}
                  className={`rounded-xl border p-3 text-left transition-colors ${
                    ativo ? "border-marca bg-marca/10" : "border-borda bg-painel-alto hover:border-suave/50"
                  }`}
                >
                  <p className="text-[12px] text-suave">
                    {f ? `${f.emoji} ${f.nome}` : a.formatoId}
                  </p>
                  <p className="mt-1 text-[13px] font-medium leading-snug">{a.ideia}</p>
                  <p className="mt-1.5 text-[12px] leading-snug text-suave">{a.porQue}</p>
                </button>
              );
            })}
          </div>
        </div>
      )}

      <div>
        <h3 className="mb-2 text-[13px] font-medium text-suave">Ou escolha o formato na mão</h3>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {FORMATOS.map((f) => {
            const ativo = formatoId === f.id;
            return (
              <button
                key={f.id}
                type="button"
                onClick={() => setFormatoId(f.id)}
                className={`rounded-xl border p-3 text-left transition-colors ${
                  ativo ? "border-marca bg-marca/10" : "border-borda bg-painel-alto hover:border-suave/50"
                }`}
              >
                <p className="text-[13px] font-semibold">
                  {f.emoji} {f.nome}
                </p>
                <p className="mt-1 text-[12px] italic leading-snug text-suave">&ldquo;{f.chamada}&rdquo;</p>
              </button>
            );
          })}
        </div>
      </div>

      {selecionado && (
        <div className="rounded-xl border border-borda bg-painel-alto p-4">
          <p className="text-[13px] leading-relaxed text-suave">{selecionado.descricao}</p>
          <div className="mt-3 flex flex-wrap gap-1.5">
            {selecionado.estrutura.map((b) => (
              <span
                key={b.nome}
                title={b.papel}
                className="rounded-md border border-borda bg-painel px-2 py-1 text-[11px] text-suave"
              >
                {b.nome}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <h3 className="mb-2 text-[13px] font-medium text-suave">Como o vídeo vai ser feito</h3>
          <div className="grid grid-cols-2 gap-2">
            {(
              [
                { id: "real" as Modo, titulo: "🎥 Eu gravo", sub: "Roteiro com falas, enquadramento e cortes" },
                { id: "ia" as Modo, titulo: "🤖 Gerar com IA", sub: "O mesmo roteiro + prompt pronto por cena" },
              ]
            ).map((op) => (
              <button
                key={op.id}
                type="button"
                onClick={() => setModo(op.id)}
                className={`rounded-xl border p-3 text-left transition-colors ${
                  modo === op.id ? "border-marca bg-marca/10" : "border-borda bg-painel-alto hover:border-suave/50"
                }`}
              >
                <p className="text-[13px] font-semibold">{op.titulo}</p>
                <p className="mt-1 text-[12px] leading-snug text-suave">{op.sub}</p>
              </button>
            ))}
          </div>
        </div>

        <div>
          <h3 className="mb-2 text-[13px] font-medium text-suave">Duração</h3>
          <div className="flex flex-wrap gap-2">
            {DURACOES.map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setDuracao(d)}
                className={`rounded-lg border px-3 py-2 text-[13px] transition-colors ${
                  duracao === d ? "border-marca bg-marca/10" : "border-borda bg-painel-alto hover:border-suave/50"
                }`}
              >
                {d}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div>
        <label htmlFor="instrucoes" className="mb-1.5 block text-[13px] font-medium">
          Alguma direção específica? <span className="font-normal text-suave">(opcional)</span>
        </label>
        <input
          id="instrucoes"
          value={instrucoes}
          onChange={(e) => setInstrucoes(e.target.value)}
          placeholder="Ex.: cita que custou R$29, tom mais bem-humorado, foca no público de cozinha"
          className="w-full rounded-xl border border-borda bg-painel-alto px-3.5 py-2.5 text-sm outline-none placeholder:text-suave/50 focus:border-marca/60"
        />
      </div>

      <Aviso texto={erro} />

      <div className="flex items-center gap-3">
        <Botao onClick={onGerar} disabled={!formatoId || gerando}>
          {gerando ? "Escrevendo..." : "Gerar roteiro"}
        </Botao>
        {gerando && <Carregando texto="Montando a estrutura, cena por cena" />}
      </div>
    </div>
  );
}
