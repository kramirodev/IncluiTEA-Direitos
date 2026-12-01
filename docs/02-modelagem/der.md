# DER e Dicionário de Dados - IncluiTEA-Direitos

Versão: 1.0. Data: 2026-12-01. Responsável: analista de sistemas.
Fontes: docs/02-modelagem/classes.md, docs/01-requisitos/regras-de-negocio.md (RN01 a RN19), docs/01-requisitos/requisitos-funcionais.md (RF01 a RF18), docs/01-requisitos/requisitos-nao-funcionais.md, docs/04-adr/ADR-001-arquitetura.md, docs/04-adr/ADR-002-decisoes-de-escopo.md e docs/04-adr/ADR-003-decisoes-de-modelagem.md.
Formato: diagrama ER em Mermaid versionado como texto e dicionário de dados em tabela.

## 1. Convenções

- O modelo físico tem 17 tabelas. As 28 classes de classes.md viram 17 tabelas porque Perfil é coluna enumerada, Sessao não é persistida, as seis subclasses de Documento usam herança de tabela única e os três serviços de infraestrutura não têm persistência; ModeloDocumento é tabela própria.
- A tabela auditoria mantém o singular por ser nome não contável; as demais tabelas usam plural.
- A tabela documentos usa o discriminador tipo para representar LaudoMedico, ComprovanteResidencia, ComprovanteCadUnico, CartaoSus, DocumentoFoto e Cpf. As colunas específicas de cada especialização ficam nulas quando não se aplicam.
- Enumerações são gravadas como varchar com verificação na aplicação e restrição no banco quando o SGBD permitir. Os valores estão em classes.md, seção 1.
- O alvo é PostgreSQL 16. O fallback SQLite usa as mesmas tabelas, com migrations em modo batch do Alembic, conforme RNF10 e ADR-001 D2. Nenhuma tabela usa JSONB ou função exclusiva de PostgreSQL.
- Campos marcados como sensíveis são cifrados na aplicação antes de chegar ao banco, conforme RNF04 e ADR-001 D2. A chave fica em variável de ambiente, fora do repositório e do banco.
- A classificação LGPD do dicionário é operacional, para orientar o tratamento. A qualificação jurídica final está na base legal e no fichamento.

## 2. Diagrama ER

