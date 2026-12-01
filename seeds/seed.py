"""Seed idempotente do IncluiTEA-Direitos.

Cria 3 benefícios, uma versão de regra vigente por benefício, critérios,
parâmetros (salário mínimo com vigência e ``[VERIFICAR]``), usuário ADMIN e
usuário demo com família e consentimento.

Regras:
- nenhum dado real de pessoa;
- valores legais são provisórios e marcados ``[VERIFICAR]`` (ADR-002 D9);
- rodar duas vezes não duplica nada (chaves naturais do DER).

Uso: ``python -m seeds.seed`` (depois de ``alembic upgrade head``).
"""

from __future__ import annotations

import os
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.core.security import gerar_hash_senha
from app.models import (
    Beneficio,
    CriterioElegibilidade,
    Familia,
    Papel,
    Parametro,
    StatusVersao,
    Usuario,
    VersaoRegra,
)
from app.services.auth import VERSAO_TERMO_ATUAL, registrar_consentimento

ADMIN_EMAIL = "admin@incluitea.local"
DEMO_EMAIL = "demo@incluitea.local"
ADMIN_SENHA = os.environ.get("SEED_ADMIN_PASSWORD", "Admin#Demo2026")
DEMO_SENHA = os.environ.get("SEED_DEMO_PASSWORD", "Demo#Demo2026")

VIGENCIA_INICIO = date(2026, 1, 1)

VERIFICAR = "[VERIFICAR] valor provisório de referência; conferir a base legal vigente."

