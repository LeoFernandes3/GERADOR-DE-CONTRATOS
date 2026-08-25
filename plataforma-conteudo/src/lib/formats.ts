import type { Formato } from "./types";

/**
 * Catálogo de estruturas narrativas para conteúdo de afiliado.
 *
 * Cada formato tem uma anatomia própria: um POV não se escreve como um
 * antes-e-depois. A fórmula base que atravessa todos eles é
 * GANCHO -> PROBLEMA -> CURIOSIDADE -> DESCOBERTA -> TESTE -> RESULTADO -> CTA,
 * e a regra que não se quebra: o produto nunca é o protagonista na abertura.
 * Quem abre o vídeo é o problema.
 */
export const FORMATOS: Formato[] = [
  {
    id: "descoberta-oculta",
    nome: "Descoberta oculta",
    emoji: "🔍",
    chamada: "Eu descobri um problema que eu não sabia que tinha",
    descricao:
      "Revela uma sujeira, um desperdício ou um incômodo que estava escondido à vista de todos. O espectador se reconhece na cena e passa a querer resolver um problema que dois segundos antes ele nem sabia que tinha.",
    quandoUsar:
      "Produtos de limpeza, organização, higiene, manutenção — qualquer coisa cujo resultado seja visualmente satisfatório.",
    duracaoPadrao: "25-35s",
    estilo: "curiosidade + transformação",
    estrutura: [
      { nome: "Gancho", papel: "Contradiz o que a pessoa acha que é verdade sobre a própria casa/rotina. Close no objeto, nada de produto ainda.", fatia: "0-10%" },
      { nome: "Descoberta", papel: "Mostra o problema escondido. É aqui que o espectador sente o incômodo na pele.", fatia: "10-25%" },
      { nome: "Produto", papel: "O produto entra como resposta ao incômodo que já foi instalado — nunca antes.", fatia: "25-45%" },
      { nome: "Transformação", papel: "Cortes rápidos ANTES → AÇÃO → DEPOIS. É a parte mais assistida do vídeo.", fatia: "45-72%" },
      { nome: "Payoff", papel: "O resultado limpo, e a sensação de querer fazer em tudo.", fatia: "72-88%" },
      { nome: "CTA", papel: "Convite leve, na linguagem de quem indica pra um amigo.", fatia: "88-100%" },
    ],
    regras: [
      "O produto só pode aparecer depois que o problema estiver visualmente estabelecido.",
      "A transformação precisa de pelo menos 3 cortes rápidos — é o trecho de maior retenção.",
      "O gancho contradiz uma crença ('eu achava que estava limpo').",
      "Terminar com a sensação de 'agora quero fazer isso em tudo', não com argumento de venda.",
    ],
    exemplosDeGancho: [
      "Eu achava que meu teclado estava limpo... até descobrir isso.",
      "Ninguém limpa esse lugar. E é o mais sujo da casa.",
      "Passei 2 anos sem saber que isso estava aqui dentro.",
    ],
  },
  {
    id: "ceticismo-reviravolta",
    nome: "Ceticismo e reviravolta",
    emoji: "🤨",
    chamada: "Falaram que era inútil — e no fim pediram emprestado",
    descricao:
      "Alguém (sua mãe, seu amigo, você mesmo) duvida do produto. O vídeo é a jornada da dúvida até a reviravolta. A pessoa assiste até o fim porque quer saber se funciona mesmo.",
    quandoUsar:
      "Gadgets de cozinha, utilidades domésticas, produtos que parecem bobos ou supérfluos à primeira vista.",
    duracaoPadrao: "30-40s",
    estilo: "conflito + demonstração + surpresa",
    estrutura: [
      { nome: "Gancho", papel: "A frase cética dita por outra pessoa, em discurso direto. Aspas na fala.", fatia: "0-12%" },
      { nome: "Conflito", papel: "Você admite que também duvidou. Isso cria cumplicidade com quem está assistindo.", fatia: "12-25%" },
      { nome: "Teste", papel: "Testa de verdade, em cortes. Cada corte é uma tentativa diferente.", fatia: "25-52%" },
      { nome: "Resultado", papel: "O que mudou na prática, em tempo e esforço — não em adjetivos.", fatia: "52-75%" },
      { nome: "Reviravolta", papel: "O cético muda de lado. É o pagamento emocional do vídeo.", fatia: "75-88%" },
      { nome: "CTA", papel: "Curto, sem pressão.", fatia: "88-100%" },
    ],
    regras: [
      "O gancho precisa ser fala de outra pessoa, entre aspas, com texto na tela reforçando.",
      "Você tem que admitir a própria dúvida — sem isso o vídeo vira propaganda.",
      "O teste precisa mostrar mais de um caso ('primeiro cenoura... depois batata').",
      "A reviravolta fecha o arco aberto no gancho, com a mesma pessoa.",
    ],
    exemplosDeGancho: [
      "Minha mãe viu isso e falou: 'pra quê você comprou essa coisa?'",
      "Meu marido riu quando chegou. Hoje ele usa mais que eu.",
      "Comprei achando que ia ficar na gaveta.",
    ],
  },
  {
    id: "erro-evitado",
    nome: "Erro evitado",
    emoji: "⚠️",
    chamada: "Eu quase comprei o produto errado",
    descricao:
      "Você conta o erro que quase cometeu e ensina o critério que ninguém olha na hora de comprar. Entrega utilidade antes de entregar produto — por isso gera salvamento e comentário.",
    quandoUsar:
      "Categorias com muitas opções parecidas e faixa de preço confusa: suportes, carregadores, organizadores, acessórios de carro.",
    duracaoPadrao: "30-40s",
    estilo: "história pessoal + erro + solução",
    estrutura: [
      { nome: "Gancho", papel: "O erro, com valor em reais. Número concreto para na rolagem.", fatia: "0-10%" },
      { nome: "Problema", papel: "Qual critério você ignorou. Aqui nasce a utilidade do vídeo.", fatia: "10-28%" },
      { nome: "Descoberta", papel: "Você procurou de novo e achou o modelo certo.", fatia: "28-42%" },
      { nome: "Demonstração", papel: "Mostra o critério funcionando, passo a passo, na mão.", fatia: "42-65%" },
      { nome: "Teste", papel: "O teste que deveria ter feito antes. Prova ao vivo.", fatia: "65-85%" },
      { nome: "CTA", papel: "Recomenda o modelo específico, não a categoria.", fatia: "85-100%" },
    ],
    regras: [
      "O gancho precisa de um número (R$, tempo perdido, quantidade de tentativas).",
      "O critério ensinado tem que ser genuinamente útil mesmo pra quem não comprar.",
      "Texto na tela do tipo 'NÃO COMETA ESSE ERRO 👇' no primeiro bloco.",
      "Recomendar o modelo exato — vídeo de erro sem solução específica frustra.",
    ],
    exemplosDeGancho: [
      "Eu quase joguei R$50 fora comprando um suporte de celular.",
      "Comprei 3 antes de entender o que importava.",
      "Todo mundo olha o preço. Ninguém olha isso aqui.",
    ],
  },
  {
    id: "antes-depois",
    nome: "Antes e depois",
    emoji: "✨",
    chamada: "Olha como estava. Agora olha agora.",
    descricao:
      "A transformação visual é o produto. Estrutura mais curta e mais direta, sustentada pelo contraste entre o caos inicial e o resultado final.",
    quandoUsar:
      "Organização, limpeza, beleza, decoração, pet — sempre que o resultado for fotografável.",
    duracaoPadrao: "20-30s",
    estilo: "contraste visual + satisfação",
    estrutura: [
      { nome: "Gancho", papel: "O 'antes' no seu pior momento, sem filtro e sem desculpa.", fatia: "0-15%" },
      { nome: "Tentativas", papel: "O que você já tentou e não funcionou. Cria a necessidade.", fatia: "15-32%" },
      { nome: "Produto", papel: "A solução entra em cena, em uso.", fatia: "32-52%" },
      { nome: "Processo", papel: "O meio da transformação em cortes acelerados.", fatia: "52-75%" },
      { nome: "Depois", papel: "O resultado no mesmo enquadramento do 'antes'. O mesmo ângulo é obrigatório.", fatia: "75-90%" },
      { nome: "CTA", papel: "Direto ao ponto.", fatia: "90-100%" },
    ],
    regras: [
      "O 'antes' e o 'depois' precisam do mesmo enquadramento, mesma luz, mesmo ângulo — sem isso o contraste não lê.",
      "Mostrar as tentativas frustradas antes do produto: sem isso, o produto parece fácil demais.",
      "O 'antes' tem que ser honesto e feio. Antes bonito mata o vídeo.",
    ],
    exemplosDeGancho: [
      "Minha mesa estava começando a parecer uma central de energia...",
      "Eu tinha vergonha de mostrar essa gaveta.",
      "Isso aqui é meu banheiro. Sim, é ruim.",
    ],
  },
  {
    id: "pov",
    nome: "POV",
    emoji: "🎭",
    chamada: "POV: você finalmente resolveu aquilo que te irritava todo dia",
    descricao:
      "Coloca o espectador dentro da cena, no presente. Sem narração explicativa: o vídeo é vivido, não contado. Texto na tela carrega a história.",
    quandoUsar:
      "Produtos ligados a irritações cotidianas específicas e muito reconhecíveis.",
    duracaoPadrao: "15-25s",
    estilo: "imersão + identificação",
    estrutura: [
      { nome: "POV", papel: "A frase 'POV:' na tela estabelece a situação em uma linha.", fatia: "0-15%" },
      { nome: "Irritação", papel: "A cena da irritação acontecendo, vivida em primeira pessoa.", fatia: "15-40%" },
      { nome: "Virada", papel: "O produto entra na cena sem apresentação formal.", fatia: "40-62%" },
      { nome: "Alívio", papel: "A sensação de resolvido. Silêncio ou trilha carregam.", fatia: "62-85%" },
      { nome: "CTA", papel: "Texto na tela, sem quebrar a imersão narrando.", fatia: "85-100%" },
    ],
    regras: [
      "Sem narração explicativa em terceira pessoa — som ambiente, fala solta ou só trilha.",
      "Tudo no presente. Nada de 'eu comprei', é 'está acontecendo agora'.",
      "O texto na tela carrega a narrativa; o áudio carrega a emoção.",
      "A situação precisa ser específica o bastante pra alguém comentar 'sou eu'.",
    ],
    exemplosDeGancho: [
      "POV: você descobriu que dava pra resolver isso por R$20",
      "POV: seu cabo caiu atrás da mesa pela última vez",
      "POV: a gaveta que você tinha desistido de organizar",
    ],
  },
  {
    id: "teste-real",
    nome: "Teste real",
    emoji: "🔬",
    chamada: "Usei por 30 dias. Vou ser sincero.",
    descricao:
      "Review honesto com prazo. A honestidade — inclusive sobre o que não é bom — é o que constrói confiança e converte.",
    quandoUsar:
      "Produtos de ticket mais alto, ou categorias saturadas de review falso onde a sinceridade vira diferencial.",
    duracaoPadrao: "35-45s",
    estilo: "honestidade + prova",
    estrutura: [
      { nome: "Gancho", papel: "Prazo + promessa de sinceridade. O prazo dá autoridade.", fatia: "0-10%" },
      { nome: "Expectativa", papel: "O que você esperava quando comprou.", fatia: "10-25%" },
      { nome: "Uso real", papel: "Cenas de uso no dia a dia, não em estúdio.", fatia: "25-50%" },
      { nome: "O que não gostei", papel: "Um ponto negativo real. É o bloco que faz o resto ser acreditado.", fatia: "50-65%" },
      { nome: "Veredito", papel: "Vale ou não vale, e pra quem.", fatia: "65-88%" },
      { nome: "CTA", papel: "Recomendação condicionada ao perfil certo.", fatia: "88-100%" },
    ],
    regras: [
      "O ponto negativo é obrigatório e precisa ser real — sem ele o vídeo perde toda a credibilidade.",
      "O veredito tem que dizer PRA QUEM vale, não só 'vale a pena'.",
      "Cenas de uso real, com a bagunça da vida em volta. Estúdio limpo mata a premissa.",
    ],
    exemplosDeGancho: [
      "Usei por 30 dias. Vou ser sincero sobre o que não gostei.",
      "Comprei com meu dinheiro. Ninguém me pagou pra falar disso.",
      "Todo mundo elogia esse produto. Eu tenho uma ressalva.",
    ],
  },
  {
    id: "problema-cotidiano",
    nome: "Problema do dia a dia",
    emoji: "🏠",
    chamada: "Isso me irritava todo santo dia",
    descricao:
      "Storytelling puro sobre uma irritação pequena e crônica. O produto aparece como o fim de uma novela doméstica.",
    quandoUsar:
      "Utilidades domésticas, cozinha, pet, decoração — produtos baratos que resolvem incômodos recorrentes.",
    duracaoPadrao: "25-35s",
    estilo: "narrativa pessoal + alívio",
    estrutura: [
      { nome: "Gancho", papel: "A irritação, contada como quem desabafa.", fatia: "0-12%" },
      { nome: "Recorrência", papel: "Mostra que acontece sempre. A repetição é o que dói.", fatia: "12-30%" },
      { nome: "Tentativas", papel: "As gambiarras que você tentou.", fatia: "30-48%" },
      { nome: "Solução", papel: "O produto, encontrado meio por acaso.", fatia: "48-68%" },
      { nome: "Nova rotina", papel: "Como o dia a dia ficou depois.", fatia: "68-88%" },
      { nome: "CTA", papel: "Tom de indicação entre amigos.", fatia: "88-100%" },
    ],
    regras: [
      "A irritação tem que ser pequena e específica — irritação genérica não gera identificação.",
      "As gambiarras tentadas são o coração cômico do vídeo.",
      "O produto é encontrado, não pesquisado. 'Achei sem querer' soa mais real.",
    ],
    exemplosDeGancho: [
      "Todo dia eu perdia 10 minutos procurando a mesma coisa.",
      "Isso caía. Todo. Santo. Dia.",
      "Eu já tinha aceitado que ia ser assim pra sempre.",
    ],
  },
  {
    id: "comparacao",
    nome: "Comparação",
    emoji: "⚖️",
    chamada: "O de R$20 contra o de R$200",
    descricao:
      "Coloca duas opções lado a lado e deixa a diferença aparecer sozinha. Funciona porque o espectador quer o veredito antes de gastar.",
    quandoUsar:
      "Quando existe uma versão cara conhecida e uma alternativa de marketplace que entrega quase o mesmo.",
    duracaoPadrao: "30-40s",
    estilo: "prova comparativa",
    estrutura: [
      { nome: "Gancho", papel: "Os dois preços na tela, lado a lado. O contraste é o gancho.", fatia: "0-12%" },
      { nome: "Aposta", papel: "Você diz o que esperava que acontecesse.", fatia: "12-25%" },
      { nome: "Teste 1", papel: "Mesmo teste no produto caro.", fatia: "25-45%" },
      { nome: "Teste 2", papel: "Mesmo teste, mesmas condições, no barato.", fatia: "45-65%" },
      { nome: "Diferença real", papel: "Onde de fato existe diferença — e onde não existe.", fatia: "65-85%" },
      { nome: "Veredito + CTA", papel: "Qual vale pra qual situação.", fatia: "85-100%" },
    ],
    regras: [
      "Condições idênticas nos dois testes, senão a comparação não vale nada.",
      "Admitir onde o caro é melhor. Comparação enviesada queima confiança.",
      "Os dois preços precisam estar na tela nos primeiros 3 segundos.",
    ],
    exemplosDeGancho: [
      "Esse custou R$200. Esse custou R$20. Vamos ver.",
      "Comprei a versão barata do produto que todo mundo indica.",
      "Será que dá pra sentir a diferença? Eu testei.",
    ],
  },
  {
    id: "top-lista",
    nome: "Lista rápida",
    emoji: "📋",
    chamada: "3 produtos que resolveram problemas que eu nem sabia que tinha",
    descricao:
      "Vários produtos em sequência, cada um com micro-história própria. Cada item precisa do seu próprio mini-gancho para segurar até o próximo.",
    quandoUsar:
      "Quando você tem vários produtos da mesma categoria ou quer testar quais ângulos performam melhor.",
    duracaoPadrao: "35-50s",
    estilo: "ritmo + acúmulo",
    estrutura: [
      { nome: "Gancho", papel: "A promessa da lista + o número. Número fecha o loop de expectativa.", fatia: "0-10%" },
      { nome: "Item 1", papel: "O mais visual dos três, para segurar a rolagem.", fatia: "10-35%" },
      { nome: "Item 2", papel: "O mais barato ou mais inesperado.", fatia: "35-58%" },
      { nome: "Item 3", papel: "O melhor de todos — guardado pro final por isso mesmo.", fatia: "58-85%" },
      { nome: "CTA", papel: "Todos no link, com a ordem citada.", fatia: "85-100%" },
    ],
    regras: [
      "Cada item precisa do próprio micro-gancho: problema antes de produto, mesmo dentro dos 8 segundos.",
      "O melhor item fica por último e isso é anunciado ('o terceiro é o que eu mais uso').",
      "Ritmo acelerado: nenhum item passa de um quarto do vídeo.",
    ],
    exemplosDeGancho: [
      "3 produtos que resolveram problemas que eu nem sabia que tinha.",
      "Gastei R$100 na Shopee. Só 3 valeram.",
      "O terceiro é o que eu mais uso até hoje.",
    ],
  },
  {
    id: "unboxing-reacao",
    nome: "Unboxing com reação",
    emoji: "📦",
    chamada: "Chegou. E eu não esperava por isso.",
    descricao:
      "A primeira impressão real, sem roteiro ensaiado. Funciona pela curiosidade de ver junto — e pela reação genuína.",
    quandoUsar:
      "Produtos com aparência surpreendente, tamanho inesperado ou qualidade acima do preço.",
    duracaoPadrao: "20-30s",
    estilo: "curiosidade + reação",
    estrutura: [
      { nome: "Gancho", papel: "A caixa fechada + a expectativa (ou a desconfiança).", fatia: "0-15%" },
      { nome: "Abertura", papel: "Abre de verdade, em tempo real, sem corte.", fatia: "15-38%" },
      { nome: "Primeira impressão", papel: "A reação honesta ao ver — inclusive se for morna.", fatia: "38-58%" },
      { nome: "Teste imediato", papel: "Usa na hora, sem preparo.", fatia: "58-82%" },
      { nome: "Veredito + CTA", papel: "Valeu o preço ou não.", fatia: "82-100%" },
    ],
    regras: [
      "A abertura tem que ser em plano contínuo — corte no meio mata a sensação de real.",
      "A reação precisa incluir o que surpreendeu NEGATIVAMENTE também.",
      "Testar na hora, sem preparação. Unboxing sem teste é conteúdo vazio.",
    ],
    exemplosDeGancho: [
      "Paguei R$18 nisso. Vamos ver o que chegou.",
      "Chegou menor do que eu imaginava. Muito menor.",
      "Comprei sem ler as avaliações. Erro ou acerto?",
    ],
  },
];

export const FORMATOS_POR_ID = Object.fromEntries(
  FORMATOS.map((f) => [f.id, f]),
) as Record<string, Formato>;

/** A fórmula-mãe, usada no prompt e exibida na interface. */
export const FORMULA_BASE = [
  "GANCHO",
  "PROBLEMA",
  "CURIOSIDADE",
  "DESCOBERTA",
  "TESTE",
  "RESULTADO",
  "CTA",
];
