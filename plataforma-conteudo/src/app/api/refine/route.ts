import { NextResponse } from "next/server";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import { getCliente, mensagemDeErro, temChave, MODELO } from "@/lib/claude";
import { RoteiroSchema } from "@/lib/schemas";
import { systemRefino, userRefino } from "@/lib/prompts";
import { FORMATOS_POR_ID } from "@/lib/formats";
import type { Roteiro, Modo } from "@/lib/types";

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
    const { roteiro, pedido, modo } = (await req.json()) as {
      roteiro: Roteiro;
      pedido: string;
      modo: Modo;
    };

    const formato = FORMATOS_POR_ID[roteiro?.formatoId];
    if (!formato) {
      return NextResponse.json({ erro: "Formato desconhecido." }, { status: 400 });
    }
    if (!pedido?.trim()) {
      return NextResponse.json({ erro: "Diga o que você quer ajustar." }, { status: 400 });
    }

    const resposta = await getCliente().messages.parse({
      model: MODELO,
      max_tokens: 16000,
      system: systemRefino(formato, modo),
      thinking: { type: "adaptive" },
      output_config: { effort: "high", format: zodOutputFormat(RoteiroSchema) },
      messages: [{ role: "user", content: userRefino(roteiro, pedido) }],
    });

    if (!resposta.parsed_output) {
      return NextResponse.json({ erro: "Não consegui aplicar o ajuste. Tente reformular." }, { status: 502 });
    }

    return NextResponse.json({ roteiro: { ...resposta.parsed_output, formatoId: roteiro.formatoId } });
  } catch (e) {
    const { mensagem, status } = mensagemDeErro(e);
    console.error("[refine]", e);
    return NextResponse.json({ erro: mensagem }, { status });
  }
}
