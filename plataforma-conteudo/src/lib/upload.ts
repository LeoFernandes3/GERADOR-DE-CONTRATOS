"use client";

import type { Material } from "./types";

const MAX_LADO = 1400;
const QUALIDADE = 0.82;
/** Quantos frames extrair de um vídeo importado. */
const FRAMES_POR_VIDEO = 5;
/** A API aceita até 32MB por requisição; ficamos bem abaixo disso. */
export const MAX_BYTES_ARQUIVO = 20 * 1024 * 1024;

export const TIPOS_ACEITOS =
  "image/png,image/jpeg,image/webp,image/gif,application/pdf,video/mp4,video/quicktime,video/webm";

function lerComoBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const r = reader.result as string;
      resolve(r.slice(r.indexOf(",") + 1));
    };
    reader.onerror = () => reject(new Error("Não consegui ler o arquivo."));
    reader.readAsDataURL(file);
  });
}

/** Redimensiona a imagem antes de enviar — economiza tokens e tempo. */
function redimensionar(fonte: HTMLImageElement | HTMLVideoElement, largura: number, altura: number) {
  const escala = Math.min(1, MAX_LADO / Math.max(largura, altura));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(largura * escala);
  canvas.height = Math.round(altura * escala);
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Canvas indisponível neste navegador.");
  ctx.drawImage(fonte, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", QUALIDADE).split(",")[1];
}

async function processarImagem(file: File): Promise<Material> {
  const url = URL.createObjectURL(file);
  try {
    const img = await new Promise<HTMLImageElement>((resolve, reject) => {
      const el = new Image();
      el.onload = () => resolve(el);
      el.onerror = () => reject(new Error(`Não consegui abrir "${file.name}".`));
      el.src = url;
    });
    return {
      tipo: "imagem",
      nome: file.name,
      mediaType: "image/jpeg",
      dados: redimensionar(img, img.naturalWidth, img.naturalHeight),
    };
  } finally {
    URL.revokeObjectURL(url);
  }
}

/**
 * Extrai frames espalhados ao longo do vídeo, direto no navegador.
 * Evita ffmpeg no servidor e mantém o upload leve.
 */
async function processarVideo(file: File): Promise<Material> {
  const url = URL.createObjectURL(file);
  const video = document.createElement("video");
  video.muted = true;
  video.playsInline = true;
  video.preload = "auto";
  video.src = url;

  try {
    await new Promise<void>((resolve, reject) => {
      video.onloadeddata = () => resolve();
      video.onerror = () => reject(new Error(`Não consegui abrir o vídeo "${file.name}".`));
      setTimeout(() => reject(new Error("O vídeo demorou demais para carregar.")), 30000);
    });

    const duracao = Number.isFinite(video.duration) && video.duration > 0 ? video.duration : 1;
    const frames: { mediaType: string; dados: string }[] = [];

    for (let i = 0; i < FRAMES_POR_VIDEO; i++) {
      // Evita o primeiro e o último instante, que costumam ser preto.
      const t = (duracao * (i + 0.5)) / FRAMES_POR_VIDEO;
      await new Promise<void>((resolve, reject) => {
        video.onseeked = () => resolve();
        video.onerror = () => reject(new Error("Falha ao percorrer o vídeo."));
        video.currentTime = Math.min(t, Math.max(0, duracao - 0.05));
      });
      frames.push({
        mediaType: "image/jpeg",
        dados: redimensionar(video, video.videoWidth || MAX_LADO, video.videoHeight || MAX_LADO),
      });
    }

    return { tipo: "frames", nome: file.name, frames };
  } finally {
    URL.revokeObjectURL(url);
  }
}

export async function processarArquivo(file: File): Promise<Material> {
  if (file.size > MAX_BYTES_ARQUIVO) {
    throw new Error(`"${file.name}" tem mais de 20MB. Comprima ou use um arquivo menor.`);
  }
  if (file.type.startsWith("image/")) return processarImagem(file);
  if (file.type === "application/pdf") {
    return { tipo: "pdf", nome: file.name, mediaType: "application/pdf", dados: await lerComoBase64(file) };
  }
  if (file.type.startsWith("video/")) return processarVideo(file);
  throw new Error(`Formato de "${file.name}" não suportado. Use imagem, PDF ou vídeo.`);
}

/** Miniatura para a biblioteca. */
export function primeiraMiniatura(materiais: Material[]): string | undefined {
  for (const m of materiais) {
    if (m.tipo === "imagem" && m.dados) return `data:image/jpeg;base64,${m.dados}`;
    if (m.tipo === "frames" && m.frames?.[0]) return `data:image/jpeg;base64,${m.frames[0].dados}`;
  }
  return undefined;
}
