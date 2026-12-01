# Diagrama de Classes - IncluiTEA-Direitos

Versão: 1.0. Data: 2026-12-01. Responsável: analista de sistemas.
Fontes: docs/01-requisitos/regras-de-negocio.md (RN01 a RN19), docs/01-requisitos/requisitos-funcionais.md (RF01 a RF18), docs/01-requisitos/requisitos-nao-funcionais.md, docs/04-adr/ADR-001-arquitetura.md, docs/04-adr/ADR-002-decisoes-de-escopo.md e docs/04-adr/ADR-003-decisoes-de-modelagem.md.
Formato: diagrama Mermaid versionado como texto; nomes de classe iguais aos nomes de tabela que o backend utiliza.

## 1. Convenções

- O modelo tem 28 classes, distribuídas em seis grupos: Identidade e Acesso, Família, Documentação, Direitos, Execução do Requerimento e Infraestrutura.
- Nome de classe é o nome de entidade do backend; a tabela correspondente usa o plural já fixado na ADR-001 (usuarios, familias, beneficios, criterios_elegibilidade), sem sufixo de ORM. As exceções estão declaradas abaixo e justificadas no texto.
- Perfil é uma enumeração persistida na coluna usuarios.papel. Sessao é um objeto de valor do cookie assinado, não uma tabela. As seis subclasses de Documento usam herança de tabela única no DER. ModeloDocumento é uma entidade persistida com tabela própria. GeradorPDF, ServicoElegibilidade e ArmazenamentoArquivo são serviços sem persistência.
- Multiplicidades seguem a notação do Mermaid: 1, *, 0..1. Relação sem seta indica associação; seta tracejada indica dependência de serviço.
- Enumerações do domínio: Papel (CUIDADOR, ADMIN); StatusRequerimento (RASCUNHO, PENDENTE, EM_ANALISE, CONCLUIDO, DEFERIDO, INDEFERIDO); StatusDocumento (PENDENTE, VALIDO, VENCIDO, REJEITADO); StatusItem (PENDENTE, OK, DISPENSADO); StatusAvaliacao (ELEGIVEL, NAO_ELEGIVEL, PENDENTE); StatusVersao (RASCUNHO, VIGENTE, ENCERRADA); StatusConsentimento (ACEITO, REVOGADO); TipoEvento (CRIACAO, AVALIACAO, EMISSAO_PDF, MUDANCA_STATUS, INDEFERIMENTO, RECURSO, EXCLUSAO).

## 2. Diagrama

