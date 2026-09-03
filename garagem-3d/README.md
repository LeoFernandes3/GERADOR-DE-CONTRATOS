# Garagem 3D (G3D) — Gestão da loja

Sistema da **Garagem 3D** para tocar o negócio de ponta a ponta: calcular o preço das
impressões (resina e FDM), enviar orçamentos, registrar os pedidos, controlar o estoque
de material, acompanhar os clientes e cuidar do fluxo de caixa.

O caminho é sempre o mesmo: **precifica → orça → vira pedido → recebe → entra no caixa**.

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

**Dashboard** — quanto vendeu, quanto falta receber, caixa do mês, pedidos em produção,
clientes, orçamentos e um aviso quando algum material está acabando.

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

**Pedidos** — o registro do que foi realmente vendido, separado do orçamento (que é só
a proposta). Cada pedido guarda o cliente, as peças, quantidade, valor unitário e total,
**qual material foi usado e quanto se gastou dele**, prazo de entrega, desconto e
observações. A situação acompanha a produção:

| Situação | O que acontece |
|---|---|
| A fazer | ainda não desconta material |
| Imprimindo | **dá baixa no estoque** do material de cada peça |
| Pronto · Entregue | segue descontado |
| Cancelado | **devolve tudo ao estoque** |

Editar as quantidades recalcula a baixa — nunca desconta duas vezes. Cada pedido mostra
o total, quanto já foi pago, quanto falta e o lucro (preço menos custo de produção).

**Recebimentos** — o cliente pode pagar em partes (sinal e saldo). Cada valor recebido é
registrado com data e forma de pagamento, entra no caixa automaticamente e abate o que
falta. Os botões *Metade* e *Tudo* preenchem o valor sozinhos.

**Clientes** — cadastro com telefone, e-mail, CPF/CNPJ, endereço e observações. A ficha de
cada cliente mostra o histórico completo: todos os pedidos, todos os orçamentos, quanto já
comprou, quanto já pagou, quanto ainda deve e a data da última compra — com botão para
chamar no WhatsApp. O nome digitado num orçamento vira ficha de cliente automaticamente.

**Caixa** — entradas e saídas mês a mês, com saldo do mês, saldo acumulado, total a receber
e um gráfico de para onde foi o dinheiro, por categoria (material, energia, manutenção,
aluguel, marketing, impostos…). Navegue entre os meses com as setas.

- **Lançamento avulso:** qualquer entrada ou saída, na hora que acontecer.
- **Contas fixas:** aluguel, internet, assinaturas. Você cadastra uma vez com o valor e o
  dia do vencimento, e o sistema lança sozinho todo mês — sem repetir, mesmo que você abra
  o sistema várias vezes por dia. Os meses atrasados entram de uma vez.
- **Compra de material:** registra num passo só — o valor **sai do caixa** e a quantidade
  **entra no estoque**. Opcionalmente já atualiza o preço do material para as próximas
  precificações.

**Estoque** — cada filamento e resina tem saldo em kg ou litro, calculado a partir das
compras, das baixas de produção e dos ajustes manuais. Defina um mínimo por material e o
sistema avisa no painel e no caixa quando estiver na hora de repor. O botão *Ajustar*
serve para bater o saldo com a contagem real da prateleira.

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
| `GET · POST /clientes` · `GET · PUT · DELETE /clientes/{id}` | cadastro de clientes |
| `GET /clientes/{id}/historico` | pedidos, orçamentos e saldo devedor do cliente |
| `GET · POST /pedidos` · `GET · PUT · DELETE /pedidos/{id}` | pedidos com itens, material gasto e pagamentos |
| `POST /pedidos/{id}/pagamentos` | registra um recebimento e lança no caixa |
| `GET · POST /lancamentos` · `PUT · DELETE /lancamentos/{id}` | entradas e saídas do caixa |
| `GET · POST /despesasfixas` · `PUT · DELETE /despesasfixas/{id}` | contas fixas mensais |
| `GET /caixa?mes=AAAA-MM` | saldo, categorias e lançamentos do mês |
| `GET /estoque` · `GET /movimentos` | saldo por material e histórico de movimentação |
| `POST /estoque/ajuste` | corrige o saldo pela contagem real |
| `POST /compras` | compra de material: sai do caixa e entra no estoque |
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
