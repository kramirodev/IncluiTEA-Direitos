# Diagramas de atividade — IncluiTEA-Direitos

Versão 1.0 · 2026-12-01. Fluxos derivados de `docs/01-requisitos/`.

## 1. Avaliar elegibilidade

~~~mermaid
flowchart TD
    A([Início]) --> B[Carregar requerimento e versão da regra]
    B --> C{Vínculo com a família?}
    C -- Não --> X[404 sem revelar existência]
    C -- Sim --> D[Ler critérios da versão]
    D --> E{Para cada critério}
    E --> F{Renda per capita?}
    F -- Sim --> G[Comparar com o limite da versão]
    F -- Não --> H{Documento exigido?}
    H -- Sim --> I[Procurar documento válido na data]
    H -- Não --> J[Registrar não apurado]
    G --> K[Gravar valor, limite, atende e motivo]
    I --> K
    J --> K
    K --> E
    E -- Fim --> L{Todos os obrigatórios atendem?}
    L -- Sim --> M[Status ELEGIVEL e requerimento CONCLUIDO]
    L -- Não --> N[Status NAO_ELEGIVEL e requerimento PENDENTE]
    M --> O[Registrar evento de avaliação]
    N --> O
    O --> P([Fim])
~~~

## 2. Emitir PDF

~~~mermaid
flowchart TD
    A([Solicita PDF]) --> B[Verificar vínculo]
    B --> C{Checklist 100% dos obrigatórios?}
    C -- Não --> D[Listar pendentes e bloquear]
    D --> Z([Fim])
    C -- Sim --> E[Gerar PDF com versão da regra]
    E --> F[Calcular hash e gravar arquivo privado]
    F --> G[Registrar declaração e evento]
    G --> H[Devolver download]
    H --> Z
~~~

## 3. Tratar indeferimento

~~~mermaid
flowchart TD
    A([Órgão nega o pedido]) --> B[Cuidador registra data e motivo]
    B --> C[Calcular prazo de recurso pela versão vigente]
    C --> D{Prazo aberto?}
    D -- Sim --> E[Exibir roteiro de recurso administrativo]
    D -- Não --> F[Orientar Defensoria Pública ou Ministério Público]
    E --> G[Registrar evento e manter histórico]
    F --> G
    G --> H([Fim])
~~~

## 4. Ciclo do requerimento

~~~mermaid
stateDiagram-v2
    [*] --> RASCUNHO
    RASCUNHO --> PENDENTE: avaliação com pendência
    PENDENTE --> CONCLUIDO: documentos completos
    CONCLUIDO --> EM_ANALISE: protocolo
    EM_ANALISE --> DEFERIDO: decisão favorável
    EM_ANALISE --> INDEFERIDO: decisão desfavorável
    INDEFERIDO --> EM_ANALISE: recurso
    DEFERIDO --> [*]
~~~
