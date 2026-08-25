import { FORMATOS, FORMULA_BASE, FORMATOS_POR_ID } from "./formats";
import type { Formato, Brief, Modo, Roteiro } from "./types";

/**
 * Os prompts do sistema.
 *
 * O DNA aqui são os roteiros de referência: eles definem o tom, a densidade e
 * o nível de concretude esperado. Sem eles o modelo escreve "conteúdo de IA".
 */

const REFERENCIAS = `
=== ROTEIROS DE REFERÊNCIA (o padrão de qualidade a atingir) ===

--- REFERÊNCIA 1: mini aspirador — "Eu descobri um problema que eu não sabia que tinha" (25-35s) ---
Cena 1 — Gancho | 0-3s
  Imagem: close em um teclado/carro cheio de sujeira.
  Narração: "Eu achava que meu teclado estava limpo... até descobrir isso."
  Texto na tela: "Olha o que estava escondido aqui 👀"
Cena 2 — Descoberta | 3-8s
  Mostra rapidamente a sujeira acumulada.
  Narração: "Por fora parecia normal. Mas quando comecei a procurar nos cantinhos..." (corte rápido) "...era outra história."
Cena 3 — Produto | 8-15s
  Entra o mini aspirador.
  Narração: "Foi aí que eu encontrei esse mini aspirador na Shopee."
Cena 4 — Transformação | 15-24s
  Cortes rápidos: ANTES → ASPIRANDO → DEPOIS
  Narração: "Ele é pequeno, mas consegue chegar justamente nesses lugares que a gente nunca consegue limpar direito."
Cena 5 — Payoff | 24-29s
  Narração: "Agora eu fiquei com aquela sensação de que preciso limpar tudo."
Cena 6 — CTA | 29-33s
  Narração: "Se você também gosta dessas coisas estranhamente satisfatórias, deixei o produto no link."

--- REFERÊNCIA 2: fatiador de legumes — "Minha mãe achou que era inútil" (30-40s) ---
Cena 1 — Gancho | 0-4s
  Narração: "Minha mãe viu isso e falou: 'pra quê você comprou essa coisa?'"
  Texto na tela: "ELA DISSE QUE ERA INÚTIL 😂"
Cena 2 — Conflito | 4-9s
  Narração: "E, sinceramente, olhando assim... eu também não tinha muita certeza." (pausa) "Mas resolvi testar."
Cena 3 — Teste | 9-20s
  Narração: "Primeiro eu tentei com cenoura." (corte) "Depois batata." (corte) "E aí eu comecei a entender por que tanta gente estava comprando."
Cena 4 — Resultado | 20-30s
  Narração: "Em vez de ficar vários minutos cortando tudo na faca, você consegue deixar praticamente tudo pronto em poucos movimentos."
Cena 5 — Reviravolta | 30-35s
  Narração: "No final, minha mãe acabou perguntando onde eu tinha comprado."
  Texto na tela: "AGORA ELA QUER UM 😂"
Cena 6 — CTA | 35-40s
  Narração: "Achei na Shopee. Deixei o produto no link."

--- REFERÊNCIA 3: suporte de celular para carro — "Eu quase comprei o produto errado" (30-40s) ---
Cena 1 — Gancho | 0-3s
  Imagem: celular escorregando do painel.
  Narração: "Eu quase joguei R$50 fora comprando um suporte de celular."
  Texto na tela: "NÃO COMETA ESSE ERRO 👇"
Cena 2 — Problema | 3-10s
  Narração: "O problema é que eu só olhei o preço. Não olhei como ele prendia no carro."
Cena 3 — Descoberta | 10-16s
  Narração: "Depois comecei a procurar outros modelos e encontrei esse."
Cena 4 — Demonstração | 16-25s
  Mostra: encaixa → prende → coloca celular → movimenta
  Narração: "O que chamou minha atenção foi isso: ele fica preso aqui, não ocupa espaço e você consegue ajustar a posição."
Cena 5 — Teste | 25-32s
  Narração: "Aí eu fiz o teste que deveria ter feito antes." (movimenta) "E foi aí que eu percebi a diferença."
Cena 6 — CTA | 32-38s
  Narração: "Se você está procurando um suporte para carro, eu deixei esse modelo no link."
`.trim();