~~~mermaid
classDiagram
    class Usuario {
        +UUID id
        +String email
        +String senha_hash
        +Perfil papel
        +int sessao_versao
        +DateTime criado_em
        +autenticar(senha)
        +solicitar_reset()
        +incrementar_sessao_versao()
        +pode_acessar(familia_id)
    }

    class Sessao {
        +UUID usuario_id
        +int versao
        +DateTime expira_em
        +String csrf_token
        +valida(usuario)
        +renovar()
    }

    class Consentimento {
        +UUID id
        +UUID usuario_id
        +UUID familia_id
        +UUID crianca_id
        +String versao_termo
        +DateTime aceito_em
        +DateTime revogado_em
        +String status
        +registrar_aceite()
        +revogar()
    }

    class Perfil {
        <<Enumeration>>
        CUIDADOR
        ADMIN
    }

    class Familia {
        +UUID id
        +UUID usuario_responsavel_id
        +String municipio
        +Decimal renda_mensal
        +int num_membros
        +DateTime criado_em
        +renda_per_capita()
        +possui_municipio()
    }

    class Crianca {
        +UUID id
        +UUID familia_id
        +String iniciais
        +Date data_nascimento
        +String cid_criptografado
        +DateTime criado_em
        +DateTime atualizado_em
        +idade_em(data)
    }

    class Documento {
        <<Abstract>>
        +UUID id
        +UUID familia_id
        +UUID crianca_id
        +String tipo
        +String status
        +String orgao_emissor
        +Date emitido_em
        +Date validade
        +String nome_arquivo
        +String mime
        +int tamanho_bytes
        +String hash_arquivo
        +String caminho_armazenado
        +DateTime criado_em
        +DateTime atualizado_em
        +valido_em(data)
    }

    class LaudoMedico {
        +String cid_criptografado
        +String observacoes_criptografadas
    }
    class ComprovanteResidencia
    class ComprovanteCadUnico
    class CartaoSus {
        +String identificador_criptografado
    }
    class DocumentoFoto
    class Cpf {
        +String identificador_criptografado
    }
    class ModeloDocumento {
        +UUID id
        +String tipo
        +int versao
        +String conteudo
        +Date vigencia_inicio
        +bool ativo
        +DateTime criado_em
        +vigente_em(data)
    }

    class Beneficio {
        +UUID id
        +String codigo
        +String nome
        +String orgao
        +String ponto_atencao
        +String descricao
        +bool ativo
        +DateTime criado_em
        +versao_vigente(data)
    }

    class VersaoRegra {
        +UUID id
        +UUID beneficio_id
        +int numero
        +Date vigencia_inicio
        +Date vigencia_fim
        +String status
        +String fonte_legal
        +DateTime criado_em
        +vigente_em(data)
    }

    class CriterioElegibilidade {
        +UUID id
        +UUID versao_regra_id
        +String campo
        +String operador
        +String valor
        +UUID parametro_id
        +bool obrigatorio
        +String motivo
        +int ordem
    }

    class Parametro {
        +UUID id
        +UUID versao_regra_id
        +String chave
        +String valor
        +String tipo
        +String descricao
    }

    class Requerimento {
        +UUID id
        +UUID familia_id
        +UUID crianca_id
        +UUID beneficio_id
        +UUID versao_regra_id
        +String status
        +DateTime criado_em
        +DateTime atualizado_em
        +DateTime concluido_em
        +DateTime deferido_em
        +DateTime indeferido_em
        +Date data_limite_recurso
        +String motivo_indeferimento
        +editavel()
        +transicionar(novo_status)
    }

    class AvaliacaoElegibilidade {
        +UUID id
        +UUID requerimento_id
        +UUID versao_regra_id
        +UUID usuario_id
        +String status
        +DateTime avaliado_em
        +String motivo_geral
        +resultado_agregado()
    }

    class ResultadoCriterio {
        +UUID id
        +UUID avaliacao_id
        +UUID criterio_id
        +String valor_apurado
        +String limite_aplicado
        +bool atende
        +String motivo
    }

    class ItemChecklist {
        +UUID id
        +UUID requerimento_id
        +UUID documento_id
        +String descricao
        +bool obrigatorio
        +String status
        +String orgao_destino
        +String ponto_atencao
        +int ordem
        +DateTime atualizado_em
        +concluido()
    }

    class Declaracao {
        +UUID id
        +UUID requerimento_id
        +UUID versao_regra_id
        +UUID modelo_id
        +int modelo_versao
        +String caminho_arquivo
        +String hash_arquivo
        +DateTime gerado_em
        +UUID gerado_por_id
    }

    class EventoRequerimento {
        +UUID id
        +UUID requerimento_id
        +String tipo
        +String status_anterior
        +String status_novo
        +String detalhe
        +DateTime ocorrido_em
        +UUID usuario_id
    }

    class GeradorPDF {
        +gerar(requerimento)
        +aplicar_aviso_orientativo(declaracao)
    }

    class ServicoElegibilidade {
        +avaliar(requerimento)
        +explicar(resultado)
    }

    class ArmazenamentoArquivo {
        +salvar(arquivo)
        +remover(caminho)
        +validar_tipo_mime(arquivo)
    }

    class Auditoria {
        +UUID id
        +String acao
        +String recurso
        +UUID recurso_id
        +UUID ator_id
        +String origem_hash
        +String detalhe
        +DateTime ocorrido_em
        +registrar(acao)
    }

    Usuario ..> Perfil : usa
    Usuario "1" --> "*" Familia : responde
    Usuario "1" --> "*" Consentimento : concede
    Usuario "1" --> "*" AvaliacaoElegibilidade : registra
    Usuario "0..1" --> "*" Declaracao : gera
    Usuario "0..1" --> "*" EventoRequerimento : registra
    Usuario "0..1" --> "*" Auditoria : atua
    Familia "1" --> "*" Consentimento : refere
    Familia "1" --> "*" Crianca : contem
    Familia "1" --> "*" Documento : possui
    Crianca "0..1" --> "*" Consentimento : cobre
    Crianca "0..1" --> "*" Documento : possui
    Documento <|-- LaudoMedico
    Documento <|-- ComprovanteResidencia
    Documento <|-- ComprovanteCadUnico
    Documento <|-- CartaoSus
    Documento <|-- DocumentoFoto
    Documento <|-- Cpf
    Beneficio "1" --> "*" VersaoRegra : versiona
    VersaoRegra "1" --> "*" CriterioElegibilidade : define
    VersaoRegra "1" --> "*" Parametro : define
    CriterioElegibilidade "*" --> "0..1" Parametro : usa
    Familia "1" --> "*" Requerimento : abre
    Crianca "1" --> "*" Requerimento : refere
    Beneficio "1" --> "*" Requerimento : tipo
    VersaoRegra "1" --> "*" Requerimento : congela
    VersaoRegra "1" --> "*" AvaliacaoElegibilidade : registra
    VersaoRegra "1" --> "*" Declaracao : cita
    Requerimento "1" --> "*" AvaliacaoElegibilidade : avalia
    AvaliacaoElegibilidade "1" --> "*" ResultadoCriterio : detalha
    CriterioElegibilidade "1" --> "*" ResultadoCriterio : fundamenta
    Requerimento "1" --> "*" ItemChecklist : lista
    Documento "0..1" --> "*" ItemChecklist : evidencia
    Requerimento "1" --> "*" Declaracao : emite
    ModeloDocumento "1" --> "*" Declaracao : versiona
    Requerimento "1" --> "*" EventoRequerimento : registra
    ServicoElegibilidade ..> VersaoRegra : le
    ServicoElegibilidade ..> AvaliacaoElegibilidade : produz
    GeradorPDF ..> Declaracao : gera
    GeradorPDF ..> VersaoRegra : cita
    ArmazenamentoArquivo ..> Documento : armazena
    Sessao ..> Usuario : valida versao
    Auditoria ..> Usuario : referencia
