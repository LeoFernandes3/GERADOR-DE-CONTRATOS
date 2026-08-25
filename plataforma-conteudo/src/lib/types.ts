// Tipos compartilhados entre o cliente e as rotas de API.

/** Um bloco narrativo dentro da estrutura de um formato. */
export type Beat = {
  nome: string;
  /** O que este bloco precisa fazer com o espectador. */
  papel: string;
  /** Fatia da duração total, em proporção (ex.: "0-12%"). */
  fatia: string;
};

export type Formato = {
  id: string;
  nome: string;
  emoji: string;
  /** Frase que resume o ângulo, do jeito que o criador falaria. */
  chamada: string;
  descricao: string;
  quandoUsar: string;
  duracaoPadrao: string;
  estilo: string;
  estrutura: Beat[];
  /** Regras que o roteirista precisa respeitar neste formato. */
  regras: string[];
  exemplosDeGancho: string[];
};

/** O que a IA extrai do material importado. */
export type Brief = {
  produto: string;
  categoria: string;
  marketplace: string;
  problemaQueResolve: string;
  publico: string;
  dores: string[];
  momentosVisuais: string[];
  objecoes: string[];
  angulosSugeridos: { formatoId: string; ideia: string; porQue: string }[];
  observacoesDoMaterial: string;
};

export type Cena = {
  numero: number;
  nome: string;
  timestamp: string;
  /** Fala literal, do jeito que sai da boca. */
  narracao: string;
  /** O que aparece na tela / o que gravar. */
  acaoVisual: string;
  /** String vazia quando não se aplica. */
  textoNaTela: string;
  corte: string;
  /** Modo IA: prompt de geração em inglês. Vazio no modo real. */
  promptIA: string;
  /** Modo IA: movimento de câmera. Vazio no modo real. */
  movimentoCamera: string;
};

export type Roteiro = {
  titulo: string;
  formatoId: string;
  duracaoTotal: string;
  estilo: string;
  cenas: Cena[];
  ganchosAlternativos: string[];
  legenda: string;
  hashtags: string[];
  trilhaSugerida: string;
  porQueFunciona: string;
  checklistDeGravacao: string[];
};

export type Modo = "real" | "ia";

/** Material importado, já convertido para envio à API. */
export type Material = {
  tipo: "imagem" | "pdf" | "frames" | "texto";
  nome: string;
  mediaType?: string;
  /** base64 sem o prefixo data: */
  dados?: string;
  /** Para vídeo: vários frames extraídos no cliente. */
  frames?: { mediaType: string; dados: string }[];
  texto?: string;
};

/** Item salvo na biblioteca local. */
export type ItemBiblioteca = {
  id: string;
  criadoEm: number;
  brief: Brief;
  roteiro: Roteiro;
  modo: Modo;
  formatoId: string;
  thumb?: string;
};
