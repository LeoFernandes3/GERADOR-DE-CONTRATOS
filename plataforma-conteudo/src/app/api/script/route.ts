import { NextResponse } from "next/server";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import { getCliente, mensagemDeErro, temChave, MODELO } from "@/lib/claude";
import { RoteiroSchema } from "@/lib/schemas";
import { systemRoteiro, userRoteiro } from "@/lib/prompts";
import { FORMATOS_POR_ID } from "@/lib/formats";
import type { Brief, Modo } from "@/lib/types";

export const runtime = "nodejs";
// 60s é o teto do plano Hobby da Vercel; acima disso o build falha.
// Localmente e no plano Pro dá para subir (Pro aceita 300).
export const maxDuration = 60;

export async function POST(req: Request) {
  if (!temChave()) {
    return NextResponse.json(
      { erro: "Nenhuma chave configurada. Crie um .env.local com ANTHROPIC_API_KEY." },
      { status: 500 },
    );
  }

  try {
    const { brief, formatoId, modo, duracao, instrucoes } = (await req.json()) as {
      brief: Brief;
      formatoId: string;
      modo: Modo;
      duracao?: string;
      instrucoes?: string;
    };

    const formato = FORMATOS_POR_ID[formatoId];
    if (!formato) {
      return NextResponse.json({ erro: "Formato desconhecido." }, { status: 400 });
    }
    if (!brief?.produto) {
      return NextResponse.json({ erro: "Briefing ausente. Importe o material primeiro." }, { status: 400 });
    }

    const resposta = await getCliente().messages.parse({
      model: MODELO,
      max_tokens: 16000,
      system: systemRoteiro(formato, modo),
      thinking: { type: "adaptive" },
      output_config: { effort: "high", format: zodOutputFormat(RoteiroSchema) },
      messages: [
        {
          role: "user",
          content: userRoteiro(brief, formato, modo, duracao || formato.duracaoPadrao, instrucoes ?? ""),
        },
      ],
    });

    if (!resposta.parsed_output) {
      return NextResponse.json({ erro: "Não consegui montar o roteiro. Tente de novo." }, { status: 502 });
    }

    return NextResponse.json({ roteiro: { ...resposta.parsed_output, formatoId } });
  } catch (e) {
    const { mensagem, status } = mensagemDeErro(e);
    console.error("[script]", e);
    return NextResponse.json({ erro: mensagem }, { status });
  }
}
