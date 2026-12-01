# Regras de Negócio - IncluiTEA-Direitos

Versão: 1.0. Data: 2026-12-01. Responsável: analista de sistemas.
Fontes: documento de escopo do projeto (seções 2 e 5) e docs/04-adr/ADR-001-arquitetura.md (D4, D6, D7).
Formato: quadro com Identificador, Nome e Descrição, conforme o PDF-modelo.

## 1. Como ler este documento

- Cada RN descreve um comportamento do domínio, independente de tela e de tecnologia.
- A descrição segue o padrão condição, ação e resultado, para permitir teste direto.
- Regras que dependem de lei não fixam número nem prazo neste documento: remetem ao critério versionado no banco, conforme base legal vigente, com dispositivos conferidos em docs/09-fichamento/referencias.md.
- Os identificadores são estáveis. Uma regra nova recebe o próximo número livre; nenhuma regra existente é renumerada.
- O termo requerimento ativo designa o requerimento nos estados rascunho, pendente ou em análise.

## 2. Quadro 1 - Regras de negócio

| Identificador | Nome | Descrição |
|---|---|---|
| RN01 | Um requerimento ativo por criança e benefício | O sistema deve impedir a abertura de um segundo requerimento para a mesma criança e o mesmo benefício enquanto existir um requerimento ativo (RASCUNHO, PENDENTE ou EM_ANALISE); ao detectar a duplicidade, deve abrir o requerimento existente. Requerimento em CONCLUIDO, DEFERIDO ou INDEFERIDO não pode ser editado, apenas consultado ou copiado para um novo. CONCLUIDO é marco de emissão do checklist e do PDF e de protocolo, bloqueia edição de conteúdo, mas não é estado terminal: a passagem para DEFERIDO ou INDEFERIDO é transição de estado, registrada como decisão do órgão, e não edição. DEFERIDO e INDEFERIDO são estados terminais. Benefício inativo não pode ser requerido. |
| RN02 | Elegibilidade do BPC por renda per capita | Quando o benefício exigir critério de renda, o sistema deve calcular a renda per capita dividindo a renda mensal familiar declarada pelo número de membros informado, comparar o resultado com o limite registrado no critério da versão vigente e gravar o resultado como atende ou não atende, com valor apurado, limite aplicado e fundamento. O limite deve vir do critério versionado, conforme base legal vigente, e não pode estar fixado no código nem no texto da tela. |
| RN03 | CadÚnico obrigatório e atualizado | Quando o benefício exigir CadÚnico, o sistema deve verificar se há CadÚnico declarado e se a data da última atualização está dentro do prazo definido na versão vigente; se estiver ausente ou vencido, deve registrar pendência bloqueante com motivo e orientação de atualização no CRAS, conforme base legal vigente. |
| RN04 | Documento obrigatório pendente | Quando faltar documento obrigatório, ou o documento estiver inválido ou vencido, o sistema deve manter o requerimento no estado pendente, impedir a conclusão e listar cada pendência com nome do documento, motivo e local de obtenção. |
| RN05 | Emissão do checklist apenas com 100% dos obrigatórios | O sistema deve emitir checklist e declaração somente quando todos os documentos obrigatórios da versão vigente estiverem válidos na data da emissão; caso contrário, deve exibir a lista do que falta e não gerar o arquivo. |
| RN06 | Versão da regra vigente no momento do requerimento | O sistema deve gravar, em cada requerimento e em cada avaliação, o identificador e o período de vigência da versão da regra aplicada, e incluir essa referência no PDF gerado; uma reavaliação posterior deve criar novo registro sem alterar o snapshot anterior. |
| RN07 | Consentimento do responsável legal | O sistema deve exigir consentimento explícito do responsável legal, com data, versão do termo e identificação do usuário, antes de armazenar dado pessoal sensível da criança; a revogação deve impedir novos tratamentos a partir da data e manter o registro histórico do consentimento e da revogação. |
| RN08 | Exclusão de dados a pedido do titular | Quando o responsável solicitar a exclusão, o sistema deve apagar ou anonimizar, em uma única operação, os dados da família, das crianças, dos documentos, das avaliações e dos PDFs gerados, registrar o evento de auditoria sem PII e confirmar a conclusão ao usuário. |
| RN09 | Acesso restrito à própria família | Em toda requisição a família, criança, documento, avaliação ou requerimento, o sistema deve verificar o vínculo entre o usuário autenticado e a família; sem vínculo, deve negar o acesso com resposta que não revele a existência do recurso e registrar a tentativa sem PII. |
| RN10 | Prazo de recurso após indeferimento | Quando o requerimento for marcado como indeferido, o sistema deve calcular a data-limite de recurso somando o prazo definido na versão vigente da regra à data do indeferimento, exibir a contagem de dias restantes e, após o vencimento, substituir a ação de recorrer por orientação de procurar a Defensoria Pública ou o Ministério Público, conforme base legal vigente. |
| RN11 | Upload com tipo e tamanho permitidos | O sistema deve aceitar upload somente de PDF, JPG e PNG, até o tamanho máximo definido em configuração, validar o tipo real do arquivo além da extensão, renomeá-lo com identificador aleatório, armazená-lo fora de diretório público e rejeitar, com mensagem específica, o arquivo que não atender. |
| RN12 | Vedação de diagnóstico e de promessa de deferimento | O sistema não deve emitir diagnóstico, laudo, prognóstico, indicação clínica nem garantia de deferimento; toda tela que trate de benefício deve exibir aviso de que o conteúdo é orientativo, com a data de vigência da regra citada, e encaminhar dúvida clínica ou jurídica à rede competente. |
| RN13 | Elegibilidade como dado versionado | O sistema deve representar cada critério de elegibilidade como registro com campo, operador, valor, versão e vigência, de modo que criar ou alterar um benefício seja operação de cadastro, sem alteração de código ou nova implantação, e que exista no máximo uma versão vigente por benefício em cada data. |
| RN14 | Avaliação explicável e auditável | O sistema deve persistir cada avaliação com versão da regra, data e hora, usuário, resultado por critério (valor apurado, limite, atende ou não atende) e motivo textual; o resultado agregado deve ser elegível, não elegível ou pendente e deve ser reproduzível a partir do registro gravado. |
| RN15 | Documento vencido equivale a pendente | O sistema deve considerar vencido o documento cuja data de validade seja anterior à data da avaliação; documento vencido deve contar como pendência, gerar motivo e bloquear a emissão do checklist, ainda que tenha sido aprovado em avaliação anterior. |
| RN16 | Representação legal da criança | O sistema deve manter toda criança vinculada a uma família e a um responsável legal que declara o vínculo no cadastro; a criança não deve possuir credencial própria e só pode ser acessada por usuários vinculados à mesma família. |
| RN17 | Administrador sem acesso a dados de famílias | O perfil administrador deve poder criar, versionar e desativar benefícios, critérios e modelos de documento, mas não deve visualizar, exportar nem alterar dados de famílias, crianças, documentos, avaliações ou requerimentos; telas administrativas não podem exibir PII. |
| RN18 | Minimização de dados da criança | O sistema deve coletar apenas os dados necessários à finalidade do requerimento; no perfil da criança, deve usar iniciais e data de nascimento e tratar CID e laudo como opcionais, sem bloquear o cadastro pela ausência; a exigência de laudo como documento obrigatório deve vir do critério versionado do benefício, não do perfil. |
| RN19 | Território obrigatório para orientação local | O sistema deve exigir o município no cadastro da família e usá-lo para orientar o encaminhamento local (UBS e CRAS do território) e para o filtro do checklist. O órgão de destino exibido no checklist deve vir do campo orgao do benefício, não de uma tabela de serviços habilitados. Sem tabela local de serviços, a v1 não deve afirmar disponibilidade local de terapia ou serviço: deve exibir apenas o ponto de atenção padrão do benefício. A ausência de município deve ser tratada como pendência bloqueante para a emissão do checklist, com motivo e orientação de preenchimento. |

