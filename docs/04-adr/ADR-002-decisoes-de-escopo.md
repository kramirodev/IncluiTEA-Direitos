# ADR-002 — Decisões de escopo levantadas na modelagem

**Status:** aceito · **Data:** 2026-12-01 · **Decide:** equipe do projeto · **Afeta:** backend, DER, artigo

Estas três decisões fecham dúvidas abertas na modelagem e evitam que cada frente de trabalho
resolva o mesmo ponto de forma diferente.

## D9 — Parâmetros legais entram no seed como provisórios, versionados

O seed cria os critérios com os valores de referência atuais, cada um com `vigencia_inicio`,
`fonte` e o marcador `[VERIFICAR]` na descrição. O backend **não** fica bloqueado esperando o
pesquisador.

Regras:
- Nenhum limite, prazo ou alíquota pode existir como constante no código (reforça RN02, RN03, RN10).
- Enquanto a base legal não estiver fechada, a tela exibe "valor de referência, sujeito a atualização".
- O artigo só cita o valor depois que `base-legal.md` estiver sem `[VERIFICAR]`.

## D10 — Nome completo da criança não é armazenado na v1

O perfil guarda **iniciais + data de nascimento**; CID e laudo são opcionais (RN18).
A declaração em PDF é um **modelo para preenchimento pela família**, com campos em branco
para nome completo e CPF, que ela preenche à mão ou no atendimento.

Por quê: minimização de dado sensível (LGPD art. 11) e redução do dano em caso de vazamento.
Consequência: o PDF não sai pronto para protocolo — sai pronto para assinatura. Isso precisa
estar escrito na tela e no artigo, para não parecer falha.

## D11 — Compartilhamento com profissional/Defensoria sai da v1

A narrativa de "compartilhamento consentido" é substituída por **exportação consentida pelo
responsável** (RF14): ele baixa o checklist/PDF e decide com quem compartilhar.

Por quê: um fluxo de compartilhamento exige perfil de profissional, convite, prazo e revogação
— escopo que não cabe na v1 e criaria um segundo modelo de autorização. A narrativa do artigo
passa a dizer "exportação", não "compartilhamento".

Consequência: o documento de escopo do projeto e a justificativa do artigo foram ajustados; nenhum RF novo,
nenhuma renumeração.

## D12 — Redefinição de senha não passa pela interface web do administrador

Quando não houver serviço de e-mail configurado, a redefinição assistida é executada por
**linha de comando, com acesso ao servidor**, e não por tela de ADMIN.

Por quê: um ADMIN capaz de redefinir a senha de qualquer conta tem caminho indireto para os
dados da família, o que contraria RN17. A separação de papéis não protege nada se o papel
administrativo pode assumir a conta do titular.

Consequência: não existe rota HTTP de reset assistido; o procedimento é operacional, auditado
e registrado sem PII. RF03 deve descrever apenas o fluxo por token de e-mail e remeter o
fallback ao procedimento de CLI.

## D13 — Aplicação web responsiva, sem app nativo

A v1 é servida pelo navegador, mobile-first, sem instalação.

Por quê: o público usa smartphone e as barreiras relatadas incluem custo de equipamento e
complexidade de uso; um app nativo exigiria segunda stack, loja e atualização, sem reduzir
a barreira — apenas deslocá-la.

Consequência: RNF08 mede p95 em 3G; a interface não exige câmera, vídeo ou download.

## O que NÃO muda

RN01–RN19, RF01–RF18 e RNF01–RNF12 permanecem válidos. As decisões acima apenas fixam a
interpretação dos pontos que estavam em aberto.
