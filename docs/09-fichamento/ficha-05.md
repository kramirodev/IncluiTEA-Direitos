# FICHA 05

**Eixo:** E4 - ética, LGPD, LBI e acessibilidade (WCAG)
**Fonte da lista de 35:** nº 8 - W3C Web Accessibility Initiative (WAI)
**Documento fichado:** recomendação vigente WCAG 2.2 (W3C Recommendation de 12 dez. 2024)
**Data da consulta:** 1 dez. 2026

---

**Referência ABNT:** WORLD WIDE WEB CONSORTIUM. **Web Content Accessibility Guidelines (WCAG) 2.2**: W3C Recommendation. Editores: Alastair Campbell; Chuck Adams; Rachael Bradley Montgomery; Michael Cooper; Andrew Kirkpatrick. [S. l.]: W3C, 12 dez. 2024. Disponível em: <https://www.w3.org/TR/WCAG22/>. Acesso em: 1 dez. 2026.

**Tipo de estudo:** norma técnica internacional (W3C Recommendation - documento normativo, não empírico). Não é artigo revisado por pares; é o padrão técnico ao qual políticas de acessibilidade remetem na prática.

**Pergunta do estudo (questão normativa):** quais critérios de sucesso testáveis garantem que conteúdo web seja perceptível, operável, compreensível e robusto, e como se demonstra conformidade de forma verificável (níveis A, AA e AAA)?

**Território e população:** sem recorte territorial. Escopo declarado no *Abstract*: conteúdo web "em qualquer tipo de dispositivo (incluindo desktops, laptops, quiosques e dispositivos móveis)". População-alvo declarada: pessoas com deficiência visual, auditiva, de fala, motora, fotossensibilidade e, apenas parcialmente, deficiência cognitiva e de aprendizagem.

**Método e métricas:** estrutura em 4 princípios (perceptível, operável, compreensível, robusto) -> 13 diretrizes -> critérios de sucesso testáveis, agrupados em 3 níveis de conformidade (A, AA, AAA). A contagem da versão 2.2 é de 86 critérios de sucesso, sendo **9 novos** (SC 2.4.11, SC 2.4.12, SC 2.4.13, SC 2.5.7, SC 2.5.8, SC 3.2.6, SC 3.3.7, SC 3.3.8, SC 3.3.9); o critério 4.1.1 Parsing consta como obsoleto e removido. Conformidade AA exige satisfazer **todos** os critérios A e AA (SC 5.2.1); em processo com várias páginas, **todas** as páginas precisam conformar (SC 5.2.3). As métricas são booleanas por critério (passa/não passa), verificáveis por inspeção de código, teste por teclado, medição de razão de contraste e teste com tecnologia assistiva.

**Principais achados:**

- **Contraste (SC 1.4.3, AA):** texto e imagens de texto exigem razão de contraste mínima de **4,5:1**; texto em escala grande, **3:1**. É mensurável par a par (cor de texto x cor de fundo), o que permite teste dos tokens de design.
- **Alvos de toque (SC 2.5.8, AA - novo na 2.2):** alvo de ponteiro com no mínimo **24 x 24 CSS pixels**, com exceções de espaçamento, equivalência, conteúdo inline, controle do agente e essencialidade. A exigência de **44 x 44 CSS pixels** existe, mas no critério **SC 2.5.5 Target Size (Enhanced), Nível AAA** - logo 44 px é decisão de projeto acima do AA, não requisito AA.
- **Foco não obscurecido (SC 2.4.11, AA - novo na 2.2):** quando um componente recebe foco por teclado, ele **não pode ficar inteiramente oculto** por conteúdo criado pelo autor. Incide diretamente sobre barras fixas de progresso e cabeçalhos *sticky*.
- **Entrada redundante (SC 3.3.7, A - novo na 2.2):** informação já fornecida no mesmo processo deve ser **auto-preenchida** ou **selecionável**, salvo se re-digitar for essencial, por segurança ou porque o dado expirou. Incide sobre fluxo de várias etapas por benefício.
- **Rótulos e erros (SC 3.3.2 e SC 3.3.1, A):** rótulos ou instruções são obrigatórios quando há entrada de dados, e o erro detectado deve ser **identificado e descrito em texto**; cor isolada não satisfaz (correlato no SC 1.4.1, A).
- **Autenticação (SC 3.3.8, AA - novo na 2.2):** nenhum passo da autenticação pode exigir teste de função cognitiva (por exemplo, memorizar senha) sem alternativa, mecanismo de apoio, reconhecimento de objetos ou de conteúdo pessoal.

