"""
dados.py
========

Ingredientes e receitas que já vêm cadastrados no aplicativo.

Os valores nutricionais são APROXIMADOS (por 100 g do alimento cru),
baseados em tabelas de composição como a TACO, e servem apenas para
comparação entre receitas. As quantidades das receitas são POR PORÇÃO.

Para adicionar uma receita fixa, basta criar um objeto da subclasse certa
(ReceitaCafe, ReceitaPrincipal ou ReceitaLanche) na lista de `criar_livro()`.
Receitas também podem ser cadastradas pela aba "Nova receita" do aplicativo.
"""

from modelos import (Ingrediente, ItemReceita, LivroDeReceitas, Receita, ReceitaCafe,
                     ReceitaLanche, ReceitaPrincipal)

# Seções do mercado
GRAOS = "Grãos e cereais"
HORTI = "Hortifrúti"
LATIC = "Laticínios e ovos"
MERC = "Mercearia"
PROT = "Proteínas vegetais"

# nome: (seção, proteína por 100 g, kcal por 100 g)
_TABELA = {
    "Aveia em flocos": (GRAOS, 13.9, 394),
    "Arroz branco": (GRAOS, 7.2, 358),
    "Arroz integral": (GRAOS, 7.3, 360),
    "Macarrão integral": (GRAOS, 13.0, 350),
    "Quinoa": (GRAOS, 14.1, 368),
    "Granola": (GRAOS, 10.0, 420),
    "Pão integral": (GRAOS, 9.4, 253),
    "Pão de hambúrguer": (GRAOS, 8.0, 270),
    "Goma de tapioca": (GRAOS, 0.0, 240),
    "Flocos de milho (cuscuz)": (GRAOS, 7.2, 360),
    "Tortilha de trigo": (GRAOS, 8.0, 300),
    "Chia": (GRAOS, 16.5, 486),
    "Feijão preto": (PROT, 21.0, 324),
    "Grão-de-bico": (PROT, 21.2, 355),
    "Lentilha": (PROT, 23.2, 339),
    "Tofu firme": (PROT, 13.0, 130),
    "Leite": (LATIC, 3.2, 61),
    "Iogurte natural": (LATIC, 4.1, 51),
    "Ovo": (LATIC, 13.0, 143),
    "Queijo minas": (LATIC, 17.4, 264),
    "Ricota": (LATIC, 12.6, 140),
    "Muçarela": (LATIC, 22.6, 330),
    "Queijo parmesão": (LATIC, 35.6, 453),
    "Creme de leite": (LATIC, 2.4, 221),
    "Creme de ricota": (LATIC, 8.0, 160),
    "Banana": (HORTI, 1.3, 98),
    "Banana-da-terra": (HORTI, 1.4, 128),
    "Morango": (HORTI, 0.9, 30),
    "Tomate": (HORTI, 1.1, 15),
    "Cebola": (HORTI, 1.7, 39),
    "Alho": (HORTI, 7.0, 113),
    "Couve": (HORTI, 2.9, 27),
    "Espinafre": (HORTI, 2.9, 23),
    "Pimentão": (HORTI, 1.1, 21),
    "Manjericão": (HORTI, 3.2, 23),
    "Alface": (HORTI, 1.4, 14),
    "Brócolis": (HORTI, 2.8, 34),
    "Cenoura": (HORTI, 1.3, 34),
    "Pepino": (HORTI, 0.9, 10),
    "Abacate": (HORTI, 1.2, 96),
    "Abobrinha": (HORTI, 1.2, 17),
    "Limão": (HORTI, 0.9, 30),
    "Cogumelo": (HORTI, 3.1, 22),
    "Abóbora": (HORTI, 1.4, 39),
    "Berinjela": (HORTI, 1.2, 20),
    "Batata-doce": (HORTI, 1.3, 118),
    "Batata": (HORTI, 1.8, 64),
    "Milho verde": (HORTI, 2.6, 80),
    "Polpa de açaí": (HORTI, 0.8, 58),
    "Pasta de amendoim": (MERC, 25.0, 588),
    "Azeite": (MERC, 0.0, 884),
    "Azeite de dendê": (MERC, 0.0, 884),
    "Leite de coco": (MERC, 1.0, 166),
    "Castanha-do-pará": (MERC, 14.5, 643),
    "Castanha de caju": (MERC, 18.5, 570),
    "Shoyu": (MERC, 8.0, 60),
    "Molho de tomate": (MERC, 1.4, 38),
    "Tahine": (MERC, 17.0, 595),
    "Mel": (MERC, 0.3, 309),
    "Whey protein": (MERC, 80.0, 380),
}

