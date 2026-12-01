# Tela 12 - Admin de benefícios e critérios

> RF16 · RN06, RN13, RN17 · `design-system.md` §6.1, §6.2, §6.5, §6.6, §6.9
> Rota proposta: `/admin/beneficios` (a confirmar em T-027). Exclusiva do perfil administrador. **Sem PII de famílias.**

## 1. Objetivo

Criar e versionar benefícios, critérios e parâmetros **sem alterar código**. Publicar uma versão nova não mexe nos pedidos que já existem, e o administrador nunca vê dados de famílias.

## 2. Hierarquia

1. Header "IncluiTEA" + "Sair"; linha de contexto "Administração"
2. `h1` "Benefícios e critérios"
3. Apoio + aviso de que não há dados de famílias
4. Lista de benefícios (ativo/inativo, versão vigente)
5. Ação "Criar benefício"
6. Detalhe: versão vigente, critérios, parâmetros, histórico
7. Ação "Publicar nova versão"
8. Ação destrutiva "Desativar benefício"

## 3. Estrutura em 360 px - lista

```text
+--------------------------------------+
| IncluiTEA                    Sair    |
+--------------------------------------+
|  Administração                       |
|                                      |
|  Benefícios e critérios              |
|  Crie e versione benefícios. Os      |
|  pedidos já feitos não mudam.        |
|                                      |
|  (i) Área administrativa. Aqui não   |
|  aparecem dados de famílias.         |
|                                      |
|  (v) Ativo                           |
|  BPC (Benefício de Prestação         |
|  Continuada)                         |
|  Versão 3 desde 01/12/2026.          |
|  5 critérios.               Abrir -> |
|  ----------------------------------  |
|  (v) Ativo                           |
|  Terapias pelo Sistema Único de      |
|  Saúde (SUS)                         |
|  Versão 2 desde 10/11/2026.          |
|  4 critérios.               Abrir -> |
|  ----------------------------------  |
|  Inativo                             |
|  Passe Livre                         |
|  Sem versão vigente.                 |
|                              Abrir -> |
|                                      |
|  +--------------------------------+  |
|  |        Criar benefício         |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- "Inativo" é selo neutro, sem ícone e sem `danger`: não é erro.
- O nome do benefício é completo; a sigla aparece expandida na primeira aparição de cada nome.
- "Abrir ->" é um link por linha; a seta é decorativa (`aria-hidden`). Não há link dentro de link.
- O aviso de que não há dados de famílias fica visível no topo de **todas** as telas administrativas (RN17).
- Sem busca por família, sem contador de famílias, sem exportação de dados.

## 4. Estrutura - detalhe (versão publicada, somente leitura)

```text
+--------------------------------------+
| <- Voltar                   Sair     |
+--------------------------------------+
|  Administração                       |
|                                      |
|  BPC (Benefício de Prestação         |
|  Continuada)                         |
|  (v) Ativo · Versão 3                |
|  Vigente desde 01/12/2026.           |
|                                      |
|  Critérios desta versão              |
|  Renda por pessoa                    |
|  até R$ {{limite}}                   |
|  Obrigatório · {{fundamento}}        |
|  ----------------------------------  |
|  Cadastro Único em dia               |
|  atualizado nos últimos {{meses}}    |
|  meses                               |
|  Obrigatório · {{fundamento}}        |
|  ----------------------------------  |
|  Laudo médico                        |
|  documento obrigatório               |
|  Obrigatório · {{fundamento}}        |
|                                      |
|  Parâmetros                          |
|  Prazo de recurso: {{dias}} dias     |
|                                      |
|  Histórico de versões                |
|  Versão 3 · vigente       [Abrir]    |
|  Versão 2 · encerrada     [Abrir]    |
|                                      |
|  +--------------------------------+  |
|  |     Publicar nova versão       |  |  <- acento
|  +--------------------------------+  |
|  [Desativar benefício]               |  <- texto danger
+--------------------------------------+
```

- Versão publicada é **imutável**. Não existe "Salvar" por cima da vigente: "Publicar nova versão" cria outra.
- Todos os valores (`{{limite}}`, `{{meses}}`, `{{dias}}`, `{{fundamento}}`) vêm da versão no banco. **Nenhum valor legal fica fixo na tela.**
- O histórico mostra número, vigência e status (vigente/encerrada). Abrir versão antiga é somente leitura.
- "Desativar" não apaga; só impede novos pedidos (ver seção 6).
- A tela não mostra nome, iniciais, CPF, CID, documento ou pedido de nenhuma família.

## 5. Estrutura - publicar nova versão

```text
|  Nova versão do BPC                  |
|  A versão 3 vale até a véspera.      |
|                                      |
|  Vale a partir de                    |
|  +--------------------------------+  |
|  | 01/01/2027                     |  |
|  +--------------------------------+  |
|                                      |
|  Fundamento                          |
|  +--------------------------------+  |
|  | Lei, portaria ou resolução     |  |
|  +--------------------------------+  |
|                                      |
|  Critérios                           |
|  Campo                               |
|  +--------------------------------+  |
|  | Renda por pessoa               |  |
|  +--------------------------------+  |
|  Condição                            |
|  +--------------------------------+  |
|  | até                            |  |
|  +--------------------------------+  |
|  Valor                               |
|  +--------------------------------+  |
|  | R$ {{limite}}                  |  |
|  +--------------------------------+  |
|  [ ] Obrigatório                     |
|  Fundamento do critério              |
|  +--------------------------------+  |
|  | {{lei ou portaria}}            |  |
|  +--------------------------------+  |
|  [Adicionar critério]                |
|                                      |
|  Motivo da mudança                   |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|                                      |
|  +--------------------------------+  |
|  |       Publicar versão          |  |  <- acento
|  +--------------------------------+  |
|  [Cancelar]                          |
```

- A data de início precisa ser **depois** do início da versão atual. Duas versões não podem valer no mesmo dia (RN13).
- O fundamento é obrigatório. Sem ele, a publicação é bloqueada.
- Critérios são dados: campo, condição, valor, obrigatoriedade e fundamento. O serviço de elegibilidade não conhece o nome do benefício (RN13).
- Se a versão ficar sem critérios, aparece o aviso "Esta versão não tem critérios. Ela não vai bloquear nenhum pedido." com checkbox "Entendi."; a publicação só continua depois do aceite.
- "Motivo da mudança" é auditoria, não aparece para a família.
- Ao publicar: a versão atual vira "encerrada" na véspera; a nova começa na data. **Pedidos existentes continuam com a versão que usaram** (RN06).
- Conflito: se outro administrador publicou enquanto esta tela estava aberta, "A versão mudou. Recarregue antes de publicar." Nada é sobrescrito.

## 6. Estrutura - desativar benefício (confirmação na tela)

```text
|  Desativar o BPC?                    |
|  Ele deixa de aceitar novos pedidos. |
|  Os pedidos existentes não mudam.    |
|                                      |
|  +--------------------------------+  |
|  |         Manter ativo           |  |  <- acento (ação segura)
|  +--------------------------------+  |
|  [Desativar]                         |  <- texto danger
```

- Confirmação em bloco, não em diálogo (§6.11).
- Desativar não apaga versão, critério nem pedido. Reativar é possível e não cria versão nova.
- A ação segura é a primária; a destrutiva é a segunda, em texto `danger`.

## 7. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Lista sem benefícios: "Nenhum benefício cadastrado." + "Crie o primeiro benefício e os critérios dele." + "Criar benefício" (acento). |
| **Sem versão** | Benefício sem versão vigente: "Este benefício ainda não tem versão." + "Criar primeira versão" (acento). |
| **Carregando** | 3 linhas skeleton + "Carregando os benefícios."; `aria-busy="true"`; título e aviso permanecem. |
| **Erro** | "Não conseguimos carregar os benefícios." + "Tentar de novo" (acento). |
| **Erro de publicação** | Alerta com o motivo (data, fundamento, conflito); nada é alterado; o formulário preserva o que foi digitado. |
| **Publicado** | "Versão publicada. Ela vale a partir de 01/01/2027." em `aria-live="polite"`; histórico atualizado. |

## 8. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Ordem da lista | Ativos primeiro, depois inativos; dentro do grupo, ordem alfabética. Sem reordenação durante a sessão. |
| A2 | Abrir | Mostra a versão vigente e o histórico em modo somente leitura. Não edita versão publicada. |
| A3 | Publicar | Cria uma versão nova; encerra a anterior na véspera; não altera requerimentos existentes (RN06). |
| A4 | Data | Precisa ser posterior ao início da versão atual; sem sobreposição (RN13). |
| A5 | Parâmetros | Renda, CadÚnico e prazo de recurso vêm de `Parametro` da versão, não de constante no código (RN02, RN03, RN10, RN13). |
| A6 | Desativar | Impede novos pedidos; pedidos existentes continuam válidos. Não apaga nada. |
| A7 | Sem PII | Nenhuma tela administrativa exibe, busca, exporta ou altera dado de família (RN17). |
| A8 | Concorrência | Publicação concorrente é recusada com "A versão mudou. Recarregue antes de publicar."; nada é sobrescrito. |
| A9 | Auditoria | Toda criação, publicação e desativação é registrada sem PII. |
| A10 | Sessão | Perfil administrador não tem acesso a `/painel`, a pedidos nem a documentos de família. |

## 9. Acessibilidade

- Lista em `<ul>`; cada item tem nome, status, versão e um único link "Abrir". O status usa ícone + palavra.
- Datas em `<time datetime>`; "Vigente desde 01/12/2026" é lido por extenso pelo leitor.
- Critérios em lista de descrição, não em tabela larga: em 360 px, uma tabela de 5 colunas quebra o reflow (SC 1.4.10).
- Rótulos acima dos campos; erros com `role="alert"`, `aria-invalid` e resumo com links.
- Checkbox de 44 px e rótulo clicável; o checkbox "Entendi" não vem marcado.
- Alvos de toque de 44 px; ação de 52 px.
- O formulário não usa `autocomplete` de dado pessoal; o navegador não deve sugerir nome ou e-mail de família.
- A 200% de zoom, os campos e a lista crescem sem corte.

## 10. Microtextos

| Elemento | Texto |
|---|---|
| Contexto | Administração |
| `h1` | Benefícios e critérios |
| Apoio | Crie e versione benefícios. Os pedidos já feitos não mudam. |
| Aviso | Área administrativa. Aqui não aparecem dados de famílias. |
| Selo ativo | Ativo |
| Selo inativo | Inativo |
| Versão | Versão 3 desde 01/12/2026. |
| Contagem | 5 critérios. |
| Link | Abrir |
| Primário lista | Criar benefício |
| Vazio | Nenhum benefício cadastrado. |
| Vazio 2 | Crie o primeiro benefício e os critérios dele. |
| Sem versão | Este benefício ainda não tem versão. |
| Ação sem versão | Criar primeira versão |
| Seção | Critérios desta versão |
| Seção | Parâmetros |
| Seção | Histórico de versões |
| Primário detalhe | Publicar nova versão |
| Destrutivo | Desativar benefício |
| Confirmação | Desativar o BPC? |
| Confirmação 2 | Ele deixa de aceitar novos pedidos. Os pedidos existentes não mudam. |
| Seguro | Manter ativo |
| Nova versão | Nova versão do BPC |
| Data | Vale a partir de |
| Ajuda da data | A versão 3 vale até a véspera. |
| Fundamento | Fundamento |
| Ajuda do fundamento | Lei, portaria ou resolução. Sustenta o critério e a versão citada no PDF. |
| Critérios | Critérios |
| Adicionar | Adicionar critério |
| Motivo | Motivo da mudança |
| Publicar | Publicar versão |
| Sem critérios | Esta versão não tem critérios. Ela não vai bloquear nenhum pedido. |
| Confirmação sem critérios | Entendi. |
| Erro de data | Escolha uma data depois do início da versão atual. As versões não podem se sobrepor. |
| Erro de fundamento | Informe o fundamento do critério. |
| Erro de valor | Preencha o valor do critério. |
| Erro de publicação | Não conseguimos publicar. Nada foi alterado. Tente de novo. |
| Conflito | A versão mudou. Recarregue antes de publicar. |
| Sucesso | Versão publicada. Ela vale a partir de 01/01/2027. |
| Carregando | Carregando os benefícios. |
| Erro de carga | Não conseguimos carregar os benefícios. Tente de novo. |

## 11. Fora de escopo

Excluir benefício, editar versão publicada, aprovar ou negar pedido, ver famílias, importar lei automaticamente, editor de texto rico, relatórios e permissões granulares. O administrador não tem acesso a dados de famílias (RN17).

Atende: **RF16**. Regras: RN06 (snapshot), RN13 (critério versionado), RN17 (admin sem PII).