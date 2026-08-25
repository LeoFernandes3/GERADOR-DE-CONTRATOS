import type { Roteiro, Modo } from "./types";
import { FORMATOS_POR_ID } from "./formats";

/** Converte o roteiro em texto pronto para colar no bloco de notas ou no celular. */
export function roteiroParaTexto(roteiro: Roteiro, modo: Modo): string {
  const formato = FORMATOS_POR_ID[roteiro.formatoId];
  const linhas: string[] = [];

  linhas.push(roteiro.titulo.toUpperCase());
  linhas.push("=".repeat(Math.min(roteiro.titulo.length, 60)));
  linhas.push("");
  linhas.push(`Formato: ${formato ? `${formato.emoji} ${formato.nome}` : roteiro.formatoId}`);
  linhas.push(`Modo: ${modo === "ia" ? "Vídeo gerado por IA" : "Vídeo gravado"}`);
  linhas.push(`Duração: ${roteiro.duracaoTotal}`);
  linhas.push(`Estilo: ${roteiro.estilo}`);
  linhas.push("");

  for (const cena of roteiro.cenas) {
    linhas.push(`--- CENA ${cena.numero} — ${cena.nome} | ${cena.timestamp} ---`);
    linhas.push(`IMAGEM: ${cena.acaoVisual}`);
    linhas.push(`NARRAÇÃO: "${cena.narracao}"`);
    if (cena.textoNaTela) linhas.push(`TEXTO NA TELA: ${cena.textoNaTela}`);
    if (cena.corte) linhas.push(`CORTE: ${cena.corte}`);
    if (cena.promptIA) linhas.push(`PROMPT IA: ${cena.promptIA}`);
    if (cena.movimentoCamera) linhas.push(`CÂMERA: ${cena.movimentoCamera}`);
    linhas.push("");
  }

  linhas.push("GANCHOS ALTERNATIVOS PARA TESTAR");
  roteiro.ganchosAlternativos.forEach((g, i) => linhas.push(`${i + 1}. ${g}`));
  linhas.push("");

  linhas.push("LEGENDA");
  linhas.push(roteiro.legenda);
  linhas.push("");
  linhas.push(roteiro.hashtags.map((h) => (h.startsWith("#") ? h : `#${h}`)).join(" "));
  linhas.push("");

  linhas.push(`TRILHA: ${roteiro.trilhaSugerida}`);
  linhas.push("");

  linhas.push(modo === "ia" ? "CHECKLIST DE GERAÇÃO" : "CHECKLIST DE GRAVAÇÃO");
  roteiro.checklistDeGravacao.forEach((c) => linhas.push(`[ ] ${c}`));
  linhas.push("");

  linhas.push("POR QUE ESSE ROTEIRO FUNCIONA");
  linhas.push(roteiro.porQueFunciona);

  return linhas.join("\n");
}

/** Só os prompts, em ordem — para colar direto na ferramenta de geração. */
export function promptsParaTexto(roteiro: Roteiro): string {
  return roteiro.cenas
    .filter((c) => c.promptIA)
    .map((c) => {
      const camera = c.movimentoCamera ? `, ${c.movimentoCamera}` : "";
      return `[Cena ${c.numero} — ${c.timestamp}]\n${c.promptIA}${camera}`;
    })
    .join("\n\n");
}

export function baixarTexto(nomeArquivo: string, conteudo: string) {
  const blob = new Blob([conteudo], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = nomeArquivo;
  a.click();
  URL.revokeObjectURL(url);
}

export function nomeDeArquivo(roteiro: Roteiro): string {
  const base = roteiro.titulo
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 50);
  return `roteiro-${base || "sem-titulo"}.txt`;
}