~~~

## 3. Explicação dos grupos e das classes centrais

### 3.1 Identidade e Acesso

Usuario é a raiz de autenticação e autorização. Ele guarda e-mail único, hash Argon2id, papel e o campo sessao_versao, que implementa o logout global de RF02: cada cookie assinado carrega a versão vigente e só é aceito enquanto ela coincidir com a versão do usuário; o logout global incrementa o campo e invalida todos os cookies anteriores. Sessao é um objeto de valor do cookie, com usuario_id, versao, expira_em e csrf_token, e não uma tabela, porque a decisão D5 mantém a sessão assinada no cliente. Consentimento registra aceite e revogação com data, versão do termo e vínculo com a família e, quando aplicável, com a criança; é a condição de tratamento de dado sensível em RN07. Perfil representa a enumeração de papéis (Papel), com CUIDADOR e ADMIN, e sustenta a separação de papéis de RN17. O grupo realiza RN07, RN09, RN16 e RN17 e atende RF01, RF02, RF03 e RF04.

### 3.2 Família

Familia representa o núcleo familiar e é a unidade de autorização por recurso. O município é obrigatório e alimenta a orientação local de RN19; renda_mensal e num_membros permitem calcular a renda per capita de RN02 e são condicionais ao benefício. Crianca guarda apenas iniciais, data de nascimento e CID cifrado, conforme a minimização de RN18 e a decisão D10, que veda o nome completo na v1. A criança não tem credencial própria: o acesso passa sempre pelo vínculo com a família, como exige RN16. O grupo realiza RN08, RN09, RN16, RN18 e RN19 e atende RF05 e RF11.

### 3.3 Documentação

