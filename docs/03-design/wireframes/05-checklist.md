# Tela 5 - Checklist do pedido

> RF09 · RN04, RN05, RN19 · `design-system.md` §6.5, §6.6, §6.7, §6.8, §6.9
> Rota proposta: `/pedidos/{id}/checklist` (a confirmar em T-027).

## 1. Objetivo

Mostrar **o que falta**, **onde obter** e **por que ainda não dá para gerar o PDF**, nessa ordem. A pessoa não precisa entender o que é "elegibilidade"; precisa saber o próximo documento.

## 2. Hierarquia

1. "Voltar"
2. `h1` "Checklist do pedido" + criança/benefício
3. Aviso orientativo curto
4. Progresso "4 de 6 documentos obrigatórios"
5. **O que falta** (prioridade)
6. O que já está pronto
7. Opcionais
8. Ação: enviar o que falta ou gerar o PDF
9. Aviso completo

## 3. Estrutura em 360 px - bloqueado (4 de 6)

```text
+--------------------------------------+
| <- Voltar                            |
+--------------------------------------+
|                                      |
|  Checklist do pedido                 |
|  M.S. · BPC (Benefício de Prestação  |
|  Continuada)                         |
|                                      |
|  (i) Informação orientativa.         |
|  Regra vigente em 01/12/2026.        |
|                                      |
|  4 de 6 documentos obrigatórios      |
|  [==============--------]            |
|                                      |
|  Falta 2 documentos                  |
|                                      |
|  +--------------------------------+  |
|  | (!) Laudo médico               |  |
|  | Venceu em 10/11/2026.          |  |
|  | Obter na UBS (Unidade Básica   |  |
|  | de Saúde).                     |  |
|  | [Enviar]                       |  |
|  +--------------------------------+  |
|                                      |
|  +--------------------------------+  |
|  | (!) Comprovante de renda       |  |
|  | Ainda não enviado.             |  |
|  | Obter no CRAS (Centro de       |  |
|  | Referência de Assistência      |  |
|  | Social).                       |  |
|  | [Enviar]                       |  |
|  +--------------------------------+  |
|                                      |
|  Prontos (4)                         |
|  (v) RG do responsável       Ver     |
|  (v) Comprovante do CadÚnico         |
|      (Cadastro Único)                |
|  (v) Laudo anterior          Ver     |
|  (v) Comprovante de endereço Ver     |
|                                      |
|  Opcionais (1)                       |
|  Relatório escolar                   |
|                                      |
|  [Gerar PDF]  desabilitado           |
|  Falta 2 documentos obrigatórios.    |
|                                      |
|  +--------------------------------+  |
|  |   Enviar documento que falta   |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  O checklist não garante aprovação.  |
|  Quem decide é o órgão.              |
+--------------------------------------+
```

- **Ordem:** falta primeiro, depois pronto, depois opcional. Dentro de "falta", o vencido antes do nunca enviado (o vencido é uma perda).
- O nome do documento é forte (18/600); o motivo e o órgão ficam em 14,4/`ink-2`; o link "Enviar" é `brand`, 44 px.
- "Obter na UBS" e "Obter no CRAS" são **exemplos** do valor do campo `orgao` do benefício (RN19); o valor real vem do cadastro do benefício, não do desenho. O texto não afirma que a UBS emite laudo nem que existe vaga, terapia ou serviço naquele território.
- A sigla é expandida na primeira aparição na tela: "UBS (Unidade Básica de Saúde)", "CRAS (Centro de Referência de Assistência Social)", "CadÚnico (Cadastro Único)". Se o backend já entregar o nome expandido, não repita.
- "Ver" nas linhas prontas só existe se houver destino real (visualizar/baixar o arquivo, conforme T-027). Enquanto não houver, a linha fica sem ação e sem link morto.
- **"Gerar PDF" desabilitado não é um botão inerte:** use `aria-disabled="true"` com `aria-describedby` apontando para "Falta 2 documentos obrigatórios."; o motivo fica visível ao lado, não só em tooltip.
- O acento está em "Enviar documento que falta", a próxima ação útil. O botão de PDF bloqueado é neutro.

## 4. Estrutura - completo (6 de 6)

```text
|  6 de 6 documentos obrigatórios      |
|  [==============================]    |
|                                      |
|  Tudo pronto                         |
|  (v) Laudo médico                    |
|  (v) Comprovante de renda            |
|  ...                                 |
|                                      |
|  +--------------------------------+  |
|  |    Gerar PDF e declaração      |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  (i) O PDF sai pronto para assinar.  |
|  Ele não vai pronto para protocolar. |
```

- Quando completo, o acento passa para "Gerar PDF e declaração". Não há segundo botão colorido.
- O aviso de que o PDF é para assinar (D10) fica já no checklist, antes da geração, para não parecer falha depois.

## 5. Estrutura - falta 1 dado (município)

```text
|  Falta 1 dado                        |
|  +--------------------------------+  |
|  | (!) Município da família       |  |
|  | Sem o município, não dá para   |  |
|  | orientar o encaminhamento.     |  |
|  | [Completar cadastro]           |  |
|  +--------------------------------+  |
```

