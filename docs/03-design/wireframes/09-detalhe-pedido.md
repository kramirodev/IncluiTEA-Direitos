# Tela 9 - Detalhe do pedido

> RF18, RF11 · RN06, RN09, RN14 · `design-system.md` §6.5, §6.6, §6.8, §6.9, §10.2.1
> Rota proposta: `/pedidos/{id}` (a confirmar em T-027). Aberta pelo cartão do painel.

## 1. Objetivo

Contar **o que aconteceu, quando e com qual versão da regra**, em ordem. Mostrar o próximo passo e o que já existe (documentos e PDF). Sem gráfico, sem aba e sem editar.

## 2. Hierarquia

1. "Voltar ao painel"
2. `h1` "Seu pedido" + criança e benefício
3. Selo de status + versão da regra usada
4. Aviso orientativo curto
5. **Próximo passo** (o que fazer agora)
6. Linha do tempo
7. Documentos
8. PDF e declaração
9. Aviso completo

## 3. Estrutura em 360 px - pedido negado (exemplo)

```text
+--------------------------------------+
| <- Voltar ao painel                  |
+--------------------------------------+
|                                      |
|  Seu pedido                          |
|  M.S. · BPC (Benefício de Prestação  |
|  Continuada)                         |
|                                      |
|  (x) Negado (indeferido)             |
|  (i) Informação orientativa.         |
|  Regra usada: versão de 01/12/2026.  |
|                                      |
|  Próximo passo                       |
|  (!) O prazo de recurso está aberto. |
|  Faltam 9 dias · até 02/01/2027.     |
|  Leia o passo a passo antes de       |
|  entregar.                           |
|                                      |
|  +--------------------------------+  |
|  |        Ver o que fazer         |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  Linha do tempo                      |
|                                      |
|  (v) 01/12/2026 09h12                |
|  |   Pedido criado.                  |
|  |   Regra versão de 01/12/2026.     |
|  |                                   |
|  (v) 01/12/2026 09h20                |
|  |   Documentos enviados (2).        |
|  |                                   |
|  (!) 02/12/2026 10h05                |
|  |   Faltava o laudo médico.         |
|  |                                   |
|  (v) 02/12/2026 15h40                |
|  |   Laudo médico enviado.           |
|  |                                   |
|  (v) 03/12/2026 11h02                |
|  |   PDF gerado.                     |
|  |   Regra versão de 01/12/2026.     |
|  |                                   |
|  (x) 24/12/2026 16h30                |
|      Pedido negado.                  |
|      Motivo: {{motivo do órgão}}.    |
|      Prazo de recurso até 02/01/2027. |
|                                      |
|  Documentos (3)                      |
|  (v) Laudo médico                    |
|      Válido até 10/11/2027.     Ver  |
|  (v) Comprovante de renda            |
|      Válido.                    Ver  |
|  (!) Comprovante do CadÚnico         |
|      Vence em 31/12/2026.       Ver  |
|                                      |
|  PDF e declaração                    |
|  Gerado em 03/12/2026 às 11h02.      |
|  Regra usada: versão de 01/12/2026.  |
|  [Baixar PDF]                        |
|                                      |
|  As informações são orientativas.    |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- **A ordem é cronológica**, da criação para o evento mais recente. Quem lê entende a história; o próximo passo fica no topo.
- O selo usa o rótulo com o termo legal na primeira aparição: "Negado (indeferido)". Depois, "Negado".
- A versão da regra vem do snapshot do requerimento (RN06), não do relógio. Cada evento que aplicou regra repete a versão.
- O bloco de próximo passo usa `accent-soft` e uma única ação. Para outros status, a ação muda (tabela A1).
- `{{motivo do órgão}}` é texto livre do órgão. Se não houver motivo registrado, escreva "O órgão não informou o motivo." Não invente.
- "Ver" só existe quando há arquivo para abrir ou baixar; sem destino, a linha fica sem ação e sem link morto.
- O nome do arquivo do PDF não tem iniciais nem CPF.

## 4. Estrutura - pedido em preenchimento (vazio)

```text
|  Seu pedido                          |
|  M.S. · Terapias pelo Sistema Único  |
|  de Saúde (SUS)                      |
|                                      |
|  Em preenchimento                    |
|  Regra usada: versão de 01/12/2026.  |
|                                      |
|  Ainda não há outras ações neste     |
|  pedido.                             |
|  Responda as perguntas para montar   |
|  o checklist.                        |
|                                      |
|  +--------------------------------+  |
|  |       Continuar pedido         |  |  <- acento
|  +--------------------------------+  |
```

- "Em preenchimento" usa selo neutro, sem ícone.
- O vazio não inventa "0 eventos". Diz o que falta e leva ao wizard.
- A criação já aparece na linha do tempo; o texto "Ainda não há outras ações" é honesto.

## 5. Estrutura - carregando e erro

```text
|  Seu pedido                          |
|  [====]  [==================]        |  <- skeleton do cabeçalho
|  [==========]                        |
|                                      |
|  [====]  [==================]        |  <- skeleton da linha do tempo
|  [==================]                |
|  [========]                          |
```

```text
|  Seu pedido                          |
|                                      |
|  (x) Não conseguimos abrir este      |
|      pedido.                         |
|      Tente de novo em instantes.     |
|                                      |
|  +--------------------------------+  |
|  |        Tentar de novo          |  |  <- acento
|  +--------------------------------+  |
```

- No carregamento, `aria-busy="true"` e texto oculto "Carregando o pedido."; título e "Voltar" continuam.
- Para pedido inexistente ou de outra família, **o mesmo texto**: "Não encontramos este pedido. Volte ao painel." (RN09). Não diga se ele existe.
- No erro de leitura, "Tentar de novo" refaz a busca; não use dado em cache.

## 6. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Status define a ação | Em preenchimento ou falta documento: "Ver o que falta" (checklist). Em análise: nenhuma ação principal, só "Voltar ao painel". Pronto ou aprovado: "Baixar PDF". Negado: "Ver o que fazer" (tela 10). **Um único acento.** |
| A2 | Ordem dos eventos | Cronológica. Eventos com a mesma data e hora mantêm a ordem de gravação. A lista não reordena durante a sessão. |
| A3 | Documento | "Ver" abre o arquivo protegido pelo vínculo da família. Sem permissão, a mesma mensagem de pedido inexistente. |
| A4 | PDF | "Baixar PDF" entrega o arquivo gerado; não regenera. Se ainda não houver PDF, o bloco diz "Ainda não gerado." e a ação é "Ver o checklist". |
| A5 | Versão ausente | Pedido antigo sem versão registrada: "Versão da regra não registrada." Não preencha com a data de hoje. |
| A6 | Atualização | Sem polling e sem auto-refresh. Atualiza ao voltar para a tela ou ao tocar em "Tentar de novo". |
| A7 | Datas | Vêm do servidor com hora; o fuso é o do servidor. O `<time datetime>` leva a data completa. |
| A8 | Sessão expirada | Diálogo de sessão do design system; depois de entrar, volta a este pedido. |
| A9 | Recurso registrado | Se houver evento de recurso, ele entra na linha do tempo com data e versão; não cria novo status. |

## 7. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Pedido sem outras ações: explica e leva a "Continuar pedido". |
| **Carregando** | Skeleton do cabeçalho, da linha do tempo e dos documentos; `aria-busy`. |
| **Erro** | Alerta + "Tentar de novo"; título e "Voltar" permanecem. |
| **Não encontrado** | "Não encontramos este pedido. Volte ao painel." + "Voltar ao painel"; 403 e 404 iguais. |
| **Sucesso** | Linha do tempo, documentos e PDF com os dados do pedido. |

## 8. Acessibilidade

- Linha do tempo é `<ol>`; cada evento é `<li>` com `<time datetime>`, título e versão da regra em texto.
- Ícone de cada evento tem palavra ao lado; cor não é o único sinal.
- Cada seção tem `h2`; a página tem um único `h1`.
- Links "Ver" repetidos recebem nome acessível único: "Ver Laudo médico", "Ver Comprovante de renda".
- O status não é anunciado em `aria-live`; a página não deve falar sozinha ao abrir.
- Alvos de toque de 44 px; ação de 52 px; links isolados com 44 px.

## 9. Microtextos

| Elemento | Texto |
|---|---|
| `h1` | Seu pedido |
| Voltar | Voltar ao painel |
| Selo negado | Negado (indeferido) |
| Selo em análise | Em análise |
| Selo pronto | Pronto para entregar |
| Selo aprovado | Aprovado (deferido) |
| Selo em preenchimento | Em preenchimento |
| Aviso | Informação orientativa. |
| Versão | Regra usada: versão de 01/12/2026. |
| Próximo passo | Próximo passo |
| Prazo | Faltam 9 dias · até 02/01/2027. |
| Prazo vencido | O prazo terminou em 02/01/2027. |
| Ação negado | Ver o que fazer |
| Ação pendente | Ver o que falta |
| Ação pronto | Baixar PDF |
| Evento criado | Pedido criado. |
| Evento PDF | PDF gerado. |
| Evento negado | Pedido negado. |
| Motivo vazio | O órgão não informou o motivo. |
| Documentos vazios | Nenhum documento enviado ainda. |
| PDF vazio | Ainda não gerado. |
| Erro | Não conseguimos abrir este pedido. Tente de novo em instantes. |
| Não encontrado | Não encontramos este pedido. Volte ao painel. |

## 10. Fora de escopo

Registrar indeferimento (RF12), orientação de recurso (tela 10), editar o pedido, excluir evento, compartilhar, notificação, exportação, chat e visualização do PDF no navegador. A linha do tempo é somente leitura.

Atende: **RF18** (histórico e versão da regra) e **RF11** (abertura do detalhe). Regras: RN06, RN09, RN14.