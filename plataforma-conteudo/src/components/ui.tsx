"use client";

import { useEffect, useState } from "react";

export function Etapa({
  numero,
  titulo,
  descricao,
  ativa,
  children,
}: {
  numero: number;
  titulo: string;
  descricao: string;
  ativa: boolean;
  children: React.ReactNode;
}) {
  return (
    <section
      className={`rounded-2xl border transition-opacity ${
        ativa ? "border-borda bg-painel" : "border-borda/50 bg-painel/40 opacity-55"
      }`}
    >
      <header className="flex items-start gap-3 border-b border-borda/60 px-5 py-4">
        <span
          className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-sm font-semibold ${
            ativa ? "bg-marca text-white" : "bg-painel-alto text-suave"
          }`}
        >
          {numero}
        </span>
        <div className="min-w-0">
          <h2 className="text-[15px] font-semibold leading-tight">{titulo}</h2>
          <p className="mt-0.5 text-[13px] leading-snug text-suave">{descricao}</p>
        </div>
      </header>
      <div className="p-5">{children}</div>
    </section>
  );
}

export function Botao({
  children,
  onClick,
  disabled,
  variante = "primario",
  tamanho = "normal",
  titulo,
}: {
  children: React.ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  variante?: "primario" | "secundario" | "fantasma";
  tamanho?: "normal" | "pequeno";
  titulo?: string;
}) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-40";
  const tamanhos = {
    normal: "px-4 py-2.5 text-sm",
    pequeno: "px-3 py-1.5 text-[13px]",
  };
  const variantes = {
    primario: "bg-marca text-white hover:bg-marca-suave",
    secundario: "bg-painel-alto text-texto hover:bg-borda border border-borda",
    fantasma: "text-suave hover:text-texto hover:bg-painel-alto",
  };
  return (
    <button
      type="button"
      title={titulo}
      onClick={onClick}
      disabled={disabled}
      className={`${base} ${tamanhos[tamanho]} ${variantes[variante]}`}
    >
      {children}
    </button>
  );
}

export function Aviso({ texto, tipo = "erro" }: { texto: string; tipo?: "erro" | "info" }) {
  if (!texto) return null;
  return (
    <p
      role={tipo === "erro" ? "alert" : undefined}
      className={`rounded-xl border px-3.5 py-2.5 text-[13px] leading-snug ${
        tipo === "erro"
          ? "border-red-500/30 bg-red-500/10 text-red-300"
          : "border-borda bg-painel-alto text-suave"
      }`}
    >
      {texto}
    </p>
  );
}

/** Botão de copiar que confirma visualmente e volta ao normal sozinho. */
export function BotaoCopiar({
  texto,
  rotulo = "Copiar",
  tamanho = "pequeno",
  variante = "secundario",
}: {
  texto: string;
  rotulo?: string;
  tamanho?: "normal" | "pequeno";
  variante?: "primario" | "secundario" | "fantasma";
}) {
  const [copiado, setCopiado] = useState(false);

  useEffect(() => {
    if (!copiado) return;
    const t = setTimeout(() => setCopiado(false), 1800);
    return () => clearTimeout(t);
  }, [copiado]);

  async function copiar() {
    try {
      await navigator.clipboard.writeText(texto);
      setCopiado(true);
    } catch {
      // Contextos sem permissão de clipboard: cai para seleção manual.
      const ta = document.createElement("textarea");
      ta.value = texto;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand("copy");
        setCopiado(true);
      } catch {
        /* silencioso */
      }
      document.body.removeChild(ta);
    }
  }

  return (
    <Botao onClick={copiar} tamanho={tamanho} variante={copiado ? "primario" : variante}>
      {copiado ? "Copiado ✓" : rotulo}
    </Botao>
  );
}

export function Carregando({ texto }: { texto: string }) {
  return (
    <div className="flex items-center gap-2.5 text-[13px] text-suave">
      <span className="h-2 w-2 rounded-full bg-marca pulsar" />
      <span>{texto}</span>
    </div>
  );
}
