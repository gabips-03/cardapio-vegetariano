"""Testes automatizados das classes (rodar com: pytest)."""

import pytest

from dados import INGREDIENTES, criar_livro
from modelos import (ALMOCO, CAFE, JANTAR, Cardapio, ItemReceita, ListaDeCompras,
                     Receita, ReceitaCafe, ReceitaPrincipal)


def test_receita_abstrata_nao_pode_ser_criada():
    with pytest.raises(TypeError):
        Receita("Genérica", [ItemReceita(INGREDIENTES["Ovo"], 100)], "")


def test_proteina_da_receita_soma_os_ingredientes():
    receita = ReceitaCafe("Ovos", [ItemReceita(INGREDIENTES["Ovo"], 200)], "")
    assert receita.proteina() == pytest.approx(26.0)  # 13 g por 100 g


def test_meta_muda_conforme_o_tipo_de_receita():
    itens = [ItemReceita(INGREDIENTES["Ovo"], 150)]  # ~19,5 g de proteína
    assert ReceitaCafe("A", itens, "").atinge_meta()           # meta 15 g
    assert not ReceitaPrincipal("B", itens, "").atinge_meta()  # meta 25 g


def test_cardapio_nao_aceita_receita_na_refeicao_errada():
    cafe = ReceitaCafe("Ovos", [ItemReceita(INGREDIENTES["Ovo"], 100)], "")
    cardapio = Cardapio(["Segunda"], [CAFE, ALMOCO])
    with pytest.raises(ValueError):
        cardapio.definir("Segunda", ALMOCO, cafe)


def test_gerar_nao_repete_prato_no_mesmo_dia():
    dias = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta"]
    cardapio = Cardapio.gerar(criar_livro(), dias, [ALMOCO, JANTAR], semente=1)
    for dia in dias:
        assert cardapio.receita_em(dia, ALMOCO) is not cardapio.receita_em(dia, JANTAR)


def test_mesma_semente_gera_mesmo_cardapio():
    livro = criar_livro()
    a = Cardapio.gerar(livro, ["Segunda", "Terça"], [CAFE, ALMOCO], semente=7)
    b = Cardapio.gerar(livro, ["Segunda", "Terça"], [CAFE, ALMOCO], semente=7)
    assert [r.nome for *_, r in a.refeicoes()] == [r.nome for *_, r in b.refeicoes()]


def test_lista_de_compras_multiplica_pelo_numero_de_pessoas():
    receita = ReceitaCafe("Ovos", [ItemReceita(INGREDIENTES["Ovo"], 100)], "")
    cardapio = Cardapio(["Segunda"], [CAFE])
    cardapio.definir("Segunda", CAFE, receita)
    [(ingrediente, gramas)] = ListaDeCompras(cardapio, pessoas=3).itens()
    assert ingrediente.nome == "Ovo" and gramas == 300


def test_formatar_quantidade():
    assert ListaDeCompras.formatar(250) == "250 g"
    assert ListaDeCompras.formatar(1500) == "1,5 kg"


def test_fabrica_cria_a_subclasse_certa():
    from modelos import TIPOS_DE_RECEITA, ReceitaLanche
    classe = TIPOS_DE_RECEITA["Lanche"]
    receita = classe("Teste", [ItemReceita(INGREDIENTES["Banana"], 100)], "")
    assert isinstance(receita, ReceitaLanche)


def test_livro_nao_aceita_nome_repetido():
    livro = criar_livro()
    repetida = ReceitaCafe("crepioca de queijo", [ItemReceita(INGREDIENTES["Ovo"], 100)], "")
    with pytest.raises(ValueError):
        livro.adicionar(repetida)


def test_remover_receita():
    livro = criar_livro()
    total = len(livro)
    livro.remover("Açaí na tigela")
    assert len(livro) == total - 1 and livro.buscar("Açaí na tigela") is None


def test_nao_remove_a_ultima_receita_do_tipo():
    from modelos import ReceitaLanche
    livro = criar_livro()
    lanches = livro.do_tipo(ReceitaLanche.TIPO)
    for receita in lanches[:-1]:
        livro.remover(receita.nome)
    with pytest.raises(ValueError):
        livro.remover(lanches[-1].nome)