#: Dados de referência. Nada aqui é constante de regra usada pelo serviço:
#: o motor lê estes registros do banco (RN13).
BENEFICIOS: list[dict] = [
    {
        "codigo": "BPC",
        "nome": "Benefício de Prestação Continuada (BPC)",
        "orgao": "INSS",
        "ponto_atencao": (
            "O BPC não é aposentadoria. A renda e o CadÚnico precisam estar atualizados. "
            "Procure o CRAS do seu município."
        ),
        "descricao": (
            "Benefício assistencial para pessoa com deficiência em situação de baixa renda. "
            "A elegibilidade é avaliada por critérios versionados, nunca por promessa do sistema."
        ),
        "fonte_legal": (
            "[VERIFICAR] Lei orgânica da assistência social e regulamento do BPC. "
            "Conferir dispositivo, data de consulta e regra de renda per capita vigente."
        ),
        "parametros": [
            {
                "chave": "salario_minimo",
                "valor": "1621.00",
                "tipo": "moeda",
                "descricao": f"Salário mínimo de referência com vigência em {VIGENCIA_INICIO}. {VERIFICAR}",
            },
            {
                "chave": "limite_renda_per_capita",
                "valor": "405.25",
                "tipo": "moeda",
                "descricao": f"Limite de renda per capita de referência (1/4 do salário mínimo). {VERIFICAR}",
            },
            {
                "chave": "prazo_cadunico_meses",
                "valor": "24",
                "tipo": "inteiro",
                "descricao": f"Prazo máximo de atualização do CadÚnico em meses. {VERIFICAR}",
            },
            {
                "chave": "prazo_recurso_dias",
                "valor": "30",
                "tipo": "inteiro",
                "descricao": f"Prazo de recurso administrativo em dias. {VERIFICAR}",
            },
        ],
        "criterios": [
            {
                "campo": "renda_per_capita",
                "operador": "menor_ou_igual_a",
                "valor": None,
                "parametro_chave": "limite_renda_per_capita",
                "obrigatorio": True,
                "motivo": f"Renda familiar por pessoa deve respeitar o limite da versão vigente. {VERIFICAR}",
                "ordem": 1,
            },
            {
                "campo": "cadunico_atualizado_em",
                "operador": "dentro_de_meses",
                "valor": None,
                "parametro_chave": "prazo_cadunico_meses",
                "obrigatorio": True,
                "motivo": f"CadÚnico ausente ou desatualizado gera pendência no CRAS. {VERIFICAR}",
                "ordem": 2,
            },
            {
                "campo": "documento_LAUDO_MEDICO",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Laudo médico é documento de apoio à perícia; conferir exigência vigente. {VERIFICAR}",
                "ordem": 3,
            },
            {
                "campo": "documento_CPF",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"CPF da criança é exigido no requerimento; conferir a regra vigente. {VERIFICAR}",
                "ordem": 4,
            },
            {
                "campo": "documento_COMPROVANTE_RESIDENCIA",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Comprovante de residência comprova o vínculo territorial. {VERIFICAR}",
                "ordem": 5,
            },
            {
                "campo": "documento_DOCUMENTO_FOTO",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Documento com foto identifica o responsável legal. {VERIFICAR}",
                "ordem": 6,
            },
        ],
    },
    {
        "codigo": "PASSE_LIVRE",
        "nome": "Passe Livre para pessoa com deficiência",
        "orgao": "Órgão gestor do transporte público (estadual ou municipal)",
        "ponto_atencao": (
            "A regra e o órgão variam por estado e município. O sistema não afirma "
            "disponibilidade local: confirme no posto de atendimento."
        ),
        "descricao": (
            "Solicitação de gratuidade ou desconto no transporte público. "
            "A lista de documentos vem da versão vigente da regra."
        ),
        "fonte_legal": (
            "[VERIFICAR] Legislação estadual ou municipal de transporte e estatuto da pessoa "
            "com deficiência. Conferir órgão, documento e prazo no território da família."
        ),
        "parametros": [
            {
                "chave": "prazo_recurso_dias",
                "valor": "30",
                "tipo": "inteiro",
                "descricao": f"Prazo de recurso administrativo em dias. {VERIFICAR}",
            },
            {
                "chave": "prazo_cadunico_meses",
                "valor": "24",
                "tipo": "inteiro",
                "descricao": f"Prazo máximo de atualização do CadÚnico em meses. {VERIFICAR}",
            },
        ],
        "criterios": [
            {
                "campo": "documento_LAUDO_MEDICO",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Laudo ou relatório que caracterize a deficiência. {VERIFICAR}",
                "ordem": 1,
            },
            {
                "campo": "documento_DOCUMENTO_FOTO",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Documento com foto identifica o responsável legal. {VERIFICAR}",
                "ordem": 2,
            },
            {
                "campo": "documento_COMPROVANTE_RESIDENCIA",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Comprovante de residência no território do órgão emissor. {VERIFICAR}",
                "ordem": 3,
            },
            {
                "campo": "cadunico_atualizado_em",
                "operador": "dentro_de_meses",
                "valor": None,
                "parametro_chave": "prazo_cadunico_meses",
                "obrigatorio": True,
                "motivo": f"CadÚnico ou comprovação de renda atualizada é exigência do benefício. {VERIFICAR}",
                "ordem": 4,
            },
            {
                "campo": "documento_CARTAO_SUS",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Cartão SUS identifica o usuário no sistema de saúde. {VERIFICAR}",
                "ordem": 5,
            },
        ],
    },
    {
        "codigo": "TERAPIAS_SUS",
        "nome": "Terapias no SUS (ABA, fonoaudiologia e terapia ocupacional)",
        "orgao": "Secretaria Municipal de Saúde / CER de referência",
        "ponto_atencao": (
            "O encaminhamento começa na UBS do território. O sistema não promete vaga "
            "nem disponibilidade local de terapia."
        ),
        "descricao": (
            "Organiza documentos e o pedido de avaliação para acesso a terapias no SUS. "
            "Não emite diagnóstico nem indicação clínica."
        ),
        "fonte_legal": (
            "[VERIFICAR] Política Nacional de Atenção à Pessoa com TEA e protocolos do SUS. "
            "Conferir fluxo assistencial e documentos exigidos na versão vigente."
        ),
        "parametros": [
            {
                "chave": "prazo_recurso_dias",
                "valor": "30",
                "tipo": "inteiro",
                "descricao": f"Prazo de recurso administrativo em dias. {VERIFICAR}",
            }
        ],
        "criterios": [
            {
                "campo": "documento_LAUDO_MEDICO",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Laudo ou relatório médico que origine o pedido. {VERIFICAR}",
                "ordem": 1,
            },
            {
                "campo": "documento_ENCAMINHAMENTO",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Encaminhamento da UBS ou do CER inicia o fluxo assistencial. {VERIFICAR}",
                "ordem": 2,
            },
            {
                "campo": "documento_CARTAO_SUS",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Cadastro no SUS é necessário para o atendimento. {VERIFICAR}",
                "ordem": 3,
            },
            {
                "campo": "documento_COMPROVANTE_RESIDENCIA",
                "operador": "obrigatorio",
                "valor": "true",
                "parametro_chave": None,
                "obrigatorio": True,
                "motivo": f"Vínculo territorial define a UBS de referência. {VERIFICAR}",
                "ordem": 4,
            },
        ],
    },
]


def _obter_ou_criar_usuario(db: Session, *, email: str, senha: str, papel: Papel) -> Usuario:
    usuario = db.scalar(select(Usuario).where(Usuario.email == email))
    if usuario is None:
        usuario = Usuario(
            email=email,
            senha_hash=gerar_hash_senha(senha),
            papel=papel,
            sessao_versao=0,
        )
        db.add(usuario)
        db.flush()
    return usuario


def _obter_ou_criar_beneficio(db: Session, dados: dict) -> Beneficio:
    beneficio = db.scalar(select(Beneficio).where(Beneficio.codigo == dados["codigo"]))
    if beneficio is None:
        beneficio = Beneficio(codigo=dados["codigo"])
        db.add(beneficio)
    beneficio.nome = dados["nome"]
    beneficio.orgao = dados["orgao"]
    beneficio.ponto_atencao = dados["ponto_atencao"]
    beneficio.descricao = dados["descricao"]
    beneficio.ativo = True
    db.flush()
    return beneficio


