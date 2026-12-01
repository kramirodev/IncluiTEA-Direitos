# Requisitos Funcionais - IncluiTEA-Direitos

Versão: 1.0. Data: 2026-12-01. Responsável: analista de sistemas.
Fontes: docs/01-requisitos/regras-de-negocio.md (RN01 a RN19), documento de escopo do projeto (seção 3) e docs/04-adr/ADR-001-arquitetura.md.
Formato: tabela com ID, Nome, Descrição e RN relacionada.

## 1. Como ler este documento

- Cada RF descreve um comportamento observável do sistema, com ator e resultado.
- A coluna RN relacionada é obrigatória: nenhum RF existe sem regra de negócio que o sustente.
- Todo RF possui pelo menos uma tela de referência na seção 3.
- Os identificadores são estáveis. Um RF novo recebe o próximo número livre; nenhum RF existente é renumerado ou reaproveitado.
- O detalhamento de fluxo, pré-condição e exceção fica nos casos de uso; aqui fica o escopo funcional.

## 2. Quadro 2 - Requisitos funcionais

| ID | Nome | Descrição | RN relacionada |
|---|---|---|---|
| RF01 | Cadastro de responsável | Permitir que o responsável legal crie conta informando e-mail e senha, declare ser responsável legal pela criança e aceite o termo; validar e-mail único e força da senha e registrar data e hora do cadastro. | RN07, RN16 |
| RF02 | Login, logout e sessão | Autenticar por e-mail e senha, manter sessão com expiração por inatividade e permitir logout; o logout global incrementa o campo de versão de sessão do usuário e invalida cookies emitidos com versão anterior. | RN09 |
| RF03 | Recuperação de senha | Solicitar redefinição por token de uso único de validade limitada, entregue por e-mail quando o serviço estiver configurado; responder de forma idêntica exista ou não a conta e invalidar o token após o uso. O fallback sem serviço de e-mail é procedimento operacional de linha de comando, executado com acesso ao servidor, auditado e sem PII, sem rota HTTP. | RN09 |
| RF04 | Termo de consentimento | Exibir o termo versionado, registrar aceite e revogação com data, hora e versão e bloquear a coleta de dado sensível enquanto não houver consentimento vigente. | RN07, RN18 |
| RF05 | Família e criança | Cadastrar e editar a família e uma ou mais crianças com iniciais, data de nascimento e município obrigatório, permitir corrigir e remover o vínculo, com verificação de vínculo em toda operação; o município orienta o encaminhamento local (UBS e CRAS do território) e o filtro do checklist. | RN09, RN16, RN18, RN19 |
| RF06 | Requerimento por benefício | Iniciar requerimento para benefício ativo, salvar o progresso a cada etapa, retomar e editar enquanto o requerimento estiver ativo e impedir duplicidade por criança e benefício. | RN01, RN13 |
| RF07 | Upload e registro de documentos | Enviar PDF, JPG ou PNG, informar tipo, emissor, data de emissão e validade, substituir e remover documento; validar tipo real e tamanho e sinalizar vencimento. | RN11, RN15 |
| RF08 | Avaliação de elegibilidade | Avaliar os critérios da versão vigente, gravar o resultado por critério com valor apurado e motivo, classificar em elegível, não elegível ou pendente e exibir o que falta. | RN02, RN03, RN13, RN14 |
| RF09 | Checklist personalizado | Montar checklist com itens obrigatórios e opcionais do benefício, trazendo para cada item o status, a pendência, o órgão de destino definido no benefício (campo orgao) e o ponto de atenção padrão do benefício; emitir somente com 100% dos obrigatórios válidos. | RN04, RN05, RN15, RN19 |
| RF10 | Geração de PDF | Gerar no servidor a declaração e a relação de documentos em PDF, com snapshot da versão da regra, data de vigência, aviso orientativo e opção de download. | RN05, RN06, RN12 |
| RF11 | Painel do responsável | Listar os requerimentos por criança e status, com pendências, prazos e próximo passo, e abrir o detalhe de cada um. | RN04, RN10 |
| RF12 | Registro de indeferimento | Registrar data e motivo do indeferimento, calcular a data-limite de recurso pela versão vigente e exibir contagem regressiva e alerta de vencimento. | RN10 |
| RF13 | Orientação pós-indeferimento | Exibir roteiro de recurso administrativo e, após o prazo ou em caso de dúvida, o encaminhamento à Defensoria Pública ou ao Ministério Público, sem prometer resultado. | RN10, RN12 |
| RF14 | Exportação de dados | Gerar pacote com dados da família, crianças, documentos e requerimentos em formato legível e disponibilizar download ao responsável. | RN08, RN18 |
| RF15 | Exclusão de dados | Excluir a conta e todos os dados da família em uma operação, com confirmação explícita, registro de auditoria sem PII e encerramento da sessão. | RN08 |
| RF16 | Admin de benefícios e critérios | Criar e versionar benefícios e critérios com vigência, ativar e desativar, publicar nova versão sem alterar requerimentos existentes e sem acesso a dados de famílias. | RN06, RN13, RN17 |
| RF17 | Admin de modelos e textos | Versionar modelos de PDF e textos orientativos com data de vigência; a publicação vale para novas emissões e preserva as anteriores. | RN12, RN17 |
| RF18 | Histórico do requerimento | Exibir linha do tempo com criação, avaliações, documentos, emissão de PDF, indeferimento e recurso, incluindo a versão da regra aplicada em cada evento. | RN06, RN09, RN14 |