~~~mermaid
erDiagram
    usuarios {
        uuid id PK
        string email UK
        string senha_hash
        string papel
        int sessao_versao
        datetime criado_em
    }

    consentimentos {
        uuid id PK
        uuid usuario_id FK
        uuid familia_id FK
        uuid crianca_id FK
        string versao_termo
        datetime aceito_em
        datetime revogado_em
        string status
    }

    familias {
        uuid id PK
        uuid usuario_responsavel_id FK
        string municipio
        decimal renda_mensal
        int num_membros
        datetime criado_em
    }

    criancas {
        uuid id PK
        uuid familia_id FK
        string iniciais
        date data_nascimento
        text cid_criptografado
        datetime criado_em
        datetime atualizado_em
    }

    documentos {
        uuid id PK
        uuid familia_id FK
        uuid crianca_id FK
        string tipo
        string status
        string orgao_emissor
        date emitido_em
        date validade
        string nome_arquivo
        string mime
        int tamanho_bytes
        string hash_arquivo
        string caminho_armazenado
        text identificador_criptografado
        text cid_criptografado
        text observacoes_criptografadas
        datetime criado_em
        datetime atualizado_em
    }

    beneficios {
        uuid id PK
        string codigo UK
        string nome
        string orgao
        text ponto_atencao
        text descricao
        bool ativo
        datetime criado_em
    }

    versoes_regra {
        uuid id PK
        uuid beneficio_id FK
        int numero
        date vigencia_inicio
        date vigencia_fim
        string status
        text fonte_legal
        datetime criado_em
    }

    criterios_elegibilidade {
        uuid id PK
        uuid versao_regra_id FK
        string campo
        string operador
        string valor
        uuid parametro_id FK
        bool obrigatorio
        text motivo
        int ordem
    }

    parametros {
        uuid id PK
        uuid versao_regra_id FK
        string chave
        string valor
        string tipo
        text descricao
    }

    requerimentos {
        uuid id PK
        uuid familia_id FK
        uuid crianca_id FK
        uuid beneficio_id FK
        uuid versao_regra_id FK
        string status
        datetime criado_em
        datetime atualizado_em
        datetime concluido_em
        datetime deferido_em
        datetime indeferido_em
        date data_limite_recurso
        text motivo_indeferimento
    }

    avaliacoes_elegibilidade {
        uuid id PK
        uuid requerimento_id FK
        uuid versao_regra_id FK
        uuid usuario_id FK
        string status
        datetime avaliado_em
        text motivo_geral
    }

    resultados_criterio {
        uuid id PK
        uuid avaliacao_id FK
        uuid criterio_id FK
        string valor_apurado
        string limite_aplicado
        bool atende
        text motivo
    }

    itens_checklist {
        uuid id PK
        uuid requerimento_id FK
        uuid documento_id FK
        string descricao
        bool obrigatorio
        string status
        string orgao_destino
        text ponto_atencao
        int ordem
        datetime atualizado_em
    }

    modelos_documento {
        uuid id PK
        string tipo
        int versao
        text conteudo
        date vigencia_inicio
        bool ativo
        datetime criado_em
    }

    declaracoes {
        uuid id PK
        uuid requerimento_id FK
        uuid versao_regra_id FK
        uuid modelo_id FK
        int modelo_versao
        string caminho_arquivo
        string hash_arquivo
        datetime gerado_em
        uuid gerado_por_id FK
    }

    eventos_requerimento {
        uuid id PK
        uuid requerimento_id FK
        string tipo
        string status_anterior
        string status_novo
        text detalhe
        datetime ocorrido_em
        uuid usuario_id FK
    }

    auditoria {
        uuid id PK
        string acao
        string recurso
        uuid recurso_id
        uuid ator_id FK
        string origem_hash
        text detalhe
        datetime ocorrido_em
    }

    usuarios ||--o{ familias : responde
    usuarios ||--o{ consentimentos : concede
    familias ||--o{ consentimentos : refere
    criancas |o--o{ consentimentos : cobre
    familias ||--o{ criancas : contem
    familias ||--o{ documentos : possui
    criancas |o--o{ documentos : possui
    beneficios ||--o{ versoes_regra : versiona
    versoes_regra ||--o{ criterios_elegibilidade : define
    versoes_regra ||--o{ parametros : define
    parametros |o--o{ criterios_elegibilidade : parametriza
    familias ||--o{ requerimentos : abre
    criancas ||--o{ requerimentos : refere
    beneficios ||--o{ requerimentos : tipo
    versoes_regra ||--o{ requerimentos : congela
    versoes_regra ||--o{ avaliacoes_elegibilidade : registra
    versoes_regra ||--o{ declaracoes : cita
    requerimentos ||--o{ avaliacoes_elegibilidade : avalia
    usuarios ||--o{ avaliacoes_elegibilidade : registra
    avaliacoes_elegibilidade ||--o{ resultados_criterio : detalha
    criterios_elegibilidade ||--o{ resultados_criterio : fundamenta
    requerimentos ||--o{ itens_checklist : lista
    documentos |o--o{ itens_checklist : evidencia
    requerimentos ||--o{ declaracoes : emite
    modelos_documento ||--o{ declaracoes : versiona
    usuarios |o--o{ declaracoes : gera
    requerimentos ||--o{ eventos_requerimento : registra
    usuarios |o--o{ eventos_requerimento : registra
    usuarios |o--o{ auditoria : atua
~~~

## 3. Decisões de modelagem

### 3.1 Unicidade do requerimento ativo (RN01)

A regra é garantida por índice parcial único em requerimentos, nos campos crianca_id e beneficio_id, restrito aos status RASCUNHO, PENDENTE e EM_ANALISE. PostgreSQL 16 e SQLite suportam índice parcial; a aplicação também verifica a duplicidade antes de inserir, mas a restrição do banco é a definitiva. Requerimento em CONCLUIDO, DEFERIDO ou INDEFERIDO fica fora do índice, porque CONCLUIDO não é terminal e os dois últimos são terminais para edição.

### 3.2 Snapshot da versão da regra (RN06)

Requerimento, avaliacoes_elegibilidade e declaracoes guardam versao_regra_id. Declaracao guarda ainda modelo_id e modelo_versao, para rastrear o modelo de RF17 aplicado. O vínculo é imutável: reavaliar cria nova avaliacao_elegibilidade e novos resultados_criterio, sem alterar o registro anterior. O PDF gerado cita a versão e o período de vigência, o que permite reconstruir a decisão mesmo depois de o benefício mudar.

### 3.3 Criptografia de CID e laudo (RNF04)

O CID do perfil fica em criancas.cid_criptografado; o CID e as observações clínicas do laudo ficam em documentos.cid_criptografado e documentos.observacoes_criptografadas. O identificador do CartaoSus ou do CPF fica em documentos.identificador_criptografado. O arquivo do laudo é cifrado no armazenamento, e a tabela guarda apenas caminho, hash e metadados. A cifra é simétrica e autenticada, com chave em variável de ambiente. O CID do perfil é declaratório; o do documento preserva o conteúdo do laudo, e os dois não se sobrescrevem.

### 3.4 Evidência no checklist (RF09)

Cada registro de itens_checklist aponta para o documento que o comprova em documento_id, que é opcional enquanto a pendência existe. O status do item só passa a OK quando o documento referenciado está válido na data da avaliação. orgao_destino e ponto_atencao são copiados do benefício no momento da geração, para que o checklist continue reproduzível se o cadastro do benefício mudar depois. Critérios documentais usam a convenção campo = documento_<tipo>, operador = obrigatorio ou valido e valor = true; disso deriva o template do checklist, sem tabela adicional. Não existe tabela de serviços locais: o item informa o órgão do benefício e a orientação padrão, sem afirmar disponibilidade no município.

### 3.5 Território e órgão de destino (RN19)

familias.municipio é obrigatório. beneficios.orgao é obrigatório e é a única fonte do órgão de destino exibido no checklist. O município serve para orientar o encaminhamento local (UBS e CRAS do território) e para o filtro do checklist; não existe tabela de município para serviço nem promessa de disponibilidade local de terapia.

### 3.6 Decisões D10, D11 e D12

D10: criancas guarda iniciais e data de nascimento, não o nome completo; a declaração é modelo para preenchimento. D11: não há tabela de compartilhamento; a exportação de RF14 usa os dados da própria família. D12: não há tabela nem rota de reset administrativo; o fallback é procedimento de CLI auditado. A tabela auditoria registra o evento sem PII.

### 3.7 Modelo de documento versionado (D15)

A tabela modelos_documento guarda tipo, versao, conteudo, vigencia_inicio, ativo e criado_em. A declaracao registra modelo_id e modelo_versao, além de versao_regra_id, para que o PDF continue rastreável depois da publicação de um modelo novo. A unicidade de tipo e versao é garantida por índice; a seleção do modelo ativo é feita pelo serviço de geração.

## 4. Dicionário de dados

A coluna Origem LGPD usa a classificação operacional do projeto: sensível para dado de saúde; não sensível para identificador, credencial, metadado, dado pessoal, dado financeiro ou registro pseudonimizado. Texto livre deve ser preenchido sem dado clínico ou PII.

| Tabela | Campo | Tipo | Obrigatório | Origem LGPD |
|---|---|---|---|---|
| usuarios | id | uuid | Sim | Não sensível (identificador) |
| usuarios | email | varchar(255) | Sim | Não sensível (pessoal) |
| usuarios | senha_hash | varchar(255) | Sim | Não sensível (credencial) |
| usuarios | papel | varchar(20) | Sim | Não sensível (metadado) |
| usuarios | sessao_versao | int | Sim | Não sensível (metadado) |
| usuarios | criado_em | timestamptz | Sim | Não sensível (metadado) |
| consentimentos | id | uuid | Sim | Não sensível (identificador) |
| consentimentos | usuario_id | uuid | Sim | Não sensível (identificador) |
| consentimentos | familia_id | uuid | Sim | Não sensível (identificador) |
| consentimentos | crianca_id | uuid | Não | Não sensível (identificador) |
| consentimentos | versao_termo | varchar(30) | Sim | Não sensível (metadado) |
| consentimentos | aceito_em | timestamptz | Sim | Não sensível (metadado) |
| consentimentos | revogado_em | timestamptz | Não | Não sensível (metadado) |
| consentimentos | status | varchar(20) | Sim | Não sensível (metadado) |
| familias | id | uuid | Sim | Não sensível (identificador) |
| familias | usuario_responsavel_id | uuid | Sim | Não sensível (identificador) |
| familias | municipio | varchar(120) | Sim | Não sensível (pessoal) |
| familias | renda_mensal | numeric(12,2) | Condicional | Não sensível (financeiro) |
| familias | num_membros | int | Condicional | Não sensível (pessoal) |
| familias | criado_em | timestamptz | Sim | Não sensível (metadado) |
| criancas | id | uuid | Sim | Não sensível (identificador) |
| criancas | familia_id | uuid | Sim | Não sensível (identificador) |
| criancas | iniciais | varchar(20) | Sim | Não sensível (pessoal de criança) |
| criancas | data_nascimento | date | Sim | Não sensível (pessoal de criança) |
| criancas | cid_criptografado | text | Não | Sensível (saúde) |
| criancas | criado_em | timestamptz | Sim | Não sensível (metadado) |
| criancas | atualizado_em | timestamptz | Sim | Não sensível (metadado) |
| documentos | id | uuid | Sim | Não sensível (identificador) |
| documentos | familia_id | uuid | Sim | Não sensível (identificador) |
| documentos | crianca_id | uuid | Não | Não sensível (identificador) |
| documentos | tipo | varchar(30) | Sim | Não sensível (metadado) |
| documentos | status | varchar(20) | Sim | Não sensível (metadado) |
| documentos | orgao_emissor | varchar(120) | Não | Não sensível (metadado) |
| documentos | emitido_em | date | Não | Não sensível (metadado) |
| documentos | validade | date | Não | Não sensível (metadado) |
| documentos | nome_arquivo | varchar(120) | Sim | Não sensível (metadado) |
| documentos | mime | varchar(100) | Sim | Não sensível (metadado) |
| documentos | tamanho_bytes | int | Sim | Não sensível (metadado) |
| documentos | hash_arquivo | varchar(64) | Sim | Não sensível (metadado) |
| documentos | caminho_armazenado | varchar(255) | Sim | Não sensível (metadado) |
| documentos | identificador_criptografado | text | Não | Sensível (saúde) quando CartaoSus; não sensível (pessoal) nos demais |
| documentos | cid_criptografado | text | Não | Sensível (saúde) |
| documentos | observacoes_criptografadas | text | Não | Sensível (saúde) |
| documentos | criado_em | timestamptz | Sim | Não sensível (metadado) |
| documentos | atualizado_em | timestamptz | Sim | Não sensível (metadado) |
| beneficios | id | uuid | Sim | Não sensível (identificador) |
| beneficios | codigo | varchar(30) | Sim | Não sensível (metadado) |
| beneficios | nome | varchar(120) | Sim | Não sensível (metadado) |
| beneficios | orgao | varchar(120) | Sim | Não sensível (metadado) |
| beneficios | ponto_atencao | text | Não | Não sensível (metadado) |
| beneficios | descricao | text | Não | Não sensível (metadado) |
| beneficios | ativo | boolean | Sim | Não sensível (metadado) |
| beneficios | criado_em | timestamptz | Sim | Não sensível (metadado) |
| modelos_documento | id | uuid | Sim | Não sensível (identificador) |
| modelos_documento | tipo | varchar(40) | Sim | Não sensível (metadado) |
| modelos_documento | versao | int | Sim | Não sensível (metadado) |
| modelos_documento | conteudo | text | Sim | Não sensível (metadado) |
| modelos_documento | vigencia_inicio | date | Sim | Não sensível (metadado) |
| modelos_documento | ativo | boolean | Sim | Não sensível (metadado) |
| modelos_documento | criado_em | timestamptz | Sim | Não sensível (metadado) |
| versoes_regra | id | uuid | Sim | Não sensível (identificador) |
| versoes_regra | beneficio_id | uuid | Sim | Não sensível (identificador) |
| versoes_regra | numero | int | Sim | Não sensível (metadado) |
| versoes_regra | vigencia_inicio | date | Sim | Não sensível (metadado) |
| versoes_regra | vigencia_fim | date | Não | Não sensível (metadado) |
| versoes_regra | status | varchar(20) | Sim | Não sensível (metadado) |
| versoes_regra | fonte_legal | text | Não | Não sensível (metadado) |
| versoes_regra | criado_em | timestamptz | Sim | Não sensível (metadado) |
| criterios_elegibilidade | id | uuid | Sim | Não sensível (identificador) |
| criterios_elegibilidade | versao_regra_id | uuid | Sim | Não sensível (identificador) |
| criterios_elegibilidade | campo | varchar(60) | Sim | Não sensível (metadado) |
| criterios_elegibilidade | operador | varchar(20) | Sim | Não sensível (metadado) |
| criterios_elegibilidade | valor | text | Condicional | Não sensível (metadado) |
| criterios_elegibilidade | parametro_id | uuid | Não | Não sensível (identificador) |
| criterios_elegibilidade | obrigatorio | boolean | Sim | Não sensível (metadado) |
| criterios_elegibilidade | motivo | text | Sim | Não sensível (metadado) |
| criterios_elegibilidade | ordem | int | Sim | Não sensível (metadado) |
| parametros | id | uuid | Sim | Não sensível (identificador) |
| parametros | versao_regra_id | uuid | Sim | Não sensível (identificador) |
| parametros | chave | varchar(60) | Sim | Não sensível (metadado) |
| parametros | valor | text | Sim | Não sensível (metadado) |
| parametros | tipo | varchar(20) | Sim | Não sensível (metadado) |
| parametros | descricao | text | Não | Não sensível (metadado) |
| requerimentos | id | uuid | Sim | Não sensível (identificador) |
| requerimentos | familia_id | uuid | Sim | Não sensível (identificador) |
| requerimentos | crianca_id | uuid | Sim | Não sensível (identificador) |
| requerimentos | beneficio_id | uuid | Sim | Não sensível (identificador) |
| requerimentos | versao_regra_id | uuid | Sim | Não sensível (identificador) |
| requerimentos | status | varchar(20) | Sim | Não sensível (metadado) |
| requerimentos | criado_em | timestamptz | Sim | Não sensível (metadado) |
| requerimentos | atualizado_em | timestamptz | Sim | Não sensível (metadado) |
| requerimentos | concluido_em | timestamptz | Não | Não sensível (metadado) |
| requerimentos | deferido_em | timestamptz | Não | Não sensível (metadado) |
| requerimentos | indeferido_em | timestamptz | Não | Não sensível (metadado) |
| requerimentos | data_limite_recurso | date | Não | Não sensível (metadado) |
| requerimentos | motivo_indeferimento | text | Não | Não sensível (operacional; preencher sem dado clínico ou PII) |
| avaliacoes_elegibilidade | id | uuid | Sim | Não sensível (identificador) |
| avaliacoes_elegibilidade | requerimento_id | uuid | Sim | Não sensível (identificador) |
| avaliacoes_elegibilidade | versao_regra_id | uuid | Sim | Não sensível (identificador) |
| avaliacoes_elegibilidade | usuario_id | uuid | Sim | Não sensível (identificador) |
| avaliacoes_elegibilidade | status | varchar(20) | Sim | Não sensível (metadado) |
| avaliacoes_elegibilidade | avaliado_em | timestamptz | Sim | Não sensível (metadado) |
| avaliacoes_elegibilidade | motivo_geral | text | Não | Não sensível (operacional) |
| resultados_criterio | id | uuid | Sim | Não sensível (identificador) |
| resultados_criterio | avaliacao_id | uuid | Sim | Não sensível (identificador) |
| resultados_criterio | criterio_id | uuid | Sim | Não sensível (identificador) |
| resultados_criterio | valor_apurado | varchar(120) | Sim | Não sensível (metadado) |
| resultados_criterio | limite_aplicado | varchar(120) | Não | Não sensível (metadado) |
| resultados_criterio | atende | boolean | Sim | Não sensível (metadado) |
| resultados_criterio | motivo | text | Não | Não sensível (metadado) |
| itens_checklist | id | uuid | Sim | Não sensível (identificador) |
| itens_checklist | requerimento_id | uuid | Sim | Não sensível (identificador) |
| itens_checklist | documento_id | uuid | Não | Não sensível (identificador) |
| itens_checklist | descricao | varchar(160) | Sim | Não sensível (metadado) |
| itens_checklist | obrigatorio | boolean | Sim | Não sensível (metadado) |
| itens_checklist | status | varchar(20) | Sim | Não sensível (metadado) |
| itens_checklist | orgao_destino | varchar(120) | Sim | Não sensível (metadado) |
| itens_checklist | ponto_atencao | text | Não | Não sensível (metadado) |
| itens_checklist | ordem | int | Sim | Não sensível (metadado) |
| itens_checklist | atualizado_em | timestamptz | Sim | Não sensível (metadado) |
| declaracoes | id | uuid | Sim | Não sensível (identificador) |
| declaracoes | requerimento_id | uuid | Sim | Não sensível (identificador) |
| declaracoes | versao_regra_id | uuid | Sim | Não sensível (identificador) |
| declaracoes | modelo_id | uuid | Sim | Não sensível (identificador) |
| declaracoes | modelo_versao | int | Sim | Não sensível (metadado) |
| declaracoes | caminho_arquivo | varchar(255) | Sim | Não sensível (metadado) |
| declaracoes | hash_arquivo | varchar(64) | Sim | Não sensível (metadado) |
| declaracoes | gerado_em | timestamptz | Sim | Não sensível (metadado) |
| declaracoes | gerado_por_id | uuid | Não | Não sensível (identificador) |
| eventos_requerimento | id | uuid | Sim | Não sensível (identificador) |
| eventos_requerimento | requerimento_id | uuid | Sim | Não sensível (identificador) |
| eventos_requerimento | tipo | varchar(30) | Sim | Não sensível (metadado) |
| eventos_requerimento | status_anterior | varchar(20) | Não | Não sensível (metadado) |
| eventos_requerimento | status_novo | varchar(20) | Não | Não sensível (metadado) |
| eventos_requerimento | detalhe | text | Não | Não sensível (operacional; preencher sem dado clínico ou PII) |
| eventos_requerimento | ocorrido_em | timestamptz | Sim | Não sensível (metadado) |
| eventos_requerimento | usuario_id | uuid | Não | Não sensível (identificador) |
| auditoria | id | uuid | Sim | Não sensível (identificador) |
| auditoria | acao | varchar(60) | Sim | Não sensível (metadado) |
| auditoria | recurso | varchar(40) | Sim | Não sensível (metadado) |
| auditoria | recurso_id | uuid | Não | Não sensível (identificador) |
| auditoria | ator_id | uuid | Não | Não sensível (identificador) |
| auditoria | origem_hash | varchar(64) | Não | Não sensível (pseudonimizado) |
| auditoria | detalhe | text | Não | Não sensível (sem PII) |
| auditoria | ocorrido_em | timestamptz | Sim | Não sensível (metadado) |

## 5. Índices e restrições

| Nome | Tabela | Campos | Tipo | Regra que sustenta |
|---|---|---|---|---|
| ux_usuarios_email | usuarios | email | único | login e unicidade de conta |
| ux_beneficios_codigo | beneficios | codigo | único | identificação estável do benefício |
| ux_modelos_documento_tipo_versao | modelos_documento | tipo, versao | único | D15, uma versão por tipo de modelo |
| ux_versoes_regra_beneficio_numero | versoes_regra | beneficio_id, numero | único | RN13 |
| ux_versoes_regra_vigente | versoes_regra | beneficio_id, status parcial para VIGENTE | parcial único | RN13, uma versão vigente por benefício |
| ux_parametros_versao_chave | parametros | versao_regra_id, chave | único | leitura determinística do parâmetro |
| ux_resultados_avaliacao_criterio | resultados_criterio | avaliacao_id, criterio_id | único | RN14, um resultado por critério e avaliação |
| ux_requerimento_ativo | requerimentos | crianca_id, beneficio_id, status parcial para RASCUNHO, PENDENTE e EM_ANALISE | parcial único | RN01 |
| ix_documentos_familia | documentos | familia_id, tipo | comum | RN09 e listagem do checklist |
| ix_requerimentos_crianca | requerimentos | crianca_id, status | comum | painel do responsável |
| ix_itens_checklist_requerimento | itens_checklist | requerimento_id, ordem | comum | RF09 |
| ix_eventos_requerimento | eventos_requerimento | requerimento_id, ocorrido_em | comum | histórico de RF18 |
| ix_auditoria_ocorrido | auditoria | ocorrido_em | comum | RNF12 |
| ix_consentimentos_usuario | consentimentos | usuario_id, aceito_em | comum | RN07 |

## 6. Dúvidas em aberto

- Consentimento por família ou por criança: consentimentos.crianca_id é opcional. Se a decisão for por criança, o campo passa a obrigatório e a relação com criancas muda de zero ou um para um.
- Retenção de auditoria e de eventos: RNF12 e RNF05 exigem política documentada, mas o prazo não foi definido. Sem ele, não é possível fechar a rotina de expurgo.