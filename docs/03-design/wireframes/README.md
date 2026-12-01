# Wireframes - IncluiTEA-Direitos

> **Versão** 1.1 · **Data** 01/12/2026 · **Tarefa** T-031 (1ª e 2ª rodadas)
> **Dono** design-ux · **Base** `design-system.md` v1.0, RF01-RF18 e RN01-RN19
> **Escopo** 13 telas, mobile-first em 360 px. Nada de chat, mapa, videochamada, compartilhamento ou app nativo.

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
- As telas 7 a 13 trazem os microtextos na seção 10 do próprio arquivo. A consolidação em `copy.md` fica para a revisão de copy (v1.1).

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
| Projeto acadêmico. Não é do governo. |
+--------------------------------------+
```

- Header: marca em Literata 22,5/600, `ink`; "Sair" é botão de texto de 44 px.
- O aviso **curto** também aparece logo abaixo do `h1` nas telas de benefício (painel, wizard, upload, checklist, PDF, detalhe, recurso), com `(i)` de 16 px. O rodapé repete o texto completo (RN12).
- Rodapé nunca é fixo; em tela longa, o aviso curto garante a ciência.
- Foco visível em tudo: anel de 2 px com 2 px de afastamento.
- Sem sidebar, sem barra inferior, sem header fixo.
- Admin usa a mesma casca, com a linha "Administração" abaixo do header e sem qualquer link para dados de famílias (RN17).

## 3. Mapa de navegação

```text
Login/Cadastro ──> Recuperar senha
      |
      v
   Painel ────────────────> Privacidade e dados
      |                          |
      |                          v
      |                     Exportar / Excluir
      v
  Consentimento (antes do 1º dado da criança)
      |
      v
  Wizard -> Checklist -> Upload
      |          |
      |          v
      |       PDF / Declaração
      v
  Detalhe do pedido -> Orientação de recurso

Admin: Benefícios e critérios / Modelos e textos
```

- "Voltar" sempre volta uma etapa e preserva o que foi digitado (RF06).
- Upload é aberto a partir de um item do checklist e volta para ele ao concluir.
- PDF é aberto a partir do checklist, quando 100% dos obrigatórios estão válidos (RN05).
- O detalhe do pedido (RF18) é aberto pelo cartão do painel; a orientação de recurso (RF13) sai do detalhe negado.
- Consentimento (RF04) bloqueia a coleta antes do primeiro dado da criança; privacidade (RF14/RF15) fica no painel.
- **Telas 7 a 13 (2ª rodada):** consentimento (RF04), recuperação de senha (RF03), detalhe do pedido (RF18), orientação de recurso (RF13), privacidade/exportação/exclusão (RF14/RF15), admin de benefícios (RF16) e admin de modelos (RF17).
- **Lacunas conhecidas:** RF05 (família e criança) e RF12 (registro do indeferimento) ainda não têm tela própria. Até existirem, nenhum link aponta para elas.

## 4. Telas

| # | Arquivo | Tela | RF | RN principal |
|---|---|---|---|---|
| 1 | `01-login-cadastro.md` | Entrar / Criar conta | RF01, RF02 | RN07, RN09, RN16 |
| 2 | `02-painel.md` | Meus pedidos | RF11 | RN04, RN10 |
| 3 | `03-wizard-etapa.md` | Etapa do wizard (renda) | RF06, RF08 | RN01, RN02, RN13, RN14 |
| 4 | `04-upload-documento.md` | Enviar documento | RF07 | RN11, RN15 |
| 5 | `05-checklist.md` | Checklist do pedido | RF09 | RN04, RN05, RN19 |
| 6 | `06-pdf-declaracao.md` | PDF / Declaração | RF10 | RN05, RN06, RN12 |
| 7 | `07-consentimento.md` | Consentimento dos dados da criança | RF04 | RN07, RN18 |
| 8 | `08-recuperar-senha.md` | Recuperar senha | RF03 | RN09 |
| 9 | `09-detalhe-pedido.md` | Detalhe do pedido | RF18, RF11 | RN06, RN09, RN14 |
| 10 | `10-orientacao-recurso.md` | Orientação de recurso | RF13 | RN10, RN12 |
| 11 | `11-privacidade-dados.md` | Privacidade e dados | RF14, RF15 | RN08, RN09, RN18 |
| 12 | `12-admin-beneficios.md` | Admin de benefícios e critérios | RF16 | RN06, RN13, RN17 |
| 13 | `13-admin-modelos.md` | Admin de modelos e textos | RF17 | RN06, RN12, RN17, RN18 |

## 5. Contrato de estados

| Tela | Vazio | Carregando | Erro |
|---|---|---|---|
| Login/Cadastro | formulário em branco, sem mensagem | botão "Entrando..." / "Criando conta..." | resumo `role=alert` + erro no campo |
| Painel | "Você ainda não tem pedidos." + ação | 3 cartões skeleton | aviso inline + "Tentar de novo" |
| Wizard | campo sem valor, ajuda visível | "Salvando..." no status; botão "Continuando..." | erro no campo ou aviso de falha ao salvar |
| Upload | nenhum arquivo escolhido, instruções | barra determinada + percentual | erro específico (tipo, tamanho, rede) |
| Checklist | "Este pedido ainda não tem checklist." | linhas skeleton + progresso | aviso inline + "Tentar de novo" |
| PDF | bloqueado por pendência, com motivo | "Preparando PDF..." indeterminado | aviso + "Tentar de novo" |
| Consentimento | sem aceite, termo e checkbox | "Verificando o consentimento..." | "Não conseguimos carregar o termo." + retry |
| Recuperar senha | campo vazio, ajuda visível | "Enviando..." / "Salvando..." | e-mail inválido ou link inválido/expirado |
| Detalhe do pedido | pedido sem outras ações | skeleton do cabeçalho e da linha do tempo | "Não conseguimos abrir este pedido." / não encontrado |
| Orientação de recurso | pedido não negado | "Carregando o prazo..." | "Não conseguimos carregar o prazo." + retry |
| Privacidade | nenhum arquivo gerado | "Preparando arquivo..." / "Excluindo..." | exportação ou exclusão com retry; dados preservados |
| Admin de benefícios | nenhum benefício | skeleton de linhas | carga ou publicação com retry; nada alterado |
| Admin de modelos | nenhum modelo | skeleton da lista/editor | carga ou publicação com retry; nada alterado |

## 6. Regras de anotação

- **A1, A2...** são anotações de comportamento; **E1, E2...** são estados.
- Toda ação destrutiva (remover arquivo, revogar consentimento, excluir conta, desativar benefício) pede confirmação. Nas telas 7, 11 e 12 a confirmação é um bloco na própria página, não um diálogo: o design system reserva diálogo a dois casos (§6.11).
- Nenhum toast. Erro fica na página, com ícone + texto.
- Nenhum dado sensível em URL, título de página ou nome de arquivo baixado.
- Quando o texto exato importa, ele está em `copy.md` (telas 1 a 6) ou na seção 10 do wireframe (telas 7 a 13); o desenho mostra a intenção.