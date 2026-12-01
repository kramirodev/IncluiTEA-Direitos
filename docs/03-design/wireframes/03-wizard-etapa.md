# Tela 3 - Wizard, uma etapa

> RF06, RF08 · RN01, RN02, RN13, RN14 · `design-system.md` §6.1, §6.2, §6.6, §6.7, §6.10
> Rota proposta: `/pedidos/{id}/etapa/{n}` (a confirmar em T-027). Exemplo: etapa de renda do BPC.

## 1. Objetivo

Fazer **uma pergunta por tela**, salvar sem exigir que a pessoa entenda "salvar", e deixar claro onde ela está e como sair sem perder o que respondeu.

## 2. Hierarquia

1. "Voltar" + "Sair"
2. Progresso nomeado ("Etapa 2 de 6 · Renda")
3. A pergunta como `h1`
4. Ajuda + exemplo
5. Campo
6. Status de salvamento
7. Ação principal "Continuar" + saída "Salvar e sair"

## 3. Estrutura em 360 px

```text
+--------------------------------------+
| <- Voltar                   Sair     |
+--------------------------------------+
|                                      |
|  Etapa 2 de 6 · Renda                |
|  [====][====][----][----][----][----]|
|                                      |
|  Quanto entra na casa por mês?       |
|  Some o que a família recebe em um   |
|  mês. Use números.                   |
|                                      |
|  (i) Informação orientativa.         |
|  Regra vigente em 01/12/2026.        |
|                                      |
|  Valor por mês                       |
|  +--------------------------------+  |
|  | R$                             |  |
|  +--------------------------------+  |
|  Exemplo: 1.200,00                   |
|                                      |
|  (v) Salvo às 14h32                  |
|                                      |
|  [Por que perguntamos?]              |
|                                      |
|                                      |
|  +--------------------------------+  |
|  |          Continuar             |  |  <- acento, fixo no rodapé
|  +--------------------------------+  |
|  [Salvar e sair]                     |
+--------------------------------------+
```

- O `h1` é a pergunta, não "Wizard". O progresso fica acima, em 14,4/600.
- Segmentos de 6 px, 6 no total; o texto nomeia a etapa. A cor não é o único sinal: "Etapa 2 de 6 · Renda" já diz tudo.
- O aviso orientativo curto aparece em toda etapa que trate de direito. O completo fica no rodapé da tela (fora do recorte).
- "Salvar e sair" é botão de texto de 44 px, **acima** da ação fixa; não fica escondido.
- A barra de ação é fixa apenas nesta tela (uma pergunta). `padding-bottom` de 24 px + `--safe-bottom`; `scroll-padding-bottom` igual à altura da barra.
- O prefixo "R$" é fixo e `aria-hidden`; o rótulo acessível é "Valor por mês, em reais".

## 4. Estrutura - erro de campo

```text
|  Quanto entra na casa por mês?       |
|  Some o que a família recebe em um   |
|  mês. Use números.                   |
|                                      |
|  Valor por mês                       |
|  +--------------------------------+  |
|  | R$ 0                           |  |  <- borda 2 px danger
|  +--------------------------------+  |
|  (!) Digite o valor. Use só números. |
|      Exemplo: 1.200,00.              |
|                                      |
|  (v) Salvo às 14h32                  |
```

- Erro de um único campo não precisa de resumo no topo; a mensagem fica abaixo e o foco vai para o campo no envio.
- O texto do erro **não** usa "inválido" nem culpa. Diz o que fazer e dá exemplo.
- A borda de erro é 2 px `danger`; a mensagem tem ícone + texto; `aria-invalid="true"` e `aria-describedby`.

## 5. Estrutura - salvando e falha ao salvar

```text
|  (v) Salvando...                     |   <- aria-live polite
|  +--------------------------------+  |
|  |        Continuando...          |  |   <- aria-busy, largura igual
|  +--------------------------------+  |
```

```text
|  (x) Não conseguimos salvar.         |
|      Seu texto continua nesta tela.  |
|                                      |
|  +--------------------------------+  |
|  |        Tentar de novo          |  |   <- único acento neste estado
|  +--------------------------------+  |
|  [Continuar]                         |   <- secundário/desabilitado
```

- O salvamento automático acontece 800 ms depois da última alteração e **antes** de "Continuar".
- Falhou: o texto permanece, a pessoa pode tentar de novo; o acento passa para "Tentar de novo" e "Continuar" fica neutro até salvar. Não perca a digitação.
- **Nada de `localStorage`** para rascunho (DSN-09): o rascunho vive no servidor e na memória da página. Celular compartilhado não pode guardar renda e dados da criança.

## 6. Estrutura - retomada e sessão

