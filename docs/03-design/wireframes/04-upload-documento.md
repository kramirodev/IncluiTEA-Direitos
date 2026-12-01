# Tela 4 - Upload de documento

> RF07 · RN11, RN15 · `design-system.md` §6.2, §6.4, §6.6, §6.10, §6.13
> Rota proposta: `/pedidos/{id}/documentos/enviar` (a confirmar em T-027). Um arquivo por envio.

## 1. Objetivo

Enviar um documento com o mínimo de metadados, deixando claro **o que é aceito, o que vai acontecer e como corrigir** quando o arquivo não serve. O erro nunca pode ser um beco sem saída.

## 2. Hierarquia

1. "Voltar ao checklist" (contexto de retorno)
2. `h1` "Enviar documento" + para quem/qual benefício
3. Tipo do documento
4. Arquivo + limites
5. Metadados (emissor, data, validade)
6. Ação principal
7. Resultado do envio

## 3. Estrutura em 360 px - vazio

```text
+--------------------------------------+
| <- Voltar ao checklist               |
+--------------------------------------+
|                                      |
|  Enviar documento                    |
|  Para M.S. · BPC (Benefício de       |
|  Prestação Continuada)               |
|                                      |
|  (i) Informação orientativa.         |
|  Regra vigente em 01/12/2026.        |
|                                      |
|  Qual documento?                     |
|  +--------------------------------+  |
|  | Laudo médico                 v |  |
|  +--------------------------------+  |
|  Escolha o nome que está no          |
|  checklist. [Ver o checklist]        |
|                                      |
|  Arquivo                             |
|  +--------------------------------+  |
|  |       Escolher arquivo         |  |
|  +--------------------------------+  |
|  PDF, JPG ou PNG. Até 10 MB.         |
|                                      |
|  Sobre o documento                   |
|                                      |
|  Quem emitiu?                        |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|  Exemplo: Hospital Municipal.        |
|                                      |
|  Data do documento                   |
|  +--------------------------------+  |
|  |  /  /                          |  |
|  +--------------------------------+  |
|  Exemplo: 12/03/2026.                |
|                                      |
|  Vale até (opcional)                 |
|  +--------------------------------+  |
|  |  /  /                          |  |
|  +--------------------------------+  |
|  Deixe em branco se não tiver        |
|  validade.                           |
|                                      |
|  +--------------------------------+  |
|  |        Enviar documento        |  |  <- acento
|  +--------------------------------+  |
+--------------------------------------+
```

- O contexto "Para M.S. · BPC (Benefício de Prestação Continuada)" expande a sigla na primeira aparição. Sem nome completo da criança (RN18).
- Se a tela for aberta pelo checklist, o tipo vem selecionado; se for aberta direto, o select começa em "Escolha o documento." e não deixa enviar sem escolha.
- "Escolher arquivo" é botão secundário; o input de arquivo é acessível por teclado e por leitor de tela. **Arrastar não é obrigatório** (SC 2.5.7).
- "Até 10 MB" vem da configuração do backend (DSN-10); se o limite mudar, o texto muda junto.
- Os metadados ficam sob "Sobre o documento", um grupo só. O envio é uma tarefa, não um questionário; ainda assim, são 3 campos no máximo.
- "Vale até" é opcional e tem instrução explícita; não use "validade" sem explicar.

## 4. Estrutura - arquivo escolhido

```text
|  Arquivo                             |
|  +--------------------------------+  |
|  |       Trocar arquivo           |  |
|  +--------------------------------+  |
|                                      |
|  laudo-2026.pdf                      |
|  2,1 MB · PDF                        |
|  [Remover]                           |
```

- Nome em 18/600; tamanho e tipo em 14,4/`ink-2`; "Remover" é botão de texto `danger` de 44 px.
- "Trocar arquivo" reabre o seletor; não apaga os metadados já preenchidos.
- Remover abre confirmação (ver §8); não remove no primeiro toque.

## 5. Estrutura - enviando

```text
|  Enviando... 45%                     |
|  [==========------------]            |
|  [Cancelar envio]                    |
|                                      |
|  laudo-2026.pdf                      |
|  2,1 MB · PDF                        |
```

- Barra determinada de 8 px; percentual em texto; anúncio a cada 10% via `aria-live="polite"`; `role="progressbar"` com `aria-valuenow`.
- "Cancelar envio" é botão de texto de 44 px; cancela sem apagar os metadados e mostra "Envio cancelado. Você pode tentar de novo.".
- O botão primário não fica ao lado de "Cancelar" durante o envio; a barra ocupa o lugar da ação para não haver dois caminhos.

## 6. Estrutura - enviado

