
import os
import re
import hashlib


def pseudonimizar_autor(autor):
    """
    Protege o identificador do autor
    utilizando SHA-256 com Salt.
    """

    salt = os.getenv("HASH_SALT", "").strip()

    if not salt:
        raise RuntimeError("HASH_SALT nao configurado.")

    if not autor:
        return None

    valor = f"{autor}:{salt}"

    return hashlib.sha256(
        valor.encode("utf-8")
    ).hexdigest()


def sanitizar_texto(texto):
    """
    Remove informacoes pessoais identificaveis
    utilizando expressoes regulares.
    """

    if texto is None:
        return None

    texto = str(texto)

    # Remover e-mails
    texto = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[EMAIL_REMOVIDO]",
        texto
    )

    # Remover CPF
    texto = re.sub(
        r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
        "[CPF_REMOVIDO]",
        texto
    )

    # Remover telefones brasileiros
    texto = re.sub(
        r"(?<!\w)(?:\+55[\s-]?)?"
        r"(?:\(?\d{2}\)?[\s-]?)?"
        r"\d{4,5}[\s.-]?\d{4}(?!\w)",
        "[TELEFONE_REMOVIDO]",
        texto
    )

    # Remover URLs
    texto = re.sub(
        r"https?://\S+|www\.\S+",
        "[URL_REMOVIDA]",
        texto
    )

    # Remover mencoes a usuarios
    texto = re.sub(
        r"(?<!\w)@[\w.-]+",
        "[USUARIO_REMOVIDO]",
        texto
    )

    return texto.strip()
