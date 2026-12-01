# Design System - IncluiTEA-Direitos

> **Versão** 1.0 · **Data** 01/12/2026 · **Tarefa** T-030
> **Dono** design-ux · **Status** proposta para aval do supervisor
> **Arquivos desta entrega** `design-system.md`, `app/static/css/tokens.css`, `wireframes/`, `copy.md`
> **Escopo** telas do responsável legal (RF01-RF15, RF18). As telas de administração (RF16, RF17) ficam para rodada própria e herdam estes tokens, sem PII por decisão (RN17).

Este documento é **normativo** para a aparência. Em conflito: RF/RN vencem sobre comportamento; `copy.md` vence sobre palavras; este arquivo vence sobre cor, tipo, espaço, forma e movimento. Nenhum valor visual deve ser escrito à mão em template: todo valor vem de `tokens.css`.

---

## 0. Em uma frase

**O IncluiTEA-Direitos deve parecer um documento de família bem composto — papel quente, tinta firme, uma ação por tela — e não um app de bem-estar.**

Quatro princípios, nesta ordem:

1. **Dignidade não é enfeite.** Nada de mascote, fonte arredondada, tom de "mamãe", confete ou recompensa. A pessoa está resolvendo um problema do Estado; o produto a trata como adulta.
2. **Uma decisão por tela.** Cada tela responde "o que eu faço agora?" com uma única ação preenchida. O resto é leitura, contexto ou navegação.
3. **O produto explica; o órgão decide.** A interface nunca promete deferimento, nunca diagnostica e nunca esconde a data da regra que usou (RN12).
4. **Economia de atenção e de dados.** Sem imagem decorativa, sem animação de vaidade, sem campo que não muda a decisão. Isso é respeito e é desempenho em 3G (RNF08).

---

## 1. Direção visual

### 1.1 O que o produto é

Uma **pasta de documentos com prazos**. A metáfora não é "diário de saúde", é **ficha, requerimento, relação de documentos, protocolo**. Por isso: títulos serifados, corpo sans, réguas finas, números tabulares, margens generosas, nenhum brilho.

### 1.2 Referências e anti-referências

| Serve de referência | Não copiar | Por quê |
|---|---|---|
| Tipografia editorial de documento impresso: título serifado, texto sans, entrelinha aberta | Dashboard de saúde com cards pastel e ícones em círculo | O primeiro informa; o segundo tranquiliza sem informar |
| Ficha de posto de saúde, caderno, requerimento em papel | Gradiente teal, glassmorphism, "hero" com foto de criança | Decoram e custam dados; a foto de criança é risco ético e de privacidade |
| Sinalização pública: alto contraste, palavra + símbolo | Mascote, emoji, confete, "Você conseguiu!" | Infantiliza um problema adulto |
| Uma cor de tinta e uma de destaque, como carimbo | Duas ou três cores competindo por atenção | A pessoa precisa saber onde tocar |
| Texto como imagem principal | Ilustração de criança autista, cena de terapia, família genérica | Estereotipa, expõe e não ajuda a decidir |

**Não imitar documento oficial.** Nada de brasão, selo, faixa verde-amarela, header que pareça gov.br. O produto é um projeto acadêmico e precisa dizer isso no rodapé, sem parecer órgão público.

### 1.3 Regras invioláveis

| # | Regra | Verificação |
|---|---|---|
| 1 | **Uma cor de destaque por tela**, só na ação principal preenchida | Contar elementos com `--color-accent` na tela: no máximo 1 preenchimento |
| 2 | **Cor nunca é o único sinal** | Todo estado tem ícone + palavra; todo link tem sublinhado ou contexto |
| 3 | **Nada decorativo** | Se o elemento não ajuda a decidir, conferir ou navegar, sai |
| 4 | **Alvo de toque de 44 × 44 px** | Medir a área clicável, não o desenho |
| 5 | **Corpo em 18 px** e uma pergunta por tela | Inspeção a 360 px e com fonte em 200% |
| 6 | **Sem promessa e sem diagnóstico** | Revisão de copy + aviso orientativo em toda tela de benefício |
| 7 | **Sem gradiente, sem blur, sem vidro** | Busca por `gradient`, `backdrop-filter`, `filter: blur` no CSS |
| 8 | **Nenhum ícone sem função** | Cada SVG tem `aria-hidden` e um texto ao lado, ou nome acessível e ação |

### 1.4 Barreira do público -> decisão de design

| Barreira real | Decisão | Onde aparece |
|---|---|---|
| Baixo letramento digital | Uma pergunta por tela, rótulo acima do campo, exemplo no texto de ajuda, botão com verbo | Wizard, upload, login |
| Celular antigo e 3G | Sem foto/ilustração, 2 arquivos de fonte, CSS de tokens enxuto, nenhum vídeo | Global |
| Medo de golpe e de expor o filho | Aviso "não é do governo", versão da regra visível, nenhuma foto, nenhum compartilhamento | Rodapé, PDF |
| Cansaço e fila de espera | Progresso nomeado, rascunho salvo, retomada, "Salvar e sair" | Wizard, painel |
| Dignidade | Serif editorial, sentence case, zero diminutivo, zero emoji | Global |
| Visão e audição | Contraste medido, foco visível, fonte ampliável, leitor de tela | Global |

---

## 2. Cor

### 2.1 Modelo e construção

A paleta é escrita em **OKLCH** (L = luminosidade perceptual 0-1, C = croma, H = matiz). Vantagens para este projeto: L previsível para contraste, neutros sem o cinza azulado de app de tecnologia, e ajuste de tema escuro sem "inverter" cores.

| Família | Matiz (H) | Papel | Croma máxima |
|---|---|---|---|
| Marca — verde-azulado profundo | 190 | identidade, link, progresso, informação | 0.085 |
| Acento — terracota | 45 (claro) / 55 (escuro) | **apenas** a ação principal | 0.135 |
| Neutros quentes | 60-85 | papel, superfície, tinta, linha | 0.022 |
| Sucesso | 150-152 | concluído, aprovado | 0.100 |
| Alerta | 72-80 | prazo, pendência | 0.105 |
| Erro | 25 | erro, negado, ação destrutiva | 0.160 |

Regras de construção:

- **Nenhum gradiente.** Preenchimento chapado. Gradiente só existiria para representar dado (não há gráfico no escopo).
- **Nenhum blur/glass.** Sobreposição usa `--color-overlay` chapado com alfa; diálogo é superfície opaca.
- **Hex é fallback, não fonte.** O `tokens.css` declara o hex e troca por OKLCH dentro de `@supports (color: oklch(0 0 0))`, para Android antigo não herdar transparente.
- **Croma é limitado ao gamut sRGB.** O hex ao lado é o resultado já dentro do gamut; onde houve redução, a diferença é imperceptível e não altera a razão em mais de 0,01. Nenhuma cor "quase fora" depende do monitor.

### 2.2 Tema claro — primitivas

| Token | OKLCH | Hex | Papel | Onde pode aparecer |
|---|---|---|---|---|
| `--color-paper` | `oklch(0.974 0.008 85)` | `#F9F6F0` | fundo da página | body, área atrás do app no desktop |
| `--color-surface` | `oklch(0.995 0.004 85)` | `#FFFDFA` | superfície elevada | cartão, campo, diálogo |
| `--color-surface-2` | `oklch(0.947 0.011 82)` | `#F1EDE5` | fundo afundado | skeleton, hover de secundário, selo neutro |
| `--color-line` | `oklch(0.880 0.014 82)` | `#DCD7CD` | divisória decorativa | entre linhas de lista; **nunca** limite de campo |
| `--color-line-strong` | `oklch(0.620 0.020 80)` | `#8D8579` | limite de controle | borda de campo, botão secundário, checkbox |
| `--color-ink` | `oklch(0.235 0.016 60)` | `#241C17` | tinta principal | títulos, corpo, rótulo |
| `--color-ink-2` | `oklch(0.435 0.018 62)` | `#594F47` | tinta secundária | ajuda, metadado, texto de apoio |
| `--color-ink-disabled` | `oklch(0.600 0.014 70)` | `#867F77` | texto desativado | só controle inativo; nunca informação |
| `--color-brand` | `oklch(0.400 0.068 190)` | `#035350` | marca | link, ícone informativo, progresso, seleção |
| `--color-brand-strong` | `oklch(0.320 0.060 190)` | `#003C39` | marca pressionada | hover de link, texto sobre `brand-soft` |
| `--color-brand-soft` | `oklch(0.930 0.022 190)` | `#D8EDEB` | tinta de marca diluída | fundo de aviso informativo, item selecionado |
| `--color-brand-on-soft` | `oklch(0.320 0.060 190)` | `#003C39` | texto sobre marca diluída | aviso informativo |
| `--color-accent` | `oklch(0.550 0.135 45)` | `#B05323` | **ação principal** | preenchimento do único botão primário |
| `--color-accent-strong` | `oklch(0.470 0.130 42)` | `#943B12` | ação pressionada | hover/pressed do primário |
| `--color-accent-soft` | `oklch(0.950 0.025 55)` | `#FDEBDF` | realce de contexto | no máximo 1 bloco que explica a ação principal |
| `--color-on-accent` | `oklch(1 0 0)` | `#FFFFFF` | texto sobre ação | rótulo do primário |
| `--color-on-brand` | `oklch(1 0 0)` | `#FFFFFF` | texto sobre marca | uso raro; não há botão cheio de marca |
| `--color-success` | `oklch(0.430 0.095 152)` | `#1D5E35` | sucesso | ícone + texto "Aprovado", "Pronto" |
| `--color-success-soft` | `oklch(0.940 0.030 150)` | `#DEF1E1` | fundo de sucesso | selo e aviso de sucesso |
| `--color-warning` | `oklch(0.500 0.105 72)` | `#875806` | atenção | prazo, pendência, vencimento |
| `--color-warning-soft` | `oklch(0.950 0.035 80)` | `#FBEDD5` | fundo de atenção | selo e aviso de pendência |
| `--color-danger` | `oklch(0.470 0.160 25)` | `#A12628` | erro | erro, negado, remover |
| `--color-danger-soft` | `oklch(0.950 0.025 25)` | `#FFE9E6` | fundo de erro | aviso de erro, selo negado |
| `--color-focus` | `oklch(0.235 0.016 60)` | `#241C17` | anel de foco | outline de qualquer elemento focável |
| `--color-overlay` | `oklch(0.180 0.020 60 / 0.55)` | `#180F09` a 55% | véu de diálogo | atrás de diálogo |