**Limitações declaradas (pelo próprio documento):**

- *Abstract*: as diretrizes "não atenderão a todas as necessidades dos usuários" com essas deficiências; a Introdução reforça que o padrão "não consegue atender às necessidades de pessoas com todos os tipos, graus e combinações de deficiência".
- Introdução: houve "desafios significativos" para definir critérios adicionais para deficiência **cognitiva, de linguagem e de aprendizagem**, e o trabalho "continuará em versões futuras" - conformidade AA não é prova de acessibilidade cognitiva.
- Conformidade é por página e por processo (SC 5.2.2 e SC 5.2.3); não há certificação global de "site acessível" nem garantia de usabilidade para população de baixa escolaridade.

**Citação direta (SC 1.4.3 Contrast (Minimum), Nível AA):** "The visual presentation of text and images of text has a contrast ratio of at least 4.5:1, except for the following: (...) Large-scale text and images of large-scale text have a contrast ratio of at least 3:1".

**Citação direta (SC 2.5.8 Target Size (Minimum), Nível AA):** "The size of the target for pointer inputs is at least 24 by 24 CSS pixels, except when: (...)". 

Localização: o documento é publicado em HTML, sem paginação; a referência é o número do critério de sucesso e o nível de conformidade.

**Aderência ao projeto:**

- **RNF06 (acessibilidade)**: o SC 1.4.3 fixa o número que o design system precisa provar - 4,5:1 para texto normal e 3:1 para texto grande. Consequência prática: o teste da paleta de tokens precisa registrar a razão de contraste **par a par** (texto x fundo), não a cor isolada.
- **Barra de progresso do wizard ("3 de 6 - Documentos", RF06 e RNF07)**: se for fixa no topo, pode cobrir o elemento focado ao navegar por teclado - exatamente o caso do SC 2.4.11. Vira item do critério de verificação do RNF06, não apenas recomendação de design.
- **Alvos de toque (RNF06)**: o projeto adota 44 px, mas o AA (SC 2.5.8) pede 24 px. RNF06 registra a distinção - mínimo de 24 x 24 CSS px como exigência AA e 44 x 44 px como decisão de projeto equivalente ao AAA (SC 2.5.5) -, evitando alegar conformidade AA inexistente.
- **Wizard por benefício com dados da criança já coletados**: o SC 3.3.7 (A) exige auto-preenchimento ou seleção; o fluxo não pode obrigar a redigitar iniciais, data de nascimento e município a cada benefício.
- **Tela de login e recuperação de senha**: o SC 3.3.8 (AA) incide sobre a política de senha - exige alternativa ou mecanismo de apoio, além de permitir gerenciador de senhas e colar.
- **Processo completo (SC 5.2.3)**: se a tela de checklist ou a geração do PDF falhar em acessibilidade, o fluxo inteiro deixa de conformar; o PDF, por não ser conteúdo web, **não** está coberto pela WCAG - lacuna a declarar no artigo.


**Força da evidência:** **alta** - é a recomendação vigente do W3C (2024), com critérios testáveis e auditáveis um a um, verificáveis por inspeção e por teste. Ressalva metodológica: é norma, não estudo empírico, e o próprio documento declara que não cobre todas as necessidades cognitivas nem garante usabilidade para população de baixa escolaridade.