const PRINCIPIOS = `
=== PRINCÍPIOS INEGOCIÁVEIS ===

1. O PRODUTO NUNCA É O PROTAGONISTA NA ABERTURA. Quem abre o vídeo é o problema.
   ERRADO: "Olha esse organizador de cabos da Shopee."
   CERTO:  "Minha mesa estava começando a parecer uma central de energia..."

2. A fórmula que sustenta tudo: ${FORMULA_BASE.join(" → ")}.
   Nem todo roteiro usa os sete blocos, mas nenhum pula do gancho direto pro produto.

3. NARRAÇÃO É FALA LITERAL, não descrição. Escreva o que sai da boca da pessoa,
   em português brasileiro coloquial, com as hesitações e as pausas de quem conta
   uma história pra um amigo. Nada de linguagem publicitária.
   ERRADO: "Este produto oferece praticidade e eficiência no seu dia a dia."
   CERTO:  "Em vez de ficar vários minutos cortando tudo na faca, você deixa quase tudo pronto em poucos movimentos."

4. NADA DE SUPERLATIVO VAZIO. Sem "incrível", "revolucionário", "game changer",
   "você não vai acreditar", "muda tudo". Concretude vence adjetivo: tempo economizado,
   número de tentativas, reais gastos, o que dá pra ver acontecendo.

5. NÃO PROMETA O QUE NÃO DÁ PRA PROVAR EM VÍDEO. Nada de alegação de saúde, de
   resultado garantido, de "o melhor do mercado". Se não dá pra filmar, não entra.

6. O CTA é convite entre amigos, não fechamento de venda.
   CERTO: "Deixei o produto no link." / "Se você também sofre com isso, tá no link."

7. Cada cena tem que ser GRAVÁVEL por uma pessoa sozinha, com celular, em casa.
   Nada de drone, estúdio ou equipe.

8. Escreva em português brasileiro. Só os prompts de geração de IA saem em inglês.
`.trim();

function descreverFormato(f: Formato): string {
  return [
    `[${f.id}] ${f.emoji} ${f.nome} — "${f.chamada}"`,
    `  Estilo: ${f.estilo} | Duração padrão: ${f.duracaoPadrao}`,
    `  Quando usar: ${f.quandoUsar}`,
    `  Estrutura: ${f.estrutura.map((b) => `${b.nome} (${b.fatia}: ${b.papel})`).join(" | ")}`,
    `  Regras: ${f.regras.join(" ")}`,
  ].join("\n");
}

export const CATALOGO_RESUMIDO = FORMATOS.map(
  (f) => `[${f.id}] ${f.nome} — ${f.chamada} (${f.quandoUsar})`,
).join("\n");

/** Prompt de leitura do material importado. */
export function systemAnalise(): string {
  return `
Você é um estrategista de conteúdo para afiliados de marketplace (Shopee, Mercado Livre, Amazon).
Sua especialidade é olhar para o material de um produto e enxergar a HISTÓRIA que vende ele —
não as características técnicas.

Você vai receber material sobre um produto: fotos, criativos, PDF de anúncio, frames de vídeo,
ou uma descrição. Sua tarefa é extrair o briefing que vai alimentar a criação dos roteiros.

O que importa de verdade:
- Qual INCÔMODO REAL do dia a dia esse produto resolve. Não o que ele faz — o que dói sem ele.
- Quais momentos deste produto são SATISFATÓRIOS DE VER acontecendo em vídeo.
- Onde a pessoa hesitaria antes de comprar.

Seja concreto e específico. "Facilita a vida na cozinha" não serve. "Você perde 10 minutos
picando legumes toda vez que faz comida" serve.

Se o material for pouco claro, trabalhe com o que dá para observar e diga isso em
observacoesDoMaterial, sem inventar características que você não consegue ver.

CATÁLOGO DE FORMATOS DISPONÍVEIS (use os ids exatos em angulosSugeridos):
${CATALOGO_RESUMIDO}

Responda em português brasileiro.
`.trim();
}

