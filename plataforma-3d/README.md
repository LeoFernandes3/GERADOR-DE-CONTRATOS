# Plataforma 3D — Precificação e Orçamentos

Sistema web simples para calcular o preço de impressões 3D (resina e FDM) e gerar
orçamentos prontos para enviar ao cliente.

**Tudo em um único arquivo: `Plataforma3D.html`.**
Não precisa instalar nada, não precisa de internet e não precisa de servidor.

## Como usar

1. Salve o arquivo `Plataforma3D.html` na sua Área de Trabalho.
2. Dê dois cliques nele. Ele abre no seu navegador (Chrome, Edge, Firefox ou Safari).
3. Pronto. Já vem com dados de exemplo para você testar.

> Dica: com o arquivo aberto, aperte `Ctrl + D` (ou `Cmd + D` no Mac) para deixá-lo
> nos favoritos e abrir com um clique sempre que precisar.

## O que o sistema faz

### Dashboard
Vendas aprovadas, valores em aberto, lucro estimado, ticket médio e os últimos orçamentos.

### Nova Precificação
Você escolhe **Resina** ou **FDM** e preenche:

| Campo | Observação |
|---|---|
| Quantidade de peças | |
| Material e quanto foi usado | gramas no FDM, mililitros na resina — por peça ou total |
| Custo do material | por kg (FDM) ou por litro (resina) — preenchido sozinho pelo cadastro |
| Impressora e tempo de impressão | por peça ou total |
| Custo por hora da impressora | preenchido sozinho pelo cadastro |
| Consumo de energia | watts da máquina × preço do kWh |
| Mão de obra | horas de trabalho × valor da sua hora |
| Custos adicionais | pintura, embalagem, frete, álcool, lixa… |
| Perdas / refugo | % para cobrir impressões que falham |
| Margem de lucro e impostos | % |

E o sistema mostra **na hora**:

- Custo total de produção (com a divisão de cada item do custo)
- Custo por unidade
- Preço de venda (total e por unidade)
- Lucro estimado e margem líquida

### Como o preço é calculado

```
custo do material  = (material usado ÷ 1000) × preço por kg/L
custo de energia   = (watts ÷ 1000) × horas × preço do kWh
custo da máquina   = horas × custo por hora da impressora
custo de mão obra  = horas de trabalho × valor da hora
subtotal           = material + energia + máquina + mão de obra + adicionais
perdas             = subtotal × % de refugo
CUSTO DE PRODUÇÃO  = subtotal + perdas

PREÇO DE VENDA     = custo de produção × (1 + margem%) ÷ (1 − impostos%)
LUCRO              = preço de venda − custo de produção − impostos
```

O preço é dividido por `(1 − impostos%)` de propósito: assim, **depois** de pagar os
impostos e taxas sobre o valor vendido, ainda sobra exatamente o custo mais a sua
margem de lucro. Se você usar apenas `custo × (1 + margem)`, o imposto sai do seu bolso.

### Orçamentos
Gere um orçamento direto da precificação (ou adicione a peça a um orçamento já existente).
Cada orçamento tem cliente, contato, data, itens, quantidade, valor unitário, valor total,
desconto, prazo de produção, observações e status (**Rascunho → Enviado → Aprovado / Recusado**).
Também dá para duplicar e editar tudo depois.

### Exportação e compartilhamento
No orçamento aberto:

- **Imprimir** — imprime só o documento, sem menus.
- **Exportar PDF** — abre a impressão; escolha *"Salvar como PDF"* como impressora.
- **Compartilhar** — WhatsApp, e-mail, copiar o resumo em texto ou baixar o
  orçamento como arquivo para enviar ao cliente.

### Materiais e Impressoras
Cadastre filamentos, resinas e impressoras uma vez e eles são reaproveitados
automaticamente em todos os cálculos seguintes. Não sabe o custo por hora da máquina?
Informe o valor dela e a vida útil em horas que o sistema calcula.

### Configurações
Dados da empresa (aparecem no cabeçalho do orçamento), condições de pagamento e os
valores padrão: preço do kWh, valor da sua hora, margem, impostos, perdas, prazo e
validade do orçamento.

## Onde ficam os meus dados

Ficam salvos **no seu próprio navegador**, neste computador. Nada é enviado para a internet.

Por isso, faça cópias de segurança: **Configurações → Baixar cópia de segurança**.
Para voltar os dados (ou levá-los para outro computador), use **Restaurar de um arquivo**.

⚠️ Limpar os dados de navegação do navegador pode apagar as informações. A cópia de
segurança é a sua proteção.

## Perguntas rápidas

**Posso usar no celular?** Sim, a tela se adapta. O jeito mais fácil é salvar o arquivo
num serviço de nuvem e abrir por lá — lembrando que os dados de cada aparelho são separados.

**Preciso de internet?** Não. Só para o botão do WhatsApp.

**Como recomeço do zero?** Configurações → *Apagar tudo e recomeçar*.
