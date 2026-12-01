# Tela 7 - Consentimento dos dados da criança

> RF04 · RN07, RN18 · `design-system.md` §6.1, §6.3, §6.6, §6.9
> Rota proposta: `/consentimento` (a confirmar em T-027). Porta de entrada antes do primeiro dado da criança.

## 1. Objetivo

Obter um aceite claro e registrado antes de guardar dado de saúde. Mostrar o que será guardado, para quê, e como revogar. Sem letra miúda e sem caixa pré-marcada.

## 2. Hierarquia

1. `h1` "Cuidar dos dados da criança"
2. Uma frase de apoio
3. O que será guardado
4. Por que guardamos e quem vê
5. Termo completo (expansível), com versão e data
6. Checkbox de aceite
7. Ação "Aceitar e continuar"
8. Saída "Agora não"
9. Aviso orientativo

## 3. Estrutura em 360 px - sem consentimento (bloqueio)

```text
+--------------------------------------+
| IncluiTEA                    Sair    |
+--------------------------------------+
|                                      |
|  Cuidar dos dados da criança         |
|  Precisamos do seu aceite antes de   |
|  guardar dados de saúde.             |
|                                      |
|  O que vamos guardar                 |
|  - As iniciais e a data de           |
|    nascimento da criança.            |
|  - O município da família.           |
|  - A renda da família, quando o      |
|    benefício pedir.                  |
|  - O CID (Classificação Internacional|
|    de Doenças) e o laudo, se você    |
|    quiser enviar.                    |
|  - Os documentos que você enviar.    |
|                                      |
|  Por que guardamos                   |
|  Para montar o pedido, o checklist   |
|  e o PDF.                            |
|                                      |
|  Quem pode ver                       |
|  Só você, pela sua conta.            |
|                                      |
|  Você pode revogar o aceite quando   |
|  quiser.                             |
|                                      |
|  +--------------------------------+  |
|  | Ler o termo completo (versão   |  |
|  | 1.0, de 01/12/2026)            |  |
|  +--------------------------------+  |
|                                      |
|  [ ] Li o termo e aceito o uso dos   |
|      dados da criança para os        |
|      pedidos.                        |
|                                      |
|  +--------------------------------+  |
|  |     Aceitar e continuar        |  |  <- acento
|  +--------------------------------+  |
|  [Agora não]                         |
|                                      |
|  (i) Informação orientativa.         |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- "Ler o termo completo" é `<details>` nativo com `summary` de 44 px; abre o texto na própria tela. Não é link para página inexistente.
- O texto do termo traz a versão e a data. A versão exibida é a mesma gravada no aceite.
- "CID" é expandido na primeira aparição. "Laudo" não é sigla.
- Checkbox desmarcado, área de 44 px, rótulo inteiro clicável. Este aceite é específico; não serve o checkbox do cadastro (RF01).
- "Agora não" leva ao painel. Nada de dado da criança é coletado. O painel mostra o bloqueio da seção 6.

## 4. Estrutura - consentimento ativo

```text
|  Consentimento                       |
|  Este é o aceite que vale hoje.      |
|                                      |
|  (v) Consentimento ativo             |
|  Aceito em 02/12/2026 às 14h32.      |
|  Termo versão 1.0, de 01/12/2026.    |
|                                      |
|  [Ver termo completo]                |
|                                      |
|  Você pode revogar quando quiser.    |
|  Revogar não apaga os dados. Para    |
|  apagar, use Privacidade e dados.    |
|                                      |
|  [Revogar consentimento]             |  <- texto danger
```

- O status não usa só cor: ícone + palavra + data.
- "Privacidade e dados" é link para a tela 11 (RF14/RF15).
- O alcance do aceite (família ou criança) é o que está gravado no registro.

## 5. Estrutura - confirmação de revogação (na própria tela)

```text
|  Revogar o consentimento?            |
|                                      |
|  Você não vai poder começar pedidos  |
|  nem enviar dados da criança.        |
|  O que já foi enviado continua       |
|  guardado.                           |
|                                      |
|  +--------------------------------+  |
|  |     Manter consentimento       |  |  <- acento (ação segura)
|  +--------------------------------+  |
|  [Revogar agora]                     |  <- texto danger
```

- A confirmação é um bloco na página, **não** um diálogo. O design system reserva diálogo para dois casos (§6.11); não amplie.
- A ação segura é a primária; a destrutiva é a segunda, em texto `danger`.
- Ao revogar, o registro guarda data, hora e versão do termo. O histórico anterior permanece (RN07).
- Foco vai para o título do bloco ao abrir; ao cancelar, volta para "Revogar consentimento".

## 6. Bloqueio nas telas que guardam dado sensível

```text
|  (!) Falta o consentimento           |
|  Sem o aceite, não guardamos novos   |
|  dados da criança.                   |
|                                      |
|  +--------------------------------+  |
|  |    Ler e aceitar o termo       |  |  <- único acento da tela
|  +--------------------------------+  |
```

- Aparece em vez do formulário em: perfil da criança, wizard, upload, avaliação, checklist e PDF.
- Quando o bloqueio aparece, ele substitui a ação principal da tela. Não deixe dois acentos.
- Enquanto não houver consentimento, essas telas mostram o bloqueio no lugar do conteúdo. O que já existe pode ser exportado ou excluído em "Privacidade e dados".
- Depois de revogar, o bloqueio volta na próxima abertura; a sessão não é encerrada.
- Se o termo não carregar, o aceite fica indisponível com o motivo ao lado. Não aceite um texto que a pessoa não conseguiu ler.

## 7. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Entrada | Sem aceite, mostra o termo e o checkbox. Com aceite, mostra o status. Com aceite revogado, mostra o status e "Aceitar de novo". |
| A2 | Abrir o termo | `<details>` abre e fecha sem sair da tela; não marca o checkbox por abrir. |
| A3 | Aceitar | Exige o checkbox; botão "Aceitando..." com `aria-busy="true"`; grava usuário, família, data, hora e versão do termo; segue para o perfil da criança ou o painel. |
| A4 | Falha ao aceitar | "Não conseguimos registrar seu aceite. Tente de novo." O checkbox permanece; nada é gravado. |
| A5 | Revogar | Exige o segundo toque; botão "Revogando..."; depois mostra "Consentimento revogado em ...". |
| A6 | Termo novo | Nova versão exige novo aceite antes do próximo dado sensível. O aceite antigo fica no histórico. |
| A7 | "Agora não" | Vai ao painel sem coletar dado. O bloqueio da seção 6 aparece no lugar da ação de pedido. |
| A8 | Sessão expirada | Volta ao login. Depois de entrar, retorna a esta tela se ainda não houver aceite. |
| A9 | Sem internet | Erro no topo; o texto do termo e o checkbox não são perdidos. |

## 8. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Sem aceite: termo visível, checkbox vazio, ação "Aceitar e continuar". |
| **Carregando** | "Verificando o consentimento..."; skeleton do bloco; aceite indisponível até o termo carregar. |
| **Erro** | "Não conseguimos carregar o termo. Tente de novo." + "Tentar de novo"; sem aceite. |
| **Ativo** | Status com data, hora e versão + ação de revogar. |
| **Revogado** | Status com data + "Aceitar de novo" + link para excluir dados. |

## 9. Acessibilidade

- Checkbox nativo em `fieldset`/`legend` "Aceite"; área de 44 px; rótulo completo; nunca pré-marcado.
- `<details>`/`<summary>` com 44 px e foco visível; o termo usa títulos e listas reais.
- Status com ícone + palavra; a data usa `<time datetime>`.
- A confirmação de revogação não é diálogo; o foco vai ao título do bloco e volta ao gatilho ao cancelar.
- Erros com `role="alert"` e foco no resumo; o erro não apaga o checkbox.
- A 200% de zoom, o termo e o checkbox crescem sem corte.

## 10. Microtextos

| Elemento | Texto |
|---|---|
| `h1` | Cuidar dos dados da criança |
| Apoio | Precisamos do seu aceite antes de guardar dados de saúde. |
| Seção | O que vamos guardar |
| Seção | Por que guardamos |
| Seção | Quem pode ver |
| Termo | Ler o termo completo (versão 1.0, de 01/12/2026) |
| Checkbox | Li o termo e aceito o uso dos dados da criança para os pedidos. |
| Primário | Aceitar e continuar |
| Saída | Agora não |
| Ativo | Consentimento ativo |
| Revogar | Revogar consentimento |
| Confirmação | Revogar o consentimento? |
| Erro | Não conseguimos registrar seu aceite. Tente de novo. |
| Erro de termo | Não conseguimos carregar o termo. Tente de novo. |

## 11. Fora de escopo

Texto jurídico do Termo de Uso e da Política (RF01), versão administrável do termo (não há RF), exclusão de dados (RF15), assinatura digital, aceite por telefone e consentimento de terceiro. O alcance família/criança vem do modelo de dados, não desta tela.

Atende: **RF04**. Regras: RN07 (aceite e revogação), RN18 (minimização).