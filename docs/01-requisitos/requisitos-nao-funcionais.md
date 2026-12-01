# Requisitos Não Funcionais - IncluiTEA-Direitos

Versão: 1.0. Data: 2026-12-01. Responsável: analista de sistemas.
Fontes: documento de escopo do projeto (seções 5 e 6), docs/04-adr/ADR-001-arquitetura.md (D2, D5, D6, D7) e docs/01-requisitos/regras-de-negocio.md.
Formato: tabela com ID, Categoria, Descrição e Métrica ou forma de verificação.

## 1. Como ler este documento

- Cada RNF define uma qualidade mensurável do sistema, não uma funcionalidade.
- A coluna de verificação indica como a conformidade será comprovada; sem verificação, o requisito não é aceito.
- Metas numéricas são alvos de projeto, não medições realizadas. O resultado apurado fica no relatório de QA.
- Os identificadores são estáveis. Um RNF novo recebe o próximo número livre.

## 2. Quadro 3 - Requisitos não funcionais

| ID | Categoria | Descrição | Métrica ou verificação |
|---|---|---|---|
| RNF01 | Segurança | Armazenar senha apenas como hash Argon2id, aplicar política mínima de força e nunca registrar senha em log ou mensagem de erro. | Teste automatizado verifica o identificador de hash Argon2id, rejeita senha fora da política e inspeciona o log sem ocorrência de senha. |
| RNF02 | Segurança | Emitir cookie de sessão HttpOnly, Secure sob HTTPS e SameSite=Lax; expirar por inatividade; exigir token CSRF em todo POST; permitir logout global por incremento da versão de sessão do usuário. | Teste de integração confere os atributos do cookie, rejeita POST sem token e verifica que o logout global invalida cookies emitidos com versão anterior. |
| RNF03 | Privacidade e LGPD | Negar todo acesso a recurso de família sem vínculo com o usuário, sem revelar a existência do recurso, cobrindo leitura e escrita. | Suíte de IDOR com casos de um usuário acessando recursos de outro em família, criança, documento, requerimento e PDF: todas as tentativas negadas e registradas. |
| RNF04 | Privacidade e LGPD | Armazenar CID, conteúdo de laudo e observações clínicas criptografados em repouso, com chave em variável de ambiente, fora do repositório e do banco. | Consulta direta ao banco não retorna texto legível; teste de escrita e leitura confirma a recuperação; verificação de que nenhuma chave está versionada. |
| RNF05 | Privacidade e LGPD | Disponibilizar exportação e exclusão completas ao responsável, registrar consentimento e revogação com versão e documentar o prazo de retenção. | Teste de ponta a ponta de exportação e de exclusão; conferência de que a exclusão remove arquivos e registros e mantém apenas o evento de auditoria sem PII. |
| RNF06 | Acessibilidade | Atender à WCAG 2.2, nível AA, no fluxo crítico: contraste mínimo de 4,5:1, foco visível, operação por teclado, rótulo em todo campo, erro com aria-live e ícone mais texto, alvo de toque mínimo de 24×24 CSS px (SC 2.5.8, AA), adotando-se 44×44 px como decisão de projeto (equivalente ao SC 2.5.5, AAA), SC 3.3.7 (entrada redundante, A), sem redigitar dado já informado entre etapas, SC 3.3.8 (autenticação acessível, AA), com login que não exige teste cognitivo e permite gerenciador de senhas, reflow em 320 px e suporte a fonte ampliada em 200%. | Checklist por critério da WCAG, teste automatizado com axe sem violação crítica no fluxo, teste manual de teclado e leitor de tela, verificação de que dados já informados não são redigitados entre etapas e teste de login sem teste cognitivo e com gerenciador de senhas. |
| RNF07 | Usabilidade e baixo letramento | Usar linguagem nível A2, com frases curtas e voz ativa, uma pergunta por tela, progresso com etapa nomeada, sigla explicada na primeira aparição e exemplo em campo ambíguo. | Revisão de copy aprova todas as telas do fluxo crítico; teste de compreensão com público-alvo registra conclusão da tarefa sem ajuda do moderador. |
| RNF08 | Desempenho | Responder as páginas do fluxo crítico em p95 de até 1 segundo e gerar o PDF em até 5 segundos, em ambiente de referência, com conexão simulada de 3G no teste de front-end. | Script de carga versionado (k6 ou Locust) mede o p95; resultado anexado ao relatório de QA. São metas de projeto, não medições. |
| RNF09 | Disponibilidade e recuperação | Expor verificação de saúde, executar backup automático com o mesmo nível de proteção da base e manter procedimento de restauração testado e documentado. | Verificação de saúde monitorada; teste de restauração registra tempo e integridade dos dados; janelas de manutenção registradas. |
| RNF10 | Portabilidade | Executar em PostgreSQL 16 e em SQLite sem alteração de código de aplicação, com SQLAlchemy e Alembic; no SQLite, as migrations usam o modo batch do Alembic, e recursos inexistentes no SQLite não entram na v1. | A mesma suíte de testes executa com as duas configurações de DATABASE_URL e passa; as migrations aplicam nos dois alvos, com batch no SQLite; revisão do schema confirma ausência de recurso exclusivo. |
| RNF11 | Manutenibilidade | Manter a separação entre routers, services e models, com regra de negócio apenas em services, tipagem e lint verificados na integração contínua. | Revisão confirma router sem regra de negócio; ruff e mypy sem erro; todas as RN com teste automatizado que referencia o identificador da regra. |
| RNF12 | Observabilidade e auditoria | Registrar eventos de segurança e de negócio (login, acesso negado, avaliação, emissão de PDF, consentimento e exclusão) com data, hora, ator e recurso, em log estruturado sem PII, com retenção definida em política. | Amostra de log não contém nome, CPF, e-mail completo, CID ou laudo; cada evento crítico é rastreável por identificador de requisição. |

## 3. Notas de verificação

- RNF03 realiza RN09 na camada técnica. RNF04 complementa a RN18 com criptografia em repouso. Ambos são bloqueadores de entrega, não itens opcionais.
- RNF05 cobre os direitos do titular exigidos por RN07 e RN08.
- RNF06 adota a WCAG 2.2 nível AA como referência técnica; o relatório de QA deve listar critério, resultado e evidência.
- RNF08, RNF11 e RNF09 usam metas declaradas pelo projeto. Nenhum número deste documento representa medição de campo nem resultado de pesquisa.
- RNF10 decorre da decisão D2 da ADR-001: PostgreSQL 16 como alvo e SQLite como alternativa de demonstração, sem recurso exclusivo de SGBD.
- RNF11 decorre da decisão D3 da ADR-001: router sem regra de negócio e serviço testável sem HTTP.
- RNF12 decorre da seção 5 do prompt mestre: log sem PII, com trilha de auditoria suficiente para reconstruir avaliações e emissões de PDF.
- O relatório de QA deve separar o que é exigência AA do que é decisão de projeto acima do AA: o SC 2.5.8 (alvo de 24×24 CSS px) é obrigatório; o alvo de 44×44 px adotado no produto é decisão de projeto equivalente ao SC 2.5.5, nível AAA.