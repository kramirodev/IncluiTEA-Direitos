# Tela 11 - Privacidade e dados

> RF14, RF15 · RN08, RN09, RN18 · `design-system.md` §6.1, §6.3, §6.6, §6.9, §6.11
> Rota proposta: `/privacidade` (a confirmar em T-027). A confirmação de exclusão é um estado da mesma tela, não um diálogo.

## 1. Objetivo

Cumprir os direitos do titular sem atendimento manual: **baixar** uma cópia legível e **excluir** a conta e todos os dados da família em uma operação. A exclusão é explícita, irreversível e avisada antes.

## 2. Hierarquia

1. "Voltar" + "Sair"
2. `h1` "Privacidade e dados"
3. Uma frase de apoio
4. **Baixar meus dados** (ação segura)
5. Excluir conta e dados (ação destrutiva, separada)
6. Aviso orientativo

**Estado de confirmação:**

1. `h1` "Excluir conta e dados?"
2. Lista do que será apagado
3. Aviso de irreversibilidade
4. Checkbox de confirmação
5. Ação segura "Manter minha conta" (acento)
6. Ação destrutiva "Excluir agora" (texto `danger`)

## 3. Estrutura em 360 px - tela inicial

```text
+--------------------------------------+
| <- Voltar                   Sair     |
+--------------------------------------+
|                                      |
|  Privacidade e dados                 |
|  Baixe ou apague o que está guardado |
|  sobre sua família.                  |
|                                      |
|  Baixar meus dados                   |
|  O arquivo inclui seus dados, os     |
|  dados da criança, os documentos e   |
|  os pedidos.                         |
|  Você baixa direto no seu aparelho.  |
|                                      |
|  +--------------------------------+  |
|  |      Baixar meus dados         |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  ----------------------------------  |
|                                      |
|  Excluir conta e dados               |
|  Apaga sua conta, os dados da        |
|  criança, os documentos, os pedidos  |
|  e os PDFs. Não dá para desfazer.    |
|                                      |
|  [Excluir conta e dados]             |  <- texto danger
|                                      |
|  (i) Informação orientativa.         |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- As duas ações ficam **separadas** e com peso diferente. A segura é a primária; a destrutiva é texto `danger`, sem preenchimento.
- O arquivo é gerado no servidor e baixado pelo navegador. **Sem envio por e-mail** e sem link compartilhável: o dado não sai para terceiro.
- O nome do arquivo é genérico: `meus-dados-2026-12-01`. Sem iniciais, nome ou CPF; o formato vem do backend.
- "Você baixa direto no seu aparelho" prepara o comportamento; não prometa envio.
- O aviso de que a exclusão não desfaz aparece antes do clique, não depois.

## 4. Estrutura - confirmação de exclusão

```text
|  Excluir conta e dados?              |
|                                      |
|  Esta ação apaga:                    |
|  - sua conta e seu e-mail;           |
|  - os dados da família e da criança; |
|  - os documentos;                    |
|  - os pedidos e as avaliações;       |
|  - os PDFs gerados.                  |
|                                      |
|  Não dá para desfazer.               |
|  O registro de auditoria fica sem    |
|  seus dados.                         |
|                                      |
|  [ ] Entendi que não dá para         |
|      desfazer.                       |
|                                      |
|  +--------------------------------+  |
|  |      Manter minha conta        |  |  <- acento (ação segura)
|  +--------------------------------+  |
|  [Excluir agora]                     |  <- texto danger
```

- A confirmação é uma **página/estado**, não um diálogo. O design system limita diálogo a dois casos (§6.11); não amplie.
- A ação segura é a primária e recebe o acento. A destrutiva é a segunda, em texto `danger`.
- O checkbox é obrigatório; sem ele, "Excluir agora" mostra "Marque a confirmação para excluir." e não apaga nada. Não use `disabled` como única explicação.
- **Não** peça para digitar "EXCLUIR" ou o nome da criança: é barreira cognitiva e não aumenta a segurança real (decisão de design).
- Se houver pedido em andamento, o texto avisa: "Seus pedidos em andamento também serão apagados." A exclusão continua disponível (RN08).

## 5. Estrutura - exclusão concluída

```text
+--------------------------------------+
| IncluiTEA                            |
+--------------------------------------+
|                                      |
|  (v) Sua conta foi excluída.         |
|  Apagamos os dados da sua família.   |
|  A sessão foi encerrada.             |
|                                      |
|  +--------------------------------+  |
|  |      Voltar ao início          |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- A sessão é encerrada e os cookies são invalidados. O botão "Voltar" do navegador não reabre dado apagado (`Cache-Control: no-store`).
- Nada de "sentiremos sua falta" ou tom de despedida. O texto confirma o fato.