Documento é a classe abstrata que concentra identidade, tipo, status, emissor, datas, validade e localização do arquivo. As seis subclasses são LaudoMedico, ComprovanteResidencia, ComprovanteCadUnico, CartaoSus, DocumentoFoto e Cpf; no DER elas compartilham a tabela documentos com o discriminador tipo, solução de tabela única explicada em der.md. A especialização LaudoMedico usa as colunas cifradas cid_criptografado e observacoes_criptografadas; CartaoSus e Cpf usam identificador_criptografado. As colunas específicas ficam na tabela documentos por causa da herança de tabela única. O método valido_em implementa RN15, e o status PENDENTE, VALIDO, VENCIDO ou REJEITADO alimenta o checklist. ModeloDocumento guarda o modelo versionado de RF17, com tipo, versão, conteúdo, vigência e ativo; Declaracao registra o modelo_id e a modelo_versao aplicados. O grupo realiza RN03, RN04, RN08, RN11, RN12, RN15 e RN18, atende RF07 e RF17 e depende de RNF04 para a criptografia em repouso.

### 3.4 Direitos

Beneficio descreve o direito requerível, com código, nome, descrição, indicador de ativo, o campo orgao, que é a fonte do órgão de destino exibido no checklist conforme RN19, e o campo ponto_atencao, que é a orientação padrão do benefício. VersaoRegra é o cabeçalho versionado do benefício, com número, vigência e fonte legal; CriterioElegibilidade guarda campo, operador, valor, obrigatoriedade, motivo e ordem; Parametro guarda limites e prazos nomeados, como renda per capita e prazo de recurso. Os critérios usam campos como renda_per_capita, cadunico_atualizado_em, idade e documento_laudo_medico; os parâmetros usam chaves como limite_renda_per_capita, prazo_cadunico_meses e prazo_recurso_dias. Essa separação realiza RN02, RN03, RN06, RN13 e RN19, permite que a lei mude sem deploy e evita que o serviço conheça o nome de um benefício. O grupo atende RF06, RF08, RF16 e RF17 e sustenta a vedação de promessa de deferimento de RN12.

### 3.5 Execução do Requerimento

Requerimento é a classe central da execução: liga família, criança, benefício e a versão da regra congelada no momento da abertura. O status percorre RASCUNHO, PENDENTE, EM_ANALISE, CONCLUIDO, DEFERIDO e INDEFERIDO; a unicidade do requerimento ativo por criança e benefício é garantida no banco por índice parcial, conforme RN01. O campo data_limite_recurso é calculado no indeferimento a partir do parâmetro de prazo da versão vigente, como exige RN10. AvaliacaoElegibilidade e ResultadoCriterio registram a versão, o usuário, a data e o resultado por critério, tornando a avaliação reproduzível e auditável (RN14). O template do checklist é derivado dos critérios da versão que referenciam um tipo de documento; ItemChecklist é a materialização por requerimento, guardando a evidência em documento_id, o órgão de destino e o ponto de atenção padrão herdados do benefício, sem afirmar disponibilidade local (RN04, RN05, RN15 e RN19). Declaracao registra o PDF gerado, seu hash, a versão da regra e o modelo aplicado; EventoRequerimento forma a linha do tempo de criação, avaliação, emissão, decisão e recurso. O grupo atende RF06, RF08, RF09, RF10, RF11, RF12, RF13 e RF18.

### 3.6 Infraestrutura

GeradorPDF, ServicoElegibilidade e ArmazenamentoArquivo são serviços de domínio sem tabela própria. ServicoElegibilidade interpreta critérios e parâmetros da versão, sem conhecer o nome de nenhum benefício, e produz AvaliacaoElegibilidade com resultados por critério (RN02, RN03, RN13 e RN14). GeradorPDF aplica o aviso orientativo e o snapshot da versão no PDF (RN05, RN06 e RN12) e usa o ModeloDocumento vigente de RF17. ArmazenamentoArquivo valida tipo real e tamanho, renomeia o arquivo com identificador aleatório e o mantém fora de diretório público (RN11). Auditoria é a única classe persistente do grupo: registra login, acesso negado, exportação, exclusão e ação administrativa sem PII, atendendo RN08, RN09 e RN17 e a verificação de RNF12.

### 3.7 Coerência com o DER

