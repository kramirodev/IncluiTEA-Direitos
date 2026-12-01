# IncluiTEA-Direitos

Assistente para famílias de crianças com TEA organizarem documentos e requererem terapias no
SUS, Passe Livre e BPC. O sistema não diagnostica, não substitui laudo e não garante deferimento.

## Como rodar

```bash
python -m pip install -e ".[dev]"
python -m alembic -c migrations/alembic.ini upgrade head
python -m seeds.seed
python -m uvicorn app.main:app --reload
```

Abra <http://localhost:8000>.

Usuários de demonstração (senha `1234` para ambos):

- cuidador: `demo@incluitea.local`
- admin: `admin@incluitea.local`

> `1234` é senha de demonstração e não atende à política de 12 caracteres exigida no cadastro. Não use em produção.

Com Docker:

```bash
docker compose up --build
```

Testes:

```bash
python -m pytest -q
```

## Arquivos que a disciplina pede

| Item | Caminho |
|---|---|
| **Artigo completo (PDF)** | [`docs/10-artigo/IAS_Artigo_Completo.pdf`](docs/10-artigo/IAS_Artigo_Completo.pdf) |
| **Artigo completo (DOCX)** | [`docs/10-artigo/IAS_Artigo_Completo.docx`](docs/10-artigo/IAS_Artigo_Completo.docx) |
| Regras de negócio (RN01–RN19) | [`docs/01-requisitos/regras-de-negocio.md`](docs/01-requisitos/regras-de-negocio.md) |
| Requisitos funcionais (RF01–RF18) | [`docs/01-requisitos/requisitos-funcionais.md`](docs/01-requisitos/requisitos-funcionais.md) |
| Requisitos não funcionais (RNF01–RNF12) | [`docs/01-requisitos/requisitos-nao-funcionais.md`](docs/01-requisitos/requisitos-nao-funcionais.md) |
| Diagrama de casos de uso + especificações | [`docs/02-modelagem/casos-de-uso.md`](docs/02-modelagem/casos-de-uso.md) |
| Diagrama de classes | [`docs/02-modelagem/classes.md`](docs/02-modelagem/classes.md) |
| Diagramas de atividade | [`docs/02-modelagem/atividades.md`](docs/02-modelagem/atividades.md) |
| BPMN (AS-IS e TO-BE) | [`docs/02-modelagem/bpmn.md`](docs/02-modelagem/bpmn.md) |
| DER e dicionário de dados | [`docs/02-modelagem/der.md`](docs/02-modelagem/der.md) |
| Protótipo (código) | [`app/`](app/) |
| Fichamento, análise crítica e matriz | [`docs/09-fichamento/IAS1_Fichamento.pdf`](docs/09-fichamento/IAS1_Fichamento.pdf) |
| Decisões de arquitetura e escopo | [`docs/04-adr/`](docs/04-adr/) |
| Runbook de deploy | [`docs/06-entrega/DEPLOY.md`](docs/06-entrega/DEPLOY.md) |
| Design system e telas | [`docs/03-design/`](docs/03-design/) |

## O que o protótipo faz

1. Cadastro e login do responsável, com consentimento.
2. Família e criança (iniciais, nascimento, CID opcional).
3. Escolha do benefício: terapias no SUS, Passe Livre ou BPC.
4. Checklist por benefício, com documentos obrigatórios.
5. Avaliação de elegibilidade explicável, critério por critério.
6. Geração de PDF com a versão da regra aplicada.

## Estrutura

```
app/
  core/        configuração, banco, segurança, criptografia, templates
  models/      17 tabelas do DER
  services/    regra de negócio (auth, família, documentos, elegibilidade, PDF)
  routers/     rotas HTTP
  templates/   Jinja2
  static/css/  tokens e componentes
docs/
  01-requisitos/  02-modelagem/  03-design/  04-adr/  06-entrega/  09-fichamento/
migrations/    seeds/    tests/
```

## Stack

Python 3.12+ · FastAPI · SQLAlchemy 2 · Alembic · PostgreSQL 16 · Jinja2 · ReportLab ·
Docker Compose. A demonstração roda em SQLite sem Docker; a modelagem é a mesma.