### 2.3 Tema escuro — primitivas

O escuro é **marrom-preto quente**, não cinza-azulado e não `#000`. Superfícies sobem por tom; a sombra quase não desenha (ver §5).

| Token | OKLCH | Hex | Papel |
|---|---|---|---|
| `--color-paper` | `oklch(0.165 0.012 65)` | `#120D09` | fundo |
| `--color-surface` | `oklch(0.205 0.014 65)` | `#1C1610` | cartão, campo |
| `--color-surface-2` | `oklch(0.255 0.015 65)` | `#28211B` | afundado, skeleton |
| `--color-line` | `oklch(0.320 0.015 65)` | `#38312B` | divisória decorativa |
| `--color-line-strong` | `oklch(0.540 0.020 65)` | `#776D63` | limite de controle |
| `--color-ink` | `oklch(0.950 0.012 85)` | `#F2EEE6` | texto principal (não branco puro) |
| `--color-ink-2` | `oklch(0.785 0.015 85)` | `#BDB8AE` | texto secundário |
| `--color-ink-disabled` | `oklch(0.560 0.012 75)` | `#79746D` | desativado |
| `--color-brand` | `oklch(0.820 0.085 185)` | `#81D6CB` | link, progresso |
| `--color-brand-strong` | `oklch(0.900 0.070 185)` | `#A9EEE4` | hover |
| `--color-brand-soft` | `oklch(0.270 0.030 190)` | `#132B2A` | fundo informativo |
| `--color-brand-on-soft` | `oklch(0.860 0.075 185)` | `#98E2D7` | texto sobre informativo |
| `--color-accent` | `oklch(0.760 0.125 55)` | `#EE9B5F` | ação principal |
| `--color-accent-strong` | `oklch(0.830 0.110 58)` | `#FDB57E` | hover/pressed |
| `--color-accent-soft` | `oklch(0.280 0.040 50)` | `#392316` | realce de contexto |
| `--color-on-accent` | `oklch(0.200 0.020 50)` | `#1E130E` | texto sobre ação |
| `--color-on-brand` | `oklch(0.200 0.020 50)` | `#1E130E` | texto sobre marca |
| `--color-success` | `oklch(0.800 0.100 150)` | `#8ED09C` | sucesso |
| `--color-success-soft` | `oklch(0.260 0.035 150)` | `#17291B` | fundo de sucesso |
| `--color-warning` | `oklch(0.840 0.100 80)` | `#EDC47D` | atenção |
| `--color-warning-soft` | `oklch(0.270 0.040 80)` | `#31240E` | fundo de atenção |
| `--color-danger` | `oklch(0.780 0.110 25)` | `#F69B94` | erro |
| `--color-danger-soft` | `oklch(0.270 0.040 25)` | `#381E1C` | fundo de erro |
| `--color-focus` | `oklch(0.950 0.012 85)` | `#F2EEE6` | anel de foco |
| `--color-overlay` | `oklch(0.100 0.010 60 / 0.72)` | `#050302` a 72% | véu de diálogo |

### 2.4 Cotas de cor — a regra de "uma cor de destaque por tela"

**Acento é ação, não personalidade.** Ele não decora, não destaca título e não marca status. Ele só existe no preenchimento do **único controle primário da tela**.

| Elemento | Cor permitida | Proibido |
|---|---|---|
| Botão primário | `accent` (hover `accent-strong`, texto `on-accent`) | `brand` como preenchimento de botão; dois botões `accent` |
| Botão secundário | `surface` + borda `line-strong` + texto `ink` | preenchimento colorido |
| Botão de texto / link de ação | `brand` com sublinhado | `accent` em link |
| Link no corpo | `brand`, sublinhado | `accent`, cor sem sublinhado |
| Progresso | trilho `surface-2`, preenchimento `brand` | `accent` no progresso |
| Selo de status | fundo `*-soft` + texto `*` + ícone | preenchimento forte, pílula colorida, só cor |
| Aviso informativo | `brand-soft` + `brand-on-soft` | `accent-soft` como aviso padrão |
| Aviso de atenção / erro / sucesso | `warning`/`danger`/`success` + soft correspondente | usar `accent` como alarme |
| Campo em foco | anel `focus` | borda `accent` |
| Divisória | `line` (decorativa) | `line` como borda de campo |
| Fundo de página | `paper` | gradiente, textura, foto |

**Se a ação principal não estiver disponível**, o acento passa para a **próxima ação útil** (ex.: "Enviar documento que falta"), e o botão bloqueado fica neutro com o motivo ao lado. **Nunca** deixe dois acentos na tela para "equilibrar".

**Cores de estado não contam como cor de destaque** porque (a) nunca preenchem botão, (b) sempre vêm com ícone e palavra, (c) só aparecem no contexto do estado. Ainda assim, uma tela não deve ter, ao mesmo tempo, alerta de erro e alerta de atenção competindo: o mais grave fica no topo e o outro vira texto.

### 2.5 Estados do pedido -> cor, ícone e palavra

O estado técnico (RN01) não vai para a tela. A tela usa a palavra comum e, na primeira aparição, o termo legal entre parênteses.

| Estado técnico | Rótulo na tela | Cor | Ícone | Ação oferecida |
|---|---|---|---|---|
| `RASCUNHO` | Em preenchimento | neutro (`surface-2` + `ink-2`) | nenhum | Continuar |
| `PENDENTE` | Falta documento | `warning` + `warning-soft` | `alert-triangle` | Ver o que falta |
| `EM_ANALISE` | Em análise | `brand` + `brand-soft` | `clock` | Nenhuma (só acompanhar) |
| `CONCLUIDO` | Pronto para entregar | `success` + `success-soft` | `check` | Baixar PDF |
| `DEFERIDO` | Aprovado (deferido) | `success` + `success-soft` | `check` | Guardar comprovante |
| `INDEFERIDO` | Negado (indeferido) | `danger` + `danger-soft` | `x-circle` | Ver recurso / Defensoria |

O prazo de recurso é um **segundo dado**, não um segundo estado: aparece como linha `warning` com `clock` e "Faltam 9 dias · até 12/03/2026". Depois do vencimento, vira `danger` com "O prazo terminou" e a ação muda para Defensoria/MP (RN10), sem prometer resultado.

### 2.6 Contraste medido (WCAG 2.2, SC 1.4.3 e 1.4.11)

**Método.** As cores OKLCH foram convertidas para OKLab, depois para sRGB linear, com redução de croma quando fora do gamut; a razão usa a luminância relativa da WCAG 2.x: `(L1 + 0.05) / (L2 + 0.05)`. Medição em 2026-12-01. O hex ao lado permite reproduzir em qualquer verificador; a diferença de arredondamento é menor que 0,01.

**Meta.** Texto normal: 4,5:1. Texto grande (>= 24 px, ou >= 18,66 px em negrito): 3:1. Limite de controle e indicador: 3:1. O produto adota 4,5:1 para **todo** texto, inclusive o grande, e reserva 3:1 para componentes.

#### Texto normal — tema claro

