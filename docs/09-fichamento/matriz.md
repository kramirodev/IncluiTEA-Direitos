# 5. MATRIZ DE ADERÊNCIA

Cada linha liga um achado de uma ficha a um requisito real do projeto. A coluna de lacuna é obrigatória: nenhuma fonte adere a todos os pontos.

**Quadro 1 – Matriz de aderência entre evidências e requisitos**

| Evidência (ficha) | Achado | Requisito/artefato | Como o software adere | Lacuna | Força da evidência |
|---|---|---|---|---|---|
| Ficha 01 (JMIR) | Complexidade de uso e custo de equipamento entre as barreiras mais citadas; 5,9% usavam e 79,6% demandavam serviços digitais de saúde para TEA | RNF07 (linguagem A2); RF06 (wizard) | Wizard por benefício, com etapa nomeada e uma pergunta por tela | Nenhum teste de compreensão com cuidadores foi executado; taxa de conclusão de tarefa não é medida | Média |
| Ficha 01 (JMIR) | Preferência por smartphone e rejeição a equipamento adicional | RNF08 (p95 de 1 s em 3G); RF09 (checklist) | Aplicação web responsiva, testável em 3G, sem instalação | Sem medição de posse de dispositivo e de qualidade de conexão do público-alvo | Média |
| Ficha 02 (PLOS Digital Health) | "Digital literacy among parents and clinicians could exacerbate health disparities" (p. 23) | RNF07; RF06 | Linguagem A2, uma pergunta por tela, nenhum campo de vídeo ou upload obrigatório | WCAG AA não cobre usabilidade cognitiva e não houve teste com baixo letramento | Alta |
| Ficha 02 (PLOS Digital Health) | Famílias socioeconomicamente vulneráveis foram prejudicadas no acesso ao telehealth (p. 22) | RNF07 (usabilidade e baixo letramento) | Fluxo sem câmera ou vídeo, linguagem A2 e encaminhamento presencial a UBS ou CER | O sistema não oferece canal assistido para quem não consegue usar a web | Alta |
| Ficha 03 (CSP/Fiocruz) | Sete de oito estados na faixa intermediária; contratualização sem grau avançado e subdimensão de desenho da rede com mediana de 0,0% | RF09 (órgão de destino); RF05 (município obrigatório) | Checklist indica órgão de destino e documento por benefício, com aviso de que a oferta varia por território | Sem base local de serviços habilitados por município; não mede fila nem tempo de espera | Média |
| Ficha 03 (CSP/Fiocruz) | Monitoramento da rede com mediana de 14,1% e protocolos com 37,5% | — | Evidência de contexto, sem aderência direta ao produto | O produto não cobre o achado; a única peça vizinha é a rastreabilidade da versão da regra (RN06, RF18), que não monitora a rede | Média |
| Ficha 04 (Revista Direito GV) | 53% das ações civis públicas tratam de interesses individuais; judicialização atomizada (seção 4.2) | RF13 (orientação pós-indeferimento); RN10 | Recurso administrativo como primeiro passo, com prazo e encaminhamento à Defensoria ou ao MP | Não mede judicialização evitada; o estudo é restrito a São Paulo | Alta |
| Ficha 04 (Revista Direito GV) | 345 inquéritos civis, 11 gerando ação civil pública (pouco mais de 3%); promotores preferem a via extrajudicial (seção 4.3) | RF12 (registro de indeferimento); RF14 (exportação) | Contagem regressiva do prazo de recurso e exportação consentida do checklist pelo responsável | Prazo ainda depende de confirmação na base legal vigente (ADR-002, D9) | Alta |
| Ficha 05 (WCAG 2.2) | SC 1.4.3 exige razão de contraste de 4,5:1 para texto normal | RNF06 | Tokens de cor definidos par a par (texto x fundo) e previsão de teste com axe | O PDF não é conteúdo web: não é coberto pela WCAG e não foi auditado como PDF/UA | Alta |
| Ficha 05 (WCAG 2.2) | SC 2.5.8 (AA) exige 24 x 24 CSS px; 44 px está no SC 2.5.5, nível AAA | RNF06 | Decisão de projeto de 44 px, declarada como acima do mínimo AA | O relatório de QA ainda não comprovou critério por critério, e o teste manual com leitor de tela não foi executado | Alta |
| Ficha 05 (WCAG 2.2) | SC 2.4.11: o foco por teclado não pode ficar oculto por conteúdo do autor | RNF06; RF06 (barra de progresso) | A barra fixa deve ser testada por teclado para não cobrir o elemento focado | A barra fixa ainda não foi testada em reflow de 320 px | Alta |
| Ficha 06 (Ipea) | Quase 3 milhões de famílias elegíveis por renda e cerca de 660 mil habilitadas | RF08 (avaliação); RN14 (resultado explicável) | Resultado por critério, com valor apurado, limite e motivo, em vez de binário | Renda é autodeclarada e não há consulta ao CadÚnico | Alta |
| Ficha 06 (Ipea) | Rio de Janeiro concentra quase 40% da pobreza excedente; 41 municípios respondem por quase 45% da diferença agregada | RF05 (município obrigatório); RF09 (órgão de destino) | Campo de município obrigatório e checklist por benefício | Meta municipal não pode virar critério individual; os dados são agregados | Alta |
| Ficha 06 (Ipea) | Travas administrativas com prazo: averiguação cadastral, óbito na família, cancelamento há menos de seis meses | RN03 (CadÚnico); RN15; RF09 (checklist) | Status e vigência por critério, com motivo e orientação de obtenção | RN15 cobre apenas documento vencido; travas administrativas não têm regra própria na v1 | Alta |

Fonte: elaborado pelo autor (2026).


