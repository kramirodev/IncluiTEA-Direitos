# Tela 2 - Painel do responsável

> RF11 · RN04, RN10 · `design-system.md` §6.5, §6.8, §6.9, §6.10
> Rota proposta: `/painel` (a confirmar em T-027).

## 1. Objetivo

Responder, em uma tela: **o que está em andamento, o que precisa de mim e qual é o próximo passo.** Sem gráfico, sem contador de "progresso geral", sem filtro.

## 2. Hierarquia

1. `h1` "Meus pedidos" + uma frase de apoio
2. Aviso orientativo curto
3. Ação principal "Começar um pedido"
4. Lista de pedidos, do que precisa de ação para o que só se acompanha
5. Rodapé com o aviso completo

## 3. Estrutura em 360 px - lista com pedidos

```text
+--------------------------------------+
| IncluiTEA                    Sair    |
+--------------------------------------+
|                                      |
|  Meus pedidos                        |
|  Acompanhe documentos, prazos e o    |
|  próximo passo.                      |
|                                      |
|  (i) Informação orientativa.         |
|                                      |
|  +--------------------------------+  |
|  |       Começar um pedido        |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  +--------------------------------+  |
|  | [M.S.]  Benefício de Prestação |  |
|  |         Continuada             |  |
|  |                                |  |
|  | (!) Falta documento            |  |
|  | Faltam 2 documentos.           |  |
|  | Salvo em 28/11/2026            |  |
|  |                                |  |
|  | Ver e continuar ->             |  |
|  +--------------------------------+  |
|                                      |
|  +--------------------------------+  |
|  | [M.S.]  Terapias pelo Sistema  |  |
|  |         Único de Saúde         |  |
|  |                                |  |
|  | (i) Em análise                 |  |
|  | Entregue em 20/11/2026         |  |
|  |                                |  |
|  | Ver detalhes ->                |  |
|  +--------------------------------+  |
|                                      |
|  +--------------------------------+  |
|  | [M.S.]  Passe Livre            |  |
|  |                                |  |
|  | (x) Negado                     |  |
|  | (i) Recurso até 12/03/2026     |  |
|  | Faltam 9 dias.                 |  |
|  |                                |  |
|  | Ver o que fazer ->             |  |
|  +--------------------------------+  |
|                                      |
|  Informação orientativa.             |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- `[M.S.]` é um quadrado de 40 px, fundo `brand-soft`, iniciais em `brand-on-soft`, 14,4/600. **Nunca** foto, nunca nome completo (RN18).
- O nome do benefício usa a forma completa, sem sigla, para não exigir explicação: "Benefício de Prestação Continuada", "Terapias pelo Sistema Único de Saúde". A sigla aparece só quando o termo legal for necessário, com expansão (ver `copy.md`).
- O cartão inteiro é um link (uma ação); a seta `->` é decorativa e `aria-hidden`. Não há link dentro de link.
- "Falta documento" é selo (`warning`), não botão. "Faltam 2 documentos." é o dado que importa; fica em texto, não no selo.
- O prazo de recurso é uma **linha de atenção**, não um segundo selo; usa `clock` e a data. Depois de vencido, vira `danger` com "O prazo terminou" (RN10).

## 4. Estrutura - vazio

```text
+--------------------------------------+
|  Meus pedidos                        |
|  Acompanhe documentos, prazos e o    |
|  próximo passo.                      |
|                                      |
|  Você ainda não tem pedidos.         |
|  Um pedido reúne os documentos de um |
|  direito. Comece pelo que precisa.   |
|                                      |
|  +--------------------------------+  |
|  |       Começar um pedido        |  |  <- único acento
|  +--------------------------------+  |
|                                      |
|  Exemplos: terapias pelo Sistema     |
|  Único de Saúde, Passe Livre,        |
|  Benefício de Prestação Continuada.  |
+--------------------------------------+
```

- No vazio, o botão do topo **não** é renderizado; o único acento é o do estado vazio. Sem "0 pedidos" como se fosse métrica.
- O texto de exemplo usa nomes completos, coerentes com os cartões.

## 5. Estrutura - carregando

```text
+--------------------------------------+
|  Meus pedidos                        |
|  Acompanhe documentos, prazos e o    |
|  próximo passo.                      |
|                                      |
|  +--------------------------------+  |
|  | [====]  [==================]   |  |  <- skeleton
|  |         [==========]           |  |
|  | [========]                     |  |
|  | [==================]           |  |
|  +--------------------------------+  |
|  ... (mais 2 cartões)                |
+--------------------------------------+
```

- 3 skeletons com a mesma altura dos cartões; `aria-busy="true"` no contêiner; texto oculto "Carregando seus pedidos.".
- O `h1` e a ação "Começar um pedido" continuam visíveis; o carregamento não esconde o caminho de saída.
- Sem spinner de tela inteira.

## 6. Estrutura - erro

```text
+--------------------------------------+
|  Meus pedidos                        |
|                                      |
|  (x) Não conseguimos carregar seus   |
|      pedidos.                        |
|      Tente de novo em instantes.     |
|                                      |
|  +--------------------------------+  |
|  |        Tentar de novo          |  |  <- único acento
|  +--------------------------------+  |
|                                      |
|  Seus pedidos continuam salvos.      |
+--------------------------------------+
```

- O erro **substitui a lista**, não o título. "Seus pedidos continuam salvos" só aparece se o backend confirmar que a falha foi de leitura; caso contrário, omita a frase.
- "Começar um pedido" fica oculto no erro para não competir com "Tentar de novo".
- O alerta é `role="alert"`; o foco vai para ele no retorno do HTMX.

## 7. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Ordem da lista | (1) prazo de recurso vencendo ou vencido, (2) falta documento, (3) em análise, (4) em preenchimento, (5) concluído/aprovado. Dentro do grupo, o mais recente primeiro. Itens não pulam de lugar durante a sessão sem recarregar. |
| A2 | Toque no cartão | Abre o pedido (RF18/RF13, fora desta rodada). O cartão tem foco visível e nome acessível com criança + benefício + status. |
| A3 | "Começar um pedido" | Abre o wizard no primeiro passo (RF06); se houver mais de um direito, o primeiro passo escolhe o benefício, dentro do próprio wizard. Se já existe requerimento ativo para a criança e o benefício, o sistema abre o existente (RN01), não cria duplicata. |
| A4 | Prazo | Calculado no servidor (RN10). Formato "Faltam 9 dias · até 12/03/2026"; com 0 dias, "O prazo termina hoje"; negativo, "O prazo terminou" + Defensoria/MP. |
| A5 | Sessão expirada | Diálogo "Você ficou muito tempo sem usar esta conta." com "Entrar de novo" (primário) e "Sair" (texto). O fundo fica inerte. |
| A6 | Erro de rede | O alerta de erro; "Tentar de novo" refaz a busca. Não invente dados em cache. |
| A7 | Atualização | Sem polling e sem auto-refresh; a lista atualiza ao voltar para a tela ou ao tocar em "Tentar de novo". |
| A8 | Muitos pedidos | A lista cresce em uma coluna. Sem carrossel, sem abas, sem filtro na v1. Paginação e limite não foram definidos nesta rodada; ficam para T-027. Não invente rolagem infinita. |

## 8. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Título + explicação de 2 frases + ação principal + exemplos de direitos. Sem cartões vazios. |
| **Carregando** | 3 skeletons; `aria-busy`; ação de começar permanece. |
| **Erro** | Alerta + "Tentar de novo" como único acento; sem lista inventada. |
| **Sucesso** | Lista com 1..n cartões; `h1` não muda; foco no `h1` ao entrar. |

## 9. Acessibilidade

- Lista semântica (`ul`/`li`) ou uma sequência de artigos com `aria-labelledby`; cada cartão tem um único link com nome acessível completo.
- Selo com ícone + palavra; nunca só cor.
- `time datetime="2026-03-12"` nas datas; leitor de tela lê "12 de março de 2026".
- Contagem "Faltam 9 dias" com plural correto ("Falta 1 dia").
- Ordem de foco = ordem visual; "Sair" no header é o primeiro link de navegação, depois "Começar", depois os cartões.
- Ao voltar de uma etapa, o foco retorna ao cartão que originou o fluxo, não ao topo.
- Não anuncie a lista inteira em `aria-live`; só o erro.

## 10. Responsivo

- **>= 600 px:** cartões ocupam até 720 px; o selo e a data podem alinhar à direita; o botão "Começar um pedido" deixa de ser largura total e fica com largura de conteúdo (mínimo 240 px), ainda no topo.
- **>= 960 px:** app centrado em 720 px sobre `paper`; sem sidebar e sem grade de cartões (duas colunas quebram a leitura de status).
- O nome do benefício pode ocupar 2 linhas; nunca truncar com reticências (o leitor precisa do nome inteiro).

## 11. Copy

`copy.md` §6.2: títulos, apoio, selos, prazos, vazio, erro, sessão. Exemplos: "Meus pedidos", "Começar um pedido", "Falta documento", "Ver e continuar", "Você ainda não tem pedidos.".

## 12. Fora de escopo

Filtro por criança, busca, gráfico, notificações push, compartilhamento, edição de perfil, exportação/exclusão (RF14/RF15) e detalhe do pedido (RF18). O cartão aponta para eles quando existirem; não os simula aqui.