| Primeiro plano | Fundo | Hex | Razão | Mínimo | Uso |
|---|---|---|---|---|---|
| `ink` | `paper` | `#241C17` / `#F9F6F0` | **15,50:1** | 4,5 | corpo e título na página |
| `ink` | `surface` | `#241C17` / `#FFFDFA` | **16,48:1** | 4,5 | texto em cartão |
| `ink` | `surface-2` | `#241C17` / `#F1EDE5` | **14,31:1** | 4,5 | texto em bloco afundado |
| `ink-2` | `paper` | `#594F47` / `#F9F6F0` | **7,39:1** | 4,5 | ajuda, metadado |
| `ink-2` | `surface` | `#594F47` / `#FFFDFA` | **7,85:1** | 4,5 | ajuda em cartão |
| `ink-2` | `surface-2` | `#594F47` / `#F1EDE5` | **6,82:1** | 4,5 | metadado em bloco afundado |
| `brand` | `paper` | `#035350` / `#F9F6F0` | **8,25:1** | 4,5 | link |
| `brand` | `surface` | `#035350` / `#FFFDFA` | **8,77:1** | 4,5 | link em cartão |
| `brand-on-soft` | `brand-soft` | `#003C39` / `#D8EDEB` | **10,14:1** | 4,5 | aviso informativo |
| `ink-2` | `brand-soft` | `#594F47` / `#D8EDEB` | **6,54:1** | 4,5 | texto secundário sobre informativo |
| `on-accent` | `accent` | `#FFFFFF` / `#B05323` | **5,13:1** | 4,5 | rótulo do botão primário |
| `on-accent` | `accent-strong` | `#FFFFFF` / `#943B12` | **7,23:1** | 4,5 | primário em hover/pressed |
| `success` | `paper` | `#1D5E35` / `#F9F6F0` | **7,19:1** | 4,5 | "Aprovado" |
| `success` | `success-soft` | `#1D5E35` / `#DEF1E1` | **6,56:1** | 4,5 | selo de sucesso |
| `warning` | `paper` | `#875806` / `#F9F6F0` | **5,69:1** | 4,5 | prazo, pendência |
| `warning` | `warning-soft` | `#875806` / `#FBEDD5` | **5,29:1** | 4,5 | selo de atenção |
| `danger` | `paper` | `#A12628` / `#F9F6F0` | **6,88:1** | 4,5 | erro, "Negado" |
| `danger` | `danger-soft` | `#A12628` / `#FFE9E6` | **6,36:1** | 4,5 | selo e aviso de erro |
| `ink` | `accent-soft` | `#241C17` / `#FDEBDF` | **14,37:1** | 4,5 | bloco de contexto da ação |

#### Texto normal — tema escuro

| Primeiro plano | Fundo | Hex | Razão | Mínimo | Uso |
|---|---|---|---|---|---|
| `ink` | `paper` | `#F2EEE6` / `#120D09` | **16,67:1** | 4,5 | corpo e título |
| `ink` | `surface` | `#F2EEE6` / `#1C1610` | **15,50:1** | 4,5 | texto em cartão |
| `ink` | `surface-2` | `#F2EEE6` / `#28211B` | **13,66:1** | 4,5 | texto em bloco afundado |
| `ink-2` | `paper` | `#BDB8AE` / `#120D09` | **9,80:1** | 4,5 | ajuda, metadado |
| `ink-2` | `surface` | `#BDB8AE` / `#1C1610` | **9,12:1** | 4,5 | ajuda em cartão |
| `ink-2` | `surface-2` | `#BDB8AE` / `#28211B` | **8,03:1** | 4,5 | metadado em bloco afundado |
| `brand` | `paper` | `#81D6CB` / `#120D09` | **11,44:1** | 4,5 | link |
| `brand` | `surface` | `#81D6CB` / `#1C1610` | **10,64:1** | 4,5 | link em cartão |
| `brand-strong` | `paper` | `#A9EEE4` / `#120D09` | **14,70:1** | 4,5 | link em hover |
| `brand-on-soft` | `brand-soft` | `#98E2D7` / `#132B2A` | **10,03:1** | 4,5 | aviso informativo |
| `ink-2` | `brand-soft` | `#BDB8AE` / `#132B2A` | **7,57:1** | 4,5 | texto secundário sobre informativo |
| `on-accent` | `accent` | `#1E130E` / `#EE9B5F` | **8,18:1** | 4,5 | rótulo do botão primário |
| `success` | `paper` | `#8ED09C` / `#120D09` | **10,72:1** | 4,5 | "Aprovado" |
| `success` | `success-soft` | `#8ED09C` / `#17291B` | **8,54:1** | 4,5 | selo de sucesso |
| `warning` | `paper` | `#EDC47D` / `#120D09` | **11,72:1** | 4,5 | prazo, pendência |
| `warning` | `warning-soft` | `#EDC47D` / `#31240E` | **9,18:1** | 4,5 | selo de atenção |
| `danger` | `paper` | `#F69B94` / `#120D09` | **9,22:1** | 4,5 | erro, "Negado" |
| `danger` | `danger-soft` | `#F69B94` / `#381E1C` | **7,31:1** | 4,5 | selo e aviso de erro |
| `ink` | `accent-soft` | `#F2EEE6` / `#392316` | **12,75:1** | 4,5 | bloco de contexto da ação |

#### Texto grande — verificação de 3:1 (SC 1.4.3)

Texto grande é >= 24 px, ou >= 18,66 px com peso >= 700. Na prática, todos os tokens de texto já passam de 4,5:1, então o critério de 3:1 é atendido com folga. A tabela registra os pares em que o texto grande realmente aparece:

| Par | Claro | Escuro | Mínimo | Situação |
|---|---|---|---|---|
| `ink` sobre `paper` | 15,50:1 | 16,67:1 | 3,0 | passa |
| `brand` sobre `paper` (link em h1) | 8,25:1 | 11,44:1 | 3,0 | passa |
| `ink-2` sobre `paper` (subtítulo) | 7,39:1 | 9,80:1 | 3,0 | passa |
| `on-accent` sobre `accent` (rótulo de 18 px/600 não conta como grande) | 5,13:1 | 8,18:1 | 4,5 (normal) | passa |
| `warning` sobre `paper` (prazo em destaque) | 5,69:1 | 11,72:1 | 3,0 | passa |

**Nenhum texto usa 3:1 como desculpa.** O piso do produto é 4,5:1; 3:1 fica reservado a borda, ícone e indicador.

#### Componentes e limites — 3:1 (SC 1.4.11)

| Elemento | Claro | Escuro | Mínimo | Situação |
|---|---|---|---|---|
| Borda de campo `line-strong` / `paper` | 3,38:1 | 3,80:1 | 3,0 | passa |
| Borda de campo `line-strong` / `surface` | 3,59:1 | 3,53:1 | 3,0 | passa |
| Borda de campo `line-strong` / `surface-2` | 3,12:1 | 3,11:1 | 3,0 | passa |
| Botão primário `accent` / `paper` (limite do controle) | 4,76:1 | 8,68:1 | 3,0 | passa |
| Botão primário `accent` / `surface` (limite do controle) | 5,05:1 | 8,08:1 | 3,0 | passa |
| Progresso `brand` / trilho `surface-2` | 7,62:1 | 9,38:1 | 3,0 | passa |
| Ícone de erro `danger` / `paper` | 6,88:1 | 9,22:1 | 3,0 | passa |
| Anel de foco `focus` / `paper` | 15,50:1 | 16,67:1 | 3,0 | passa |

**Limites conhecidos e por que são aceitáveis:**

| Caso | Razão | Decisão |
|---|---|---|
| `ink-disabled` / `paper` | 3,67:1 (claro) / 4,14:1 (escuro) | Só controle inativo; SC 1.4.3 isenta componente desativado. Nunca carrega informação necessária. |
| `ink-disabled` / `surface-2` | 3,39:1 nos dois temas | Mesmo caso: botão desativado. O motivo do bloqueio vai em `ink-2`, fora do botão. |
| Anel de foco desenhado direto sobre `accent` | 3,26:1 (claro) / 1,92:1 (escuro) | **Proibido desenhar sem afastamento.** O foco usa `outline` de 2 px com `outline-offset` de 2 px; o anel encosta no papel, não no acento. |
| `line` / `paper` | 1,33:1 (claro) | Divisória puramente decorativa; não identifica controle nem transmite informação. Borda de campo usa `line-strong`. |
| Acento `#B05323` e erro `#A12628` | matizes próximos (45 e 25) | São parecidos de propósito? Não. O erro nunca preenche botão e sempre tem ícone + palavra; o acento só aparece no botão primário. Se o teste de campo mostrar confusão, escureça o erro para matiz 15 e refaça a tabela. |

---

## 3. Tipografia

### 3.1 Famílias

| Papel | Fonte | Por quê | Fallback |
|---|---|---|---|
| Display (h1, h2, marca) | **Literata** | Serifada humanista, serifas firmes, desenhada para leitura em tela; dá peso de documento sem virar "jornal". Cobre acentos do português. | `"Iowan Old Style", "Palatino Linotype", "Book Antiqua", Georgia, serif` |
| Corpo e interface | **Public Sans** | Sans humanista de serviço público: formas simples, boa altura de x, números claros; não é a sans padrão de template (Inter/Roboto). | `"Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif` |

