# Tela 10 - Orientação de recurso

> RF13 · RN10, RN12 · `design-system.md` §6.1, §6.2, §6.6, §6.14, §10.2
> Rota proposta: `/pedidos/{id}/recurso` (a confirmar em T-027). Aberta pelo detalhe do pedido negado (tela 9).

## 1. Objetivo

Dizer **o que fazer depois da negativa**, com prazo visível, passo a passo e encaminhamento à Defensoria Pública ou ao Ministério Público (MP). Sem prometer resultado e sem prestar assessoria jurídica.

## 2. Hierarquia

1. "Voltar ao pedido"
2. `h1` "O que fazer depois da negativa" + criança e benefício
3. Selo "Negado (indeferido)", data e motivo
4. Versão da regra usada
5. **Prazo** (faltam dias ou terminou)
6. Passo a passo do recurso
7. Onde entregar
8. Encaminhamento à Defensoria ou ao MP
9. Limite: sem promessa e sem assessoria
10. Ação "Baixar o pedido em PDF"

## 3. Estrutura em 360 px - dentro do prazo

```text
+--------------------------------------+
| <- Voltar ao pedido                  |
+--------------------------------------+
|                                      |
|  O que fazer depois da negativa      |
|  M.S. · BPC (Benefício de Prestação  |
|  Continuada)                         |
|                                      |
|  (x) Negado (indeferido)             |
|  Decisão em 24/12/2026.              |
|  Motivo: {{motivo do órgão}}.        |
|                                      |
|  (i) Informação orientativa.         |
|  Regra usada: versão de 01/12/2026.  |
|                                      |
|  (!) Faltam 9 dias                   |
|  até 02/01/2027                      |
|                                      |
|  Passo a passo                       |
|  1. Leia o motivo da negativa.       |
|  2. Separe os documentos que o       |
|     órgão pediu.                     |
|  3. Escreva um pedido de revisão     |
|     (recurso). Diga o que faltou.    |
|  4. Entregue no órgão que negou o    |
|     pedido e guarde o comprovante.   |
|                                      |
|  Onde entregar                       |
|  No órgão indicado no seu checklist. |
|  Se não souber onde é, procure a     |
|  Defensoria Pública.                 |
|                                      |
|  Se o prazo terminar ou você tiver   |
|  dúvida                              |
|  Procure a Defensoria Pública ou o   |
|  Ministério Público (MP). Leve o     |
|  pedido negado e os documentos.      |
|                                      |
|  Você pode pedir a revisão. O órgão  |
|  decide de novo.                     |
|  Não podemos garantir que a decisão  |
|  vai mudar.                          |
|                                      |
|  +--------------------------------+  |
|  |    Leve o PDF e os documentos. |  |
|  |    Guarde o comprovante.       |  |  <- realce de contexto
|  +--------------------------------+  |
|                                      |
|  +--------------------------------+  |
|  |    Baixar o pedido em PDF      |  |  <- acento
|  +--------------------------------+  |
|  [Voltar ao pedido]                  |
|  [Ver o checklist]                   |
|                                      |
|  Este roteiro não é assessoria       |
|  jurídica.                           |
|  Dúvida sobre saúde? Procure a UBS   |
|  (Unidade Básica de Saúde).          |
+--------------------------------------+
```

- O prazo é calculado no servidor a partir da versão vigente (RN10) e vem do registro do indeferimento (RF12). **Nenhum número de dias fica fixo na tela ou no código.**
- "Faltam 9 dias" é exemplo. O texto usa plural correto: "Falta 1 dia".
- O motivo é o texto do órgão. Sem motivo registrado: "O órgão não informou o motivo."
- "O órgão indicado no seu checklist" usa o campo `orgao` do benefício (RN19). Não invente endereço nem unidade local.
- O bloco `accent-soft` resume o que levar. Não é aviso orientativo e não usa texto `accent`.
- O acento está em "Baixar o pedido em PDF", a ação que resolve a próxima necessidade. Se o PDF ainda não existir, o acento passa para "Ver o checklist" e o texto diz "O PDF ainda não foi gerado."

## 4. Estrutura - prazo terminado

```text
|  (x) O prazo terminou                |
|  em 02/01/2027                       |
|                                      |
|  Ainda dá para procurar ajuda.       |
|                                      |
|  O que fazer agora                   |
|  1. Reúna o pedido negado, o PDF e   |
|     os documentos.                   |
|  2. Procure a Defensoria Pública ou  |
|     o Ministério Público (MP).       |
|  3. Explique o que aconteceu e mostre |
|     os papéis.                       |
|                                      |
|  O órgão pode rever a decisão. Não   |
|  podemos garantir que vai rever.     |
|                                      |
|  +--------------------------------+  |
|  |    Baixar o pedido em PDF      |  |  <- acento
|  +--------------------------------+  |
```

- Depois do vencimento, o roteiro de recurso **sai da tela**; não fica desabilitado. O caminho passa a ser Defensoria/MP (RN10).
- Nada de "corra" ou "última chance": o texto é sóbrio e ainda oferece saída.
- A data do vencimento vem do registro, não do relógio.