## 6. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Baixar | Gera o pacote no servidor com os dados da própria família (RN09). Botão "Preparando arquivo..." com `aria-busy="true"`; sem percentual inventado. |
| A2 | Download pronto | "Arquivo pronto. O download começou." + "Baixar de novo". O arquivo não fica publicado em URL adivinhável. |
| A3 | Falha ao gerar | "Não conseguimos preparar o arquivo. Seus dados continuam salvos. Tente de novo." |
| A4 | Excluir | Exige o checkbox e o segundo toque. Botão "Excluindo..." com `aria-busy="true"`; a operação é uma transação. |
| A5 | Falha ao excluir | "Não conseguimos excluir. Seus dados continuam salvos. Tente de novo." Nada é apagado pela metade. |
| A6 | Exclusão concluída | Apaga conta, família, criança, documentos, avaliações, pedidos e PDFs; registra auditoria **sem PII** (RN08); encerra a sessão. |
| A7 | Consentimento revogado | O download continua disponível: é direito de acesso. A exclusão também. |
| A8 | Voltar da confirmação | Volta à tela inicial sem apagar; o checkbox não fica marcado ao voltar. |
| A9 | Sessão expirada | Volta ao login. A exclusão não é executada sem sessão válida. |
| A10 | Duplo toque | Ignorado; o servidor recusa a segunda exclusão e mostra a tela de concluído. |

## 7. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Nenhum arquivo gerado nesta sessão: "Baixe uma cópia dos seus dados." + explicação + "Baixar meus dados" (acento). |
| **Carregando** | "Preparando arquivo..." ou "Excluindo..."; título e contexto permanecem; botão não muda de largura. |
| **Erro** | Exportação ou exclusão: alerta com o que aconteceu + "Tentar de novo"; dados preservados. |
| **Confirmação** | Lista do que será apagado, checkbox obrigatório, ação segura primária e destrutiva em texto. |
| **Concluído** | Conta excluída, sessão encerrada, caminho para o início. |

## 8. Acessibilidade

- Checkbox nativo em `fieldset`/`legend` "Confirmação"; 44 px; rótulo completo; nunca pré-marcado.
- A ação destrutiva usa `danger` sobre `paper` (6,88:1 no claro; 9,22:1 no escuro) e texto, não só cor.
- A confirmação não é diálogo; o foco vai ao `h1` ao abrir e volta ao gatilho ao cancelar.
- Mensagens de exportação e exclusão em `aria-live="polite"`; erros em `role="alert"`.
- O botão de download é `<button>` ou `<a download>` com nome "Baixar meus dados"; o nome do arquivo é anunciado.
- Alvos de toque de 44 px; ação de 52 px.
- A 200% de zoom, a lista do que será apagado cresce sem corte.

## 9. Microtextos

| Elemento | Texto |
|---|---|
| `h1` | Privacidade e dados |
| Apoio | Baixe ou apague o que está guardado sobre sua família. |
| Seção 1 | Baixar meus dados |
| Corpo 1 | O arquivo inclui seus dados, os dados da criança, os documentos e os pedidos. Você baixa direto no seu aparelho. |
| Primário | Baixar meus dados |
| Seção 2 | Excluir conta e dados |
| Corpo 2 | Apaga sua conta, os dados da criança, os documentos, os pedidos e os PDFs. Não dá para desfazer. |
| Destrutivo | Excluir conta e dados |
| `h1` confirmação | Excluir conta e dados? |
| Lista | Esta ação apaga: sua conta e seu e-mail; os dados da família e da criança; os documentos; os pedidos e as avaliações; os PDFs gerados. |
| Aviso | Não dá para desfazer. O registro de auditoria fica sem seus dados. |
| Checkbox | Entendi que não dá para desfazer. |
| Seguro | Manter minha conta |
| Destrutivo 2 | Excluir agora |
| Erro de checkbox | Marque a confirmação para excluir. |
| Carregando | Preparando arquivo... |
| Excluindo | Excluindo... |
| Download | Arquivo pronto. O download começou. |
| Repetir | Baixar de novo |
| Erro de exportação | Não conseguimos preparar o arquivo. Seus dados continuam salvos. Tente de novo. |
| Erro de exclusão | Não conseguimos excluir. Seus dados continuam salvos. Tente de novo. |
| Concluído | Sua conta foi excluída. |
| Concluído 2 | Apagamos os dados da sua família. A sessão foi encerrada. |
| Início | Voltar ao início |

## 10. Fora de escopo

Excluir um documento ou um pedido isolado, anonimizar em vez de excluir, escolher formato de exportação, enviar o pacote por e-mail, compartilhar link, retenção legal (não definida nos requisitos), suporte manual e recuperação de conta excluída. A exclusão é total e encerra a conta.

Atende: **RF14** (exportação) e **RF15** (exclusão). Regras: RN08 (apagar em uma operação, auditoria sem PII), RN09 (só a própria família), RN18 (minimização).