- **Duas famílias, nada de terceira.** Não usar mono no produto; números de protocolo usam `font-variant-numeric: tabular-nums` no corpo.
- **Serif só a partir de 22,5 px.** Abaixo disso (rótulo, botão, ajuda), serifa perde clareza em tela barata. h3 é sans 600.
- **Itálico não é ênfase.** Ênfase é peso 600; itálico só em citação legal, se houver.
- **Sem caixa-alta.** Nada de `text-transform: uppercase` em rótulo, botão ou selo. O token `--tracking-caps` existe para um overline raro e não é usado na v1.

### 3.2 Escala 1.25, base 18 px

Razão de 1,25 entre passos, ancorada em 18 px (corpo). Em `rem`, para acompanhar a fonte ampliada do navegador.

| Token | rem | px (raiz 16) | Entrelinha | Peso | Uso |
|---|---|---|---|---|---|
| `--text-xs` | 0.9000 | 14,4 | 1,45 | 400/600 | ajuda, metadado, legenda, selo |
| `--text-base` | 1.1250 | 18,0 | 1,55 | 400/600 | corpo, rótulo, botão, link |
| `--text-md` | 1.4063 | 22,5 | 1,35 | 600 | h3, título de estado vazio, título de diálogo |
| `--text-lg` | 1.7578 | 28,1 | 1,20 | 600 | h2 de seção |
| `--text-xl` | 2.1973 | 35,2 | 1,15 | 600 | h1 no celular |
| `--text-2xl` | 2.7466 | 43,9 | 1,08 | 600 | h1 a partir de 600 px |
| `--text-3xl` | 3.4332 | 54,9 | 1,08 | 600 | material de apoio; **não usar no app** |

Regras:

1. **Uma `h1` por tela.** É o título da tarefa, não o nome do produto. O nome do produto fica no header, em 22,5 px serif.
2. **Sentence case sempre.** "Enviar documento", não "Enviar Documento".
3. **Medida de 62 caracteres** no texto corrido (`--layout-prose`). No celular, 320 px de conteúdo dão cerca de 35-38 caracteres, o que é adequado.
4. **Nada justificado.** Alinhamento à esquerda, com `text-wrap: pretty` quando suportado.
5. **Não quebrar palavra com hífen** (`hyphens: manual`); em 320 px, prefira frase curta a palavra partida.
6. **Números tabulares** em datas, valores e contadores: `font-variant-numeric: tabular-nums`.
7. **Não use 12 px.** O menor tamanho do produto é 14,4 px, e só para apoio; informação essencial fica em 18 px.
8. **Links sublinhados** no corpo. Em navegação (header, "Voltar"), o contexto e a posição já identificam; ainda assim, `hover` e `focus` mostram sublinhado.
9. **Títulos de até 2 linhas a 360 px.** Se passar, o título está longo: corte para a próxima etapa ou reescreva (ver `copy.md`).
10. **Sem sombra de texto, sem contorno, sem gradiente em texto.**

### 3.3 Carregamento das fontes

- **Auto-hospedar** os arquivos em `app/static/fonts/` (fora do escopo desta tarefa criar os binários): Literata 400/600 e Public Sans 400/600/700, variáveis, subset latin + latin-ext.
- **Não usar Google Fonts CDN**: adiciona conexão de terceiro em 3G e transfere IP do usuário a terceiro (LGPD). Decisão DSN-01 em §14.
- `font-display: swap`; pré-carregar **somente** o corpo 400. Sem FOIT, sem texto invisível.
- Orçamento: **<= 120 KB** de woff2 no total. Se estourar, corte Literata para um peso e mantenha o fallback Georgia.
- Sem `size-adjust` obrigatório; o fallback é aceitável porque a hierarquia não depende de métrica exata.

---

## 4. Espaço e layout

### 4.1 Escala de 4 px

| Token | px | Uso típico |
|---|---|---|
| `--space-1` | 4 | espaço entre ícone e texto, ajuste fino |
| `--space-2` | 8 | rótulo -> campo, ajuda -> campo, selo interno |
| `--space-3` | 12 | entre checkbox e rótulo, padding de selo |
| `--space-4` | 16 | padding de aviso, gap entre botões empilhados |
| `--space-5` | 20 | gutter no celular, padding de cartão |
| `--space-6` | 24 | entre grupos de campo, padding de diálogo |
| `--space-8` | 32 | entre seções |
| `--space-10` | 40 | respiro antes de bloco de decisão |
| `--space-12` | 48 | topo de página com header |
| `--space-16` | 64 | separação de blocos editoriais (raro) |

Ritmo vertical: **rótulo -> campo 8; campo -> ajuda 8; campo -> erro 8; grupo -> grupo 20; seção -> seção 32; cartão -> cartão 16.** Use espaço, não moldura, para agrupar. Régua só entre linhas de uma mesma lista.

### 4.2 Grade e largura

| Contexto | Largura | Comportamento |
|---|---|---|
| Base | 360 px | uma coluna; gutter 20; conteúdo 320 |
| >= 600 px | app 720 px | uma coluna; gutter 24; cartões podem alinhar metadado à direita |
| >= 960 px | app 720 px centrado | papel ao fundo; **sem sidebar** |
| Texto corrido | 62ch | nunca ocupar 720 px inteiros |

- **Mobile-first em 360 px**, testado também em 320 px (reflow, SC 1.4.10).
- **Sem navegação inferior.** O fluxo tem no máximo 3 destinos (painel, pedido, documento); uma barra inferior com ícones sem rótulo piora o letramento. Navegação é "Voltar" + link de saída.
- **Header de 56 px de altura mínima, estático.** Não fica fixo: em tela pequena, header fixo come roubar 56 px de leitura.
- **Barra de ação fixa só no wizard** (uma pergunta por tela). Em formulários longos (upload), a ação fica no fim do conteúdo para não cobrir o campo quando o teclado abre.
- **`padding-bottom` de 24 px + `--safe-bottom`** em qualquer barra fixa; `scroll-padding-bottom` equivalente para o foco não ficar escondido (SC 2.4.11).

### 4.3 Alvos de toque

| Elemento | Área mínima | Observação |
|---|---|---|
| Botão primário e secundário | 52 px de altura mínima | largura total no celular |
| Botão pequeno / "Sair" / "Voltar" | 44 × 44 px | pode ter aparência de texto |
| Campo de texto e select | 52 px de altura mínima | cresce com a fonte; não use `height` fixo |
| Checkbox / radio | 44 × 44 px de área | desenho de 24 px dentro |
| Linha de documento clicável | 64 px de altura | alvo inteiro, não só o texto |
| Link isolado | 44 px de altura | padding vertical, sem `display: inline` |
| Link dentro de frase | isento (SC 2.5.8) | sublinhado e espaçamento normal |

**Mínimo legal:** 24 × 24 px (SC 2.5.8, AA). **Decisão do produto:** 44 × 44 px, equivalente ao SC 2.5.5 (AAA). Não há exceção para ícone, "x" de fechar ou seta de voltar.

---

## 5. Forma e elevação

### 5.1 Raios

| Token | px | Uso |
|---|---|---|
| `--radius-xs` | 2 | selo de status |
| `--radius-sm` | 4 | campo, aviso, skeleton |
| `--radius-md` | 6 | botão, bloco de contexto |
| `--radius-lg` | 10 | cartão, linha de documento elevada |
| `--radius-xl` | 14 | diálogo |
| `--radius-full` | 999 | só avatar de iniciais; **não** use em selo |

**Raio concêntrico:** `raio do filho = raio do pai - padding`. Exemplo: cartão de 10 px com 20 px de padding não tem filho arredondado; o filho é reto. Isso evita o "canto duplo" que faz a tela parecer amadora.

### 5.2 Bordas

| Token | Valor | Uso |
|---|---|---|
| `--border-width` | 1 px | divisória, borda de cartão, borda de aviso |
| `--border-width-strong` | 2 px | campo em erro, item selecionado, foco de grupo |
| `--focus-width` | 2 px | anel de foco |
| `--focus-offset` | 2 px | afastamento do anel (obrigatório) |

- Borda de campo usa `line-strong`, não `line` (3:1).
- Não combine borda forte + sombra forte no mesmo cartão. Escolha um: **superfície com borda** (padrão) ou **superfície com sombra** (flutuante).

### 5.3 Sombras em camadas

Luz vem de cima; a sombra é quente (marrom), nunca cinza-azulada. Três níveis, cada um com 2-3 camadas:

| Token | Quando usar | Composição (claro) |
|---|---|---|
| `--shadow-1` | cartão em repouso, linha elevada | 1 px de contato + 4 px de dispersão |
| `--shadow-2` | barra fixa, popover, elemento que sai do fluxo | 1 px + 10 px + 20 px |
| `--shadow-3` | diálogo | 2 px + 24 px + 48 px |

**Não usar sombra em campo, botão em repouso, selo ou tabela.** Sombra indica que algo flutua; campo não flutua.

**Tema escuro:** sombra não desenha em fundo escuro. A elevação vem de (a) superfície mais clara, (b) borda de 1 px, (c) brilho interno de 1 px no topo (`inset 0 1px 0 rgb(255 255 255 / 0.05)`). O `tokens.css` já troca as três sombras no escuro.