INGREDIENTES = {nome: Ingrediente(nome, *valores) for nome, valores in _TABELA.items()}


def _itens(quantidades: dict[str, float]) -> list[ItemReceita]:
    """Atalho: _itens({"Ovo": 100}) -> [ItemReceita(INGREDIENTES["Ovo"], 100)]."""
    return [ItemReceita(INGREDIENTES[nome], gramas) for nome, gramas in quantidades.items()]


def criar_receitas() -> list[Receita]:
    """Cria (sempre do zero) a lista de receitas que vêm com o aplicativo."""
    return [
        # ======================= Café da manhã =======================
        ReceitaCafe("Mingau de aveia com banana",
                    _itens({"Aveia em flocos": 40, "Leite": 200, "Banana": 100, "Pasta de amendoim": 15}),
                    "Cozinhe a aveia no leite por 5 min, mexendo. Sirva com banana em rodelas "
                    "e pasta de amendoim por cima.", "🥣", 10),
        ReceitaCafe("Ovos mexidos com pão e queijo",
                    _itens({"Ovo": 100, "Pão integral": 50, "Queijo minas": 30}),
                    "Mexa os ovos em fogo baixo até ficarem cremosos. Sirva com o pão tostado "
                    "e o queijo.", "🍳", 10),
        ReceitaCafe("Iogurte com granola e morango",
                    _itens({"Iogurte natural": 170, "Granola": 40, "Morango": 80}),
                    "Monte em camadas: iogurte, morangos picados e granola.", "🍓", 5),
        ReceitaCafe("Tapioca de queijo com tomate",
                    _itens({"Goma de tapioca": 60, "Queijo minas": 40, "Tomate": 50}),
                    "Espalhe a goma na frigideira quente, recheie com queijo e tomate e dobre "
                    "ao meio.", "🫓", 10),
        ReceitaCafe("Cuscuz nordestino com ovo",
                    _itens({"Flocos de milho (cuscuz)": 60, "Ovo": 100, "Tomate": 40}),
                    "Hidrate os flocos com água e sal, cozinhe na cuscuzeira por 10 min e "
                    "sirva com ovos mexidos e tomate.", "🌽", 15),
        ReceitaCafe("Panqueca de banana e aveia",
                    _itens({"Ovo": 100, "Banana": 100, "Aveia em flocos": 30, "Mel": 10}),
                    "Amasse a banana, misture ovos e aveia e doure pequenas panquecas na "
                    "frigideira. Finalize com mel.", "🥞", 15),
        ReceitaCafe("Pudim de chia com morango",
                    _itens({"Chia": 25, "Leite": 200, "Morango": 80, "Mel": 10}),
                    "Misture chia, leite e mel e deixe na geladeira de um dia para o outro. "
                    "Sirva com morangos.", "🍮", 5),
        ReceitaCafe("Crepioca de queijo",
                    _itens({"Goma de tapioca": 30, "Ovo": 100, "Queijo minas": 30}),
                    "Bata ovos com a goma, despeje na frigideira, recheie com queijo e dobre.",
                    "🧀", 10),

        ReceitaCafe("Pão com creme de ricota e ovos",
                    _itens({"Pão integral": 25, "Creme de ricota": 30, "Ovo": 100}),
                    "Toste uma fatia de pão, espalhe o creme de ricota e sirva com dois ovos "
                    "mexidos ou cozidos.", "🥚", 10),
        ReceitaCafe("Iogurte com whey e fruta",
                    _itens({"Iogurte natural": 170, "Whey protein": 30, "Banana": 100}),
                    "Misture o whey ao iogurte até ficar cremoso e cubra com a fruta picada. "
                    "Boa opção de pós-treino.", "💪", 3),

        # ================= Pratos principais (almoço e jantar) =================
        ReceitaPrincipal("Arroz, feijão, ovo e couve",
                         _itens({"Arroz branco": 60, "Feijão preto": 60, "Ovo": 50, "Couve": 50,
                                 "Alho": 5, "Azeite": 5}),
                         "Cozinhe o feijão (de molho na véspera). Faça o arroz, refogue a couve "
                         "no alho e frite o ovo.", "🍛", 40),
        ReceitaPrincipal("Curry de grão-de-bico",
                         _itens({"Grão-de-bico": 85, "Leite de coco": 60, "Arroz branco": 60,
                                 "Cebola": 40, "Tomate": 80, "Espinafre": 40}),
                         "Refogue cebola e tomate, junte o grão-de-bico cozido, o leite de coco "
                         "e o curry. Finalize com espinafre e sirva com arroz.", "🍲", 30),
        ReceitaPrincipal("Moqueca de banana-da-terra",
                         _itens({"Banana-da-terra": 150, "Leite de coco": 80, "Pimentão": 50,
                                 "Tomate": 80, "Cebola": 50, "Azeite de dendê": 10,
                                 "Arroz branco": 60}),
                         "Em camadas na panela: cebola, tomate, pimentão e banana. Regue com "
                         "leite de coco e dendê e cozinhe tampado por 15 min.", "🥘", 35),
        ReceitaPrincipal("Macarrão ao pesto com ricota",
                         _itens({"Macarrão integral": 80, "Manjericão": 15, "Azeite": 10,
                                 "Castanha-do-pará": 10, "Ricota": 60, "Tomate": 80}),
                         "Bata manjericão, azeite e castanha para o pesto. Misture ao macarrão "
                         "e finalize com ricota esfarelada e tomate.", "🍝", 20),
        ReceitaPrincipal("Hambúrguer de lentilha",
                         _itens({"Lentilha": 70, "Aveia em flocos": 20, "Cebola": 30,
                                 "Pão de hambúrguer": 60, "Alface": 30, "Tomate": 50}),
                         "Amasse a lentilha cozida com aveia e cebola, modele e doure dos dois "
                         "lados. Monte no pão com alface e tomate.", "🍔", 40),
        ReceitaPrincipal("Tofu grelhado com legumes",
                         _itens({"Tofu firme": 150, "Brócolis": 100, "Cenoura": 50,
                                 "Arroz integral": 60, "Shoyu": 10}),
                         "Grelhe o tofu em cubos com shoyu. Salteie brócolis e cenoura e sirva "
                         "com arroz integral.", "🥦", 30),
        ReceitaPrincipal("Bowl de quinoa",
                         _itens({"Quinoa": 60, "Grão-de-bico": 40, "Pepino": 60, "Tomate": 60,
                                 "Abacate": 50, "Queijo minas": 40}),
                         "Cozinhe a quinoa e monte o bowl com grão-de-bico, legumes picados, "
                         "abacate e queijo em cubos.", "🥗", 25),
        ReceitaPrincipal("Omelete de espinafre",
                         _itens({"Ovo": 150, "Espinafre": 60, "Muçarela": 30, "Pão integral": 50}),
                         "Bata os ovos, junte espinafre e muçarela e cozinhe em fogo baixo, "
                         "tampado. Sirva com pão.", "🍳", 15),
        ReceitaPrincipal("Lasanha de abobrinha",
                         _itens({"Abobrinha": 200, "Ricota": 100, "Molho de tomate": 120,
                                 "Muçarela": 40}),
                         "Intercale fatias finas de abobrinha, ricota e molho. Cubra com "
                         "muçarela e asse por 25 min.", "🫕", 45),
        ReceitaPrincipal("Feijoada vegetariana",
                         _itens({"Feijão preto": 80, "Abóbora": 80, "Cogumelo": 60, "Couve": 50,
                                 "Arroz branco": 60, "Cebola": 30}),
                         "Cozinhe o feijão com abóbora e cogumelos em cubos até engrossar. "
                         "Sirva com arroz e couve refogada.", "🫘", 60),
        ReceitaPrincipal("Escondidinho de lentilha",
                         _itens({"Lentilha": 66, "Batata-doce": 200, "Muçarela": 30, "Cebola": 30}),
                         "Refogue a lentilha cozida com cebola. Cubra com purê de batata-doce e "
                         "muçarela e gratine por 15 min.", "🥔", 50),
        ReceitaPrincipal("Burrito de feijão",
                         _itens({"Tortilha de trigo": 70, "Feijão preto": 60, "Milho verde": 40,
                                 "Abacate": 50, "Muçarela": 30, "Tomate": 50}),
                         "Aqueça o feijão cozido com milho, espalhe na tortilha com abacate, "
                         "tomate e queijo e enrole.", "🌯", 20),
        ReceitaPrincipal("Parmegiana de berinjela",
                         _itens({"Berinjela": 200, "Molho de tomate": 100, "Muçarela": 50,
                                 "Queijo parmesão": 15, "Macarrão integral": 60}),
                         "Asse fatias de berinjela, cubra com molho, muçarela e parmesão e "
                         "gratine. Sirva com macarrão.", "🍆", 45),
        ReceitaPrincipal("Risoto de cogumelos",
                         _itens({"Arroz branco": 70, "Cogumelo": 100, "Queijo parmesão": 20,
                                 "Cebola": 30, "Azeite": 10}),
                         "Refogue cebola e arroz, adicione caldo aos poucos mexendo sempre. "
                         "Junte os cogumelos salteados e finalize com parmesão.", "🍄", 35),
        ReceitaPrincipal("Strogonoff de grão-de-bico",
                         _itens({"Grão-de-bico": 70, "Cogumelo": 80, "Creme de leite": 50,
                                 "Molho de tomate": 40, "Arroz branco": 60}),
                         "Refogue cogumelos, junte grão-de-bico cozido e molho de tomate e "
                         "desligue o fogo com o creme de leite. Sirva com arroz.", "🍛", 25),
        ReceitaPrincipal("Yakisoba de legumes com tofu",
                         _itens({"Macarrão integral": 70, "Tofu firme": 110, "Brócolis": 60,
                                 "Cenoura": 40, "Shoyu": 15}),
                         "Cozinhe o macarrão. Salteie tofu e legumes em fogo alto, junte o "
                         "macarrão e o shoyu e misture.", "🥢", 25),

        ReceitaPrincipal("Grão-de-bico com legumes e batata",
                         _itens({"Grão-de-bico": 100, "Batata": 100, "Abobrinha": 100,
                                 "Cenoura": 50, "Tomate": 50}),
                         "Asse batata, abobrinha e cenoura em cubos com azeite e ervas. Junte o "
                         "grão-de-bico cozido e o tomate nos últimos 10 min.", "🧆", 40),
        ReceitaPrincipal("Ovos com hortaliças e cuscuz",
                         _itens({"Ovo": 150, "Flocos de milho (cuscuz)": 30, "Brócolis": 80,
                                 "Abobrinha": 80, "Tomate": 50}),
                         "Prepare o cuscuz e salteie as hortaliças. Sirva com ovos cozidos ou "
                         "mexidos.", "🥬", 20),

        # ========================== Lanches ==========================
        ReceitaLanche("Torrada com pasta de amendoim",
                      _itens({"Pão integral": 50, "Pasta de amendoim": 20, "Banana": 100}),
                      "Toste o pão, espalhe a pasta de amendoim e cubra com banana.", "🍞", 5),
        ReceitaLanche("Homus com palitos de cenoura",
                      _itens({"Grão-de-bico": 40, "Tahine": 15, "Limão": 10, "Cenoura": 100}),
                      "Bata o grão-de-bico cozido com tahine, limão e um pouco de água. Sirva "
                      "com cenoura em palitos.", "🥕", 10),
        ReceitaLanche("Vitamina de banana com aveia",
                      _itens({"Leite": 250, "Banana": 100, "Aveia em flocos": 20}),
                      "Bata tudo no liquidificador.", "🥤", 5),
        ReceitaLanche("Açaí na tigela",
                      _itens({"Polpa de açaí": 200, "Banana": 100, "Granola": 30}),
                      "Bata a polpa de açaí com metade da banana. Cubra com o resto da banana "
                      "e granola.", "🍇", 5),
        ReceitaLanche("Mix de castanhas e morango",
                      _itens({"Castanha de caju": 30, "Castanha-do-pará": 15, "Morango": 100}),
                      "Sirva as castanhas com os morangos lavados.", "🥜", 2),
        ReceitaLanche("Misto quente vegetariano",
                      _itens({"Pão integral": 50, "Muçarela": 30, "Tomate": 40}),
                      "Monte o sanduíche com muçarela e tomate e doure na frigideira dos dois "
                      "lados.", "🥪", 8),
        ReceitaLanche("Sanduíche de muçarela com ovos",
                      _itens({"Pão integral": 50, "Muçarela": 40, "Ovo": 100}),
                      "Monte o sanduíche com duas fatias de pão, muçarela e ovos mexidos.",
                      "🥪", 10),
        ReceitaLanche("Shake de whey com morango",
                      _itens({"Whey protein": 30, "Morango": 100}),
                      "Bata o whey com água gelada e os morangos no liquidificador.", "🥤", 3),
    ]


def criar_livro() -> LivroDeReceitas:
    """Monta o livro com todas as receitas que vêm com o aplicativo."""
    return LivroDeReceitas(criar_receitas())
