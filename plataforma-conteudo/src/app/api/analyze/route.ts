import { NextResponse } from "next/server";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import { getCliente, materiaisParaBlocos, mensagemDeErro, temChave, MODELO } from "@/lib/claude";
import { BriefSchema } from "@/lib/schemas";
import { systemAnalise } from "@/lib/prompts";
import type { Material } from "@/lib/types";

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
    const { materiais } = (await req.json()) as { materiais: Material[] };

    const blocos = materiaisParaBlocos(materiais ?? []);
    if (blocos.length === 0) {
      return NextResponse.json(
        { erro: "Envie pelo menos uma imagem, PDF, vídeo ou descrição do produto." },
        { status: 400 },
      );
    }

    const resposta = await getCliente().messages.parse({
      model: MODELO,
      max_tokens: 16000,
      system: systemAnalise(),
      thinking: { type: "adaptive" },
      output_config: { effort: "high", format: zodOutputFormat(BriefSchema) },
      messages: [
        {
          role: "user",
          content: [
            ...blocos,
            {
              type: "text",
              text: "Leia este material e monte o briefing do produto para criação de conteúdo de afiliado.",
            },
          ],
        },
      ],
    });

    if (!resposta.parsed_output) {
      return NextResponse.json({ erro: "Não consegui interpretar o material enviado." }, { status: 502 });
    }

    return NextResponse.json({ brief: resposta.parsed_output });
  } catch (e) {
    const { mensagem, status } = mensagemDeErro(e);
    console.error("[analyze]", e);
    return NextResponse.json({ erro: mensagem }, { status });
  }
}
