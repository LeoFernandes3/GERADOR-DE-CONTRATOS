"use client";

import { useRef, useState } from "react";
import { processarArquivo, TIPOS_ACEITOS } from "@/lib/upload";
import type { Material } from "@/lib/types";
import { Botao, Aviso, Carregando } from "./ui";

const ICONES: Record<Material["tipo"], string> = {
  imagem: "🖼️",
  pdf: "📄",
  frames: "🎬",
  texto: "✍️",
};

export function PainelImportar({
  materiais,
  setMateriais,
  descricao,
  setDescricao,
  onLer,
  lendo,
  erro,
}: {
  materiais: Material[];
  setMateriais: (m: Material[]) => void;
  descricao: string;
  setDescricao: (d: string) => void;
  onLer: () => void;
  lendo: boolean;
  erro: string;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [processando, setProcessando] = useState("");
  const [erroLocal, setErroLocal] = useState("");
  const [arrastando, setArrastando] = useState(false);

  async function receber(files: FileList | null) {
    if (!files?.length) return;
    setErroLocal("");
    const novos: Material[] = [];

    for (const file of Array.from(files)) {
      setProcessando(
        file.type.startsWith("video/") ? `Extraindo frames de "${file.name}"...` : `Lendo "${file.name}"...`,
      );
      try {
        novos.push(await processarArquivo(file));
      } catch (e) {
        setErroLocal(e instanceof Error ? e.message : "Falha ao ler o arquivo.");
      }
    }

    setProcessando("");
    if (novos.length) setMateriais([...materiais, ...novos]);
  }

  const temAlgo = materiais.length > 0 || descricao.trim().length > 0;

  return (
    <div className="space-y-4">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setArrastando(true);
        }}
        onDragLeave={() => setArrastando(false)}
        onDrop={(e) => {
          e.preventDefault();
          setArrastando(false);
          void receber(e.dataTransfer.files);
        }}
        onClick={() => inputRef.current?.click()}
        className={`cursor-pointer rounded-xl border-2 border-dashed px-6 py-9 text-center transition-colors ${
          arrastando ? "border-marca bg-marca/5" : "border-borda hover:border-suave/50 hover:bg-painel-alto/50"
        }`}
      >
        <p className="text-sm font-medium">Arraste a foto, o criativo, o PDF ou o vídeo do produto</p>
        <p className="mt-1 text-[13px] text-suave">ou clique para escolher — dá para enviar vários de uma vez</p>
        <p className="mt-3 text-[11px] uppercase tracking-wide text-suave/60">
          JPG · PNG · WEBP · PDF · MP4 · MOV — até 20MB cada
        </p>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept={TIPOS_ACEITOS}
          className="hidden"
          onChange={(e) => {
            void receber(e.target.files);
            e.target.value = "";
          }}
        />
      </div>

      {processando && <Carregando texto={processando} />}
      <Aviso texto={erroLocal} />

      {materiais.length > 0 && (
        <ul className="flex flex-wrap gap-2">
          {materiais.map((m, i) => (
            <li
              key={`${m.nome}-${i}`}
              className="flex items-center gap-2 rounded-lg border border-borda bg-painel-alto py-1.5 pl-2.5 pr-1.5 text-[13px]"
            >
              <span>{ICONES[m.tipo]}</span>
              <span className="max-w-[190px] truncate">{m.nome}</span>
              {m.tipo === "frames" && (
                <span className="text-[11px] text-suave">{m.frames?.length} frames</span>
              )}
              <button
                type="button"
                aria-label={`Remover ${m.nome}`}
                onClick={() => setMateriais(materiais.filter((_, idx) => idx !== i))}
                className="ml-0.5 flex h-5 w-5 items-center justify-center rounded text-suave hover:bg-borda hover:text-texto"
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}

      <div>
        <label htmlFor="descricao" className="mb-1.5 block text-[13px] font-medium">
          Quer acrescentar algo? <span className="font-normal text-suave">(opcional)</span>
        </label>
        <textarea
          id="descricao"
          value={descricao}
          onChange={(e) => setDescricao(e.target.value)}
          rows={2}
          placeholder="Ex.: comprei por R$29 na Shopee, uso na cozinha todo dia, o cabo é curto demais"
          className="w-full resize-y rounded-xl border border-borda bg-painel-alto px-3.5 py-2.5 text-sm outline-none placeholder:text-suave/50 focus:border-marca/60"
        />
      </div>

      <Aviso texto={erro} />

      <div className="flex items-center gap-3">
        <Botao onClick={onLer} disabled={!temAlgo || lendo || Boolean(processando)}>
          {lendo ? "Lendo o material..." : "Ler o material"}
        </Botao>
        {lendo && <Carregando texto="Identificando o produto e o problema que ele resolve" />}
      </div>
    </div>
  );
}