## 3. Notas de aplicação

### 3.1 Motor de elegibilidade

As regras RN02, RN03, RN13, RN14 e RN15 formam o núcleo do motor. O serviço de elegibilidade interpreta critérios persistidos e não conhece o nome de nenhum benefício. Incluir um benefício novo é operação de cadastro (RN13), e o resultado precisa ser justificável por critério (RN14). Limites de renda, prazos de atualização do CadÚnico e prazos de recurso são lidos da versão vigente, nunca de constante no código.

### 3.2 Ciclo de vida do requerimento

RN01 define a unicidade do requerimento ativo. RN04 e RN15 definem quando o requerimento fica pendente. RN05 define a condição de emissão do checklist. RN06 garante que a versão da regra usada seja preservada. RN10 cobre o ramo de indeferimento. Essas regras delimitam os estados que o diagrama de atividades e o DER devem representar.

### 3.3 Proteção de dados

RN07, RN08, RN09, RN17 e RN18 derivam da LGPD e da decisão D6 da ADR-001. RN09 é o controle de autorização por recurso e exige teste de IDOR. RN17 separa o perfil administrativo dos dados das famílias. RN18 aplica minimização: o perfil da criança não exige nome completo nem CID.

### 3.4 Limite de produto

RN12 é regra de produto e exigência ética do artigo. Ela alcança qualquer tela, PDF ou texto gerado pelo sistema, inclusive os modelos administrados por RF17.