---

## 6. Componentes

### 6.1 Botão

**Anatomia:** rótulo (18 px/600) + ícone opcional de 20 px (só se ajudar a reconhecer a ação). Altura mínima de 52 px; padding horizontal 20; raio 6; largura total no celular.

| Variante | Aparência | Uso | Estados |
|---|---|---|---|
| Primário | fundo `accent`, texto `on-accent`, sem borda | **1 por tela**, a ação que faz avançar | hover `accent-strong`; pressed `accent-strong` + `translateY(1px)` 80 ms; focus anel; loading; disabled |
| Secundário | fundo `surface`, borda `line-strong`, texto `ink` | ação alternativa que não é o caminho principal | hover `surface-2`; focus; disabled |
| Texto (ghost) | sem fundo, texto `brand`, altura mínima de 44 | "Voltar", "Salvar e sair", "Ver detalhes" | hover sublinhado; focus |
| Destrutivo em texto | texto `danger`, sem fundo | "Remover arquivo" | confirmação em diálogo antes de executar |

Regras:

- **Rótulo começa com verbo e tem no máximo 3 palavras:** "Entrar", "Continuar", "Enviar documento", "Baixar PDF". Nunca "OK", "Enviar", "Sim".
- **Loading mantém a largura.** O rótulo muda ("Entrando...") e um spinner de 16 px entra antes do texto; `aria-busy="true"`. Não use `disabled` para loading, porque o botão perde o foco; use `aria-disabled="true"` e bloqueie o segundo envio no servidor/cliente.
- **Disabled tem motivo ao lado**, em `ink-2`, 14,4 px. Ex.: "Falta 2 documentos obrigatórios." O botão desativado não pode ser a única explicação.
- **Nada de ícone sozinho.** "Mostrar senha" é texto, não olho. "Fechar" é texto + ícone, com 44 px.
- **Nada de botão com duas cores, gradiente, sombra colorida ou caixa alta.**

### 6.2 Campo de texto

**Anatomia (de cima para baixo):** rótulo 18/600 -> campo com altura mínima de 52 px -> ajuda 14,4/`ink-2` -> erro 14,4/`danger` com ícone.

| Propriedade | Especificação |
|---|---|
| Altura | mínima de 52 px, cresce com a fonte (não usar `line-height` para simular) |
| Padding | 14 px vertical, 16 px horizontal |
| Borda | 1 px `line-strong`; raio 4; fundo `surface` |
| Texto | 18 px; `ink`; números tabulares quando for valor/data |
| Foco | `outline: 2px solid var(--focus-ring); outline-offset: 2px`; borda permanece |
| Erro | borda 2 px `danger`, ícone de 20 px, mensagem com `aria-describedby`; `aria-invalid="true"` |
| Desativado | fundo `surface-2`, texto `ink-disabled`, sem sombra |
| Placeholder | **evitar**. Quando existir, nunca substitui rótulo e usa `ink-2` (contraste 7,39:1) |

- **Rótulo acima, sempre visível.** Não use rótulo flutuante, nem placeholder como rótulo (SC 3.3.2).
- **Exemplo no texto de ajuda**, não no placeholder: "Exemplo: 1.200,00".
- **Tipo e teclado corretos:** `type="email"` + `inputmode="email"` + `autocomplete="username"`; data com `inputmode="numeric"` e exemplo; valor com prefixo R$ fora do valor.
- **Nunca redigitar** dado já informado (SC 3.3.7). O wizard pré-preenche a partir do perfil e do passo anterior.
- **Erro não move o foco durante a digitação.** No envio, o foco vai para o primeiro campo inválido ou para o resumo de erros.
- **Autocomplete permitido e incentivado:** `current-password`, `new-password`, `email`, `name`, `postal-code`. Não bloqueie colar nem gerenciador de senhas (SC 3.3.8).

### 6.3 Checkbox e radio

- Desenho de 24 × 24 px, área clicável de 44 × 44 px, rótulo de 18 px alinhado ao topo, gap de 12 px.
- Marcado: preenchimento `brand`, check branco; foco no desenho, com anel.
- **Consentimento não é switch.** Use checkbox com rótulo completo; o texto do termo é link sublinhado.
- Grupo de rádio em `fieldset` + `legend` de 18/600; o erro do grupo usa `aria-describedby` e uma mensagem abaixo do `fieldset`, com ícone.
- Toque no rótulo inteiro marca; nunca exija toque no quadrado.

### 6.4 Select

- **Select nativo.** Em celular, o seletor do sistema é mais acessível e mais rápido que lista customizada.
- Altura mínima de 52; mesma borda e foco do campo; seta de 20 px é funcional (indica que abre).
- Rótulo acima; opção vazia inicial só se o campo for opcional ("Escolha").
- Não use select para 2 opções (use rádio) nem para mais de 15 itens (reveja o modelo).
- Em erro, mesma mensagem e `aria-invalid`.

### 6.5 Selo de status

**Forma:** retângulo de raio 2 px (não pílula), padding 2 px 8 px, texto 14,4/600, ícone de 16 px, fundo `*-soft`, texto `*`, borda de 1 px na mesma cor com 30% de alfa (opcional; se usar, manter 3:1 com o fundo).

| Selo | Fundo | Texto/ícone | Conteúdo |
|---|---|---|---|
| Em preenchimento | `surface-2` | `ink-2` | "Em preenchimento" |
| Falta documento | `warning-soft` | `warning` + `alert-triangle` | "Falta documento" |
| Em análise | `brand-soft` | `brand-on-soft` + `clock` | "Em análise" |
| Pronto | `success-soft` | `success` + `check` | "Pronto para entregar" |
| Aprovado | `success-soft` | `success` + `check` | "Aprovado" |
| Negado | `danger-soft` | `danger` + `x-circle` | "Negado" |

Regras: o selo **não é botão**; não recebe foco; não usa só cor; não usa caixa alta; não vira pílula. Ao lado do selo, o dado que importa (data, "faltam 2") fica em texto normal, não dentro do selo.

### 6.6 Aviso (alerta)

**Anatomia:** ícone de 20 px no topo esquerdo + título 18/600 + corpo 18 + ação opcional (link). Borda 1 px, raio 4, padding 16, gap 12.

| Variante | Borda/fundo | Ícone | Uso |
|---|---|---|---|
| Informativo | `brand` / `brand-soft` | `info` | aviso orientativo, versão da regra, explicação |
| Atenção | `warning` / `warning-soft` | `alert-triangle` | prazo, documento vencido, pendência |
| Erro | `danger` / `danger-soft` | `x-circle` | falha de envio, dado inválido, acesso negado |
| Sucesso | `success` / `success-soft` | `check` | documento enviado, PDF gerado |

- **Aviso orientativo não é dispensável.** Não use "x" para fechar. Ele fica junto ao título (uma linha) e completo no rodapé.
- **Erro depois do envio** usa `role="alert"`; erro de campo usa `aria-live="polite"` no grupo.
- **Resumo de erros** no topo do formulário, com links para os campos; é o primeiro elemento focável depois do envio.
- **Nada de toast para erro.** Toast some antes de o leitor de tela terminar e não fica no histórico.

### 6.7 Progresso e etapas

**Wizard:** 6 segmentos de 6 px de altura, gap 4, raio 2. Segmento concluído e atual em `brand`; futuro em `surface-2`. Acima, texto 14,4/600: "Etapa 2 de 6 · Renda". Abaixo, o nome da etapa em 18/600. A cor não é o único sinal: o texto nomeia a etapa e o número.

**Checklist:** barra única de 8 px, trilho `surface-2`, preenchimento `brand`, com texto "4 de 6 documentos obrigatórios". `role="progressbar"` com `aria-valuemin="0"`, `aria-valuemax="6"`, `aria-valuenow="4"`, `aria-valuetext="4 de 6 documentos obrigatórios"`.

- Nunca use progresso indeterminado onde é possível contar.
- No upload, a barra é determinada e anuncia o percentual a cada 10% (não a cada 1%, para não saturar o leitor).
- No PDF, use indeterminado + texto "Preparando o PDF..." e `aria-live="polite"`; não invente percentual.

### 6.8 Linha de documento

**Anatomia:** ícone funcional de 24 px (`file-text`) + nome 18/600 + metadado 14,4/`ink-2` + status à direita + ação.

- Altura mínima 64 px; padding vertical 12; separador de 1 px `line` entre linhas.
- **Não use cartão por linha.** Uma lista de cartões dentro de um cartão cria camadas falsas e ruído. A lista vive no papel; o cartão é para o bloco inteiro.
- A linha inteira pode ser o link (se houver uma única ação); se houver duas ("Ver" e "Remover"), só os botões são alvo.
- Documento vencido: ícone `alert-triangle` + "Venceu em 10/11/2026" em `warning`, não só a data.
- Documento faltando: "Ainda não enviado" + "Obter na UBS" (órgão vem do benefício, RN19).