- RN19: município ausente é pendência bloqueante, com motivo e orientação. Não esconda dentro da lista de documentos: é dado, não papel.
- O link "Completar cadastro" aponta para RF05 (fora desta rodada); enquanto a tela não existir, o campo é editável no wizard e o link aponta para a etapa correspondente.

## 6. Estrutura - vazio, carregando e erro

```text
|  Este pedido ainda não tem checklist.|
|  Responda as perguntas do pedido     |
|  para montar a lista.                |
|                                      |
|  +--------------------------------+  |
|  |       Continuar pedido         |  |  <- acento
|  +--------------------------------+  |
```

```text
|  Montando seu checklist...           |
|  [====]  [==================]        |  <- skeleton
|  [========]  [==========]            |
```

```text
|  (x) Não conseguimos montar o        |
|      checklist.                      |
|      Tente de novo em instantes.     |
|                                      |
|  +--------------------------------+  |
|  |        Tentar de novo          |  |  <- acento
|  +--------------------------------+  |
```

- No carregamento, não invente uma barra de progresso: o total ainda não é conhecido. Skeleton + texto; `aria-busy="true"`.
- No erro, o título e o contexto permanecem; a lista some; um único acento no "Tentar de novo".

## 7. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Toque em "Enviar" | Abre o upload com o tipo de documento já selecionado e retorno para este checklist; ao voltar, o foco vai para a linha do documento enviado. |
| A2 | "Enviar documento que falta" | Abre o upload para o primeiro item pendente, não apenas rola a página. Se houver mais de um, o retorno traz a lista atualizada. |
| A3 | Documento vence durante a sessão | A linha muda para `warning`, "Venceu em ..."; o progresso e o botão de PDF recalculam ao recarregar (RN15). |
| A4 | 100% dos obrigatórios | O botão de PDF habilita e recebe o acento; o texto "Tudo pronto" aparece com check. |
| A5 | Voltar do upload | Recarrega o checklist (HTMX) e anuncia "Checklist atualizado"; não usa cache antigo. |
| A6 | Documento opcional | Aparece depois dos obrigatórios; não entra na conta "4 de 6" e não é pré-requisito de emissão, salvo regra versionada em contrário. |
| A7 | Sem município | Bloqueia a emissão mesmo com 6 de 6; o motivo fica acima da ação. |
| A8 | Erro de rede ao enviar | O upload trata; o checklist não perde o estado. |

## 8. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Sem checklist: explica que as respostas do pedido montam a lista e leva de volta ao wizard. |
| **Carregando** | Skeleton de linhas + "Montando seu checklist..."; sem barra falsa. |
| **Erro** | Alerta + "Tentar de novo"; sem lista parcial inventada. |
| **Bloqueado** | 0-5 de 6: falta primeiro, PDF desabilitado com motivo, acento em enviar. |
| **Completo** | 6 de 6: "Tudo pronto", PDF com acento. |

## 9. Acessibilidade

- Barra de progresso com `role="progressbar"`, `aria-valuemin="0"`, `aria-valuemax="6"`, `aria-valuenow="4"`, `aria-valuetext="4 de 6 documentos obrigatórios"`.
- Cada linha é um item de lista; o status tem ícone + texto; não dependa de cor.
- Links "Enviar" repetidos recebem nome acessível único: "Enviar Laudo médico", "Enviar Comprovante de renda" (`aria-label` ou texto visualmente oculto).
- O botão de PDF bloqueado continua focável com `aria-disabled="true"` e motivo em `aria-describedby`; não use `disabled` puro.
- O aviso orientativo é texto, não `title`; leitor de tela lê a versão da regra.
- Ao voltar do upload, o foco vai para a linha alterada e um `aria-live="polite"` anuncia "Checklist atualizado".
- A 200% de zoom, as linhas crescem; nada de truncar nome de documento.

## 10. Responsivo

- **>= 600 px:** a lista ocupa 720 px; "Prontos" pode mostrar a validade à direita; a ação principal fica no fim, alinhada à direita com largura de conteúdo (mínimo 240 px).
- **>= 960 px:** app centrado em 720 px; sem duas colunas de checklist.
- O botão de ação não é fixo nesta tela (lista pode ser longa e o teclado não está aberto); se virar fixo no futuro, precisa de `scroll-padding-bottom` e de um teste com leitor de tela.

## 11. Copy

`copy.md` §6.5. Textos-chave: "Checklist do pedido", "4 de 6 documentos obrigatórios", "Falta 2 documentos", "Ainda não enviado.", "Venceu em 10/11/2026.", "Obter na UBS...", "Prontos (4)", "Opcionais (1)", "Gerar PDF e declaração", "Falta 2 documentos obrigatórios.", "Enviar documento que falta", "O checklist não garante aprovação.".

## 12. Fora de escopo

Substituir/remover documento já enviado (RF07, fora das 6 telas), pré-visualizar PDF, orientação de recurso (RF13), detalhe do pedido (RF18), disponibilidade local de terapia (RN19 proíbe afirmar sem tabela de serviços) e qualquer cálculo de elegibilidade exibido aqui sem o motivo por critério.
