# ADR-004 — Decisões de design

**Status:** aceito · **Data:** 2026-12-01 · **Decide:** equipe do projeto · **Afeta:** frontend, QA, artigo

Registra o aval às decisões do design system e a uma correção de segurança.

## Aprovadas

| ID | Decisão |
|---|---|
| DSN-01 | Fontes auto-hospedadas, sem CDN de terceiros. Sem os binários, usar a pilha local (Georgia/system-ui); nunca Google Fonts em produção. |
| DSN-02 | Uma única ação preenchida por tela; a marca não preenche botão. |
| DSN-03 | Vocabulário comum com o termo legal na primeira aparição: "pedido", "Aprovado (deferido)", "Negado (indeferido)". |
| DSN-04 | Sem barra inferior de ícones; coluna única com "Voltar" e "Sair". |
| DSN-05 | Sem foto, ilustração ou mascote; marca tipográfica. |
| DSN-06 | Dark mode em marrom-preto quente, não cinza. |
| DSN-07 | Corpo 18 px, alvo de toque 44 px, ação 52 px. |
| DSN-08 | PDF apenas para download, sem compartilhamento direto (alinha D11). |
| DSN-09 | Nenhum rascunho em `localStorage`; autosave no servidor. |
| DSN-13 | Tailwind compilado no build para a entrega; CDN apenas em desenvolvimento. |
| DSN-14 | Rótulos de status "Aprovado (deferido)" e "Negado (indeferido)". |

## Corrigida

### DSN-12 — mensagem de cadastro genérica

O design propôs "e-mail já cadastrado". **Não será usado.** Num sistema que trata dado de
saúde de criança, a mensagem específica permite descobrir quem é usuário do serviço
(enumeração de contas), o que é vazamento de informação sensível por si só.

Decisão: cadastro responde sempre "Não foi possível concluir o cadastro com estes dados.
Se você já tem conta, entre." O login também mantém "E-mail ou senha incorretos." A
usabilidade perde um pouco; a privacidade ganha.

## Consequências

- O frontend segue `docs/03-design/design-system.md`, `wireframes/` e `copy.md`.
- Toda tela tem estado vazio, carregando e erro (RNF07).
- Contraste mínimo 4,5:1; alvo 44 px como decisão de projeto (AA é 24 px).
- O QA valida com axe e teclado; o teste manual com leitor de tela continua pendente.
