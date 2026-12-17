"""
app.py
======

Interface web do Planejador de Cardápio Vegetariano (Streamlit).

Este arquivo só cuida da TELA: lê as escolhas do usuário, pede às classes de
`modelos.py` que montem o cardápio e a lista de compras e mostra os resultados.

Para rodar localmente:  streamlit run app.py
"""

from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

from dados import INGREDIENTES, criar_receitas
from modelos import (MOMENTOS, TIPOS_DE_RECEITA, Cardapio, ItemReceita, ListaDeCompras,
                     LivroDeReceitas)

DIAS_DA_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
ICONE_MOMENTO = {"Café da manhã": "☀️", "Almoço": "🍽️", "Lanche": "🍎", "Jantar": "🌙"}
CORES = ["#F4A261", "#2A9D8F", "#E9C46A", "#264653"]

st.set_page_config(page_title="Cardápio Vegetariano", page_icon="🥗", layout="wide")

# ---------------------------------------------------------------- Estilo visual
st.markdown("""
<style>
.hero {background: linear-gradient(135deg, #2A9D8F 0%, #264653 100%); color: white;
       padding: 26px 32px; border-radius: 18px; margin-bottom: 8px;}
.hero h1 {color: white; margin: 0; font-size: 2.1rem; padding: 0;}
.hero p {margin: 6px 0 0; opacity: .92; font-size: 1.05rem;}
.dia {font-weight: 700; font-size: 1.05rem; color: #264653; margin: 6px 0 8px;}
.card {background: #fff; border: 1px solid #E1ECE8; border-radius: 14px;
       padding: 11px 13px; margin-bottom: 9px; box-shadow: 0 1px 3px rgba(0,0,0,.05);}
.card .momento {font-size: .7rem; text-transform: uppercase; letter-spacing: .06em; color: #6B7F7A;}
.card .nome {font-weight: 600; font-size: .95rem; margin: 3px 0 7px; color: #1F2D2A; line-height: 1.25;}
.badge {display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: .74rem;
        font-weight: 600; margin: 0 4px 3px 0;}
.ok {background: #E3F4F1; color: #1E7A6E;}
.baixo {background: #FDEBD9; color: #B4581F;}
.neutro {background: #F1F3F2; color: #55625F;}
.receita-titulo {font-size: 1.05rem; font-weight: 700; color: #1F2D2A; margin-bottom: 4px;}
</style>
""", unsafe_allow_html=True)


def badges(receita, mostrar_tipo=False) -> str:
    """Selos coloridos com proteína, tempo (e tipo) de uma receita."""
    classe = "ok" if receita.atinge_meta() else "baixo"
    html = f'<span class="badge {classe}">💪 {receita.proteina():.0f} g proteína</span>'
    html += f'<span class="badge neutro">⏱️ {receita.minutos} min</span>'
    if mostrar_tipo:
        html += f'<span class="badge neutro">{escape(receita.TIPO)}</span>'
    return html


# ---------------------------------------------------------------- Estado da sessão
# A "semente" controla o sorteio: o cardápio só muda quando o usuário pede.
st.session_state.setdefault("semente", 0)
# Receitas cadastradas pelo usuário na aba "Nova receita" e nomes das receitas
# excluídas (ficam guardados enquanto a página estiver aberta).
st.session_state.setdefault("receitas_extras", [])
st.session_state.setdefault("removidas", [])

# Monta o livro: receitas do app, menos as excluídas, mais as cadastradas.
livro = LivroDeReceitas(criar_receitas())
for nome_removido in st.session_state.removidas:
    try:
        livro.remover(nome_removido)
    except ValueError:
        pass
for receita_extra in st.session_state.receitas_extras:
    try:
        livro.adicionar(receita_extra)
    except ValueError:
        pass

if "aviso_geral" in st.session_state:
    st.toast(st.session_state.pop("aviso_geral"))