### 6.9 Estado vazio

**Anatomia:** título 22,5/600 (sans) + corpo 18/`ink-2` (no máximo 2 frases) + uma ação.

- Sem ilustração, sem mascote, sem emoji.
- A ação é a mesma que resolve o vazio; se a tela já tem uma ação principal, o vazio usa link, não um segundo botão.
- Nunca mostre número inventado ("0 pedidos") como se fosse dado; diga "Você ainda não tem pedidos".
- Se o vazio for por bloqueio (checklist sem 100%), explique **o que falta**, não "nenhum item".

### 6.10 Carregando e skeleton

- **Skeleton** com blocos `surface-2`, raio 4, altura igual à do conteúdo final (24, 18, 14 px); 3 linhas. Sem gradiente de brilho. Pulso de opacidade 1 -> 0,6 em 1,6 s; desligado em `prefers-reduced-motion`.
- O contêiner recebe `aria-busy="true"` e um texto visualmente oculto "Carregando..."; o skeleton é `aria-hidden`.
- **Nunca** troque a tela inteira por um spinner. Mantenha header, título e contexto; carregue o bloco.
- **Salvamento automático** no wizard: texto 14,4/`ink-2` "Salvando..." -> "Salvo às 14h32" com check; `aria-live="polite"`. Não use toast.
- **Upload:** barra determinada + "Enviando 45%" + "Cancelar envio" (botão de texto). O arquivo escolhido continua visível.
- **PDF:** botão muda para "Preparando PDF..." com spinner de 16 px; `aria-live` anuncia "Preparando seu documento"; o botão não muda de largura.
- **Sem layout shift:** reserve a altura do bloco de status e do botão.

### 6.11 Diálogo

- Só para **duas decisões**: sessão prestes a expirar e confirmação de remoção de arquivo. Nada de diálogo para informação (use aviso na página).
- Largura máxima 320 px no celular; raio 14; sombra 3; overlay `--overlay`; padding 24.
- Título 22,5/600; corpo 18; no máximo 2 botões, empilhados, cada um com 52 px.
- `role="dialog"`, `aria-modal="true"`, `aria-labelledby`; foco preso; `Esc` fecha; foco volta ao elemento que abriu.
- Ação destrutiva é a **segunda** opção e usa texto `danger`; a ação segura é a primária.
- Não use diálogo aninhado; não use confirmação por digitar palavra.

### 6.12 Header, rodapé e skip link

- **Skip link** como primeiro elemento focável: "Pular para o conteúdo", visível só no foco, fundo `paper`, texto `brand`, 44 px, `z-index: --z-skip`.
- **Header** de 56 px de altura mínima, estático, fundo `paper`, borda inferior 1 px `line`. Marca em Literata 22,5/600 `ink`; "Sair" como botão de texto 44 px à direita.
- **Marca tipográfica, sem símbolo.** "IncluiTEA" em Literata 22,5/600, `ink`, sem caixa-alta e sem ícone. O nome completo "IncluiTEA Direitos" aparece só no `<title>` e no rodapé; não invente logotipo, brasão ou selo.
- **Rodapé** com o aviso orientativo completo, a versão da regra quando houver, e a frase "Este site é um projeto acadêmico. Não é do governo." em 14,4/`ink-2`.
- O aviso **curto** ("Informação orientativa. Regra vigente em 01/12/2026.") também aparece logo abaixo do título nas telas que aplicam uma versão específica; o rodapé repete o texto completo. Isso atende RN12 sem esconder o aviso no fim de uma lista longa.

### 6.13 Upload de arquivo

- **Botão "Escolher arquivo"** (secundário, 52 px); o `<input type="file">` fica visualmente oculto, mas acessível, ou usa `label` estilizado com foco no input.
- Tipos aceitos e limite **antes** da escolha: "PDF, JPG ou PNG. Até 10 MB." (limite vem da configuração; ver DSN-10).
- Drag-and-drop é opcional e nunca o único caminho (SC 2.5.7). No celular, não prometa arrastar.
- Após escolher: nome do arquivo em 18/600, tamanho em 14,4/`ink-2`, ações "Trocar" e "Remover" (44 px).
- Durante o envio: barra determinada, percentual, "Cancelar envio"; mantenha os metadados na tela.
- Erro: mensagem específica ao lado do campo, com ícone; o arquivo escolhido permanece para nova tentativa quando possível.
- Sucesso: bloco de resultado com `check`, "Documento enviado", status "Em análise" e a ação "Voltar ao checklist".

### 6.14 Bloco de contexto da ação

Fundo `accent-soft`, texto `ink`, padding 16, raio 6, **sem** ícone de alerta. No máximo 1 por tela, imediatamente acima do botão primário, para resumir o que vai acontecer (ex.: "Você vai gerar o PDF e a declaração"). Não é aviso orientativo, não é erro e não usa texto `accent`.

### 6.15 Links e texto de apoio

- Link no corpo: `brand` + sublinhado; `hover` `brand-strong`; `visited` não muda de cor (evita confundir com alerta).
- Texto de apoio: 14,4/`ink-2`, entrelinha 1,45; nunca centralizado em bloco longo.
- "Saiba mais" não é rótulo de link; escreva o destino: "Ver o checklist", "Entender o aviso".
- Não use negrito em frase inteira; no máximo uma expressão por parágrafo.

---

## 7. Ícones

**Regras:** grade de 24 px, traço de 1,75 px, pontas arredondadas, `currentColor`, sem preenchimento, sem duotone, sem emoji. O ícone herda a cor do texto e **nunca** é a única informação. Quando decorativo, `aria-hidden="true"`; quando é o único conteúdo de um botão, o botão tem `aria-label` (mas isso é proibido nos controles principais; ver 6.1).

| Ícone | Função | Onde | Tamanho |
|---|---|---|---|
| `arrow-left` | voltar | topo de wizard, upload, checklist, PDF | 20 |
| `check` | concluído, pronto, aprovado | selo, lista de documentos, status de salvamento | 16/20 |
| `alert-triangle` | falta, atenção, vencido | selo de pendência, linha de documento, aviso | 16/20 |
| `x-circle` | erro, negado | aviso de erro, selo negado | 16/20 |
| `clock` | prazo, em análise | selo, linha de prazo | 16/20 |
| `upload` | enviar arquivo | botão de escolher arquivo | 20 |
| `file-text` | documento | linha de documento | 24 |
| `download` | baixar PDF | botão de download | 20 |
| `chevron-right` | linha navegável | cartão de pedido | 20 |
| `lock` | privacidade | rodapé, aviso de dados | 20 |
| `info` | informação orientativa | aviso informativo | 20 |

**Fora do conjunto:** olho (use o texto "Mostrar"), câmera, microfone, mapa, chat, compartilhar, estrela, coração, robô. Nenhum deles tem função no escopo (D11 e seção 3 do prompt mestre).

---

## 8. Movimento

Movimento existe para **explicar uma mudança de estado**, não para animar a marca.

| Interação | Duração | Propriedade | Curva |
|---|---|---|---|
| Retorno de toque | 80 ms | `transform: translateY(1px)` | `ease-out` |
| Hover de botão/link | 120 ms | `background-color`, `color` | `ease-out` |
| Entrada de aviso | 180 ms | `opacity` + 4 px de `translateY` | `ease-out` |
| Diálogo | 260 ms | `opacity` + `scale(0.98 -> 1)` | `ease-out` |
| Skeleton | 1600 ms, loop | `opacity` 1 -> 0.6 | `ease-in-out` |
| Status "Salvo" | 180 ms | `opacity` | `ease-out` |
| Spinner | 800 ms, linear, loop | `rotate` | linear |

Regras:

- **Só `opacity` e `transform`.** Nunca anime `height`, `width`, `top` ou `margin`; isso causa layout shift e travamento em celular fraco.
- **Troca de etapa do wizard não desliza.** O foco vai para o `h1`, o leitor de tela anuncia "Etapa 3 de 6, Documentos", e o conteúdo troca com fade de 120 ms. Deslizar sugere uma direção que o histórico do navegador não garante.
- **Nada de confete, bounce, shake, parallax, auto-scroll decorativo.** "Shake" no erro é hostil para quem tem sensibilidade vestibular e não acrescenta informação.
- **`prefers-reduced-motion: reduce`** zera as durações nos tokens (1 ms, não 0, para manter `transitionend`) e desliga o pulso do skeleton.
- **Foco não anima.** O anel aparece imediatamente.
- **Carregamento não é comemoração.** Spinner só onde há espera real; não use animação para "parecer vivo".

---

## 9. Dark mode

**Estratégia:** tema escuro quente, derivado do mesmo matiz, com contraste recalculado. Não é inversão do claro e não usa `#000` nem `#FFF` puros.

