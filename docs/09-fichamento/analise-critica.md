# 4. ANÁLISE CRÍTICA

## 4.1 O problema socioespacial e de saúde

A Constituição de 1988 faz da saúde direito de todos (art. 196), impõe prioridade à criança (art. 227) e ancora a assistência social que sustenta BPC e CadÚnico (art. 203) (BRASIL, 1988); a Lei nº 12.764/2012 equipara a pessoa com TEA à pessoa com deficiência (BRASIL, 2012), e a Lei nº 13.146/2015 veda a discriminação (BRASIL, 2015).

Sete dos oito estados ficaram na faixa intermediária de implantação da Rede de Cuidados à Pessoa com Deficiência, sem que nenhum estado alcançasse grau avançado na contratualização (RIBEIRO et al., 2023, p. 6-10). O desfecho é a implantação da política, não o acesso de famílias; não há recorte por TEA.

Das quase 3 milhões de famílias elegíveis por renda sem Bolsa Família, só cerca de 660 mil estavam habilitadas; as demais, bloqueadas por travas administrativas (SOUZA; OSÓRIO, 2024, p. 8).

O Rio de Janeiro concentra quase 40% da pobreza excedente do país (SOUZA; OSÓRIO, 2024, p. 34-35). O recorte do projeto é a Baixada Fluminense. O gargalo é a distância entre critério e habilitação, mediada por documento, prazo e balcão.

No digital, 5,9% dos pais usavam serviços para TEA contra 79,6% que os demandavam (ZOU et al., 2025); custo, complexidade e letramento agravam o acesso (KATAKIS et al., 2025, p. 23).

Pergunta de pesquisa: em que medida um instrumento digital para baixo letramento e 3G reduz a distância informacional entre essas famílias e seus direitos, sem ampliar a exclusão digital?

## 4.2 Métricas e metodologias da literatura

### (a) Usabilidade

As fichas usam questionário, MMAT e critérios booleanos. O projeto adota o verificável: checklist por critério da WCAG 2.2 AA (RNF06), linguagem A2, uma pergunta por tela (RNF07) e p95 de 1 s em 3G (RNF08). Taxa de conclusão, tempo de tarefa e escore SUS não são medidos.

### (b) Equidade

A ficha 01 mede equidade por uso e demanda; a 02, por relato de famílias vulneráveis; a 06, por desvio municipal, com 49,6% abaixo do piso na baixa renda. O projeto adota web responsiva em 3G, sem app nativo (ADR-002, D13; RNF08), e campo de município (RF05).

### (c) Judicialização

A ficha 04 mede efetivação por desfecho; como 53% de 288 ações sorteadas tratam de interesses individuais, os autores falam de "uma judicialização atomizada" (RODRIGUES; OLIVEIRA, 2022, seção 4.2; citação de seção, não de página). O projeto adota recurso administrativo (RF13), prazo calculado (RN10) e exportação consentida (RF14); a redução de judicialização permanece hipótese.

## 4.3 Diretrizes éticas, regulatórias e de equidade

A LGPD trata dado de saúde como sensível e exige consentimento do responsável (BRASIL, 2018, arts. 11, I, e 14, §1º). A WCAG 2.2 consultada é a Recomendação de 12 dez. 2024 (W3C, 2024): o nível AA pede 24 x 24 CSS px (SC 2.5.8); os 44 px adotados são decisão de projeto (SC 2.5.5, AAA).

**Tabela 1 – Norma, exigência e decisão no software**

| Norma | Exigência | Decisão no software |
|---|---|---|
| LGPD, arts. 11, I, e 14, §1º | Consentimento específico | RF04 versionado; RN18 minimiza; RNF04 criptografa |
| LBI | Acessibilidade e não discriminação | WCAG 2.2 AA, linguagem A2 e teclado (RNF06, RNF07) |
| WCAG 2.2 | Contraste, foco, entrada redundante | Contraste par a par; foco não oculto (SC 2.4.11); dado não redigitado (SC 3.3.7) |
| Equidade | Não ampliar desigualdade digital | Web sem app, 3G, campo de município (RNF08, RF05) |
| Ética em saúde | Não diagnosticar nem prometer benefício | Aviso em toda tela (RN12); encaminhamento (RF13); PDF para assinatura (D10) |

Fonte: elaborado pelo autor (2026).

O PDF não é conteúdo web e não é coberto pela WCAG: a conformidade AA vale para as telas, e o arquivo não foi auditado.

## Viabilidade

O escopo cabe na v1: sem perfil de profissional nem CadÚnico, o esforço fica no motor de elegibilidade (RN13, RN14), no checklist (RF09) e na exportação (RF14). O documento pretende demonstrar conformidade por critério e declara o não medido: sem teste com usuários, sem fila, sem judicialização evitada.

