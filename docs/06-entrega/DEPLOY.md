# FASE DE DEPLOY — IncluiTEA-Direitos

> Runbook da fase de implantação. Descreve **como** publicar o sistema, não publica nada por si.
> Status: planejado. Execução depende do protótipo estar construído (Fases 4–6 do plano).

---

## 1. Escopo

| Entra no deploy | Não entra |
|---|---|
| Aplicação web (FastAPI + Jinja2/HTMX) | Aplicativo mobile nativo |
| PostgreSQL 16 e migrações Alembic | Integração oficial com e-SUS, INSS, CadÚnico ou gov.br |
| Arquivos enviados pelas famílias | OCR de laudos e IA generativa |
| Documento PDF gerado no servidor | Peticionamento judicial automático |

## 2. Ambientes

| Ambiente | Banco | Uso | Dados |
|---|---|---|---|
| **Local** | SQLite | desenvolvimento e testes | fictícios |
| **Demonstração** | PostgreSQL em Docker Compose | apresentação e banca | fictícios, recriados a cada seed |
| **Produção** | PostgreSQL gerenciado ou VPS | uso real | dados sensíveis de famílias |

Regra: **nenhum dado real em ambiente de demonstração.** O seed cria apenas dados fictícios.

## 3. Pré-requisitos

- Python 3.12+ e `uv` (ou `pip`).
- Docker e Docker Compose (demonstração e produção).
- Domínio e certificado TLS (produção).
- Acesso a um provedor de e-mail, se a recuperação de senha for habilitada.
- Chave de criptografia de campo gerada fora do repositório.

## 4. Variáveis de ambiente

Arquivo `.env` (nunca versionado; `.env.example` é o modelo):

```env
APP_ENV=production
SECRET_KEY=<64 caracteres aleatórios>
DATABASE_URL=postgresql+psycopg://usuario:senha@host:5432/incluitea
FIELD_ENCRYPTION_KEY=<chave gerada com Fernet>
UPLOAD_DIR=/var/lib/incluitea/uploads
MAX_UPLOAD_MB=10
SESSION_MAX_AGE=28800
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
```

Checklist:
- [ ] `SECRET_KEY` e `FIELD_ENCRYPTION_KEY` geradas por comando, nunca copiadas de exemplo.
- [ ] `.env` com permissão restrita ao usuário da aplicação.
- [ ] Nenhum segredo em imagem Docker, log ou histórico de shell.

## 5. Deploy de demonstração (Docker Compose)

```bash
docker compose build
docker compose up -d db
docker compose run --rm app alembic upgrade head
docker compose run --rm app python -m seeds.seed
docker compose up -d app
curl -fsS http://localhost:8000/health
```

Critério de aceite: `/health` responde `{"status":"ok","db":"ok"}` e a página inicial carrega.

## 6. Deploy em produção

### 6.1 Ordem de execução

1. Provisionar PostgreSQL e criar o banco e o usuário da aplicação (sem superusuário).
2. Criar o diretório de uploads fora da pasta pública, com dono e permissão `750`.
3. Publicar a imagem ou o código na versão marcada (tag `vX.Y.Z`).
4. Configurar `.env` de produção.
5. Rodar `alembic upgrade head` **antes** de subir a nova versão da aplicação.
6. Subir a aplicação atrás de proxy reverso com TLS.
7. Executar o seed apenas se for a primeira instalação (nunca em base com dados reais).
8. Validar o checklist da seção 12.
9. Registrar a versão implantada e a data no changelog.

### 6.2 Proxy reverso

- HTTPS obrigatório; redirecionar HTTP para HTTPS.
- Cabeçalhos: `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`,
  `Referrer-Policy: no-referrer`, `Content-Security-Policy` compatível com os assets.
- Limite de corpo de requisição igual ao `MAX_UPLOAD_MB`.
- Rate limit no login e na recuperação de senha.

### 6.3 Cookies e sessão

- `HttpOnly`, `Secure`, `SameSite=Lax`.
- Expiração por inatividade conforme `SESSION_MAX_AGE`.
- Logout global incrementa `sessao_versao` e invalida cookies anteriores.

## 7. Migrações e dados iniciais

```bash
alembic upgrade head          # aplica migrações
alembic current               # confirma a revisão ativa
alembic downgrade -1          # rollback de uma revisão (ensaiar antes)
```

Regras:
- Migração sempre testada em cópia do banco antes da produção.
- No SQLite, usar o modo batch do Alembic (limitação de `ALTER TABLE`).
- Seed cria benefícios, critérios versionados, parâmetros e usuário de demonstração.
- Parâmetros legais entram com `vigencia_inicio` e marcador de verificação; nunca como constante no código.

