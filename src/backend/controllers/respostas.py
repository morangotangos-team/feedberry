"""Respostas HTTP repetidas entre os controllers."""

from flask import jsonify


def metodo_nao_permitido(permitido: str):
    """405 em JSON, com o método aceito no cabeçalho Allow.

    Como o Flask também entrega as telas na raiz do site, um método não
    previsto em uma rota da API cairia na busca de arquivos estáticos e
    voltaria 404. As rotas de 405 garantem a resposta correta do HTTP.
    """
    resposta = jsonify(sucesso=False, mensagem=f"Método não permitido. Use {permitido}.")
    resposta.status_code = 405
    resposta.headers["Allow"] = permitido
    return resposta
