# Mesa de Roteiro

Plataforma de criação de conteúdo para afiliados de marketplace (Shopee, Mercado Livre, Amazon).

Você importa o material do produto — foto, criativo, PDF do anúncio, vídeo — escolhe o formato
narrativo e o modo de produção, e a plataforma devolve um roteiro completo com storytelling:
cena por cena, com fala literal, enquadramento, texto na tela e ponto de corte.

## A ideia

O que faz um vídeo de afiliado funcionar não é o produto — é a história. A regra que atravessa
todo o sistema:

> **O produto nunca é o protagonista na abertura. Quem abre o vídeo é o problema.**

❌ "Olha esse organizador de cabos da Shopee."
✅ "Minha mesa estava começando a parecer uma central de energia..."

A fórmula que sustenta os roteiros:

```
GANCHO → PROBLEMA → CURIOSIDADE → DESCOBERTA → TESTE → RESULTADO → CTA
```

## Como funciona

**1. Importe o material.** Imagem, PDF ou vídeo. O vídeo tem 5 frames extraídos no próprio
navegador (sem ffmpeg, sem upload pesado). A plataforma lê o material e monta um briefing:
qual o incômodo real que o produto resolve, quem sente esse incômodo, quais momentos rendem
bem em vídeo, e onde a pessoa hesitaria antes de comprar.

**2. Escolha o formato e o modo.** São 10 estruturas narrativas, cada uma com anatomia própria —
um POV não se escreve como um antes-e-depois. A leitura do material já sugere os 3 ângulos
mais fortes para aquele produto.

O **modo** muda o que sai no final:

| Modo | O que você recebe |
|---|---|
| 🎥 **Eu gravo** | Roteiro em blocos com timestamp: fala literal, enquadramento, o que fica na mão, onde corta |
| 🤖 **Gerar com IA** | O mesmo roteiro + prompt de geração em inglês por cena, com movimento de câmera |

No modo IA o roteiro é escrito **pensando no que a IA gera bem** (objetos, mãos em ação,
texturas, antes/depois) e evitando o que ela gera mal (rostos falando em close, texto legível,
continuidade exata entre cenas).

**3. Ajuste até ficar do seu jeito.** Ajustes rápidos de um clique ("troca o gancho", "menos
vendedor, mais conversa") ou escreva o que quiser mudar. Salve na biblioteca, copie ou baixe.

## Os 10 formatos

| Formato | Ângulo |
|---|---|
| 🔍 Descoberta oculta | "Eu descobri um problema que eu não sabia que tinha" |
| 🤨 Ceticismo e reviravolta | "Falaram que era inútil — e no fim pediram emprestado" |
| ⚠️ Erro evitado | "Eu quase comprei o produto errado" |
| ✨ Antes e depois | "Olha como estava. Agora olha agora." |
| 🎭 POV | "POV: você finalmente resolveu aquilo que te irritava todo dia" |
| 🔬 Teste real | "Usei por 30 dias. Vou ser sincero." |
| 🏠 Problema do dia a dia | "Isso me irritava todo santo dia" |
| ⚖️ Comparação | "O de R$20 contra o de R$200" |
| 📋 Lista rápida | "3 produtos que resolveram problemas que eu nem sabia que tinha" |
| 📦 Unboxing com reação | "Chegou. E eu não esperava por isso." |

Cada formato carrega sua estrutura (os blocos e a proporção de tempo de cada um) e suas regras
inegociáveis. Exemplo, no antes-e-depois: *"o 'antes' e o 'depois' precisam do mesmo
enquadramento, mesma luz, mesmo ângulo — sem isso o contraste não lê."*

## Rodando

Requer Node 20+ e uma chave da API da Anthropic.

```bash
cd plataforma-conteudo
npm install
cp .env.example .env.local   # cole sua chave em ANTHROPIC_API_KEY
npm run dev
```

Abra http://localhost:3000.

A chave sai do [console da Anthropic](https://console.anthropic.com/settings/keys). Ela fica
só no servidor — o navegador nunca a vê.

## Estrutura

```
src/
├── app/
│   ├── page.tsx              # o estúdio: as 3 etapas
│   └── api/
│       ├── analyze/          # material → briefing do produto
│       ├── script/           # briefing + formato + modo → roteiro
│       └── refine/           # roteiro + pedido → roteiro ajustado
├── lib/
│   ├── formats.ts            # ← o catálogo de estruturas narrativas
│   ├── prompts.ts            # ← os prompts, calibrados em roteiros de referência
│   ├── schemas.ts            # saída estruturada (Zod)
│   ├── claude.ts             # cliente da API e tratamento de erro
│   ├── upload.ts             # extração de frames de vídeo no navegador
│   ├── biblioteca.ts         # persistência local
│   └── exportar.ts           # roteiro → texto
└── components/
```

**`formats.ts` e `prompts.ts` são o produto.** A interface é a parte fácil; o valor está no
catálogo de estruturas e na calibragem dos prompts. É neles que você mexe para melhorar a
qualidade da saída — adicionar um formato novo é adicionar uma entrada em `FORMATOS`.

## Notas técnicas

- Next.js 16 (App Router) + React 19 + Tailwind 4.
- Claude Opus 5 com saída estruturada (`messages.parse` + `zodOutputFormat`) — o roteiro chega
  como objeto tipado, não como texto para parsear.
- Sem login e sem banco: a biblioteca vive no `localStorage` do navegador.
- Imagens são redimensionadas para no máximo 1400px antes do envio, para economizar tokens.
- PDF vai direto como bloco de documento — a API lê PDF nativamente, sem extração de texto.

## O que ainda não existe

- **Geração do vídeo dentro da plataforma.** Hoje o modo IA entrega os prompts prontos para
  você levar ao Higgsfield / Sora / Runway. Chamar a API de geração e devolver as cenas em
  vídeo é a fase 2.
- **Login e multiusuário.** Ferramenta de uso pessoal por enquanto.
- **Análise quadro a quadro de vídeo.** O vídeo entra como referência de estilo (5 frames),
  não como análise completa com transcrição de áudio.