# ---------------------------------------------------------------- Barra lateral
with st.sidebar:
    st.header("⚙️ Monte sua semana")
    dias = st.multiselect("Dias", DIAS_DA_SEMANA, default=DIAS_DA_SEMANA[:5])
    momentos = st.multiselect("Refeições", MOMENTOS, default=list(MOMENTOS))
    pessoas = st.number_input("Pessoas", min_value=1, max_value=10, value=1)
    meta_diaria = st.slider("Meta de proteína por dia (g)", 30, 150, 70, step=5)
    if st.button("🎲 Sortear outro cardápio", width="stretch", type="primary"):
        st.session_state.semente += 1
    st.caption(f"📚 {len(livro)} receitas no livro")

# ---------------------------------------------------------------- Cabeçalho
st.markdown("""
<div class="hero">
  <h1>🥗 Cardápio Vegetariano</h1>
  <p>Monte a semana sem carne, confira se a proteína fecha e saia com a lista de compras pronta.</p>
</div>
""", unsafe_allow_html=True)

if not dias or not momentos:
    st.info("👈 Escolha pelo menos um dia e uma refeição na barra lateral.")
    st.stop()

dias = [d for d in DIAS_DA_SEMANA if d in dias]  # ordem da semana

# Toda a lógica está nas classes: a tela só pede o resultado.
cardapio = Cardapio.gerar(livro, dias, momentos, semente=st.session_state.semente)
lista = ListaDeCompras(cardapio, pessoas=pessoas)

proteina_por_dia = {d: cardapio.proteina_do_dia(d) for d in dias}
dias_na_meta = sum(p >= meta_diaria for p in proteina_por_dia.values())

c1, c2, c3, c4 = st.columns(4)
c1.metric("💪 Proteína média/dia", f"{sum(proteina_por_dia.values()) / len(dias):.0f} g", border=True)
c2.metric("🔥 Calorias médias/dia",
          f"{sum(cardapio.kcal_do_dia(d) for d in dias) / len(dias):.0f} kcal", border=True)
c3.metric("🎯 Dias na meta", f"{dias_na_meta} de {len(dias)}", border=True)
c4.metric("🛒 Itens para comprar", len(lista), border=True)

aba_cardapio, aba_proteina, aba_compras, aba_receitas, aba_nova = st.tabs(
    ["📅 Cardápio", "💪 Proteína", "🛒 Lista de compras", "📖 Receitas", "➕ Nova receita"]
)

# ---------------------------------------------------------------- Aba 1: cardápio em cards
with aba_cardapio:
    por_linha = 4
    for inicio in range(0, len(dias), por_linha):
        colunas = st.columns(por_linha)
        for coluna, dia in zip(colunas, dias[inicio:inicio + por_linha]):
            with coluna:
                total = proteina_por_dia[dia]
                selo = "ok" if total >= meta_diaria else "baixo"
                html = (f'<div class="dia">{dia} <span class="badge {selo}">'
                        f'{total:.0f} g</span></div>')
                for momento in cardapio.momentos:
                    receita = cardapio.receita_em(dia, momento)
                    if receita is None:
                        continue
                    html += (f'<div class="card"><div class="momento">{ICONE_MOMENTO[momento]} '
                             f'{momento}</div><div class="nome">{escape(receita.emoji)} '
                             f'{escape(receita.nome)}</div>{badges(receita)}</div>')
                st.markdown(html, unsafe_allow_html=True)
    st.caption("Selo verde: a receita atinge a meta de proteína do seu tipo "
               "(café 15 g · prato principal 25 g · lanche 8 g). Laranja: abaixo da meta.")