## 3. Telas de referência

Os nomes são provisórios até o fechamento dos wireframes pelo design. A tabela existe para garantir que nenhum RF fique sem tela.

| RF | Tela de referência | Ator principal |
|---|---|---|
| RF01 | Cadastro de responsável | Responsável |
| RF02 | Login | Responsável |
| RF03 | Recuperação de senha | Responsável |
| RF04 | Consentimento e privacidade | Responsável |
| RF05 | Família e crianças | Responsável |
| RF06 | Wizard de requerimento | Responsável |
| RF07 | Etapa de documentos | Responsável |
| RF08 | Resultado da elegibilidade | Responsável |
| RF09 | Checklist do benefício | Responsável |
| RF10 | Emissão e download do PDF | Responsável |
| RF11 | Painel do responsável | Responsável |
| RF12 | Registro de indeferimento | Responsável |
| RF13 | Orientação de recurso | Responsável |
| RF14 | Privacidade e dados: exportar | Responsável |
| RF15 | Privacidade e dados: excluir | Responsável |
| RF16 | Admin de benefícios e critérios | Administrador |
| RF17 | Admin de modelos e textos | Administrador |
| RF18 | Histórico do requerimento | Responsável |

## 4. Observações

- RF16 e RF17 são as únicas telas do perfil administrador e não podem exibir PII, conforme RN17.
- A avaliação de RF08 é orientativa: não substitui a análise oficial do órgão competente e não promete deferimento (RN12).
- RF14 e RF15 atendem aos direitos do titular e devem ser executáveis sem atendimento manual.
- A coluna RN relacionada é a ligação mínima de rastreabilidade; o vínculo completo com caso de uso, tela, teste e seção do artigo fica a consolidar na modelagem (docs/02-modelagem).
- RF02 exige o campo sessao_versao em usuarios, a ser incluído no DER e no diagrama de classes; cada cookie carrega a versão vigente e só é aceito enquanto coincidir com a do usuário.
- RF03 (D12): a entrega por e-mail depende de serviço configurado; sem ele, a redefinição é procedimento operacional de linha de comando, executado com acesso ao servidor, auditado e sem PII. Nenhuma rota administrativa de reset existe na v1: o ADMIN não redefine senha pela aplicação, para não criar caminho indireto para dado da família (RN17).