```text
|  (v) Documento enviado               |
|  Laudo médico · Em análise           |
|  Você não precisa fazer mais nada    |
|  agora.                              |
|                                      |
|  +--------------------------------+  |
|  |      Voltar ao checklist       |  |  <- acento
|  +--------------------------------+  |
|  [Enviar outro documento]            |
|                                      |
|  (i) O órgão analisa o pedido.        |
|  O envio não garante aceite.          |
```

- O formulário é substituído pelo resultado; não deixe os dois na tela.
- "Voltar ao checklist" é o único acento; "Enviar outro documento" é secundário e reinicia o formulário vazio.
- A frase "não garante aceite" evita promessa (RN12).

## 7. Erros e como corrigir

| Situação | Mensagem | Ação |
|---|---|---|
| Nenhum arquivo | "Escolha um arquivo para enviar." | foco no botão de arquivo |
| Tipo não aceito | "Este arquivo não é PDF, JPG ou PNG. Escolha outro." | mantém metadados |
| Acima do limite | "O arquivo tem mais de 10 MB. Escolha um arquivo menor." | mantém metadados |
| Arquivo corrompido | "Não conseguimos abrir este arquivo. Tente outro ou tire uma foto nova." | mantém metadados |
| Data futura | "A data do documento não pode ser depois de hoje." | foco na data |
| Validade anterior | "A validade não pode ser antes da data do documento." | foco na validade |
| Emissor vazio | "Digite quem emitiu o documento. Exemplo: Hospital Municipal." | foco no emissor |
| Duplicado | "Este documento já está neste pedido. [Ver o checklist]" | link para o checklist |
| Rede caiu | "O arquivo não foi enviado. Confira a internet e escolha o arquivo de novo." | mantém metadados; arquivo pode precisar ser reescolhido |
| Sessão expirou | Diálogo "Entre de novo para enviar este documento." | após entrar, volta ao formulário |

- O erro aparece **acima do botão**, junto ao campo que o causou, com ícone + texto; nunca só borda vermelha.
- Se houver mais de um erro, um resumo `role="alert"` no topo lista os campos; o foco vai para o resumo.
- O arquivo e os metadados permanecem quando possível; não obrigue a redigitar (SC 3.3.7).

## 8. Confirmação de remoção

```text
+--------------------------------+
| Remover este arquivo?          |
| Você pode escolher outro       |
| depois.                        |
|                                |
| [== Manter arquivo ==]         |
| [Remover]                      |  <- danger, texto
+--------------------------------+
```

- A ação segura é a primária; a destrutiva é a segunda, em texto `danger`.
- `Esc` mantém; foco volta ao botão que abriu.

## 9. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Instruções de tipo/tamanho e formulário sem arquivo; "Enviar documento" ativo e valida no toque. |
| **Carregando** | Barra determinada + percentual + cancelar; campos legíveis, não apagados. |
| **Erro** | Mensagem específica + correção; resumo se múltiplos; foco no erro. |
| **Sucesso** | Bloco de resultado substitui o formulário; "Voltar ao checklist" como acento. |

## 10. Acessibilidade

- `<label for>` no input de arquivo; o botão visível pode ser um `<label>` estilizado, com foco no input real.
- `accept=".pdf,.jpg,.jpeg,.png"` ajuda o seletor, mas **não** substitui a validação de tipo real no servidor (RN11).
- O nome do arquivo escolhido é anunciado em `aria-live="polite"`.
- A barra de progresso tem nome acessível "Enviando documento" e `aria-valuetext="45 por cento"`.
- Datas com `time datetime`; o eco em dd/mm/aaaa é texto, não placeholder.
- O botão "Remover" tem 44 px e não fica colado em "Trocar" (8 px de separação).
- A 200% de zoom, o formulário cresce; nada de altura fixa em área de texto.

## 11. Responsivo

- **>= 600 px:** formulário de 560 px; "Escolher arquivo" não ocupa a largura toda; o resultado mantém a mesma coluna.
- **>= 960 px:** app centrado em 720 px; sem pré-visualização lateral do arquivo (não há renderização de PDF no cliente).
- Sem câmera embutida: o seletor do sistema pode oferecer câmera, mas o produto não promete nem exige.

## 12. Copy

`copy.md` §6.4. Textos-chave: "Enviar documento", "Qual documento?", "Escolher arquivo", "PDF, JPG ou PNG. Até 10 MB.", "Quem emitiu?", "Data do documento", "Vale até (opcional)", "Enviar documento", "Documento enviado", erros específicos.

## 13. Fora de escopo

OCR, leitura automática do laudo, pré-visualização do PDF, múltiplos arquivos no mesmo envio, arrastar como único caminho, câmera embutida e edição de documento já enviado (fica no checklist/detalhe, fora desta rodada).