# ---------------------------------------------------------------- Aba 2: proteína
with aba_proteina:
    linhas = [{"Dia": d, "Refeição": m, "Receita": r.nome, "Proteína (g)": round(r.proteina(), 1)}
              for d, m, r in cardapio.refeicoes()]
    grafico = px.bar(
        pd.DataFrame(linhas), x="Dia", y="Proteína (g)", color="Refeição",
        hover_data=["Receita"], category_orders={"Dia": dias, "Refeição": list(MOMENTOS)},
        color_discrete_sequence=CORES,
    )
    grafico.add_hline(y=meta_diaria, line_dash="dash", line_color="#E76F51",
                      annotation_text=f"Meta: {meta_diaria} g", annotation_position="top left")
    grafico.update_layout(legend_title_text="", margin=dict(t=30, b=0),
                          plot_bgcolor="rgba(0,0,0,0)", bargap=0.35)
    grafico.update_yaxes(gridcolor="#E9EFED")
    st.plotly_chart(grafico, width="stretch")

    st.subheader("Proteína por refeição do cardápio")
    ranking = sorted({id(r): r for *_, r in cardapio.refeicoes()}.values(),
                     key=lambda r: r.proteina(), reverse=True)
    st.dataframe(
        pd.DataFrame([{"": r.emoji, "Receita": r.nome, "Tipo": r.TIPO,
                       "Proteína (g)": round(r.proteina(), 1), "Meta (g)": r.META_PROTEINA,
                       "kcal": round(r.kcal())} for r in ranking]),
        hide_index=True, width="stretch",
        column_config={"Proteína (g)": st.column_config.ProgressColumn(
            "Proteína (g)", min_value=0, max_value=50, format="%.0f g")},
    )

# ---------------------------------------------------------------- Aba 3: compras
with aba_compras:
    chaves = [f"compra_{ing.nome}" for ing, _ in lista.itens()]
    marcados = sum(bool(st.session_state.get(k)) for k in chaves)
    st.progress(marcados / len(chaves) if chaves else 0,
                text=f"🛒 {marcados} de {len(chaves)} itens no carrinho · "
                     f"{pessoas} pessoa(s), {len(dias)} dia(s)")
    colunas = st.columns(3)
    for i, (categoria, itens) in enumerate(lista.por_categoria().items()):
        with colunas[i % 3]:
            with st.container(border=True):
                st.markdown(f"**{categoria}**")
                for ingrediente, gramas in itens:
                    st.checkbox(f"{ingrediente.nome} — {ListaDeCompras.formatar(gramas)}",
                                key=f"compra_{ingrediente.nome}")

    csv = pd.DataFrame(
        [{"Seção": ing.categoria, "Ingrediente": ing.nome, "Quantidade (g)": round(g)}
         for ing, g in lista.itens()]
    ).to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ Baixar lista (CSV)", csv, "lista_de_compras.csv", "text/csv")

# ---------------------------------------------------------------- Aba 4: livro de receitas
with aba_receitas:
    tipo_escolhido = st.segmented_control("Tipo", list(TIPOS_DE_RECEITA),
                                          default="Prato principal", label_visibility="collapsed")
    if st.session_state.removidas:
        if st.button(f"↩️ Restaurar receitas excluídas ({len(st.session_state.removidas)})"):
            st.session_state.removidas = []
            st.session_state.aviso_geral = "Receitas restauradas!"
            st.rerun()

    no_cardapio = {r.nome for r in cardapio.receitas_usadas()}
    nomes_extras = {r.nome for r in st.session_state.receitas_extras}
    receitas = livro.do_tipo(tipo_escolhido) if tipo_escolhido else livro.receitas
    colunas = st.columns(3)
    for i, receita in enumerate(receitas):
        with colunas[i % 3]:
            with st.container(border=True):
                extra = (' <span class="badge ok">📅 no cardápio</span>'
                         if receita.nome in no_cardapio else "")
                if receita.nome in nomes_extras:
                    extra += ' <span class="badge neutro">✍️ sua</span>'
                st.markdown(f'<div class="receita-titulo">{escape(receita.emoji)} '
                            f'{escape(receita.nome)}</div>{badges(receita)}{extra}',
                            unsafe_allow_html=True)
                with st.expander("Ver receita"):
                    st.markdown("\n".join(f"- {item.ingrediente.nome}: {item.gramas:.0f} g"
                                          for item in receita.itens))
                    st.write(receita.preparo)
                    st.caption(f"{receita.kcal():.0f} kcal por porção")
                if st.button("🗑️ Excluir", key=f"excluir_{receita.nome}"):
                    try:
                        livro.remover(receita.nome)  # a classe valida a exclusão
                    except ValueError as erro:
                        st.error(str(erro))
                    else:
                        if receita.nome in nomes_extras:  # receita cadastrada pelo usuário
                            st.session_state.receitas_extras = [
                                r for r in st.session_state.receitas_extras if r.nome != receita.nome]
                        else:                             # receita que vem com o app
                            st.session_state.removidas.append(receita.nome)
                        st.session_state.aviso_geral = f"🗑️ {receita.nome} excluída."
                        st.rerun()

