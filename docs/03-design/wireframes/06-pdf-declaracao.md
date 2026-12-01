# Tela 6 - PDF e declaração

> RF10 · RN05, RN06, RN12 · `design-system.md` §6.1, §6.5, §6.6, §6.10
> Rota proposta: `/pedidos/{id}/documento` (a confirmar em T-027).

## 1. Objetivo

Explicar **o que a pessoa está baixando**, **o que ela ainda precisa fazer à mão** e **o que o PDF não garante**, antes do download. O documento é uma ferramenta; não é aprovação, não é laudo.

## 2. Hierarquia

1. "Voltar ao checklist"
2. `h1` "Seu documento" + criança/benefício
3. Versão da regra usada
4. O que vai no PDF
5. Aviso de que o PDF é para assinar, não para protocolar (D10)
6. Como usar
7. Ação "Baixar PDF"
8. Aviso orientativo

## 3. Estrutura em 360 px - pronto

```text
+--------------------------------------+
| <- Voltar ao checklist               |
+--------------------------------------+
|                                      |
|  Seu documento                       |
|  M.S. · BPC (Benefício de Prestação  |
|  Continuada)                         |
|  Regra usada: versão de 01/12/2026   |
|                                      |
|  O que vai no PDF                    |
|  - A declaração para você assinar.   |
|  - A lista de documentos do pedido.  |
|  - A data e a versão da regra.       |
|  - O aviso de que a informação é     |
|    orientativa.                      |
|                                      |
|  (!) O PDF não vai pronto para       |
|      protocolar. Ele vai pronto para |
|      assinar.                        |
|      Preencha à mão os campos em     |
|      branco: nome completo e CPF.    |
|                                      |
|  Como usar                           |
|  1. Baixe o PDF.                     |
|  2. Imprima, se puder.               |
|  3. Assine e leve ao órgão indicado  |
|     no checklist.                    |
|                                      |
|  (i) Informação orientativa.         |
|  A versão usada está acima.          |
|  Projeto acadêmico. Não é do governo.|
|                                      |
|  +--------------------------------+  |
|  |           Baixar PDF           |  |  <- acento
|  +--------------------------------+  |
|  [Voltar ao checklist]               |
+--------------------------------------+
```

- **Sem botão de compartilhar, enviar por e-mail ou WhatsApp.** A v1 exporta; quem compartilha é a pessoa (D11). Não crie esse caminho.
- "Imprima, se puder" reconhece quem não tem impressora; o passo seguinte não depende de impressão (levar o arquivo no celular é aceitável, conforme orientação do órgão).
- "Leve ao órgão indicado no checklist" usa o campo `orgao` do benefício (RN19); não invente UBS/CRAS na tela.
- A versão da regra vem do snapshot gravado no requerimento (RN06), não do relógio do celular.
- O PDF é claro por natureza, mesmo com o app em tema escuro; não aplique filtro de inversão.

## 4. Estrutura - gerando

```text
|  +--------------------------------+  |
|  |      Preparando PDF...         |  |  <- aria-busy, sem percentual
|  +--------------------------------+  |
|  (i) Isso pode levar alguns         |
|      segundos. Seus dados estão      |
|      salvos.                         |
```

- Botão com spinner de 16 px e rótulo "Preparando PDF..."; `aria-live="polite"` anuncia "Preparando seu documento.".
- **Não invente percentual.** A geração é indeterminada; o texto não promete 5 segundos, apenas "alguns segundos" (RNF08 é meta de servidor).
- O botão mantém a largura; os blocos de conteúdo continuam visíveis.

## 5. Estrutura - bloqueado

```text
|  (x) Ainda não dá para gerar o PDF.  |
|      Falta 1 documento obrigatório.  |
|                                      |
|  +--------------------------------+  |
|  |        Ver o que falta         |  |  <- acento
|  +--------------------------------+  |
|  [Voltar ao checklist]               |
```

- O motivo é específico e leva ao checklist; não mostre "erro" para uma pendência esperada (RN05).
- O acento vai para a ação que resolve o bloqueio.

## 6. Estrutura - erro

```text
|  (x) Não conseguimos gerar o PDF.    |
|      Seus dados estão salvos.        |
|      Tente de novo em instantes.     |
|                                      |
|  +--------------------------------+  |
|  |        Tentar de novo          |  |  <- acento
|  +--------------------------------+  |
|  [Voltar ao checklist]               |
```

