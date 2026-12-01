"""Serviço de família e criança (RF05; RN09, RN16, RN18, RN19).

Regra de negócio vive aqui, nunca no router (ADR-001 D3). Toda operação que
recebe um identificador de família ou de criança verifica o vínculo com o
usuário autenticado (RN09/RN16) antes de ler ou gravar. O município é
obrigatório em qualquer cadastro/edição de família (RN19) e o perfil da criança
guarda apenas iniciais, nascimento e CID opcional (RN18).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Crianca, Familia, Papel, Usuario
from app.services.auth import AcessoNegadoError, ErroDeValidacao, exigir_acesso_familia

MUNICIPIO_MAX = 120
INICIAIS_MAX = 20
CID_MAX = 20
NUM_MEMBROS_MAX = 50

_ERRO_RECURSO = "Recurso não encontrado."


class FamiliaNaoEncontrada(LookupError):
    """Conta sem família vinculada (ex.: perfil administrativo)."""


def _exigir_cuidador(usuario: Usuario) -> None:
    """RN17: ADMIN não cria, lê nem edita dados de família."""
    if usuario.papel != Papel.CUIDADOR:
        raise AcessoNegadoError(_ERRO_RECURSO)


def _como_uuid(valor: uuid.UUID | str | None) -> uuid.UUID | None:
    if isinstance(valor, uuid.UUID):
        return valor
    if isinstance(valor, str):
        try:
            return uuid.UUID(valor)
        except ValueError:
            return None
    return None


def _como_data(valor: date | datetime | str | None, *, obrigatoria: bool) -> date | None:
    """Aceita ``date``, ISO ``aaaa-mm-dd`` ou ``dd/mm/aaaa``; não ecoa o valor no erro."""
    if valor is None or valor == "":
        if obrigatoria:
            raise ErroDeValidacao("Informe a data de nascimento da criança.")
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor).strip()
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    if obrigatoria:
        raise ErroDeValidacao("Informe a data de nascimento no formato aaaa-mm-dd.")
    raise ErroDeValidacao("Confira a data informada.")


def _validar_municipio(municipio: str) -> str:
    limpo = (municipio or "").strip()
    if not limpo:
        raise ErroDeValidacao("Informe o município da família.")
    if len(limpo) > MUNICIPIO_MAX:
        raise ErroDeValidacao(f"Use no máximo {MUNICIPIO_MAX} caracteres no município.")
    return limpo


def _como_renda(renda_mensal: Decimal | str | None) -> Decimal | None:
    if renda_mensal is None or str(renda_mensal).strip() == "":
        return None
    texto = str(renda_mensal).strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        numero = Decimal(texto)
    except (InvalidOperation, ValueError):
        raise ErroDeValidacao("Informe a renda mensal em reais, como 1200,00.") from None
    if not numero.is_finite() or numero < 0:
        raise ErroDeValidacao("A renda mensal não pode ser negativa.")
    return numero.quantize(Decimal("0.01"))


def _como_num_membros(num_membros: int | str | None) -> int | None:
    if num_membros is None or str(num_membros).strip() == "":
        return None
    try:
        total = int(str(num_membros).strip())
    except (TypeError, ValueError):
        raise ErroDeValidacao("Informe o número de pessoas da família.") from None
    if total < 1 or total > NUM_MEMBROS_MAX:
        raise ErroDeValidacao(f"O número de pessoas deve ficar entre 1 e {NUM_MEMBROS_MAX}.")
    return total


def _validar_iniciais(iniciais: str) -> str:
    limpo = (iniciais or "").strip()
    if not limpo:
        raise ErroDeValidacao("Informe as iniciais da criança.")
    if len(limpo) > INICIAIS_MAX:
        raise ErroDeValidacao(f"Use no máximo {INICIAIS_MAX} caracteres nas iniciais.")
    return limpo


def _validar_nascimento(data_nascimento: date | datetime | str | None) -> date:
    nascimento = _como_data(data_nascimento, obrigatoria=True)
    assert nascimento is not None
    hoje = date.today()
    if nascimento > hoje:
        raise ErroDeValidacao("A data de nascimento não pode ser no futuro.")
    if nascimento < date(1900, 1, 1):
        raise ErroDeValidacao("Confira a data de nascimento informada.")
    return nascimento


def _validar_cid(cid: str | None) -> str | None:
    limpo = (cid or "").strip().upper()
    if not limpo:
        return None
    if len(limpo) > CID_MAX:
        raise ErroDeValidacao(f"Use no máximo {CID_MAX} caracteres no CID.")
    return limpo


def _buscar_familia_do_usuario(db: Session, usuario: Usuario) -> Familia | None:
    return db.scalar(
        select(Familia)
        .where(Familia.usuario_responsavel_id == usuario.id)
        .order_by(Familia.criado_em.asc(), Familia.id.asc())
        .limit(1)
    )


def obter_familia_do_usuario(db: Session, *, usuario: Usuario) -> Familia:
    """Família do cuidador autenticado. ADMIN ou conta sem família recebem erro de ausência."""
    _exigir_cuidador(usuario)
    familia = _buscar_familia_do_usuario(db, usuario)
    if familia is None:
        raise FamiliaNaoEncontrada(_ERRO_RECURSO)
    return familia


def obter_familia(db: Session, *, usuario: Usuario, familia_id: uuid.UUID | str) -> Familia:
    """Lê uma família por identificador somente se houver vínculo (RN09)."""
    return exigir_acesso_familia(db, usuario=usuario, familia_id=familia_id)


def criar_familia(
    db: Session,
    *,
    usuario: Usuario,
    municipio: str,
    renda_mensal: Decimal | str | None = None,
    num_membros: int | str | None = None,
) -> Familia:
    """Cria a família do cuidador. O município é obrigatório (RN19)."""
    _exigir_cuidador(usuario)
    if _buscar_familia_do_usuario(db, usuario) is not None:
        raise ErroDeValidacao("Esta conta já tem uma família cadastrada.")
    familia = Familia(
        usuario_responsavel_id=usuario.id,
        municipio=_validar_municipio(municipio),
        renda_mensal=_como_renda(renda_mensal),
        num_membros=_como_num_membros(num_membros),
    )
    db.add(familia)
    db.commit()
    db.refresh(familia)
    return familia


def atualizar_familia(
    db: Session,
    *,
    usuario: Usuario,
    familia_id: uuid.UUID | str,
    municipio: str,
    renda_mensal: Decimal | str | None = None,
    num_membros: int | str | None = None,
) -> Familia:
    """Edita a família somente com vínculo comprovado (RN09). Município nunca fica vazio (RN19)."""
    familia = exigir_acesso_familia(db, usuario=usuario, familia_id=familia_id)
    familia.municipio = _validar_municipio(municipio)
    familia.renda_mensal = _como_renda(renda_mensal)
    familia.num_membros = _como_num_membros(num_membros)
    db.commit()
    db.refresh(familia)
    return familia


def atualizar_familia_do_usuario(
    db: Session,
    *,
    usuario: Usuario,
    municipio: str,
    renda_mensal: Decimal | str | None = None,
    num_membros: int | str | None = None,
) -> Familia:
    """Atalho para a tela /familia: resolve a própria família e delega com verificação."""
    familia = obter_familia_do_usuario(db, usuario=usuario)
    return atualizar_familia(
        db,
        usuario=usuario,
        familia_id=familia.id,
        municipio=municipio,
        renda_mensal=renda_mensal,
        num_membros=num_membros,
    )


def listar_criancas(
    db: Session, *, usuario: Usuario, familia_id: uuid.UUID | str
) -> list[Crianca]:
    """Crianças da família, após verificar o vínculo (RN09/RN16)."""
    familia = exigir_acesso_familia(db, usuario=usuario, familia_id=familia_id)
    return list(
        db.scalars(
            select(Crianca)
            .where(Crianca.familia_id == familia.id)
            .order_by(Crianca.data_nascimento.asc(), Crianca.criado_em.asc())
        ).all()
    )


def obter_crianca(
    db: Session, *, usuario: Usuario, crianca_id: uuid.UUID | str
) -> Crianca:
    """Criança por identificador, somente se pertencer à família do usuário (RN16)."""
    alvo = _como_uuid(crianca_id)
    if alvo is None:
        raise AcessoNegadoError(_ERRO_RECURSO)
    crianca = db.get(Crianca, alvo)
    if crianca is None:
        raise AcessoNegadoError(_ERRO_RECURSO)
    # A criança não tem credencial própria: o acesso passa pela família (RN16).
    exigir_acesso_familia(db, usuario=usuario, familia_id=crianca.familia_id)
    return crianca


def criar_crianca(
    db: Session,
    *,
    usuario: Usuario,
    familia_id: uuid.UUID | str,
    iniciais: str,
    data_nascimento: date | str,
    cid: str | None = None,
) -> Crianca:
    """Cadastra criança com dados mínimos (RN18) após verificar o vínculo da família."""
    familia = exigir_acesso_familia(db, usuario=usuario, familia_id=familia_id)
    crianca = Crianca(
        familia_id=familia.id,
        iniciais=_validar_iniciais(iniciais),
        data_nascimento=_validar_nascimento(data_nascimento),
        cid_criptografado=_validar_cid(cid),
    )
    db.add(crianca)
    db.commit()
    db.refresh(crianca)
    return crianca


def editar_crianca(
    db: Session,
    *,
    usuario: Usuario,
    crianca_id: uuid.UUID | str,
    iniciais: str,
    data_nascimento: date | str,
    cid: str | None = None,
) -> Crianca:
    """Edita a criança somente se ela pertencer à família do usuário (RN09/RN16)."""
    crianca = obter_crianca(db, usuario=usuario, crianca_id=crianca_id)
    crianca.iniciais = _validar_iniciais(iniciais)
    crianca.data_nascimento = _validar_nascimento(data_nascimento)
    crianca.cid_criptografado = _validar_cid(cid)
    db.commit()
    db.refresh(crianca)
    return crianca
