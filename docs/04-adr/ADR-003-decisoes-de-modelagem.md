# ADR-003 — Decisões de modelagem

**Status:** aceito · **Data:** 2026-12-01 · **Decide:** equipe do projeto · **Afeta:** DER, backend, artigo

Fecha as três dúvidas abertas na modelagem (classes.md e der.md). O DER passa de 16 para
17 tabelas.

## D14 — Consentimento no nível da família

O consentimento é registrado por **família**, com `crianca_id` opcional para casos em que o
responsável queira consentir especificamente sobre uma criança.

Por quê: o titular do consentimento é o responsável legal, e um único termo cobre os dados
das crianças sob sua guarda. Criar um consentimento por criança multiplicaria registros sem
ganho de controle.

Consequência: `consentimentos.crianca_id` permanece anulável; a revogação vale para toda a
família e bloqueia novos tratamentos.

## D15 — Modelos de documento são entidade versionada

Entra a tabela `modelos_documento` (tipo, versão, conteúdo, vigência, ativo), para que RF17
seja executável pela interface administrativa.

Por quê: RF17 exige versionar modelos de PDF e textos orientativos. Guardar apenas arquivos
soltos impediria a edição pelo admin e a rastreabilidade da versão aplicada.

Consequência: a declaração gerada grava o `modelo_id` e a versão usados, além da versão da
regra (RN06). O DER passa a ter 17 tabelas.

## D16 — Retenção de dados

| Dado | Prazo | Ação ao vencer |
|---|---|---|
| Dados da família (cadastro, criança, documentos, requerimentos) | enquanto a conta existir | exclusão imediata a pedido do titular |
| PDFs gerados | enquanto o requerimento existir | exclusão junto com a família |
| Eventos de auditoria | 5 anos | expurgo, mantendo apenas contagem agregada |
| Logs técnicos | 90 dias | expurgo automático |

Por quê: a auditoria precisa sobreviver a questionamentos do órgão e da Defensoria; o dado
sensível não pode sobreviver ao pedido de exclusão.

Consequência: a exclusão anonimiza o evento de auditoria (sem PII) em vez de apagá-lo, para
preservar a prova de que a operação ocorreu. O prazo entra na política de privacidade e no
artigo como limitação declarada.
