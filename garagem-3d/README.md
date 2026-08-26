# Garagem 3D (G3D) — Precificação e Orçamentos

Sistema da **Garagem 3D** para calcular o preço de impressões 3D (resina e FDM)
e gerar orçamentos prontos para enviar ao cliente.

Funciona de **dois jeitos**, e você escolhe:

| | Modo simples | Modo loja (com servidor) |
|---|---|---|
| Como abre | dois cliques no `GaragemG3D.html` | liga o servidor e abre no navegador |
| Onde ficam os dados | no navegador daquele computador | no banco `garagem3d.db` (arquivo da loja) |
| Vários computadores | não, cada um tem os seus | sim, todos veem os mesmos orçamentos |
| Precisa de Python | não | sim (já vem no Mac e no Linux) |

Comece pelo modo simples. Quando a loja crescer, ligue o servidor — os dados
podem ser levados de um modo para o outro pela cópia de segurança.

---

## Modo simples (sem instalar nada)

1. Salve o arquivo `GaragemG3D.html` na Área de Trabalho.
2. Dê dois cliques. Abre no navegador e já vem com dados de exemplo.

A barra lateral mostra **Modo local**: os dados ficam apenas naquele navegador.
Faça cópias de segurança em **Configurações → Baixar cópia de segurança**.

## Modo loja (com servidor)

1. Guarde a pasta inteira `garagem-3d` no computador da loja.
2. Ligue o servidor:
   - **Windows:** dois cliques em `Iniciar-Windows.bat`
   - **Mac / Linux:** dois cliques em `Iniciar-Mac-Linux.command`
   - ou, pelo terminal: `python servidor.py`
3. O navegador abre sozinho em `http://localhost:8000`.
4. A barra lateral mostra **Servidor conectado** — está gravando no banco da loja.

Deixe a janela preta do servidor aberta enquanto usa o sistema. Para desligar,
feche a janela ou aperte `Ctrl + C`.

**Usar em outro aparelho da loja** (outro computador, tablet ou celular na mesma rede):
descubra o IP do computador que roda o servidor e acesse `http://SEU_IP:8000`.
Todos enxergam os mesmos orçamentos, em tempo real a cada recarga.

> Este servidor foi feito para a rede interna da loja. Não coloque na internet
> aberta sem uma camada de proteção (senha, VPN ou proxy), porque ele não tem login.

---

## O que o sistema faz

**Dashboard** — vendas aprovadas, valores em aberto, lucro estimado, ticket médio,
situação dos orçamentos e os últimos pedidos.

**Nova Precificação** — escolhe Resina ou FDM e preenche:

| Campo | Observação |
|---|---|
| Quantidade de peças | |
| Material usado | gramas no FDM, mililitros na resina — por peça ou total |
| Custo do material | por kg (FDM) ou por litro (resina) — vem do cadastro |
| Impressora e tempo | por peça ou total |
| Custo por hora da impressora | vem do cadastro |
| Consumo de energia | watts da máquina × preço do kWh |
| Mão de obra | horas de trabalho × valor da hora |
| Custos adicionais | pintura, embalagem, frete, álcool, lixa… |
| Perdas / refugo | % para cobrir impressões que falham |
| Margem de lucro e impostos | % |

O resultado aparece na hora: custo total, custo por unidade, preço de venda
(total e unitário), lucro estimado, margem líquida e a divisão de cada custo.

**Orçamentos** — criados direto da precificação, com cliente, itens, quantidade,
valor unitário e total, desconto, prazo, observações e status
(**Rascunho → Enviado → Aprovado / Recusado**). Dá para editar e duplicar.

**Exportação** — imprimir (só o documento, sem menus), salvar em PDF, baixar o
orçamento como arquivo e compartilhar por WhatsApp, e-mail ou texto copiado.

**Materiais e Impressoras** — cadastre uma vez e o sistema reaproveita em todos os
cálculos. Não sabe o custo por hora da máquina? Informe o valor dela e a vida útil
em horas que o sistema calcula.

**Configurações** — dados da loja que aparecem no orçamento, **sua logo** (envie um
PNG ou JPG), condições de pagamento e os valores padrão (kWh, valor da hora, margem,
impostos, perdas, prazo e validade).

---

## Como o preço é calculado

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

A divisão por `(1 − impostos%)` é de propósito: assim, **depois** de pagar imposto,
maquininha e comissão sobre o valor vendido, ainda sobra exatamente o custo mais a
sua margem. Na conta comum (`custo × (1 + margem)`), o imposto sai do seu bolso.

A mesma conta existe nos dois lados — na tela e no servidor (`POST /api/calcular`) —
e os dois dão o mesmo resultado.

---

## API (para quem quiser integrar)

Base: `http://localhost:8000/api`. Tudo em JSON.

| Método e rota | O que faz |
|---|---|
| `GET /saude` | verifica se o servidor está no ar |
| `GET /dados` | tudo de uma vez (configuração, cadastros e orçamentos) |
| `GET /resumo` | números do dashboard |
| `GET · PUT /config` | dados da loja e valores padrão |
| `GET · POST /materiais` · `GET · PUT · DELETE /materiais/{id}` | filamentos e resinas |
| `GET · POST /impressoras` · `GET · PUT · DELETE /impressoras/{id}` | máquinas |
| `GET · POST /orcamentos` · `GET · PUT · DELETE /orcamentos/{id}` | orçamentos com seus itens |
| `POST /orcamentos/{id}/duplicar` | cópia como novo rascunho |
| `POST /calcular` | motor de precificação |
| `GET /backup` · `POST /restaurar` | exportar e importar tudo |
| `POST /recomecar` | apaga tudo e recarrega os dados de exemplo |

O número do orçamento é gerado pelo servidor, então dois computadores nunca criam
o mesmo número.

## Onde ficam os dados

**Modo loja:** no arquivo `garagem3d.db` (SQLite), dentro da pasta do sistema.
Para fazer backup, basta copiar esse arquivo — ou usar **Configurações → Baixar
cópia de segurança**. Antes de uma restauração, o sistema guarda o banco anterior
como `garagem3d.db.antes-da-restauracao`.

**Modo simples:** no navegador daquele computador. Limpar os dados de navegação
apaga tudo, então a cópia de segurança é a sua proteção.

## Arquivos da pasta

```
garagem-3d/
├── GaragemG3D.html          interface (funciona sozinha ou com o servidor)
├── servidor.py              backend: API + banco SQLite + entrega a interface
├── Iniciar-Windows.bat      liga o servidor no Windows
├── Iniciar-Mac-Linux.command liga o servidor no Mac/Linux
└── garagem3d.db             banco da loja (criado no primeiro uso)
```

## Perguntas rápidas

**Preciso de internet?** Não. Só o botão do WhatsApp usa internet.

**A porta 8000 está ocupada.** O servidor procura a próxima livre sozinho e mostra
o endereço certo na tela. Para escolher, use `PORTA=8080 python servidor.py`.

**Como recomeço do zero?** Configurações → *Apagar tudo e recomeçar*.

**Como coloco a logo da G3D?** Configurações → *Enviar minha logo*.