```text
|  (i) Continuamos de onde você parou. |
```

- Aparece uma vez, no topo, quando o requerimento foi retomado. Sem botão "Começar do início" (evita apagar sem querer); para refazer, a pessoa volta etapa por etapa.
- Diálogo de sessão (sobreposto, fundo inerte):

```text
+--------------------------------+
| Você vai sair em 5 minutos.    |
| Quer continuar conectado?      |
|                                |
| [== Continuar conectado ==]    |
| [Sair agora]                   |
+--------------------------------+
```

- O tempo exato vem da configuração de sessão (RF02); o texto não promete 5 minutos se o backend usar outro valor.
- Antes de abrir o diálogo, o sistema salva o campo atual. Se a pessoa sair, o que foi salvo fica; o campo em edição pode ser perdido, e o texto do diálogo não promete o contrário.

## 7. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Entrada na etapa | Foco no `h1`; progresso annunciado como "Etapa 2 de 6, Renda"; nenhum autofocus no campo (teclado não cobre a pergunta). |
| A2 | Digitação | Aceita "1200", "1.200", "1.200,00"; normaliza para "R$ 1.200,00" ao sair do campo; não reformata a cada tecla. |
| A3 | Continuar | Salva e avança; se o valor estiver vazio ou não numérico, mostra o erro e foca o campo; não avança. |
| A4 | Voltar | Volta uma etapa sem perder a resposta; se estiver na primeira, volta ao painel. |
| A5 | Salvar e sair | Salva e vai ao painel; se falhar, mostra o erro e não sai. |
| A6 | Duplicidade | Se já existe requerimento ativo para a criança e o benefício, o sistema retoma o existente (RN01) em vez de criar outro. |
| A7 | Renda zero | Permitido; a ajuda diz "Digite 0 se não houver renda." Não trate zero como erro. |
| A8 | Valor negativo | "O valor não pode ser negativo. Digite só o que entra." |
| A9 | Regra | O limite e o cálculo por pessoa vêm da versão vigente (RN02/RN13); **nenhum valor legal aparece nesta tela**. |
| A10 | Sessão | Aviso antes de expirar; salvar; diálogo; se expirar, o login retorna à etapa salva. |

## 8. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Campo sem valor, ajuda e exemplo visíveis; "Continuar" ativo e valida no toque (não desabilite por campo vazio sem explicar). |
| **Carregando** | Se a etapa vier do servidor, skeleton de 1 campo + status; se for salvamento, "Salvando..." sem bloquear a leitura. |
| **Erro** | Erro de campo (foco no campo) ou falha de salvamento (alerta + "Tentar de novo"). |
| **Sucesso** | "Salvo às HH:MM" com check; ao continuar, próxima etapa com foco no `h1`. |

## 9. Acessibilidade

- `role="progressbar"` no conjunto de segmentos, com `aria-valuemin="1"`, `aria-valuemax="6"`, `aria-valuenow`, `aria-valuetext="Etapa 2 de 6, Renda"`.
- Campo com rótulo visível; `aria-describedby` aponta para ajuda + exemplo; erro usa o mesmo mecanismo + `aria-invalid`.
- Não use `maxlength` que corte valores; não use máscara que impeça colar.
- Teclado numérico no celular (`inputmode="decimal"`), sem `type="number"` (setas e rolagem acidental).
- Barra fixa não cobre o campo focado: `scroll-padding-bottom` = altura da barra + 16 px (SC 2.4.11).
- "Por que perguntamos?" é `<details>` nativo; o `summary` tem 44 px e foco visível.
- A 200% de zoom, o `h1` quebra em mais linhas e a barra cresce; nada é cortado.

## 10. Responsivo

- **>= 600 px:** conteúdo de 600 px, `h1` em 43,9 px, campo de 480 px; a barra fixa acompanha a largura do app (720 px) e mantém o botão à direita.
- **>= 960 px:** app centrado em 720 px; a barra fica dentro da coluna, não na borda da janela.
- Sem duas colunas: a pergunta e o campo precisam ficar na mesma linha de leitura.

## 11. Copy

`copy.md` §6.3. Textos-chave: "Etapa 2 de 6 · Renda", "Quanto entra na casa por mês?", "Some o que a família recebe em um mês. Use números.", "Valor por mês", "Exemplo: 1.200,00", "Por que perguntamos?", "Salvo às 14h32", "Continuar", "Salvar e sair", erros.

## 12. Fora de escopo

Cálculo de elegibilidade nesta etapa (o resultado é explicado em RF08, com motivo por critério), contagem de moradores (é a próxima pergunta), upload, PDF, valores legais fixos e qualquer "barra de progresso geral do benefício" que misture etapas de direitos diferentes.