## 5. Estrutura - prazo não calculável

```text
|  (!) Não temos o prazo desta regra.  |
|  Procure o órgão que negou o pedido  |
|  ou a Defensoria Pública.            |
```

- Se a versão não trouxer prazo de recurso, **não invente** uma data. Mostra o encaminhamento e mantém o PDF disponível.
- Esse estado também cobre versão antiga sem o parâmetro: o texto não diz que o prazo "expirou".

## 6. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Entrada | Calcula o prazo no servidor e mostra dias restantes. Não usa contagem regressiva em tempo real; o valor é recalculado ao abrir ou recarregar. |
| A2 | Vence durante a sessão | Ao recarregar, a tela muda para a seção 4. Não há alerta sonoro nem pop-up. |
| A3 | Prazo ausente | Seção 5. O encaminhamento à Defensoria/MP continua. |
| A4 | PDF indisponível | O acento vai para "Ver o checklist"; o texto explica que o PDF ainda não foi gerado. Nunca simule um PDF. |
| A5 | "Ver o checklist" | Volta ao checklist sem perder o estado; o foco vai para o título. |
| A6 | Motivo | Texto do órgão, sem interpretação. Não classifique o motivo como "erro do órgão" nem como "falta sua". |
| A7 | Sem promessa | Nenhum texto afirma que o recurso será aceito, que é "fácil" ou que "resolve rápido". |
| A8 | Sem endereço local | Não afirma que existe Defensoria, MP, UBS ou terapia no município (RN19). Diz o nome do órgão, não o endereço. |
| A9 | Sessão expirada | Volta ao login; depois, retorna a esta tela. |

## 7. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Pedido não negado: "Este pedido não está negado." + "Voltar ao pedido" (acento). Sem passo a passo. |
| **Carregando** | "Carregando o prazo..." + skeleton do bloco; título, status e motivo permanecem. |
| **Erro** | "Não conseguimos carregar o prazo. Tente de novo." + "Tentar de novo" (acento); sem data inventada. |
| **Dentro do prazo** | Passo a passo + Defensoria/MP + PDF. |
| **Vencido** | O que fazer agora + Defensoria/MP + PDF. |
| **Sem prazo** | Aviso de prazo indisponível + Defensoria/MP + PDF. |

## 8. Acessibilidade

- O prazo é `<time datetime="2027-01-02">`; o leitor lê "2 de janeiro de 2027".
- O passo a passo é `<ol>`; a seção de prazo tem `h2` e ícone + palavra.
- O status "Negado (indeferido)" não depende de cor; o motivo é texto no fluxo.
- "Baixar o pedido em PDF" mantém a largura no estado de carregamento e anuncia "Preparando seu documento.".
- Links repetidos ("Ver o checklist") têm nome acessível que diz o destino.
- Alvos de toque de 44 px; ação de 52 px; links isolados com 44 px.

## 9. Microtextos

| Elemento | Texto |
|---|---|
| `h1` | O que fazer depois da negativa |
| Voltar | Voltar ao pedido |
| Status | Negado (indeferido) |
| Decisão | Decisão em 24/12/2026. |
| Motivo | Motivo: {{motivo do órgão}}. |
| Aviso | Informação orientativa. |
| Versão | Regra usada: versão de 01/12/2026. |
| Prazo | Faltam 9 dias · até 02/01/2027. |
| Prazo vencido | O prazo terminou em 02/01/2027. |
| Sem prazo | Não temos o prazo desta regra. Procure o órgão que negou o pedido ou a Defensoria Pública. |
| Passo 1 | Leia o motivo da negativa. |
| Passo 2 | Separe os documentos que o órgão pediu. |
| Passo 3 | Escreva um pedido de revisão (recurso). Diga o que faltou. |
| Passo 4 | Entregue no órgão que negou o pedido e guarde o comprovante. |
| Onde | No órgão indicado no seu checklist. Se não souber onde é, procure a Defensoria Pública. |
| Depois do prazo | Ainda dá para procurar ajuda. |
| Limite | Você pode pedir a revisão. O órgão decide de novo. Não podemos garantir que a decisão vai mudar. |
| Primário | Baixar o pedido em PDF |
| Secundário | Voltar ao pedido |
| Link | Ver o checklist |
| Rodapé | Este roteiro não é assessoria jurídica. |
| Saúde | Dúvida sobre saúde? Procure a UBS (Unidade Básica de Saúde). |
| Erro | Não conseguimos carregar o prazo. Tente de novo. |

## 10. Fora de escopo

Peticionamento, geração do texto do recurso, cálculo do prazo nesta tela (vem de RF12), contato direto com o órgão, endereços e horários, andamento processual, promessa de resultado, compartilhamento e assessoria jurídica. O produto orienta e encaminha; quem decide é o órgão.

Atende: **RF13**. Regras: RN10 (prazo e encaminhamento), RN12 (sem promessa, sem diagnóstico e sem assessoria).