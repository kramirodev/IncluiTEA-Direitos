# ADR-001 — Arquitetura do IncluiTEA-Direitos

**Status:** aceito · **Data:** 2026-12-01 · **Decisores:** equipe do projeto

## Contexto

O escopo original do repositório previa um frontend estático, sem servidor e sem banco, com
progresso no `localStorage`. O projeto evoluiu para um wizard autenticado, com persistência
e compartilhamento consentido. Esta ADR registra as decisões que substituem o desenho antigo
e serve de contrato entre as frentes de desenvolvimento.

## Decisões

### D1 — Stack única em Python
FastAPI + Jinja2 + HTMX + Tailwind, servidos pelo mesmo processo.
**Por quê:** uma linguagem, um deploy, sem duplicação de regra entre API e tela.
**Alternativa descartada:** React separado — custo de build e dois contratos para manter.

### D2 — PostgreSQL como SGBD, com fallback SQLite para demonstração
`DATABASE_URL` define o destino; SQLAlchemy mantém o código portável.
**Por quê:** o enunciado exige PostgreSQL; a máquina de desenvolvimento não tem Docker nem
servidor instalado, e a demonstração não pode depender disso.
**Consequência:** nenhum recurso exclusivo de PostgreSQL (ex.: `JSONB`, `pgcrypto`) na v1;
criptografia de campo, se necessária, fica na aplicação.

### D3 — Camadas rígidas
`routers` → `services` → `models`.
**Por quê:** a regra de negócio precisa ser testável sem HTTP. Router que decide é o
defeito mais comum em projeto de TCC e o mais fácil de a banca apontar.

### D4 — Regra de elegibilidade como dado versionado
`beneficios` → `criterios_elegibilidade` (versão, vigência, campo, operador, valor) →
`avaliacoes_elegibilidade`. O serviço interpreta critérios; não conhece nomes de benefício.
**Por quê:** a lei muda; o requerimento antigo precisa continuar citando a regra da época.
**Consequência:** incluir um benefício novo é cadastro, não deploy. É o principal diferencial
técnico do trabalho e deve aparecer no artigo (seção 2.2 e 2.5).

### D5 — Sessão e autenticação
Cookie assinado (`SessionMiddleware`), `HttpOnly`, `SameSite=Lax`, CSRF em todo POST,
senha em Argon2id. Papéis: `CUIDADOR` e `ADMIN`.
**Por quê:** simplicidade operacional sem abrir mão do básico de segurança. JWT não traz
benefício aqui e aumenta a superfície de erro.

### D6 — Autorização por recurso
Toda leitura de família/criança/documento passa por verificação de vínculo com o usuário.
Teste de IDOR é obrigatório na entrega.
**Por quê:** é dado de saúde de criança (LGPD art. 11). Vazamento entre famílias é falha grave.

### D7 — PDF no servidor, com snapshot da regra
`ReportLab`, template versionado, PDF registra a versão da regra aplicada.
**Por quê:** o documento precisa ser reproduzível e auditável; gerar no cliente impede o
snapshot e quebra a trilha.

### D8 — Diagramas como texto, exportados como imagem
Mermaid/PlantUML versionados; PNG/SVG em `docs/05-artigo/figuras/` para o `.docx`.
**Por quê:** permite revisão por diff e evita arquivo binário sem fonte.

## Consequências

- O README antigo ("não há servidor nem banco") deixa de valer e é substituído.
- A justificativa acadêmica muda de "privacidade por ausência de servidor" para
  "proteção por autenticação, autorização, criptografia e consentimento".
- O número de classes sobe de 20 para ~27, com os grupos Identidade/Acesso e Infraestrutura.
- O projeto passa a exigir migration, seed e teste de autorização em toda entrega.

## Riscos assumidos

| Risco | Mitigação |
|---|---|
| Duplicação de regra entre tela e serviço | Regra só em `services/`; revisão obrigatória |
| Critério legal desatualizado | `base-legal.md` com data de consulta + `[VERIFICAR]` |
| Upload malicioso | tipo/tamanho validados, nome aleatório, fora da pasta pública |
| Escopo crescer | congelado em `docs/00-visao/escopo.md`; ideia nova vai para propostas futuras |
