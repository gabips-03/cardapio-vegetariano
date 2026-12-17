# 🥗 Planejador de Cardápio Vegetariano

Trabalho final da disciplina **Computação 2** (UFRJ).
Autora: Gabriela Pereira de Souza.

**Aplicativo publicado:** https://cardapio-vegetariano-k8wcaw5ui8mamnhndfoyez.streamlit.app/

## Motivação

Quem não come carne precisa planejar melhor as refeições: além de variar o cardápio,
é preciso garantir proteína suficiente ao longo do dia e organizar as compras da semana.
Este aplicativo automatiza essas três tarefas: sorteia um cardápio vegetariano sem
repetições, compara a proteína de cada dia com uma meta definida pelo usuário e gera
a lista de compras agrupada por seção do mercado.

## Funcionalidades

- Escolha dos dias da semana, das refeições, do número de pessoas e da meta diária de proteína;
- Sorteio de cardápio sem repetir pratos no mesmo dia nem na mesma refeição em dias seguidos;
- Gráfico interativo (Plotly) com a proteína de cada dia, separada por refeição;
- Lista de compras com quantidades somadas, marcação de itens e download em CSV;
- Cardápio exibido em cartões, com selo indicando se cada receita atinge a meta de proteína do seu tipo;
- Livro com 36 receitas, filtráveis por tipo, com ingredientes, proteína, calorias, tempo e modo de preparo;
- Cadastro de novas receitas pelo próprio aplicativo (aba "Nova receita"), que passam a participar do sorteio;
- Exclusão de qualquer receita (aba "Receitas"), com opção de restaurar. A classe `LivroDeReceitas`
  impede que um tipo fique sem nenhuma receita, o que deixaria refeições vazias no cardápio.

## Como executar

### Online
Acesse o link indicado no início deste documento. Não é necessário instalar nada.

### No computador (macOS, Linux ou Windows)
```bash
git clone https://github.com/gabips-03/cardapio-vegetariano
cd cardapio-vegetariano
python3 -m venv venv
source venv/bin/activate          # no Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
O aplicativo abre automaticamente no navegador (http://localhost:8501).

Para rodar os testes automatizados: `pip install pytest` e depois `pytest`.

## Estrutura do projeto

| Arquivo | Função |
|---|---|
| `modelos.py` | Classes do domínio (toda a lógica do programa) |
| `dados.py` | Tabela de ingredientes e cadastro das 36 receitas |
| `app.py` | Interface web em Streamlit (apenas exibição) |
| `test_modelos.py` | Testes automatizados das classes (pytest) |
| `diagrama_classes.mmd` | Código do diagrama de classes (Mermaid) |
| `requirements.txt` | Bibliotecas necessárias |

A separação entre `modelos.py` e `app.py` foi intencional: a lógica não depende da
interface, o que permite testá-la isoladamente e trocar a interface sem reescrever as classes.

## Diagrama de classes

```mermaid
classDiagram
    direction LR
    class Ingrediente {
        +nome
        +categoria
        +proteina_100g
        +kcal_100g
        +proteina(gramas)
        +kcal(gramas)
    }
    class ItemReceita {
        +ingrediente
        +gramas
        +proteina
        +kcal
    }
    class Receita {
        <<abstract>>
        +META_PROTEINA
        +nome
        +preparo
        +emoji
        +minutos
        -_itens
        +momentos()*
        +proteina()
        +kcal()
        +atinge_meta()
        +serve_para(momento)
    }
    class ReceitaCafe {
        META_PROTEINA = 15
        +momentos()
    }
    class ReceitaPrincipal {
        META_PROTEINA = 25
        +momentos()
    }
    class ReceitaLanche {
        META_PROTEINA = 8
        +momentos()
    }
    class LivroDeReceitas {
        -_receitas
        +adicionar(receita)
        +opcoes_para(momento)
        +do_tipo(tipo)
        +buscar(nome)
        +remover(nome)
    }
    class Cardapio {
        +dias
        +momentos
        -_refeicoes
        +gerar(livro, dias, momentos, semente)$
        +definir(dia, momento, receita)
        +proteina_do_dia(dia)
        +kcal_do_dia(dia)
    }
    class ListaDeCompras {
        +pessoas
        -_quantidades
        +itens()
        +por_categoria()
        +formatar(gramas)$
    }
    class TIPOS_DE_RECEITA {
        <<fábrica>>
        tipo -> subclasse
    }
    TIPOS_DE_RECEITA ..> Receita : cria
    Receita <|-- ReceitaCafe
    Receita <|-- ReceitaPrincipal
    Receita <|-- ReceitaLanche
    ItemReceita --> Ingrediente
    Receita *-- ItemReceita
    LivroDeReceitas o-- Receita
    Cardapio --> LivroDeReceitas : sorteia de
    Cardapio o-- Receita
    ListaDeCompras --> Cardapio : soma ingredientes de
```

## Decisões de orientação a objetos

- **Abstração:** `Receita` é uma classe abstrata (`ABC`). Ela define o que toda receita
  sabe fazer (calcular proteína e calorias, verificar a meta), mas não pode ser instanciada
  diretamente, pois toda receita precisa pertencer a um tipo.
- **Herança:** `ReceitaCafe`, `ReceitaPrincipal` e `ReceitaLanche` herdam de `Receita` e
  reaproveitam todos os cálculos.
- **Polimorfismo:** cada subclasse define em quais refeições pode ser servida (`momentos`)
  e sua própria meta de proteína (`META_PROTEINA`). O método `atinge_meta()` é o mesmo para
  todas, mas o resultado depende do tipo da receita.
- **Composição:** uma `Receita` é composta por objetos `ItemReceita`, que por sua vez
  referenciam um `Ingrediente`.
- **Encapsulamento:** os atributos internos (`_itens`, `_refeicoes`, `_quantidades`) são
  acessados apenas por métodos, que validam os dados. Por exemplo, `Cardapio.definir()`
  impede que um prato principal seja colocado no café da manhã.
- **Fábrica de objetos:** o dicionário `TIPOS_DE_RECEITA` associa o tipo escolhido na tela à
  subclasse correspondente. Na aba "Nova receita", o objeto é criado com `TIPOS_DE_RECEITA[tipo](...)`,
  sem cadeias de `if/else`; uma nova subclasse passa a funcionar apenas sendo registrada nele.
- **Métodos de classe e estáticos:** `Cardapio.gerar()` é um construtor alternativo que já
  devolve o cardápio sorteado; `ListaDeCompras.formatar()` não depende de nenhum objeto.

## Ferramentas utilizadas

Python 3, Streamlit (interface e publicação), Pandas (tabelas), Plotly (gráficos interativos),
pytest (testes), Git/GitHub (versionamento) e Mermaid (diagrama de classes).

## Limitações e próximos passos

- Os valores nutricionais são aproximados (por 100 g do alimento cru) e servem apenas para
  comparação entre receitas;
- As receitas cadastradas e as exclusões feitas pelo aplicativo valem apenas enquanto a página
  estiver aberta; uma evolução seria armazená-las em banco de dados (SQLite);
- O sorteio poderia priorizar receitas que ajudem a atingir a meta de proteína do dia.