def _obter_ou_criar_versao(db: Session, beneficio: Beneficio, dados: dict) -> VersaoRegra:
    versao = db.scalar(
        select(VersaoRegra).where(
            VersaoRegra.beneficio_id == beneficio.id,
            VersaoRegra.numero == 1,
        )
    )
    if versao is None:
        versao = VersaoRegra(beneficio_id=beneficio.id, numero=1)
        db.add(versao)
    versao.vigencia_inicio = VIGENCIA_INICIO
    versao.status = StatusVersao.VIGENTE
    versao.fonte_legal = dados["fonte_legal"]
    db.flush()
    return versao


def _obter_ou_criar_parametro(db: Session, versao: VersaoRegra, dados: dict) -> Parametro:
    parametro = db.scalar(
        select(Parametro).where(
            Parametro.versao_regra_id == versao.id,
            Parametro.chave == dados["chave"],
        )
    )
    if parametro is None:
        parametro = Parametro(versao_regra_id=versao.id, chave=dados["chave"])
        db.add(parametro)
    parametro.valor = dados["valor"]
    parametro.tipo = dados["tipo"]
    parametro.descricao = dados["descricao"]
    db.flush()
    return parametro


def _obter_ou_criar_criterio(
    db: Session,
    versao: VersaoRegra,
    dados: dict,
    parametros: dict[str, Parametro],
) -> CriterioElegibilidade:
    criterio = db.scalar(
        select(CriterioElegibilidade).where(
            CriterioElegibilidade.versao_regra_id == versao.id,
            CriterioElegibilidade.ordem == dados["ordem"],
        )
    )
    parametro = parametros.get(dados["parametro_chave"]) if dados["parametro_chave"] else None
    if criterio is None:
        criterio = CriterioElegibilidade(versao_regra_id=versao.id, ordem=dados["ordem"])
        db.add(criterio)
    criterio.campo = dados["campo"]
    criterio.operador = dados["operador"]
    criterio.valor = dados["valor"]
    criterio.parametro_id = parametro.id if parametro else None
    criterio.obrigatorio = dados["obrigatorio"]
    criterio.motivo = dados["motivo"]
    db.flush()
    return criterio


def _obter_ou_criar_familia_demo(db: Session, usuario: Usuario) -> Familia:
    familia = db.scalar(select(Familia).where(Familia.usuario_responsavel_id == usuario.id))
    if familia is None:
        familia = Familia(
            usuario_responsavel_id=usuario.id,
            municipio="Município de Exemplo (dados fictícios)",
            renda_mensal=Decimal("1200.00"),
            num_membros=3,
        )
        db.add(familia)
        db.flush()
    return familia


def semear(db: Session) -> dict[str, int]:
    """Executa o seed inteiro e devolve contagens para a saída do CLI."""
    _obter_ou_criar_usuario(db, email=ADMIN_EMAIL, senha=ADMIN_SENHA, papel=Papel.ADMIN)
    demo = _obter_ou_criar_usuario(db, email=DEMO_EMAIL, senha=DEMO_SENHA, papel=Papel.CUIDADOR)
    familia = _obter_ou_criar_familia_demo(db, demo)
    registrar_consentimento(
        db,
        usuario_id=demo.id,
        familia_id=familia.id,
        versao_termo=VERSAO_TERMO_ATUAL,
    )

    for dados in BENEFICIOS:
        beneficio = _obter_ou_criar_beneficio(db, dados)
        versao = _obter_ou_criar_versao(db, beneficio, dados)
        parametros = {
            dados_parametro["chave"]: _obter_ou_criar_parametro(db, versao, dados_parametro)
            for dados_parametro in dados["parametros"]
        }
        for dados_criterio in dados["criterios"]:
            _obter_ou_criar_criterio(db, versao, dados_criterio, parametros)

    db.commit()

    return {
        "usuarios": _contar(db, Usuario),
        "familias": _contar(db, Familia),
        "beneficios": _contar(db, Beneficio),
        "versoes_regra": _contar(db, VersaoRegra),
        "parametros": _contar(db, Parametro),
        "criterios": _contar(db, CriterioElegibilidade),
    }


def _contar(db: Session, modelo) -> int:
    return db.scalar(select(func.count()).select_from(modelo)) or 0


def main() -> None:
    with SessionLocal() as db:
        contagens = semear(db)
    print("Seed concluído (idempotente).")
    for nome, total in contagens.items():
        print(f"  {nome}: {total}")
    print(f"  ADMIN: {ADMIN_EMAIL}")
    print(f"  demo: {DEMO_EMAIL} (família com consentimento versão {VERSAO_TERMO_ATUAL})")
    print("  senhas vêm de SEED_ADMIN_PASSWORD / SEED_DEMO_PASSWORD (padrão de desenvolvimento).")


if __name__ == "__main__":
    main()
