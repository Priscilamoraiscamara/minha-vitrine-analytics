
import os
import unittest

from src.governanca import (
    pseudonimizar_autor,
    sanitizar_texto
)


class TestGovernanca(unittest.TestCase):

    def test_hash_salt(self):
        salt = os.getenv("HASH_SALT", "").strip()
        self.assertTrue(salt)
        self.assertEqual(len(salt), 64)

    def test_hash_sha256(self):
        resultado = pseudonimizar_autor("usuario_teste")
        self.assertEqual(len(resultado), 64)
        self.assertRegex(resultado, r"^[a-f0-9]{64}$")

    def test_consistencia_hash(self):
        hash1 = pseudonimizar_autor("usuario_teste")
        hash2 = pseudonimizar_autor("usuario_teste")
        self.assertEqual(hash1, hash2)

    def test_autores_diferentes(self):
        hash1 = pseudonimizar_autor("usuario_a")
        hash2 = pseudonimizar_autor("usuario_b")
        self.assertNotEqual(hash1, hash2)

    def test_remocao_cpf(self):
        resultado = sanitizar_texto("CPF: 000.000.000-00")
        self.assertIn("[CPF_REMOVIDO]", resultado)
        self.assertNotIn("000.000.000-00", resultado)

    def test_remocao_email(self):
        resultado = sanitizar_texto("Contato: teste@example.com")
        self.assertIn("[EMAIL_REMOVIDO]", resultado)
        self.assertNotIn("teste@example.com", resultado)

    def test_remocao_telefone(self):
        resultado = sanitizar_texto("Telefone: (85) 99999-0000")
        self.assertIn("[TELEFONE_REMOVIDO]", resultado)
        self.assertNotIn("(85) 99999-0000", resultado)

    def test_remocao_url(self):
        resultado = sanitizar_texto("Visite https://example.com")
        self.assertIn("[URL_REMOVIDA]", resultado)
        self.assertNotIn("https://example.com", resultado)

    def test_remocao_mencao(self):
        resultado = sanitizar_texto("Obrigado @usuario.bsky.social")
        self.assertIn("[USUARIO_REMOVIDO]", resultado)
        self.assertNotIn("@usuario.bsky.social", resultado)

    def test_valor_nulo(self):
        self.assertIsNone(sanitizar_texto(None))
        self.assertIsNone(pseudonimizar_autor(None))

    def test_texto_vazio(self):
        self.assertEqual(sanitizar_texto(""), "")
        self.assertEqual(sanitizar_texto("   "), "")

    def test_preservacao_texto(self):
        texto = "Tenho dificuldades para vender na OLX."
        self.assertEqual(sanitizar_texto(texto), texto)


if __name__ == "__main__":
    unittest.main(verbosity=2)
