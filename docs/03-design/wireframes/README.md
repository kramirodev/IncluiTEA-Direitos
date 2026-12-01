# Wireframes - IncluiTEA-Direitos

> **Versão** 1.0 · **Data** 01/12/2026 · **Tarefa** T-031
> **Dono** design-ux · **Base** `design-system.md` v1.0, RF01-RF15 e RF18, RN01-RN19
> **Escopo** 6 telas do responsável legal, mobile-first em 360 px. Nada de chat, mapa, videochamada, compartilhamento ou app nativo.

## 1. Como ler

- A largura de referência é **360 px**; o conteúdo útil é **320 px** (gutter de 20 px em cada lado).
- O desenho é ASCII de estrutura, não de pixel. Cor, tipo e espaçamento vêm de `design-system.md` e `tokens.css`.
- Legendas:

| Símbolo | Significado |
|---|---|
| `[== texto ==]` | botão primário, fundo `accent` (o único da tela) |
| `[ texto ]` | botão secundário, borda `line-strong` |
| `[texto]` | botão de texto/link de ação, cor `brand` |
| `(!)` | ícone `alert-triangle` (atenção) |
| `(i)` | ícone `info` (orientação) |
| `(x)` | ícone `x-circle` (erro/negado) |
| `(v)` | ícone `check` (concluído) |
| `( )` / `[x]` | checkbox desmarcado / marcado |
| `====` / `----` | preenchimento / trilho de progresso |
| `...` | texto que continua, truncado no desenho |

- **Toda tela tem três estados obrigatórios:** vazio (primeiro uso ou ausência de dado), carregando e erro. O estado de sucesso é descrito quando muda a tela. Cada arquivo traz a tabela.
- **Uma cor de destaque por tela:** o desenho marca com `acento`; nenhum outro elemento recebe `accent`.
- **Nada de conteúdo inventado:** onde o dado vem do backend, o desenho usa `{{ }}` ou um exemplo marcado como exemplo.

## 2. Casca compartilhada (telas autenticadas)

```text
+--------------------------------------+
| Pular para o conteúdo                |  <- só no foco (skip link)
+--------------------------------------+
| IncluiTEA                    Sair    |  56 px, estático
+--------------------------------------+
|                                      |
|  (conteúdo, gutter 20 px)            |
|                                      |
|  ...                                 |
|                                      |
+--------------------------------------+
| Informação orientativa.              |
| Regra vigente em 01/12/2026.         |
| Projeto acadêmico. Não é do governo. |
+--------------------------------------+
```

- Header: marca em Literata 22,5/600, `ink`; "Sair" é botão de texto de 44 px.
- O aviso **curto** também aparece logo abaixo do `h1` nas telas de benefício (painel, wizard, upload, checklist, PDF), com `(i)` de 16 px. O rodapé repete o texto completo (RN12).
- Rodapé nunca é fixo; em tela longa, o aviso curto garante a ciência.
- Foco visível em tudo: anel de 2 px com 2 px de afastamento.
- Sem sidebar, sem barra inferior, sem header fixo.

## 3. Mapa de navegação

```text
Login/Cadastro
      |
      v
   Painel  ----------------------------+
      |                                |
      v                                |
  Wizard (6 etapas, uma pergunta)      |
      |                                |
      v                                |
  Checklist  ---> Upload de documento -+
      |
      v
  PDF / Declaração
```

- "Voltar" sempre volta uma etapa e preserva o que foi digitado (RF06).
- Upload é aberto a partir de um item do checklist e volta para ele ao concluir.
- PDF é aberto a partir do checklist, quando 100% dos obrigatórios estão válidos (RN05).
- **Fora desta rodada:** detalhe do pedido (RF18), orientação de recurso (RF13), consentimento (RF04), privacidade/exportação/exclusão (RF14/RF15), recuperação de senha (RF03) e admin (RF16/RF17). Os links para essas telas aparecem quando elas existirem; nenhum wireframe inventa tela nova.

## 4. Telas

| # | Arquivo | Tela | RF | RN principal |
|---|---|---|---|---|
| 1 | `01-login-cadastro.md` | Entrar / Criar conta | RF01, RF02 | RN07, RN09, RN16 |
| 2 | `02-painel.md` | Meus pedidos | RF11 | RN04, RN10 |
| 3 | `03-wizard-etapa.md` | Etapa do wizard (renda) | RF06, RF08 | RN01, RN02, RN13, RN14 |
| 4 | `04-upload-documento.md` | Enviar documento | RF07 | RN11, RN15 |
| 5 | `05-checklist.md` | Checklist do pedido | RF09 | RN04, RN05, RN19 |
| 6 | `06-pdf-declaracao.md` | PDF / Declaração | RF10 | RN05, RN06, RN12 |

## 5. Contrato de estados

| Tela | Vazio | Carregando | Erro |
|---|---|---|---|
| Login/Cadastro | formulário em branco, sem mensagem | botão "Entrando..." / "Criando conta..." | resumo `role=alert` + erro no campo |
| Painel | "Você ainda não tem pedidos." + ação | 3 cartões skeleton | aviso inline + "Tentar de novo" |
| Wizard | campo sem valor, ajuda visível | "Salvando..." no status; botão "Continuando..." | erro no campo ou aviso de falha ao salvar |
| Upload | nenhum arquivo escolhido, instruções | barra determinada + percentual | erro específico (tipo, tamanho, rede) |
| Checklist | "Este pedido ainda não tem checklist." | linhas skeleton + progresso | aviso inline + "Tentar de novo" |
| PDF | bloqueado por pendência, com motivo | "Preparando PDF..." indeterminado | aviso + "Tentar de novo" |

## 6. Regras de anotação

- **A1, A2...** são anotações de comportamento; **E1, E2...** são estados.
- Toda ação destrutiva (remover arquivo) pede confirmação em diálogo; nenhuma outra ação pede.
- Nenhum toast. Erro fica na página, com ícone + texto.
- Nenhum dado sensível em URL, título de página ou nome de arquivo baixado.
- Quando o texto exato importa, ele está em `copy.md`; o wireframe mostra a intenção.