- Falha de geração não apaga nada e não volta etapa. Um único acento no "Tentar de novo".
- Se o erro persistir, o texto orienta voltar mais tarde; **não** prometa suporte por chat (não existe).

## 7. Estrutura - baixado

```text
|  (v) Download iniciado.              |
|  Procure o arquivo em Downloads.     |
|  declaracao-bpc-2026-12-01.pdf       |
|                                      |
|  +--------------------------------+  |
|  |         Baixar de novo         |  |  <- acento
|  +--------------------------------+  |
|  [Voltar ao checklist]               |
```

- O nome do arquivo **não contém iniciais, nome ou CPF**; usa benefício + data. Em celular compartilhado, o arquivo não entrega a identidade da criança na pasta Downloads.
- Em iPhone, o PDF pode abrir em pré-visualização em vez de ir para Downloads; o texto diz "O arquivo abre ou é salvo." para não mentir. Não detecte plataforma por user-agent.
- "Baixar de novo" continua sendo a ação primária; não há confirmação.

## 8. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Toque em "Baixar PDF" | Desabilita o duplo toque com `aria-busy`; chama o endpoint; o download usa `Content-Disposition` com o nome genérico. |
| A2 | Sucesso | Anúncio em `aria-live="polite"`: "Download iniciado."; não abra nova aba automaticamente. |
| A3 | Bloqueio | Se o backend recusar por pendência (RN05), a tela mostra o motivo e o link para o checklist; não exiba erro técnico. |
| A4 | Regra atualizada | O PDF usa a versão do requerimento; a tela mostra a data da versão usada e não a data de hoje. |
| A5 | Voltar | Volta ao checklist sem perder o estado; se o PDF já foi gerado, o botão continua disponível. |
| A6 | Sessão expirada | Diálogo "Entre de novo para baixar o documento."; após entrar, volta a esta tela. |
| A7 | Impressão | Não há CSS de impressão da tela; o documento é o PDF gerado no servidor. |
| A8 | Acessibilidade do PDF | O PDF deve ter texto selecionável, título e idioma nos metadados; não pode ser imagem escaneada. Verificação em T-062. |

## 9. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Sem checklist/PDF: "Gere o checklist primeiro." + ação para o checklist (acento). |
| **Carregando** | "Preparando PDF..." indeterminado; conteúdo e aviso permanecem. |
| **Erro** | Alerta + "Tentar de novo"; dados salvos; sem perda de contexto. |
| **Sucesso** | Download iniciado; nome do arquivo, ação de repetir e caminho de volta. |

## 10. Acessibilidade

- O botão de download é um `<button>` ou `<a download>` com nome "Baixar PDF"; o estado de carregamento usa `aria-busy="true"` e mantém o foco.
- O aviso D10 é texto no fluxo, não `title` nem tooltip; leitor de tela lê antes do botão.
- A lista "O que vai no PDF" usa `<ul>`; não é uma tabela.
- O nome do arquivo é anunciado após o download, em `aria-live="polite"`.
- Se o PDF abrir em nova aba (comportamento do navegador), avise antes: "O arquivo pode abrir em outra aba."; não force `target="_blank"` sem necessidade.
- A 200% de zoom, o texto do aviso cresce e o botão continua com 52 px de altura mínima.

## 11. Responsivo

- **>= 600 px:** conteúdo de 600 px; o botão de download deixa de ser largura total e fica com largura de conteúdo (mínimo 240 px), alinhado à esquerda; a lista e os avisos mantêm a coluna.
- **>= 960 px:** app centrado em 720 px; sem pré-visualização do PDF ao lado (não há renderizador no cliente).
- O PDF em si é A4 retrato, gerado no servidor; a tela não tenta imitar a página.

## 12. Copy

`copy.md` §6.6. Textos-chave: "Seu documento", "Regra usada: versão de 01/12/2026", "O que vai no PDF", "O PDF não vai pronto para protocolar. Ele vai pronto para assinar.", "Preencha à mão os campos em branco: nome completo e CPF.", "Como usar", "Baixar PDF", "Preparando PDF...", "Download iniciado.", "Ainda não dá para gerar o PDF.", erros.

## 13. Fora de escopo

Compartilhamento direto, envio por e-mail/WhatsApp, assinatura digital, protocolo online, peticionamento, pré-visualização no navegador, OCR, edição do PDF e promessa de deferimento. O PDF é um modelo para a família preencher e entregar (D10).
