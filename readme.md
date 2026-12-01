# IncluiTEA-Direitos

Assistente de rastreio e requerimento de direitos sociais e terapias no SUS para famílias de
crianças com Transtorno do Espectro Autista (TEA).

O projeto parte de um problema concreto: o direito existe no papel, mas o acesso depende de
saber **quais documentos**, **em qual órgão**, **em qual ordem** e **o que fazer no indeferimento**.
Laudos se perdem, exigências são cumpridas pela metade e o acesso termina na judicialização.

## Entrega IAS-1

Fichamento bibliográfico, análise crítica e matriz de aderência entre a evidência científica e
o software proposto.

| Documento | Descrição |
|---|---|
| [`IAS1_Fichamento.pdf`](docs/09-fichamento/IAS1_Fichamento.pdf) | versão final para leitura |
| [`IAS1_Fichamento.docx`](docs/09-fichamento/IAS1_Fichamento.docx) | versão editável |
| [`docs/09-fichamento/`](docs/09-fichamento/) | fontes em Markdown (fichas, análise, matriz, referências) |

**Conteúdo:** 6 fontes fichadas — 2 internacionais (JMIR; PLOS Digital Health) e 4 nacionais
(Cadernos de Saúde Pública/Fiocruz; Revista Direito GV; W3C WAI; Ipea) —, análise crítica de
2 páginas e matriz de aderência com lacunas declaradas por fonte.

## Documentação do projeto

| Pasta | Conteúdo |
|---|---|
| [`docs/01-requisitos/`](docs/01-requisitos/) | 19 regras de negócio, 18 requisitos funcionais, 12 não funcionais |
| [`docs/04-adr/`](docs/04-adr/) | decisões de arquitetura e de escopo |
| [`docs/06-entrega/DEPLOY.md`](docs/06-entrega/DEPLOY.md) | runbook de implantação: ambientes, migrações, backup, rollback |
| [`docs/09-fichamento/`](docs/09-fichamento/) | entrega IAS-1 |
| [`scripts/`](scripts/) | geração do documento a partir das fontes |

## Escopo do produto (v1)

1. Cadastro e login de responsável legal, com consentimento versionado.
2. Perfil da criança com minimização de dados (iniciais, CID opcional).
3. Wizard por benefício com progresso salvo: terapias no SUS, Passe Livre e BPC.
4. Upload e controle de validade de documentos.
5. Motor de elegibilidade **explicável**, com regras versionadas por vigência.
6. Checklist personalizado e declaração em PDF, com snapshot da regra aplicada.
7. Orientação pós-indeferimento: recurso administrativo, Defensoria e Ministério Público.
8. Exportação e exclusão de dados pelo titular.

O sistema **não** diagnostica TEA, **não** substitui laudo ou perícia e **não** presta
assessoria jurídica. A informação é orientativa e a concessão depende do órgão competente.

## Stack prevista

Python 3.12+ · FastAPI · SQLAlchemy 2 · Alembic · PostgreSQL 16 · Jinja2 · HTMX · Tailwind CSS ·
Docker Compose.

O ambiente de demonstração roda sem Docker, com SQLite, mantendo a mesma modelagem
(ver `docs/04-adr/ADR-001-arquitetura.md`).

## Regenerar o documento

```bash
python -m pip install python-docx
python scripts/build_docx.py
```

## Situação

- Entrega IAS-1: concluída.
- Protótipo (API, telas, testes): em desenvolvimento, conforme `docs/01-requisitos/`.

## Licença e uso

Projeto acadêmico. Dados de saúde de crianças são tratados como informação sensível
(Lei nº 13.709/2018, art. 11), com minimização, consentimento e controle de acesso.