## 8. Backup e restauração

```bash
pg_dump --format=custom --file=incluitea_$(date +%F).dump "$DATABASE_URL"
pg_restore --clean --if-exists --dbname="$DATABASE_URL" incluitea_2026-12-01.dump
```

- Backup diário, criptografado, com retenção definida em política.
- Uploads entram no mesmo plano de backup do banco.
- **Teste de restauração trimestral**, com registro de tempo e integridade.
- Restauração nunca é feita sobre a base de produção sem janela e aviso.

## 9. Monitoramento e logs

- `/health` verificando aplicação **e** banco.
- Log estruturado em JSON, com identificador de requisição.
- **Nunca** registrar nome, CPF, e-mail completo, CID, laudo ou conteúdo de documento.
- Alertas: erro 5xx acima do limiar, falha de healthcheck, disco de uploads acima de 80%,
  backup não executado.

## 10. Segurança em produção

- [ ] Senhas em Argon2id; nenhuma senha em log.
- [ ] CSRF ativo em todo POST.
- [ ] Autorização por recurso testada (IDOR) antes de cada release.
- [ ] Upload com validação de tipo real, tamanho e nome aleatório.
- [ ] Dependências auditadas (`pip-audit`) a cada release.
- [ ] Imagem Docker sem usuário root e sem ferramentas de build.
- [ ] Acesso ao servidor por chave, sem senha; portas fechadas exceto 80/443.

## 11. LGPD em produção

- [ ] Consentimento do responsável registrado com data e versão do termo.
- [ ] Campos sensíveis criptografados em repouso; chave fora do banco.
- [ ] Exportação e exclusão de dados funcionando ponta a ponta.
- [ ] Prazo de retenção documentado e aplicado por rotina.
- [ ] Registro de operações (auditoria) sem PII.
- [ ] Procedimento para incidente de vazamento, com prazo de comunicação à ANPD e ao titular.
- [ ] Encarregado (DPO) indicado e contato publicado.

## 12. Checklist de aceite do deploy

- [ ] `alembic current` na revisão esperada.
- [ ] `/health` retorna aplicação e banco OK.
- [ ] Login, cadastro, wizard, checklist e PDF funcionando com usuário de teste.
- [ ] PDF gerado contém a versão da regra aplicada.
- [ ] Exclusão de dados remove registros e arquivos.
- [ ] Backup executado e restauração testada em cópia.
- [ ] Logs sem PII conferidos por amostragem.
- [ ] TLS válido e redirecionamento HTTP→HTTPS ativo.
- [ ] Versão e data registradas no changelog.

## 13. Rollback

1. Reverter a aplicação para a tag anterior.
2. Reverter a migração **somente** se ela for compatível com os dados já gravados; caso contrário,
   restaurar o backup anterior à implantação.
3. Confirmar `/health` e o fluxo crítico.
4. Registrar causa, horário e decisão.

Critério: rollback em até 15 minutos, com o sistema voltando à última versão estável.

## 14. Integração contínua (GitHub Actions)

```yaml
# .github/workflows/ci.yml (esboço)
on: [push, pull_request]
jobs:
  testes:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_PASSWORD: postgres
        ports: ["5432:5432"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -e ".[dev]"
      - run: ruff check .
      - run: pytest -q
      - run: alembic upgrade head
```

Regra: nenhuma tag de release sem CI verde.

## 15. Deploy da entrega acadêmica

O documento da disciplina não é o software; a publicação dele é separada.

1. Gerar `.docx` e `.pdf` a partir das fontes em `docs/09-fichamento/`.
2. Conferir nome do autor, sumário e numeração de páginas.
3. Publicar no repositório com tag (`ias1-v1.0`).
4. Guardar uma cópia do PDF fora do repositório, como comprovante de entrega.

## 16. Riscos e limitações

| Risco | Mitigação |
|---|---|
| Migração falhar em produção | Ensaio em cópia do banco + backup imediatamente antes |
| Vazamento de dado sensível | Criptografia de campo, autorização por recurso, log sem PII |
| Indisponibilidade na apresentação | Ambiente de demonstração com seed e dados fictícios, testado no dia anterior |
| Custo de infraestrutura | VPS única com Postgres local para a v1; escalar só se houver uso real |
| Serviço de e-mail ausente | Redefinição de senha por token desabilitada; fallback operacional documentado |