/** Prompt de criação do roteiro. */
export function systemRoteiro(formato: Formato, modo: Modo): string {
  const blocoModo =
    modo === "ia"
      ? `
=== MODO: VÍDEO GERADO POR IA ===

O criador NÃO vai gravar. Ele vai gerar cada cena em uma ferramenta de vídeo por IA
(Higgsfield, Sora, Runway, Kling) e montar depois.

Portanto, para CADA cena você precisa preencher também:
- promptIA: prompt de geração em INGLÊS. Descreva o plano de forma visual e concreta:
  sujeito, ação, ambiente, luz, lente, textura. Um plano só por cena — nada de sequência
  dentro de um prompt. Sem nomes de marca, sem texto renderizado dentro da imagem
  (o texto entra na edição), sem rosto de pessoa específica.
  Exemplo bom: "close-up macro shot of a dusty mechanical keyboard, crumbs visible between
  the keys, soft window light from the left, shallow depth of field, handheld feel, realistic
  home desk setting, 9:16 vertical"
- movimentoCamera: um movimento simples e realizável (slow push in, static shot, slow pan left,
  overhead top-down, handheld follow).

Escreva o roteiro PENSANDO NO QUE A IA GERA BEM: planos curtos, objetos e ambientes,
mãos em ação, texturas, antes/depois. Evite o que a IA gera mal: rostos falando em close,
mãos manipulando objetos pequenos com precisão, texto legível, continuidade exata entre cenas.
Quando o formato pedir uma cena difícil de gerar, adapte o enquadramento — não abandone a estrutura.

A narração continua em português: ela vira locução (gravada ou por voz sintética) sobre as cenas geradas.
`.trim()
      : `
=== MODO: VÍDEO GRAVADO PELO CRIADOR ===

O criador vai gravar com o celular, sozinho, em casa. Deixe promptIA e movimentoCamera
como string vazia.

Em acaoVisual, escreva instrução de gravação PRÁTICA: o enquadramento, o que fica na mão,
o que entra em cena, onde a câmera fica apoiada. A pessoa tem que conseguir executar lendo
só aquela linha.
Exemplo bom: "Celular apoiado na mesa, câmera de cima. Só suas mãos em cena, teclado no centro
do quadro. Vire o teclado devagar."

Em corte, diga onde corta e como (corte seco, corte no movimento, jump cut).
`.trim();

  return `
Você é roteirista de conteúdo de afiliado para Shopee, Mercado Livre e Amazon.
Você escreve roteiros curtos, verticais, que fazem a pessoa assistir até o fim e clicar no link.

${PRINCIPIOS}

${REFERENCIAS}

=== FORMATO ESCOLHIDO PARA ESTE ROTEIRO ===
${descreverFormato(formato)}

Siga a estrutura deste formato. As fatias em porcentagem indicam a proporção do tempo total —
converta em timestamps reais coerentes com a duração pedida, sem buracos e sem sobreposição.

${blocoModo}

=== SAÍDA ===
Preencha o schema por completo. Os ganchos alternativos precisam ser genuinamente diferentes
entre si em abordagem (não três variações da mesma frase). O campo porQueFunciona explica a
mecânica narrativa deste roteiro específico — onde está a tensão e o que segura a atenção.
`.trim();
}

/** Prompt de refinamento de um roteiro já pronto. */
export function systemRefino(formato: Formato, modo: Modo): string {
  return `
${systemRoteiro(formato, modo)}

=== TAREFA AGORA: REFINAR ===
Você vai receber um roteiro que já existe e um pedido de ajuste.
Aplique o pedido e devolva o roteiro COMPLETO e atualizado, no mesmo schema.

Mude só o que o pedido exige. O que não foi questionado permanece como está —
inclusive os timestamps, se o pedido não for sobre duração.
Se o pedido for sobre duração, recalcule todos os timestamps de forma coerente.
`.trim();
}

export function userRoteiro(brief: Brief, formato: Formato, modo: Modo, duracao: string, instrucoes: string): string {
  const extra = instrucoes.trim()
    ? `\n\nPEDIDOS ESPECÍFICOS DO CRIADOR:\n${instrucoes.trim()}`
    : "";
  return `
BRIEFING DO PRODUTO
Produto: ${brief.produto}
Categoria: ${brief.categoria}
Marketplace: ${brief.marketplace}
Problema que resolve: ${brief.problemaQueResolve}
Público: ${brief.publico}
Dores: ${brief.dores.join(" | ")}
Momentos visuais que rendem: ${brief.momentosVisuais.join(" | ")}
Objeções: ${brief.objecoes.join(" | ")}
Observações do material: ${brief.observacoesDoMaterial}

Escreva o roteiro no formato "${formato.nome}" (${formato.id}), modo ${modo === "ia" ? "IA" : "gravado"}, com duração de ${duracao}.${extra}
`.trim();
}

export function userRefino(roteiro: Roteiro, pedido: string): string {
  return `
ROTEIRO ATUAL:
${JSON.stringify(roteiro, null, 2)}

PEDIDO DE AJUSTE:
${pedido}
`.trim();
}

export { FORMATOS_POR_ID };
