# Casos de uso — IncluiTEA-Direitos

Versão 1.0 · 2026-12-01. Fonte: `docs/01-requisitos/` (RN01–RN19, RF01–RF18).

## 1. Diagrama

~~~mermaid
flowchart LR
    C([Cuidador])
    A([Administrador])

    subgraph Sistema["IncluiTEA-Direitos"]
        UC01((Cadastrar-se))
        UC02((Autenticar-se))
        UC03((Gerenciar família))
        UC04((Cadastrar criança))
        UC05((Anexar documento))
        UC06((Abrir requerimento))
        UC07((Avaliar elegibilidade))
        UC08((Gerar checklist))
        UC09((Emitir PDF))
        UC10((Registrar indeferimento))
        UC11((Exportar dados))
        UC12((Excluir conta))
        UC13((Administrar benefícios))
        UC14((Administrar modelos))
    end

    C --> UC01
    C --> UC02
    C --> UC03
    C --> UC04
    C --> UC05
    C --> UC06
    C --> UC11
    C --> UC12
    A --> UC13
    A --> UC14

    UC06 -.->|include| UC04
    UC07 -.->|include| UC08
    UC09 -.->|include| UC08
    UC09 -.->|extend| UC10
~~~

## 2. Especificações

### UC01 — Cadastrar criança

| Campo | Conteúdo |
|---|---|
| Código | UC01 |
| Ator principal | Cuidador |
| Pré-condição | Estar autenticado e ter família com município (RN19) |
| Pós-condição | Criança vinculada à família, com iniciais, nascimento e CID opcional |
| Fluxo normal | 1. Informa iniciais e data de nascimento. 2. Opcionalmente informa CID. 3. Sistema valida. 4. Sistema grava e exibe no painel. |
| Exceção | Data futura ou inválida: mensagem específica e retorno ao formulário. |
| RN/RF | RN16, RN18 · RF05 |

### UC02 — Anexar documento

| Campo | Conteúdo |
|---|---|
| Código | UC02 |
| Ator principal | Cuidador |
| Pré-condição | Família cadastrada |
| Pós-condição | Documento registrado com tipo, emissão, validade e status |
| Fluxo normal | 1. Escolhe o tipo. 2. Envia PDF/JPG/PNG. 3. Sistema valida conteúdo e tamanho. 4. Sistema grava fora da pasta pública e calcula o status. |
| Exceção | Tipo não permitido, arquivo grande ou corrompido: rejeita com motivo, sem gravar. |
| RN/RF | RN11, RN15 · RF07 |

### UC03 — Abrir requerimento

| Campo | Conteúdo |
|---|---|
| Código | UC03 |
| Ator principal | Cuidador |
| Pré-condição | Criança cadastrada; benefício ativo com versão vigente |
| Pós-condição | Requerimento criado com a versão da regra congelada (RN06) |
| Fluxo normal | 1. Escolhe criança e benefício. 2. Sistema verifica duplicidade. 3. Cria ou retoma o requerimento ativo. 4. Exibe checklist. |
| Exceção | Já existe requerimento ativo: retoma o existente (RN01). |
| RN/RF | RN01, RN06, RN13 · RF06 |

### UC04 — Avaliar elegibilidade

| Campo | Conteúdo |
|---|---|
| Código | UC04 |
| Ator principal | Cuidador |
| Pré-condição | Requerimento aberto com versão vigente |
| Pós-condição | Avaliação gravada com resultado por critério (RN14) |
| Fluxo normal | 1. Sistema lê critérios da versão. 2. Compara renda, CadÚnico e documentos. 3. Grava valor apurado, limite, atende e motivo. 4. Atualiza o status. |
| Exceção | Critério sem dado: fica pendente e explica o que falta. |
| RN/RF | RN02, RN03, RN14 · RF08 |

### UC05 — Emitir PDF

| Campo | Conteúdo |
|---|---|
| Código | UC05 |
| Ator principal | Cuidador |
| Pré-condição | Checklist com 100% dos obrigatórios (RN05) |
| Pós-condição | PDF gerado, com hash e versão da regra |
| Fluxo normal | 1. Solicita o PDF. 2. Sistema confere o checklist. 3. Gera o arquivo. 4. Registra a declaração e o evento. 5. Disponibiliza o download. |
| Exceção | Falta documento: bloqueia e lista os pendentes. |
| RN/RF | RN05, RN06, RN12 · RF09, RF10 |

### UC06 — Administrar benefícios

| Campo | Conteúdo |
|---|---|
| Código | UC06 |
| Ator principal | Administrador |
| Pré-condição | Papel ADMIN |
| Pós-condição | Nova versão de regra publicada sem alterar requerimentos existentes |
| Fluxo normal | 1. Seleciona o benefício. 2. Cria versão com vigência. 3. Define critérios. 4. Publica. |
| Exceção | Tentativa de acessar dado de família: negada (RN17). |
| RN/RF | RN13, RN17 · RF16, RF17 |