- **Implementação:** `prefers-color-scheme: dark` no `tokens.css`; `data-theme="light|dark"` no `<html>` força e vence o sistema. `color-scheme` acompanha, para o seletor nativo e a barra de rolagem combinarem.
- **Sem flash:** o atributo, quando usado, é definido antes do primeiro paint (script inline mínimo no `<head>`), e o CSS já nasce com o tema do sistema. Não espere o `DOMContentLoaded`.
- **Superfícies:** `paper` 0.165 -> `surface` 0.205 -> `surface-2` 0.255. A diferença é pequena de propósito; a borda de 1 px faz o resto.
- **Sombras:** mais profundas, com brilho interno no topo (ver §5.3). Nunca use sombra como única elevação.
- **Status:** versões claras de sucesso/atenção/erro, sobre fundo escuro dessaturado. Contraste medido em 2.6.
- **Ação principal:** terracota clara com texto marrom-escuro (8,18:1). O botão continua sendo o único preenchimento de destaque.
- **Foco:** anel claro (`#F2EEE6`) com afastamento; nunca desenhe o anel direto sobre o botão.
- **Imagens:** não há foto nem ilustração na v1. Se entrarem no futuro, precisam de variante escura; não aplique filtro de inversão.
- **Teste obrigatório:** as duas tabelas de contraste, as duas telas de cada fluxo e o PDF (que é claro por natureza, gerado no servidor).

---

## 10. Conteúdo, números e avisos

As palavras estão em `copy.md`; aqui ficam as regras que afetam o layout.

### 10.1 Números e datas

| Dado | Formato | Exemplo |
|---|---|---|
| Data | `dd/mm/aaaa` | 12/03/2026 |
| Hora | `14h32` | Salvo às 14h32 |
| Dinheiro | `R$ 1.200,00` (espaço depois de R$) | Renda: R$ 1.200,00 |
| Renda por pessoa | valor + "por pessoa" | R$ 300,00 por pessoa |
| Prazo | "Faltam 9 dias" + "até 12/03/2026" | Faltam 9 dias · até 12/03/2026 |
| Contagem | "4 de 6 documentos" | sem porcentagem solta |

- **Nunca** use ponto como separador de milhar em português nem vírgula decimal invertida.
- **Nunca** mostre "R$ 0,00" como se fosse resposta; use "Não informado" quando o dado não existe.
- Percentual só com explicação ("60% dos documentos"), e não no lugar de "4 de 6".

### 10.2 Fronteira de produto (RN12)

Proibido na interface, no PDF e nos textos:

- "Você tem direito a..." -> use **"Você pode pedir..."**.
- "Aprovado com certeza", "garantido", "rápido", "fácil".
- Diagnóstico, prognóstico, indicação de terapia, dosagem, "seu filho precisa de...".
- "O sistema aprovou/negou"; quem decide é o órgão.
- "Resolva em 1 clique"; o produto organiza, não protocola.

**Aviso curto** (abaixo do h1, 14,4/`ink-2`, com `info` de 16 px), quando a tela aplica uma versão específica:
> Informação orientativa. Regra vigente em 01/12/2026.

Em tela de lista ou de login, não fixe uma data: use só "Informação orientativa".

**Aviso completo** (rodapé, 14,4/`ink-2`):
> As informações deste site são orientativas. Elas não substituem a análise do órgão público e não garantem aprovação. A versão da regra usada aparece no checklist e no PDF. Este site é um projeto acadêmico e não é do governo.

- Em checklist e PDF, o aviso aparece **também** junto ao botão de emissão, porque é ali que a pessoa pode confundir o documento com uma decisão.
- A data vem da versão da regra gravada no requerimento (RN06), não do relógio do navegador. Em uma lista com pedidos de versões diferentes, não mostre uma data única.
- Dúvida clínica ou jurídica é encaminhada à rede (UBS, Defensoria, MP), nunca respondida pelo produto.

### 10.2.1 Elemento-assinatura: a linha de vigência

Nas telas de benefício, a versão da regra **não é um banner**. É uma linha de 1 px (`line`) com um ícone `info` de 16 px em `brand` e texto de 14,4 px em `ink-2`, imediatamente abaixo do `h1`:

> Informação orientativa · Regra vigente em 01/12/2026

Sem fundo, sem borda, sem botão de fechar. É o equivalente visual a uma nota de rodapé de documento; o texto completo fica no rodapé. No PDF, a mesma ideia vira "Regra usada: versão de 01/12/2026". Esse é o único motivo gráfico recorrente do produto além da tipografia e das réguas de lista.

### 10.3 Botões e links

- Verbo no início: "Entrar", "Continuar", "Baixar PDF", "Ver o que falta".
- **Nunca "Clique aqui"**, "Saiba mais", "OK", "Enviar" sozinho.
- O rótulo descreve o resultado, não o mecanismo: "Baixar PDF", não "Fazer download do arquivo".
- Link em frase tem no máximo 4 palavras e faz sentido fora de contexto (leitor de tela lista links).

### 10.4 Erros

Padrão de três partes: **o que aconteceu + por que + o que fazer**. Sem culpa, sem código interno, sem "Erro inesperado".

- "Não conseguimos enviar o arquivo. Ele tem mais de 10 MB. Escolha um arquivo menor."
- "Não foi possível entrar. Confira o e-mail e a senha."
- "Não conseguimos salvar. Seu texto continua nesta tela. Tente de novo."

Nunca: "Ops!", "Algo deu errado", "Entrada inválida", "Você digitou errado", "Erro 422".

---

## 11. Acessibilidade

**Meta:** WCAG 2.2 nível AA em todo o fluxo crítico, com duas decisões acima do mínimo: alvo de 44 px (SC 2.5.5, AAA) e piso de contraste de 4,5:1 também para texto grande.

### 11.1 Critérios e decisão

| Critério | Nível | Decisão no produto | Evidência |
|---|---|---|---|
| 1.4.3 Contraste (mínimo) | AA | Texto normal >= 4,5:1; grande >= 4,5:1 (acima do exigido) | Tabelas 2.6 |
| 1.4.4 Redimensionar texto | AA | Tudo em `rem`; `min-height` em vez de altura fixa; testar 200% | Teste manual |
| 1.4.10 Reflow | AA | 320 px sem rolagem horizontal; uma coluna | Teste manual |
| 1.4.11 Contraste de não-texto | AA | `line-strong` >= 3:1 em campo; ícones de estado >= 3:1 | Tabela 2.6 |
| 1.4.12 Espaçamento de texto | AA | Entrelinha 1,55; sem `overflow: hidden` em texto; sem altura fixa | Inspeção |
| 2.3.3 Animação de interação | AAA (adotado) | Sem movimento não essencial; reduced motion zera durações | §8 |
| 2.4.1 Pular blocos | A | Skip link no topo | §6.12 |
| 2.4.7 Foco visível | AA | Anel de 2 px + 2 px de afastamento, claro e escuro | §11.2 |
| 2.4.11 Foco não obscurecido | AA | `scroll-padding-bottom` igual à barra fixa; barra só no wizard | §4.2 |
| 2.5.7 Movimento de arrastar | AA | Upload por botão; arrastar é opcional | §6.13 |
| 2.5.8 Tamanho do alvo | AA | Mínimo 24 px; produto adota 44 px | §4.3 |
| 3.3.1 Identificação de erro | A | Ícone + texto + `aria-invalid` + resumo | §6.6 |
| 3.3.3 Sugestão de erro | AA | Mensagem diz como corrigir | `copy.md` |
| 3.3.7 Entrada redundante | A | Wizard pré-preenche; nunca pede de novo | §6.2 |
| 3.3.8 Autenticação acessível | AA | Sem teste cognitivo; colar e gerenciador de senha permitidos; "Mostrar" | §6.1/6.2 |
| 4.1.2 Nome, função, valor | A | Elementos nativos; ARIA só quando necessário | §11.4 |
| 4.1.3 Mensagens de status | AA | `aria-live` para salvar, enviar, gerar | §11.4 |

### 11.2 Foco

```css
:focus-visible {
  outline: var(--focus-width) solid var(--focus-ring);
  outline-offset: var(--focus-offset);
}
```

- **Nunca** `outline: none` sem substituto.
- **Nunca** desenhe o anel colado no botão `accent`: no escuro ele tem 1,92:1 contra o preenchimento. O afastamento de 2 px mostra o papel atrás do anel, onde o contraste é 15,50:1 (claro) e 16,67:1 (escuro).
- Em campo, o foco mantém a borda `line-strong` e adiciona o anel; não troque a borda para a cor da marca.
- Em `forced-colors: active`, o anel do sistema assume; não dependa de sombra para indicar foco.

### 11.3 Teclado e leitor de tela

- Ordem de tabulação = ordem visual. Sem `tabindex` positivo.
- `Enter` envia o formulário; `Space` marca checkbox; setas mudam rádio/select nativos; `Esc` fecha diálogo.
- Ao trocar de etapa (HTMX), o foco vai para o `h1` da nova etapa; o leitor anuncia "Etapa 3 de 6, Documentos".
- Ao salvar em segundo plano, **não mova o foco**; anuncie em `aria-live="polite"`.
- Ao falhar o envio, o foco vai para o resumo de erros (`role="alert"`), que lista cada campo com link.
- Ao abrir diálogo, o foco entra no título ou na primeira ação; ao fechar, volta ao gatilho.
- Não use `aria-live` na página inteira nem no progresso a cada 1%.
- Loading de botão usa `aria-busy="true"` e mantém o foco; não use `disabled` para isso.
- Imagens/ícones decorativos: `aria-hidden="true"`. Ícone com significado tem texto ao lado.
- Landmarks: `header`, `main`, `footer`; `nav` só quando houver um conjunto real de links.

