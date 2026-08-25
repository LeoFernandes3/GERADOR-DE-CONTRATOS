"use client";

import { useEffect, useRef, useState } from "react";
import type { Brief, ItemBiblioteca, Material, Modo, Roteiro } from "@/lib/types";
import { FORMATOS_POR_ID, FORMULA_BASE } from "@/lib/formats";
import { carregarBiblioteca, novoId, removerDaBiblioteca, salvarNaBiblioteca } from "@/lib/biblioteca";
import { primeiraMiniatura } from "@/lib/upload";
import { PainelImportar } from "@/components/PainelImportar";
import { PainelFormato } from "@/components/PainelFormato";
import { PainelRoteiro } from "@/components/PainelRoteiro";
import { Biblioteca } from "@/components/Biblioteca";
import { Etapa, Botao } from "@/components/ui";

async function chamar<T>(rota: string, corpo: unknown): Promise<T> {
  const resp = await fetch(rota, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
  });
  const dados = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(dados?.erro || "Algo deu errado. Tente de novo.");
  return dados as T;
}

export default function Estudio() {
  const [materiais, setMateriais] = useState<Material[]>([]);
  const [descricao, setDescricao] = useState("");
  const [brief, setBrief] = useState<Brief | null>(null);
  const [roteiro, setRoteiro] = useState<Roteiro | null>(null);

  const [formatoId, setFormatoId] = useState("");
  const [modo, setModo] = useState<Modo>("real");
  const [duracao, setDuracao] = useState("25-35s");
  const [instrucoes, setInstrucoes] = useState("");

  const [lendo, setLendo] = useState(false);
  const [gerando, setGerando] = useState(false);
  const [refinando, setRefinando] = useState(false);
  const [erroLeitura, setErroLeitura] = useState("");
  const [erroRoteiro, setErroRoteiro] = useState("");
  const [erroRefino, setErroRefino] = useState("");

  const [biblioteca, setBiblioteca] = useState<ItemBiblioteca[]>([]);
  const [bibliotecaAberta, setBibliotecaAberta] = useState(false);
  const [idSalvo, setIdSalvo] = useState<string | null>(null);

  const areaRoteiro = useRef<HTMLDivElement>(null);
  const areaFormato = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setBiblioteca(carregarBiblioteca());
  }, []);

  // Ao trocar de formato, a duração acompanha o padrão daquele formato.
  useEffect(() => {
    const f = FORMATOS_POR_ID[formatoId];
    if (f) setDuracao(f.duracaoPadrao);
  }, [formatoId]);

  async function lerMaterial() {
    setLendo(true);
    setErroLeitura("");
    try {
      const payload: Material[] = [...materiais];
      if (descricao.trim()) payload.push({ tipo: "texto", nome: "descrição", texto: descricao });

      const { brief: novo } = await chamar<{ brief: Brief }>("/api/analyze", { materiais: payload });
      setBrief(novo);
      setRoteiro(null);
      setIdSalvo(null);
      setFormatoId(novo.angulosSugeridos[0]?.formatoId ?? "");
      setTimeout(() => areaFormato.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 80);
    } catch (e) {
      setErroLeitura(e instanceof Error ? e.message : "Falha ao ler o material.");
    } finally {
      setLendo(false);
    }
  }

  async function gerarRoteiro() {
    if (!brief) return;
    setGerando(true);
    setErroRoteiro("");
    try {
      const { roteiro: novo } = await chamar<{ roteiro: Roteiro }>("/api/script", {
        brief,
        formatoId,
        modo,
        duracao,
        instrucoes,
      });
      setRoteiro(novo);
      setIdSalvo(null);
      setTimeout(() => areaRoteiro.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 80);
    } catch (e) {
      setErroRoteiro(e instanceof Error ? e.message : "Falha ao gerar o roteiro.");
    } finally {
      setGerando(false);
    }
  }

  async function refinar(pedido: string) {
    if (!roteiro) return;
    setRefinando(true);
    setErroRefino("");
    try {
      const { roteiro: novo } = await chamar<{ roteiro: Roteiro }>("/api/refine", { roteiro, pedido, modo });
      setRoteiro(novo);
      setIdSalvo(null);
    } catch (e) {
      setErroRefino(e instanceof Error ? e.message : "Falha ao ajustar o roteiro.");
    } finally {
      setRefinando(false);
    }
  }

  function salvar() {
    if (!brief || !roteiro) return;
    const item: ItemBiblioteca = {
      id: novoId(),
      criadoEm: Date.now(),
      brief,
      roteiro,
      modo,
      formatoId: roteiro.formatoId,
      thumb: primeiraMiniatura(materiais),
    };
    setBiblioteca(salvarNaBiblioteca(item));
    setIdSalvo(item.id);
  }

  function abrirDaBiblioteca(item: ItemBiblioteca) {
    setBrief(item.brief);
    setRoteiro(item.roteiro);
    setModo(item.modo);
    setFormatoId(item.formatoId);
    setIdSalvo(item.id);
    setBibliotecaAberta(false);
    setTimeout(() => areaRoteiro.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 80);
  }

  function recomecar() {
    setMateriais([]);
    setDescricao("");
    setBrief(null);
    setRoteiro(null);
    setFormatoId("");
    setInstrucoes("");
    setIdSalvo(null);
    setErroLeitura("");
    setErroRoteiro("");
    setErroRefino("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <main className="mx-auto max-w-5xl px-4 py-8 sm:px-6 sm:py-12">
      <header className="mb-8 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight sm:text-[28px]">Mesa de Roteiro</h1>
          <p className="mt-1.5 max-w-xl text-[14px] leading-relaxed text-suave">
            Joga o material do produto aqui. Sai um roteiro com storytelling — pronto pra gravar ou pra gerar.
          </p>
          <p className="mt-2.5 flex flex-wrap items-center gap-1 text-[11px] font-medium uppercase tracking-wide text-suave/60">
            {FORMULA_BASE.map((passo, i) => (
              <span key={passo} className="flex items-center gap-1">
                {passo}
                {i < FORMULA_BASE.length - 1 && <span className="text-marca/60">→</span>}
              </span>
            ))}
          </p>
        </div>
        <div className="flex gap-2">
          {(brief || roteiro) && (
            <Botao variante="fantasma" tamanho="pequeno" onClick={recomecar}>
              Novo produto
            </Botao>
          )}
          <Botao variante="secundario" tamanho="pequeno" onClick={() => setBibliotecaAberta(true)}>
            Biblioteca {biblioteca.length > 0 && `(${biblioteca.length})`}
          </Botao>
        </div>
      </header>

      <div className="space-y-4">
        <Etapa
          numero={1}
          titulo="Importe o material"
          descricao="Foto, criativo, PDF do anúncio ou vídeo. É daqui que sai o contexto."
          ativa
        >
          <PainelImportar
            materiais={materiais}
            setMateriais={setMateriais}
            descricao={descricao}
            setDescricao={setDescricao}
            onLer={lerMaterial}
            lendo={lendo}
            erro={erroLeitura}
          />
        </Etapa>

        <div ref={areaFormato}>
          <Etapa
            numero={2}
            titulo="Escolha o formato e o modo"
            descricao="Cada formato tem uma estrutura narrativa própria — e o modo muda o que sai no final."
            ativa={Boolean(brief)}
          >
            {brief ? (
              <PainelFormato
                brief={brief}
                formatoId={formatoId}
                setFormatoId={setFormatoId}
                modo={modo}
                setModo={setModo}
                duracao={duracao}
                setDuracao={setDuracao}
                instrucoes={instrucoes}
                setInstrucoes={setInstrucoes}
                onGerar={gerarRoteiro}
                gerando={gerando}
                erro={erroRoteiro}
              />
            ) : (
              <p className="text-[13px] text-suave">Importe o material primeiro.</p>
            )}
          </Etapa>
        </div>

        <div ref={areaRoteiro}>
          <Etapa
            numero={3}
            titulo="Seu roteiro"
            descricao="Cena por cena, com fala literal. Ajuste até ficar do seu jeito."
            ativa={Boolean(roteiro)}
          >
            {roteiro ? (
              <PainelRoteiro
                roteiro={roteiro}
                modo={modo}
                onRefinar={refinar}
                refinando={refinando}
                erro={erroRefino}
                onSalvar={salvar}
                salvo={idSalvo !== null}
              />
            ) : (
              <p className="text-[13px] text-suave">O roteiro aparece aqui.</p>
            )}
          </Etapa>
        </div>
      </div>

      <Biblioteca
        itens={biblioteca}
        aberta={bibliotecaAberta}
        onFechar={() => setBibliotecaAberta(false)}
        onAbrirItem={abrirDaBiblioteca}
        onRemover={(id) => {
          setBiblioteca(removerDaBiblioteca(id));
          if (idSalvo === id) setIdSalvo(null);
        }}
      />
    </main>
  );
}
