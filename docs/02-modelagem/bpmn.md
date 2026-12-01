# BPMN — IncluiTEA-Direitos

Versão 1.0 · 2026-12-01. Modelagem em Mermaid com raias. O AS-IS representa o caminho atual
da família; o TO-BE, o caminho com o sistema.

## 1. AS-IS — acesso sem o sistema

~~~mermaid
flowchart TD
    subgraph F["Família"]
        F1([Suspeita de TEA]) --> F2[Busca informação na internet ou com conhecidos]
        F2 --> F3[Junta laudo e documentos]
        F3 --> F8{Vai ao órgão}
        F8 --> F9[Descobre documento faltante]
        F9 --> F3
        F8 --> F12([Desiste ou judicializa])
    end

    subgraph U["UBS / CER"]
        U1[Consulta e laudo] --> U2[Encaminhamento]
        U2 --> U3[Fila de terapia]
    end

    subgraph C["CRAS"]
        C1[Atualiza CadÚnico] --> C2[Orienta benefício]
    end

    subgraph I["INSS"]
        I1[Perícia] --> I2{Deferido?}
        I2 -- Não --> I3[Indeferimento sem orientação clara]
    end

    subgraph D["Defensoria / MP"]
        D1[Ação judicial]
    end

    F3 --> U1
    F3 --> C1
    F8 --> I1
    I3 --> F12
    F12 --> D1
~~~

## 2. TO-BE — acesso com o sistema

~~~mermaid
flowchart TD
    subgraph F["Família"]
        F1([Entra no sistema]) --> F2[Cadastra família e criança]
        F2 --> F3[Escolhe o benefício]
        F3 --> F7[Anexa documentos pelo celular]
        F7 --> F9[Reavalia e lê o que falta]
        F9 --> F11[Baixa o PDF e protocola]
        F11 --> F14([Acompanha o pedido])
    end

    subgraph S["Sistema"]
        S1[Exibe checklist por benefício] --> S2[Valida documento e validade]
        S2 --> S3[Avalia elegibilidade com motivo]
        S3 --> S4{Checklist completo?}
        S4 -- Não --> S5[Aponta pendência e órgão]
        S4 -- Sim --> S6[Gera PDF com versão da regra]
        S6 --> S7[Registra prazo e histórico]
    end

    subgraph U["UBS / CER"]
        U1[Confere encaminhamento]
    end

    subgraph I["INSS"]
        I1[Perícia]
        I2{Decisão}
    end

    subgraph D["Defensoria / MP"]
        D1[Orienta recurso ou ação]
    end

    F3 --> S1
    F7 --> S2
    S3 --> S4
    S5 --> F7
    S6 --> F11
    F11 --> U1
    F11 --> I1
    I1 --> I2
    I2 -- Indeferido --> S7
    S7 --> D1
~~~

## 3. Leitura do antes e depois

| Dimensão | AS-IS | TO-BE |
|---|---|---|
| Descoberta | Informal, dispersa | Checklist por benefício, com órgão |
| Documento | Descoberto no balcão | Verificado antes do deslocamento |
| Prazo | Perdido sem aviso | Calculado e exibido |
| Indeferimento | Sem orientação | Roteiro de recurso e encaminhamento |
| Retrabalho | Alto | Reduzido pela checagem prévia |

O sistema não elimina a fila nem a perícia: ele remove a etapa de descobrir o requisito no
balcão. Essa é a contribuição mensurável do TO-BE.