### 11.4 Anúncios previstos

| Evento | Região | Texto |
|---|---|---|
| Salvamento automático | `polite` | "Salvo às 14h32." |
| Falha ao salvar | `assertive` (role alert) | "Não conseguimos salvar. Seu texto continua nesta tela." |
| Etapa alterada | foco no h1 | "Etapa 3 de 6, Documentos." |
| Upload | `progressbar` + `polite` a cada 10% | "Enviando 40%." |
| PDF | `polite` | "Preparando seu documento." |
| PDF pronto | foco no link/botão | "PDF pronto. Baixar PDF." |
| Erro de formulário | `assertive` no resumo | "Confira 2 campos." |

### 11.5 Zoom, reflow e toque

- Testar **200% de zoom** e **fonte do sistema ampliada**: nenhum texto cortado, nenhum botão com altura fixa.
- Testar **320 px** de largura: sem rolagem horizontal, sem tabela larga, sem imagem.
- **Nunca** `user-scalable=no` ou `maximum-scale=1`.
- Campos com 18 px evitam o zoom automático do iOS.
- `touch-action: manipulation` é permitido para remover atraso de toque; não bloqueie pinça.
- Área de toque de 44 px com 8 px de separação mínima entre alvos vizinhos.
- `-webkit-tap-highlight-color` pode usar `brand-soft`, mas não pode ser transparente a ponto de sumir o retorno.

---

## 12. Consumo no Tailwind (CDN)

O CSS de tokens é a fonte. O Tailwind deve **referenciar as variáveis**, nunca repetir hex.

```html
<script>
  tailwind.config = {
    theme: {
      extend: {
        colors: {
          paper: "var(--color-paper)",
          surface: "var(--color-surface)",
          sunken: "var(--color-surface-2)",
          ink: "var(--color-ink)",
          muted: "var(--color-ink-2)",
          line: "var(--color-line)",
          control: "var(--color-line-strong)",
          brand: "var(--color-brand)",
          "brand-strong": "var(--color-brand-strong)",
          accent: "var(--color-accent)",
          "accent-strong": "var(--color-accent-strong)",
          danger: "var(--color-danger)",
          warning: "var(--color-warning)",
          success: "var(--color-success)"
        },
        fontFamily: {
          display: ["Literata", "Georgia", "serif"],
          body: ["Public Sans", "Segoe UI", "system-ui", "sans-serif"]
        },
        borderRadius: {
          xs: "var(--radius-xs)",
          sm: "var(--radius-sm)",
          md: "var(--radius-md)",
          lg: "var(--radius-lg)",
          xl: "var(--radius-xl)"
        }
      }
    }
  };
</script>
```

Avisos de implementação:

- **Não use modificador de opacidade do Tailwind** (`bg-accent/50`) com variáveis OKLCH: o Tailwind não consegue aplicar alfa a `var()`. Use um token explícito (`accent-soft`) ou `color-mix` em CSS.
- **Play CDN compila no navegador** e baixa ~100 KB de JS; em 3G isso compromete a meta de p95 (RNF08). Para a entrega, gere o CSS no build e mantenha o CDN só no protótipo (DSN-13).
- Classes utilitárias não substituem componentes: botão, campo, selo e aviso têm especificação em §6 e devem ser componentes Jinja reutilizáveis.
- Se o template usar `dark:` do Tailwind, ele precisa estar sincronizado com `data-theme`; o padrão do projeto é o tema vir dos tokens, sem `dark:` espalhado.

---

## 13. Faça / Não faça

| Faça | Não faça |
|---|---|
| Um botão `accent` por tela | Dois botões coloridos "para equilibrar" |
| Título em sentence case, serifado | Título em caixa alta, com gradiente |
| Rótulo acima do campo | Placeholder como rótulo |
| Selo com ícone + palavra + cor | Bolinha colorida sozinha |
| Lista com divisórias finas | Cartão dentro de cartão |
| Somente tipografia e espaço | Foto de criança, ilustração, mascote |
| Aviso orientativo visível | Banner que a pessoa fecha e esquece |
| "Você pode pedir" | "Você tem direito" / "Aprovado" |
| "Negado (indeferido)" | "INDEFERIDO" solto |
| Download do PDF | Botão "Compartilhar" (fora da v1, D11) |
| `min-height` e texto em `rem` | Altura fixa que corta a fonte ampliada |
| Foco com anel afastado | `outline: none` |
| Select nativo | Lista customizada com div |

---

## 14. Decisões de design (aval registrado na ADR-004)

A ADR-004 aprovou as decisões DSN-01 a DSN-09, DSN-13 e DSN-14, e corrigiu a DSN-12. A tabela fica como registro; não é uma lista de pendências abertas.

| ID | Decisão | Recomendação | Impacto se recusada |
|---|---|---|---|
| DSN-01 | Auto-hospedar Literata e Public Sans (sem Google Fonts CDN) | **Auto-hospedar** | +1 conexão de terceiro em 3G e transferência de IP (LGPD); piora p95 |
| DSN-02 | Acento exclusivo da ação principal; marca nunca preenche botão | **Manter** | Volta o padrão "dois CTAs" e a pessoa não sabe onde tocar |
| DSN-03 | Vocabulário comum com termo legal entre parênteses na 1ª aparição | **Manter** | Rótulos técnicos aumentam abandono no público A2 |
| DSN-04 | Sem navegação inferior; uma coluna com "Voltar" | **Manter** | Barra de 4-5 ícones sem rótulo piora o letramento |
| DSN-05 | Sem foto, ilustração ou mascote; typography-only | **Manter** | Risco ético/privacidade e peso em 3G |
| DSN-06 | Dark mode quente (`#120D09`), não cinza/preto | **Manter** | Contraste e tabela teriam de ser refeitos |
| DSN-07 | Corpo 18 px, alvo 44 px, ação 52 px | **Manter** | Mais rolagem; menos densidade, mais acerto de toque |
| DSN-08 | PDF só para download, sem compartilhamento | **Manter** | Contraria D11 e cria segundo modelo de autorização |
| DSN-09 | Nenhum rascunho em `localStorage`; autosave no servidor e aviso de sessão | **Manter** | Dado sensível em celular compartilhado, fora do controle da LGPD |
| DSN-10 | Limite de upload exibido como 10 MB | **Confirmar** com a configuração do backend | Copy mente se o limite real for outro |
| DSN-11 | Senha "pelo menos 8 caracteres" no cadastro | **Confirmar** com a política do backend | Instrução e validação divergem |
| DSN-12 | Cadastro com mensagem genérica (corrigida pela ADR-004) | **Aprovada:** "Não foi possível concluir o cadastro com estes dados. Se você já tem conta, entre." | Mensagem específica permite enumeração de contas |
| DSN-13 | Gerar CSS do Tailwind no build antes do QA | **Manter** | Play CDN em 3G estoura a meta de p95 |
| DSN-14 | Rótulos "Negado (indeferido)" e "Aprovado (deferido)" | **Manter** | Termo técnico solto afasta quem não é do jurídico |

---

## 15. Verificação desta entrega

- [x] Paleta em OKLCH, com hex de fallback e papéis definidos.
- [x] Escala tipográfica 1.25, base 18 px, display serifada e corpo sans.
- [x] Espaçamento base 4 px, raios, bordas, sombras em 3 camadas e dark mode.
- [x] Contraste par a par medido para texto normal, texto grande e componentes, nos dois temas.
- [x] Alvo mínimo AA de 24 px documentado; decisão de 44 px justificada.
- [x] `tokens.css` com todos os tokens, fallback sRGB, `prefers-color-scheme` e `data-theme`.
- [x] Seis wireframes na 1ª rodada e sete na 2ª (13 no total), em 360 px, com estados vazio, carregando e erro.
- [x] Microtextos A2, com sigla explicada e sem "clique aqui".
- [ ] Teste com axe, leitor de tela e aparelho real: fica para T-062 (QA), porque depende do HTML renderizado.

**Como reproduzir o contraste:** use os hex das tabelas 2.2/2.3 em qualquer verificador WCAG. O cálculo foi feito por conversão OKLCH -> OKLab -> sRGB linear, com redução de croma no gamut, e luminância relativa da WCAG 2.x. Os valores de razão foram arredondados para duas casas; a decisão usa o valor não arredondado.

**Limite desta rodada:** o design system cobre o fluxo do responsável e as telas administrativas (RF16/RF17). A landing page continua fora do escopo; quando existir, herda estes tokens sem criar componente novo sem aval.