As 28 classes viram 17 tabelas. Perfil vira a coluna usuarios.papel; Sessao não é persistida; as seis subclasses de Documento compartilham documentos com o discriminador tipo; ModeloDocumento tem tabela própria; GeradorPDF, ServicoElegibilidade e ArmazenamentoArquivo não têm tabela; Auditoria tem tabela própria. Essa correspondência está detalhada em der.md e respeita a decisão D2, que veda recurso exclusivo de PostgreSQL na v1. Nenhum atributo usa JSONB: listas e estruturas variáveis são normalizadas ou gravadas como texto controlado.

### 3.8 Cobertura das regras

A tabela abaixo amarra cada classe às regras e aos requisitos que ela realiza. Toda RN01 a RN19 aparece em pelo menos uma classe, e toda classe aparece em pelo menos um RF, sem elo órfão. As decisões D10, D11 e D12 aparecem, respectivamente, na ausência de nome completo em Crianca, na exportação por RF14 em vez de compartilhamento e na ausência de rota administrativa de reset no modelo.

## 4. Cobertura classe para RN e RF

| Classe | Grupo | RN | RF |
|---|---|---|---|
| Usuario | Identidade e Acesso | RN07, RN09, RN16, RN17 | RF01, RF02, RF03, RF05 |
| Sessao | Identidade e Acesso | RN09 | RF02 |
| Consentimento | Identidade e Acesso | RN07 | RF01, RF04 |
| Perfil | Identidade e Acesso | RN17 | RF01, RF02 |
| Familia | Família | RN08, RN09, RN16, RN19 | RF05, RF11, RF14, RF15 |
| Crianca | Família | RN08, RN16, RN18 | RF05 |
| Documento | Documentação | RN04, RN08, RN11, RN15, RN18 | RF07 |
| LaudoMedico | Documentação | RN18 | RF07 |
| ComprovanteResidencia | Documentação | RN11, RN15 | RF07 |
| ComprovanteCadUnico | Documentação | RN03, RN11, RN15 | RF07, RF08 |
| CartaoSus | Documentação | RN11, RN18 | RF07 |
| DocumentoFoto | Documentação | RN11 | RF07 |
| Cpf | Documentação | RN11, RN18 | RF07 |
| ModeloDocumento | Documentação | RN12 | RF17 |
| Beneficio | Direitos | RN12, RN13, RN19 | RF06, RF16 |
| VersaoRegra | Direitos | RN06, RN13, RN14 | RF08, RF16, RF18 |
| CriterioElegibilidade | Direitos | RN02, RN03, RN13, RN14 | RF08, RF16 |
| Parametro | Direitos | RN02, RN03, RN10, RN13 | RF08, RF16 |
| Requerimento | Execução | RN01, RN04, RN05, RN06, RN10, RN14 | RF06, RF11, RF12, RF13, RF18 |
| AvaliacaoElegibilidade | Execução | RN02, RN03, RN06, RN14 | RF08, RF18 |
| ResultadoCriterio | Execução | RN02, RN03, RN14 | RF08 |
| ItemChecklist | Execução | RN03, RN04, RN05, RN15, RN19 | RF09, RF11 |
| Declaracao | Execução | RN05, RN06, RN12 | RF10 |
| EventoRequerimento | Execução | RN01, RN06, RN10, RN14 | RF12, RF13, RF18 |
| GeradorPDF | Infraestrutura | RN05, RN06, RN12, RN17 | RF10, RF17 |
| ServicoElegibilidade | Infraestrutura | RN02, RN03, RN13, RN14 | RF08 |
| ArmazenamentoArquivo | Infraestrutura | RN11 | RF07 |
| Auditoria | Infraestrutura | RN08, RN09, RN17 | RF14, RF15 |

## 5. Dúvidas em aberto

- Consentimento por família ou por criança: o modelo aceita crianca_id opcional, mas não decide se um único termo cobre todas as crianças da família. Se a resposta for por criança, o campo passa a obrigatório e a relação com Crianca muda no DER.
- Sessões ativas: Sessao é apenas o cookie assinado, sem tabela. Se o produto precisar listar dispositivos conectados ou encerrar sessão individualmente, será necessário um armazenamento de sessões no servidor, o que altera a decisão D5.