# ---------------------------------------------------------------- Aba 5: cadastrar receita
with aba_nova:
    st.write("Cadastre uma receita sua. Ela entra no livro e pode aparecer no próximo sorteio.")
    with st.form("nova_receita"):
        c1, c2, c3, c4 = st.columns([4, 2, 1, 1])
        nome = c1.text_input("Nome da receita", placeholder="Ex.: Salada de lentilha")
        tipo = c2.selectbox("Tipo", list(TIPOS_DE_RECEITA))
        emoji = c3.text_input("Emoji", value="🍽️", max_chars=4)
        minutos = c4.number_input("Minutos", min_value=1, max_value=240, value=20)
        ingredientes = st.data_editor(
            pd.DataFrame({"Ingrediente": pd.Series([None] * 3, dtype="object"),
                          "Gramas por porção": pd.Series([None] * 3, dtype="float")}),
            num_rows="dynamic", hide_index=True, width="stretch",
            column_config={
                "Ingrediente": st.column_config.SelectboxColumn(options=sorted(INGREDIENTES)),
                "Gramas por porção": st.column_config.NumberColumn(min_value=1, max_value=2000, step=5),
            },
        )
        preparo = st.text_area("Modo de preparo", placeholder="Descreva em poucas linhas.")
        enviado = st.form_submit_button("💾 Salvar receita", type="primary")

    if enviado:
        try:
            linhas = ingredientes.dropna()
            itens = [ItemReceita(INGREDIENTES[nome_ing], float(gramas))
                     for nome_ing, gramas in zip(linhas["Ingrediente"], linhas["Gramas por porção"])]
            # Polimorfismo: a fábrica escolhe a subclasse certa a partir do tipo.
            classe = TIPOS_DE_RECEITA[tipo]
            receita = classe(nome, itens, preparo or "Sem modo de preparo.", emoji or "🍽️", int(minutos))
            livro.adicionar(receita)  # valida nome repetido
        except ValueError as erro:
            st.error(f"Não foi possível salvar: {erro}")
        else:
            st.session_state.receitas_extras.append(receita)
            st.session_state.aviso = (f"{receita.emoji} **{receita.nome}** salva! "
                                      f"{receita.proteina():.0f} g de proteína por porção.")
            st.rerun()

    if "aviso" in st.session_state:
        st.success(st.session_state.pop("aviso"))

    if st.session_state.receitas_extras:
        st.subheader("Suas receitas")
        for i, receita in enumerate(st.session_state.receitas_extras):
            c1, c2 = st.columns([6, 1])
            c1.markdown(f"{escape(receita.emoji)} **{escape(receita.nome)}** · {receita.TIPO} "
                        f"{badges(receita)}", unsafe_allow_html=True)
            if c2.button("Remover", key=f"remover_{i}"):
                st.session_state.receitas_extras.pop(i)
                st.rerun()
    st.caption("As receitas cadastradas e as exclusões ficam salvas enquanto esta página "
               "estiver aberta. Para excluir qualquer receita, use a aba 📖 Receitas.")

st.caption("Valores nutricionais aproximados, apenas para comparação entre receitas.")