### 3.5 Estados do requerimento

A lista abaixo padroniza os estados usados em RN01, RN04, RN05, RN10 e RF06. O diagrama de atividades e o DER devem usar exatamente estes nomes.

| Estado | Significado | Edição |
|---|---|---|
| RASCUNHO | requerimento iniciado e ainda em preenchimento | permitida |
| PENDENTE | falta documento obrigatório, dado ou correção | permitida |
| EM_ANALISE | critérios em avaliação ou documentação em conferência | bloqueada |
| CONCLUIDO | marco de emissão do checklist e do PDF e de protocolo; não é estado terminal | bloqueada para conteúdo |
| DEFERIDO | decisão favorável registrada; estado terminal | bloqueada |
| INDEFERIDO | decisão desfavorável registrada; estado terminal para edição, com prazo de recurso previsto em RN10 | bloqueada |

CONCLUIDO não é estado terminal: a passagem para DEFERIDO ou INDEFERIDO é transição de estado, que registra a decisão do órgão, e não edição de conteúdo. O recurso de RN10 também não cria novo estado: é registrado como evento vinculado ao requerimento INDEFERIDO, com data-limite calculada. Requerimento DEFERIDO ou INDEFERIDO não pode voltar a RASCUNHO.

## 4. Cobertura RN para RF

| RN | Requisito funcional que a implementa |
|---|---|
| RN01 | RF06 |
| RN02 | RF08 |
| RN03 | RF08 |
| RN04 | RF09, RF11 |
| RN05 | RF09, RF10 |
| RN06 | RF10, RF16, RF18 |
| RN07 | RF01, RF04 |
| RN08 | RF14, RF15 |
| RN09 | RF02, RF03, RF05, RF18 |
| RN10 | RF11, RF12, RF13 |
| RN11 | RF07 |
| RN12 | RF10, RF13, RF17 |
| RN13 | RF06, RF08, RF16 |
| RN14 | RF08, RF18 |
| RN15 | RF07, RF09 |
| RN16 | RF01, RF05 |
| RN17 | RF16, RF17 |
| RN18 | RF04, RF05, RF14 |
| RN19 | RF05, RF09 |

Toda RN acima possui pelo menos um requisito funcional correspondente e deve constar de pelo menos um caso de uso em docs/02-modelagem/casos-de-uso.md.