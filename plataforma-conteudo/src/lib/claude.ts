import Anthropic from "@anthropic-ai/sdk";
import type { Material } from "./types";

export const MODELO = "claude-opus-5";

let cliente: Anthropic | null = null;

export function getCliente(): Anthropic {
  if (!cliente) cliente = new Anthropic();
  return cliente;
}

export function temChave(): boolean {
  return Boolean(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN);
}

/**
 * Converte o material importado nos blocos de conteúdo que a API entende.
 * Imagens e frames viram blocos de imagem, PDF vira bloco de documento.
 */
export function materiaisParaBlocos(materiais: Material[]): Anthropic.ContentBlockParam[] {
  const blocos: Anthropic.ContentBlockParam[] = [];

  for (const m of materiais) {
    switch (m.tipo) {
      case "imagem":
        if (m.dados) {
          blocos.push({
            type: "image",
            source: {
              type: "base64",
              media_type: (m.mediaType ?? "image/jpeg") as "image/jpeg" | "image/png" | "image/gif" | "image/webp",
              data: m.dados,
            },
          });
        }
        break;

      case "pdf":
        if (m.dados) {
          blocos.push({
            type: "document",
            source: { type: "base64", media_type: "application/pdf", data: m.dados },
          });
        }
        break;

      case "frames":
        // Vídeo entra como uma sequência de frames extraídos no navegador.
        blocos.push({
          type: "text",
          text: `Frames extraídos do vídeo "${m.nome}", em ordem cronológica:`,
        });
        for (const frame of m.frames ?? []) {
          blocos.push({
            type: "image",
            source: {
              type: "base64",
              media_type: (frame.mediaType ?? "image/jpeg") as "image/jpeg" | "image/png",
              data: frame.dados,
            },
          });
        }
        break;

      case "texto":
        if (m.texto?.trim()) {
          blocos.push({ type: "text", text: `Descrição fornecida pelo criador:\n${m.texto.trim()}` });
        }
        break;
    }
  }

  return blocos;
}

/** Mensagens de erro em português, sem vazar detalhe interno. */
export function mensagemDeErro(e: unknown): { mensagem: string; status: number } {
  if (e instanceof Anthropic.AuthenticationError) {
    return { mensagem: "Chave da API inválida. Confira ANTHROPIC_API_KEY no .env.local.", status: 401 };
  }
  if (e instanceof Anthropic.PermissionDeniedError) {
    return { mensagem: "Sua chave não tem permissão para este modelo.", status: 403 };
  }
  if (e instanceof Anthropic.RateLimitError) {
    return { mensagem: "Limite de requisições atingido. Espere alguns segundos e tente de novo.", status: 429 };
  }
  if (e instanceof Anthropic.BadRequestError) {
    return {
      mensagem: "A API recusou o material. Pode ser tamanho de arquivo ou formato não suportado.",
      status: 400,
    };
  }
  if (e instanceof Anthropic.APIConnectionError) {
    return { mensagem: "Não consegui falar com a API. Verifique sua conexão.", status: 503 };
  }
  if (e instanceof Anthropic.APIError) {
    const status = e.status ?? 500;
    return {
      mensagem: status >= 500 ? "A API está instável agora. Tente novamente." : "Erro na chamada à API.",
      status,
    };
  }
  return { mensagem: "Erro inesperado ao gerar. Tente novamente.", status: 500 };
}
