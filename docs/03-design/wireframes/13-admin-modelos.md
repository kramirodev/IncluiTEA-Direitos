# Tela 13 - Admin de modelos e textos

> RF17 · RN06, RN12, RN17, RN18 · `design-system.md` §6.1, §6.2, §6.6, §6.9
> Rota proposta: `/admin/modelos` (a confirmar em T-027). Exclusiva do perfil administrador. **Sem PII de famílias.**

## 1. Objetivo

Versionar os modelos de PDF e os textos orientativos com **data de vigência**. A publicação vale para novas emissões e preserva os PDFs já gerados. O aviso orientativo não pode ser removido.

## 2. Hierarquia

1. Header "IncluiTEA" + "Sair"; linha de contexto "Administração"
2. `h1` "Modelos e textos"
3. Apoio + aviso de que não há dados de famílias
4. Lista de modelos (tipo, versão, vigência)
5. Ação "Criar modelo"
6. Detalhe: prévia, variáveis, blocos fixos, histórico
7. Ação "Publicar nova versão"

## 3. Estrutura em 360 px - lista

```text
+--------------------------------------+
| IncluiTEA                    Sair    |
+--------------------------------------+
|  Administração                       |
|                                      |
|  Modelos e textos                    |
|  Cada versão vale a partir de uma    |
|  data. Os PDFs já gerados não mudam. |
|                                      |
|  (i) Área administrativa. Aqui não   |
|  aparecem dados de famílias.         |
|                                      |
|  Declaração do pedido                |
|  PDF · Versão 4 desde 01/12/2026.    |
|                              Abrir -> |
|  ----------------------------------  |
|  Relação de documentos               |
|  PDF · Versão 2 desde 10/11/2026.    |
|                              Abrir -> |
|  ----------------------------------  |
|  Orientação de protocolo             |
|  Texto · Versão 1 desde 01/12/2026.  |
|                              Abrir -> |
|                                      |
|  +--------------------------------+  |
|  |          Criar modelo          |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- A lista agrupa por tipo de modelo: PDF (declaração, relação de documentos) e texto (orientação).
- Cada linha mostra a versão vigente e a data de início. Versões antigas ficam no histórico do detalhe.
- "Abrir ->" é o único link da linha; a seta é decorativa (`aria-hidden`).
- O aviso de que não há dados de famílias fica no topo de todas as telas administrativas (RN17).

## 4. Estrutura - detalhe (versão publicada, somente leitura)

```text
+--------------------------------------+
| <- Voltar                   Sair     |
+--------------------------------------+
|  Administração                       |
|                                      |
|  Declaração do pedido                |
|  PDF · Versão 4                      |
|  Vale desde 01/12/2026.              |
|                                      |
|  Prévia                              |
|  Eu, ________________, responsável   |
|  por {{iniciais_crianca}}, declaro   |
|  que os dados deste pedido são       |
|  verdadeiros.                        |
|  ...                                 |
|  (i) Informação orientativa.         |
|  Regra usada: {{versao_regra}}.      |
|                                      |
|  A prévia usa variáveis e campos em  |
|  branco. Nenhum dado de família é    |
|  carregado.                          |
|                                      |
|  Variáveis disponíveis               |
|  {{iniciais_crianca}} {{municipio}}  |
|  {{beneficio}} {{orgao}}             |
|  {{versao_regra}}                    |
|                                      |
|  Blocos fixos                        |
|  - Aviso orientativo: não remova.    |
|  - Versão da regra: entra no rodapé. |
|                                      |
|  Histórico                           |
|  Versão 4 · vigente       [Abrir]    |
|  Versão 3 · encerrada     [Abrir]    |
|                                      |
|  +--------------------------------+  |
|  |      Publicar nova versão      |  |  <- acento
|  +--------------------------------+  |
+--------------------------------------+
```

- Versão publicada é **imutável**. Não há edição por cima; a mudança cria outra versão.
- A prévia usa **placeholders**, nunca uma família real. O nome completo e o CPF ficam em branco para preencher à mão no PDF impresso (D10).
- O aviso orientativo é bloco fixo, fora do texto editável, e não pode ser removido (RN12).
- A versão da regra no rodapé é gerada pelo servidor (RN06), não digitada pelo administrador.
- "Abrir" em versão antiga abre somente leitura, com a data de encerramento.
- A tela não mostra iniciais, nome, CPF, CID, documento ou pedido de nenhuma família (RN17).

## 5. Estrutura - publicar nova versão

```text
|  Nova versão do modelo               |
|  A versão 4 vale até a véspera.      |
|                                      |
|  Vale a partir de                    |
|  +--------------------------------+  |
|  | 01/01/2027                     |  |
|  +--------------------------------+  |
|                                      |
|  Texto do modelo                     |
|  +--------------------------------+  |
|  | Eu, ________________,          |  |
|  | responsável por                |  |
|  | {{iniciais_crianca}}, ...      |  |
|  |                                |  |
|  +--------------------------------+  |
|                                      |
|  Variáveis disponíveis               |
|  {{iniciais_crianca}} {{municipio}}  |
|  {{beneficio}} {{orgao}}             |
|  {{versao_regra}}                    |
|                                      |
|  Motivo da mudança                   |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|                                      |
|  +--------------------------------+  |
|  |        Publicar versão         |  |  <- acento
|  +--------------------------------+  |
|  [Cancelar]                          |
```

- A data de início precisa ser **depois** do início da versão atual. Duas versões não podem valer no mesmo dia.
- O texto não pode ficar vazio. Variável fora da lista bloqueia a publicação: "A variável {{variavel_desconhecida}} não existe. Use uma da lista."
- Não escreva nome completo, CPF ou CID no modelo. Use `{{iniciais_crianca}}` e deixe nome/CPF em branco para preencher à mão (RN18, D10).
- O aviso orientativo e a versão da regra entram automaticamente; não fazem parte do texto editável.
- Ao publicar, a versão anterior é encerrada na véspera e a nova vale na data. **PDFs já gerados não mudam** (RF17).
- Conflito: se outro administrador publicou enquanto esta tela estava aberta, "A versão mudou. Recarregue antes de publicar." Nada é sobrescrito.
- "Motivo da mudança" é auditoria, não aparece para a família.

## 6. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Ordem da lista | Modelos de PDF primeiro, depois textos; dentro do grupo, ordem alfabética. |
| A2 | Abrir | Mostra a versão vigente e o histórico em modo somente leitura. Não edita versão publicada. |
| A3 | Publicar | Cria uma versão nova; encerra a anterior na véspera; não altera PDFs já emitidos (RF17). |
| A4 | Data | Precisa ser posterior ao início da versão atual; sem sobreposição. |
| A5 | Variáveis | Lista fechada. Variável desconhecida bloqueia a publicação; o texto não é salvo pela metade. |
| A6 | Aviso | O bloco orientativo é fixo e não pode ser removido nem reescrito (RN12). |
| A7 | Prévia | Usa apenas placeholders e campos em branco; nunca carrega dado de família (RN17). |
| A8 | PDFs anteriores | Guardam modelo, versão e hash; não são regerados com o modelo novo. |
| A9 | Concorrência | Publicação concorrente é recusada com "A versão mudou. Recarregue antes de publicar." |
| A10 | Auditoria | Toda criação e publicação é registrada sem PII. |

## 7. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Lista sem modelos: "Nenhum modelo cadastrado." + "Crie o primeiro modelo e o texto dele." + "Criar modelo" (acento). |
| **Sem versão** | Tipo ainda sem versão: "Este modelo ainda não tem versão publicada." + "Publicar primeira versão" (acento). |
| **Carregando** | Skeleton da lista/editor + "Carregando os modelos."; `aria-busy="true"`. |
| **Erro** | "Não conseguimos carregar os modelos." + "Tentar de novo" (acento). |
| **Erro de publicação** | Alerta com o motivo (data, texto vazio, variável, conflito); nada é alterado; o texto digitado permanece. |
| **Publicado** | "Versão publicada. Ela vale a partir de 01/01/2027." em `aria-live="polite"`; histórico atualizado. |

## 8. Acessibilidade

- Lista em `<ul>`; cada item tem tipo, versão, vigência e um único link "Abrir".
- Datas em `<time datetime>`; "Vale desde 01/12/2026" é lido por extenso.
- O texto do modelo é um `<textarea>` com rótulo visível, 18 px e altura que cresce; nunca `height` fixa.
- As variáveis são explicadas em texto ("iniciais da criança"), não só pelo código entre chaves.
- A prévia é uma região com `h2` "Prévia"; não é anunciada como conteúdo editável.
- Erros com `role="alert"`, `aria-invalid` e resumo com links; o foco vai ao resumo.
- Alvos de toque de 44 px; ação de 52 px; o editor não usa altura fixa.
- A 200% de zoom, o editor e a prévia crescem sem corte e sem rolagem horizontal.

## 9. Microtextos

| Elemento | Texto |
|---|---|
| Contexto | Administração |
| `h1` | Modelos e textos |
| Apoio | Cada versão vale a partir de uma data. Os PDFs já gerados não mudam. |
| Aviso | Área administrativa. Aqui não aparecem dados de famílias. |
| Tipo PDF | PDF |
| Tipo texto | Texto |
| Versão | Versão 4 desde 01/12/2026. |
| Link | Abrir |
| Primário lista | Criar modelo |
| Vazio | Nenhum modelo cadastrado. |
| Vazio 2 | Crie o primeiro modelo e o texto dele. |
| Sem versão | Este modelo ainda não tem versão publicada. |
| Ação sem versão | Publicar primeira versão |
| Seção | Prévia |
| Aviso da prévia | A prévia usa variáveis e campos em branco. Nenhum dado de família é carregado. |
| Seção | Variáveis disponíveis |
| Seção | Blocos fixos |
| Bloco 1 | Aviso orientativo: não remova. |
| Bloco 2 | Versão da regra: entra no rodapé. |
| Seção | Histórico |
| Primário detalhe | Publicar nova versão |
| Nova versão | Nova versão do modelo |
| Data | Vale a partir de |
| Ajuda da data | A versão 4 vale até a véspera. |
| Texto | Texto do modelo |
| Motivo | Motivo da mudança |
| Publicar | Publicar versão |
| Variável inválida | A variável {{variavel_desconhecida}} não existe. Use uma da lista. |
| Texto vazio | Escreva o texto do modelo. |
| Erro de data | Escolha uma data depois do início da versão atual. As versões não podem se sobrepor. |
| Erro de publicação | Não conseguimos publicar. Nada foi alterado. Tente de novo. |
| Conflito | A versão mudou. Recarregue antes de publicar. |
| Sucesso | Versão publicada. Ela vale a partir de 01/01/2027. |
| Carregando | Carregando os modelos. |
| Erro de carga | Não conseguimos carregar os modelos. Tente de novo. |

## 10. Fora de escopo

Editor de texto rico, upload de DOCX como modelo, tradução, assinatura digital, envio do PDF, exclusão de versão publicada, dados de famílias, versionamento do Termo de Consentimento (não é RF17) e pré-visualização com dado real.

Atende: **RF17**. Regras: RN06 (versão no PDF), RN12 (aviso orientativo obrigatório), RN17 (sem PII), RN18 (minimização).