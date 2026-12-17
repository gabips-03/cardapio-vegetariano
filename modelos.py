"""
modelos.py
==========

Classes do domínio do Planejador de Cardápio Vegetariano.

Organização (do mais simples ao mais completo):

    Ingrediente      -> um produto comprado no mercado, com valores nutricionais
    ItemReceita      -> um ingrediente + a quantidade usada numa receita
    Receita (ABC)    -> classe abstrata; define o que toda receita sabe fazer
      ├── ReceitaCafe       (café da manhã)
      ├── ReceitaPrincipal  (almoço e jantar)
      └── ReceitaLanche     (lanche da tarde)
    LivroDeReceitas  -> coleção de receitas disponíveis
    Cardapio         -> distribui receitas pelos dias e refeições da semana
    ListaDeCompras   -> soma os ingredientes de um cardápio

Este arquivo não depende do Streamlit: a interface (app.py) apenas usa
estas classes. Assim a lógica pode ser testada separadamente (test_modelos.py).
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from collections import defaultdict

# Nomes das refeições do dia, na ordem em que acontecem.
CAFE = "Café da manhã"
ALMOCO = "Almoço"
LANCHE = "Lanche"
JANTAR = "Jantar"
MOMENTOS = (CAFE, ALMOCO, LANCHE, JANTAR)


class Ingrediente:
    """Um ingrediente comprado no mercado.

    Os valores nutricionais são aproximados e referem-se a 100 g do
    ingrediente cru, isto é, na forma em que é comprado.
    """

    def __init__(self, nome: str, categoria: str, proteina_100g: float, kcal_100g: float):
        self.nome = nome
        self.categoria = categoria  # seção do mercado (ex.: "Hortifrúti")
        self.proteina_100g = proteina_100g
        self.kcal_100g = kcal_100g

    def proteina(self, gramas: float) -> float:
        """Proteína (g) contida em uma quantidade (g) do ingrediente."""
        return self.proteina_100g * gramas / 100

    def kcal(self, gramas: float) -> float:
        """Calorias contidas em uma quantidade (g) do ingrediente."""
        return self.kcal_100g * gramas / 100

    def __repr__(self) -> str:
        return f"Ingrediente({self.nome!r})"


class ItemReceita:
    """Associa um ingrediente à quantidade usada em UMA porção da receita."""

    def __init__(self, ingrediente: Ingrediente, gramas: float):
        if gramas <= 0:
            raise ValueError("A quantidade deve ser positiva.")
        self.ingrediente = ingrediente
        self.gramas = gramas

    @property
    def proteina(self) -> float:
        return self.ingrediente.proteina(self.gramas)

    @property
    def kcal(self) -> float:
        return self.ingrediente.kcal(self.gramas)


class Receita(ABC):
    """Classe abstrata (não pode ser instanciada diretamente).

    Toda receita sabe calcular sua proteína e suas calorias por porção.
    O que muda entre os tipos de receita fica nas subclasses:
      - em quais refeições ela pode ser servida (propriedade `momentos`);
      - qual é a meta de proteína por porção (atributo `META_PROTEINA`).
    """

    META_PROTEINA = 0.0  # g por porção; cada subclasse define a sua
    TIPO = "Receita"     # nome amigável do tipo, usado na interface

    def __init__(self, nome: str, itens: list[ItemReceita], preparo: str,
                 emoji: str = "🍽️", minutos: int = 20):
        if not nome.strip():
            raise ValueError("A receita precisa de um nome.")
        if not itens:
            raise ValueError("Uma receita precisa de pelo menos um ingrediente.")
        self.nome = nome.strip()
        self._itens = list(itens)  # "privado": acessado pela propriedade `itens`
        self.preparo = preparo
        self.emoji = emoji
        self.minutos = minutos  # tempo de preparo aproximado

    @property
    @abstractmethod
    def momentos(self) -> tuple[str, ...]:
        """Refeições em que esta receita pode ser servida."""

    @property
    def itens(self) -> tuple[ItemReceita, ...]:
        """Ingredientes de uma porção (tupla, para não ser alterada por fora)."""
        return tuple(self._itens)

    def proteina(self) -> float:
        """Proteína total (g) de uma porção."""
        return sum(item.proteina for item in self._itens)

    def kcal(self) -> float:
        """Calorias totais de uma porção."""
        return sum(item.kcal for item in self._itens)

    def atinge_meta(self) -> bool:
        """Polimorfismo: cada subclasse compara com a SUA meta de proteína."""
        return self.proteina() >= self.META_PROTEINA

    def serve_para(self, momento: str) -> bool:
        return momento in self.momentos

    def __str__(self) -> str:
        return self.nome


class ReceitaCafe(Receita):
    """Receita de café da manhã."""

    META_PROTEINA = 15.0
    TIPO = "Café da manhã"

    @property
    def momentos(self) -> tuple[str, ...]:
        return (CAFE,)


class ReceitaPrincipal(Receita):
    """Prato principal: pode ser servido no almoço ou no jantar."""

    META_PROTEINA = 25.0
    TIPO = "Prato principal"

    @property
    def momentos(self) -> tuple[str, ...]:
        return (ALMOCO, JANTAR)


class ReceitaLanche(Receita):
    """Lanche da tarde."""

    META_PROTEINA = 8.0
    TIPO = "Lanche"

    @property
    def momentos(self) -> tuple[str, ...]:
        return (LANCHE,)


# "Fábrica" de receitas: liga o nome do tipo (escolhido na tela) à subclasse certa.
# Assim a interface cria o objeto sem precisar de vários if/else.
TIPOS_DE_RECEITA: dict[str, type[Receita]] = {
    classe.TIPO: classe for classe in (ReceitaCafe, ReceitaPrincipal, ReceitaLanche)
}


class LivroDeReceitas:
    """Coleção de receitas disponíveis para montar cardápios."""

    def __init__(self, receitas: list[Receita] | None = None):
        self._receitas: list[Receita] = []
        for receita in receitas or []:
            self.adicionar(receita)

    def adicionar(self, receita: Receita) -> None:
        """Adiciona uma receita, impedindo nomes repetidos."""
        if any(r.nome.lower() == receita.nome.lower() for r in self._receitas):
            raise ValueError(f"Já existe uma receita chamada '{receita.nome}'.")
        self._receitas.append(receita)

    def buscar(self, nome: str) -> Receita | None:
        """Procura uma receita pelo nome (sem diferenciar maiúsculas)."""
        for receita in self._receitas:
            if receita.nome.lower() == nome.lower():
                return receita
        return None

    def remover(self, nome: str) -> Receita:
        """Remove uma receita pelo nome.

        Não deixa um tipo ficar sem nenhuma receita, senão o cardápio
        teria refeições vazias.
        """
        receita = self.buscar(nome)
        if receita is None:
            raise ValueError(f"Não existe receita chamada '{nome}'.")
        if len(self.do_tipo(receita.TIPO)) == 1:
            raise ValueError(f"'{receita.nome}' é a última receita do tipo "
                             f"{receita.TIPO} e não pode ser excluída.")
        self._receitas.remove(receita)
        return receita

    def do_tipo(self, tipo: str) -> list[Receita]:
        """Receitas de um tipo (ex.: 'Lanche'), em ordem alfabética."""
        return sorted((r for r in self._receitas if r.TIPO == tipo), key=lambda r: r.nome)

    def opcoes_para(self, momento: str) -> list[Receita]:
        """Receitas que podem ser servidas em uma refeição."""
        return [r for r in self._receitas if r.serve_para(momento)]

    @property
    def receitas(self) -> tuple[Receita, ...]:
        return tuple(self._receitas)

    def __len__(self) -> int:
        return len(self._receitas)


class Cardapio:
    """Cardápio da semana: uma receita para cada (dia, refeição)."""

    def __init__(self, dias: list[str], momentos: list[str]):
        self.dias = list(dias)
        # Mantém as refeições na ordem natural do dia, seja qual for a ordem recebida.
        self.momentos = [m for m in MOMENTOS if m in momentos]
        self._refeicoes: dict[tuple[str, str], Receita] = {}

    @classmethod
    def gerar(cls, livro: LivroDeReceitas, dias: list[str], momentos: list[str],
              semente: int | None = None) -> "Cardapio":
        """Sorteia um cardápio evitando repetições.

        Regras:
          - a mesma receita não se repete na mesma refeição em dias seguidos;
          - a mesma receita não aparece duas vezes no mesmo dia
            (ex.: o mesmo prato no almoço e no jantar).
        A `semente` torna o sorteio reproduzível: a mesma semente gera
        sempre o mesmo cardápio.
        """
        sorteio = random.Random(semente)
        cardapio = cls(dias, momentos)
        ultima_por_momento: dict[str, Receita] = {}

        for dia in cardapio.dias:
            usadas_no_dia: set[Receita] = set()
            for momento in cardapio.momentos:
                opcoes = livro.opcoes_para(momento)
                if not opcoes:
                    continue
                preferidas = [r for r in opcoes
                              if r is not ultima_por_momento.get(momento)
                              and r not in usadas_no_dia]
                escolhida = sorteio.choice(preferidas or opcoes)
                cardapio.definir(dia, momento, escolhida)
                ultima_por_momento[momento] = escolhida
                usadas_no_dia.add(escolhida)
        return cardapio

    def definir(self, dia: str, momento: str, receita: Receita) -> None:
        """Coloca uma receita no cardápio, validando se ela serve para a refeição."""
        if dia not in self.dias or momento not in self.momentos:
            raise ValueError(f"{dia}/{momento} não faz parte deste cardápio.")
        if not receita.serve_para(momento):
            raise ValueError(f"'{receita}' não pode ser servida no {momento}.")
        self._refeicoes[(dia, momento)] = receita

    def receita_em(self, dia: str, momento: str) -> Receita | None:
        return self._refeicoes.get((dia, momento))

    def refeicoes(self):
        """Percorre o cardápio em ordem, gerando (dia, momento, receita)."""
        for dia in self.dias:
            for momento in self.momentos:
                receita = self.receita_em(dia, momento)
                if receita is not None:
                    yield dia, momento, receita

    def proteina_do_dia(self, dia: str) -> float:
        return sum(r.proteina() for d, _, r in self.refeicoes() if d == dia)

    def kcal_do_dia(self, dia: str) -> float:
        return sum(r.kcal() for d, _, r in self.refeicoes() if d == dia)

    def receitas_usadas(self) -> list[Receita]:
        """Receitas distintas do cardápio, em ordem alfabética."""
        unicas = {id(r): r for _, _, r in self.refeicoes()}
        return sorted(unicas.values(), key=lambda r: r.nome)


class ListaDeCompras:
    """Soma os ingredientes de todas as refeições de um cardápio."""

    def __init__(self, cardapio: Cardapio, pessoas: int = 1):
        if pessoas < 1:
            raise ValueError("O número de pessoas deve ser pelo menos 1.")
        self.pessoas = pessoas
        self._quantidades: dict[Ingrediente, float] = defaultdict(float)
        for _, _, receita in cardapio.refeicoes():
            for item in receita.itens:
                self._quantidades[item.ingrediente] += item.gramas * pessoas

    def itens(self) -> list[tuple[Ingrediente, float]]:
        """Pares (ingrediente, gramas), ordenados por seção do mercado e nome."""
        return sorted(self._quantidades.items(),
                      key=lambda par: (par[0].categoria, par[0].nome))

    def por_categoria(self) -> dict[str, list[tuple[Ingrediente, float]]]:
        """Agrupa os itens por seção do mercado, para facilitar a compra."""
        grupos: dict[str, list[tuple[Ingrediente, float]]] = defaultdict(list)
        for ingrediente, gramas in self.itens():
            grupos[ingrediente.categoria].append((ingrediente, gramas))
        return dict(grupos)

    def __len__(self) -> int:
        return len(self._quantidades)

    @staticmethod
    def formatar(gramas: float) -> str:
        """Exibe 1500 g como '1,5 kg' e 250 g como '250 g'."""
        if gramas >= 1000:
            return f"{gramas / 1000:.1f} kg".replace(".", ",")
        return f"{gramas:.0f} g"
