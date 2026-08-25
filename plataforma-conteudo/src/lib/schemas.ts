import { z } from "zod";

/**
 * Schemas de saída estruturada.
 *
 * Campos que podem não se aplicar são strings vazias em vez de null — schemas
 * estritos lidam melhor assim, e a interface trata "" como ausente.
 */

export const BriefSchema = z.object({
  produto: z.string().describe("Nome do produto como ele seria chamado num anúncio de marketplace"),
  categoria: z.string().describe("Categoria: cozinha, organização, automotivo, pet, beleza, eletrônicos, etc."),
  marketplace: z.string().describe("Marketplace mais provável: Shopee, Mercado Livre, Amazon, ou 'indefinido'"),
  problemaQueResolve: z
    .string()
    .describe("O incômodo real do dia a dia que esse produto resolve, em uma frase, na linguagem de quem sofre o problema"),
  publico: z.string().describe("Quem sente esse problema, de forma concreta"),
  dores: z.array(z.string()).describe("3 a 5 dores específicas e cotidianas, cada uma uma cena possível de vídeo"),
  momentosVisuais: z
    .array(z.string())
    .describe("3 a 5 momentos deste produto que rendem bem em vídeo — o que é satisfatório de ver acontecendo"),
  objecoes: z.array(z.string()).describe("2 a 4 motivos pelos quais alguém não compraria"),
  angulosSugeridos: z
    .array(
      z.object({
        formatoId: z.string().describe("id de um formato do catálogo fornecido"),
        ideia: z.string().describe("O ângulo específico para este produto, em uma frase"),
        porQue: z.string().describe("Por que esse ângulo funciona para este produto"),
      }),
    )
    .describe("3 ângulos, do mais forte para o mais fraco"),
  observacoesDoMaterial: z
    .string()
    .describe("O que você observou no material enviado: qualidade, ambiente, o que dá e o que não dá para usar"),
});

export const CenaSchema = z.object({
  numero: z.number().describe("Número sequencial da cena, começando em 1"),
  nome: z.string().describe("Nome do bloco narrativo: Gancho, Problema, Descoberta, Teste, Resultado, CTA..."),
  timestamp: z.string().describe("Faixa de tempo, ex.: '0-3s'"),
  narracao: z
    .string()
    .describe("A fala literal, em português brasileiro coloquial, do jeito que sai da boca. Não é descrição — é o texto falado"),
  acaoVisual: z
    .string()
    .describe("O que aparece na tela: enquadramento, ação, objeto em mão. Instrução prática de gravação"),
  textoNaTela: z.string().describe("Texto sobreposto na tela, ou string vazia se não houver"),
  corte: z.string().describe("Instrução de corte ou transição, ou string vazia"),
  promptIA: z
    .string()
    .describe("Modo IA: prompt de geração de vídeo em INGLÊS, descritivo e concreto. String vazia no modo real"),
  movimentoCamera: z
    .string()
    .describe("Modo IA: movimento de câmera (slow push in, static shot, overhead pan...). String vazia no modo real"),
});

export const RoteiroSchema = z.object({
  titulo: z.string().describe("Título curto do roteiro, no estilo do gancho"),
  formatoId: z.string().describe("id do formato usado"),
  duracaoTotal: z.string().describe("Duração total, ex.: '25-35s'"),
  estilo: z.string().describe("Estilo narrativo em poucas palavras, ex.: 'curiosidade + transformação'"),
  cenas: z.array(CenaSchema).describe("As cenas na ordem, seguindo a estrutura do formato"),
  ganchosAlternativos: z
    .array(z.string())
    .describe("3 ganchos alternativos para testar, diferentes entre si em abordagem"),
  legenda: z.string().describe("Legenda do post, curta, com quebra de linha, terminando em pergunta ou convite"),
  hashtags: z.array(z.string()).describe("5 a 8 hashtags em português, misturando amplas e de nicho"),
  trilhaSugerida: z.string().describe("Tipo de trilha e por quê, em uma frase"),
  porQueFunciona: z
    .string()
    .describe("Explicação curta da mecânica narrativa deste roteiro — o que segura a atenção e onde"),
  checklistDeGravacao: z
    .array(z.string())
    .describe("4 a 6 itens práticos do que preparar antes de gravar (ou de gerar, no modo IA)"),
});
