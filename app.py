"""AndesRetail · Tablero comercial de segmentación de clientes."""
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

CARPETA = Path(__file__).parent
st.set_page_config(page_title='AndesRetail · Tablero comercial', page_icon='🛍️', layout='wide')


@st.cache_resource
def cargar_modelo():
    return joblib.load(CARPETA / 'modelo_segmentacion.pkl')


@st.cache_data
def cargar_clientes():
    return pd.read_csv(CARPETA / 'clientes_segmentados.csv')


modelo = cargar_modelo()
base = cargar_clientes()
PERFILES, COLORES = modelo['perfiles'], modelo['colores']
ORDEN = ['Clientes VIP', 'Clientes activos en desarrollo', 'Clientes en riesgo']
POR_SEGMENTO = {p['Segmento']: p for p in PERFILES.values()}

# ------------------------------------------------------------------ Encabezado
st.markdown(
    """<div style="background:linear-gradient(90deg,#0f2b3d,#16695f);padding:1.4rem 1.8rem;border-radius:12px;color:white">
    <h1 style="color:white;margin:0">🛍️ AndesRetail — Inteligencia comercial y segmentación de clientes</h1>
    <p style="margin:.6rem 0 0 0">Tablero de analítica descriptiva sobre 1.196 clientes de Colombia, México, Chile, Perú y Argentina,
    segmentados con K-means (k = 3) para diseñar estrategias de retención y fidelización.</p></div>""",
    unsafe_allow_html=True)
st.write('')

# ------------------------------------------------------- Filtros globales
with st.sidebar:
    st.header('🎛️ Filtros globales')
    st.caption('Los filtros se aplican a todo el tablero.')
    segmentos = st.multiselect('Segmento / clúster', ORDEN, default=ORDEN)
    paises = st.multiselect('País', sorted(base['Pais'].unique()), default=sorted(base['Pais'].unique()))
    categorias = st.multiselect('Categoría favorita', sorted(base['Categoria_Favorita'].unique()),
                                default=sorted(base['Categoria_Favorita'].unique()))
    canales = st.multiselect('Canal principal', sorted(base['Canal_Principal'].unique()),
                             default=sorted(base['Canal_Principal'].unique()))
    g_min, g_max = float(base['Gasto_Total_USD'].min()), float(base['Gasto_Total_USD'].max())
    gasto = st.slider('Gasto total (USD)', g_min, g_max, (g_min, g_max), step=10.0)
    r_min, r_max = int(base['Recencia_Dias'].min()), int(base['Recencia_Dias'].max())
    recencia = st.slider('Recencia (días)', r_min, r_max, (r_min, r_max))

filtro = (base['Segmento'].isin(segmentos) & base['Pais'].isin(paises)
          & base['Categoria_Favorita'].isin(categorias) & base['Canal_Principal'].isin(canales)
          & base['Gasto_Total_USD'].between(*gasto) & base['Recencia_Dias'].between(*recencia))
datos = base[filtro]

with st.sidebar:
    st.divider()
    st.download_button('⬇️ Descargar base filtrada (CSV)', datos.to_csv(index=False).encode('utf-8-sig'),
                       file_name='clientes_filtrados.csv', mime='text/csv', width='stretch')
    st.caption(f'{len(datos):,} de {len(base):,} clientes'.replace(',', '.'))

if datos.empty:
    st.warning('Ningún cliente cumple los filtros seleccionados. Amplíe los filtros del panel lateral.')
    st.stop()


def miles(x, dec=0):
    """Formato colombiano: punto de miles y coma decimal."""
    return f'{x:,.{dec}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


tab_resumen, tab_perfiles = st.tabs(['📊 1. Resumen ejecutivo y KPIs', '🧩 2. Perfiles y ofertas comerciales'])

# --------------------------------------------------------- Pestaña 1
with tab_resumen:
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric('Clientes seleccionados', miles(len(datos)), f'{miles(len(datos) / len(base) * 100, 1)} % de la cartera',
              delta_color='off', border=True)
    k2.metric('Gasto promedio (USD)', f"${miles(datos['Gasto_Total_USD'].mean(), 2)}",
              f"{miles(datos['Gasto_Total_USD'].mean() - base['Gasto_Total_USD'].mean(), 2)} vs. total", border=True)
    k3.metric('Recencia media (días)', f"{miles(datos['Recencia_Dias'].mean(), 1)} días",
              f"{miles(datos['Recencia_Dias'].mean() - base['Recencia_Dias'].mean(), 1)} d vs. total",
              delta_color='inverse', border=True)
    k4.metric('Satisfacción promedio', f"{miles(datos['Puntaje_Satisfaccion'].mean(), 2)} / 5",
              f"{miles(datos['Puntaje_Satisfaccion'].mean() - base['Puntaje_Satisfaccion'].mean(), 2)} vs. total", border=True)
    k5.metric('Ingresos acumulados (USD)', f"${miles(datos['Gasto_Total_USD'].sum())}",
              f"{miles(datos['Gasto_Total_USD'].sum() / base['Gasto_Total_USD'].sum() * 100, 1)} % del total",
              delta_color='off', border=True)

    st.subheader('📋 Tabla comparativa por segmento y estrategia comercial')
    tabla = (datos.groupby('Segmento')
             .agg(Clientes=('CustomerID', 'count'), Gasto=('Gasto_Total_USD', 'mean'), Ingresos=('Gasto_Total_USD', 'sum'),
                  Frecuencia=('Frecuencia_Compras', 'mean'), Recencia=('Recencia_Dias', 'mean'),
                  Satisfaccion=('Puntaje_Satisfaccion', 'mean'))
             .reindex([s for s in ORDEN if s in datos['Segmento'].unique()]))
    tabla.insert(1, '% Clientes', tabla['Clientes'] / tabla['Clientes'].sum() * 100)
    tabla.insert(2, '% Ingresos', tabla['Ingresos'] / tabla['Ingresos'].sum() * 100)
    tabla['Descripción del perfil'] = [POR_SEGMENTO[s]['Descripcion'] for s in tabla.index]
    tabla['Oferta comercial'] = [POR_SEGMENTO[s]['Oferta'] for s in tabla.index]
    st.dataframe(
        tabla.drop(columns='Ingresos'), width='stretch',
        column_config={
            '% Clientes': st.column_config.NumberColumn(format='%.1f %%'),
            '% Ingresos': st.column_config.NumberColumn(format='%.1f %%'),
            'Gasto': st.column_config.NumberColumn('Gasto prom. (USD)', format='$%.2f'),
            'Frecuencia': st.column_config.NumberColumn('Frecuencia (compras)', format='%.1f'),
            'Recencia': st.column_config.NumberColumn('Recencia (días)', format='%.1f'),
            'Satisfaccion': st.column_config.NumberColumn('Satisfacción', format='%.2f'),
            'Descripción del perfil': st.column_config.TextColumn(width='large'),
            'Oferta comercial': st.column_config.TextColumn(width='large'),
        })

    st.subheader('🌎 Composición de la cartera y participación en el valor')
    dimension = st.radio('Ver composición por', ['Pais', 'Categoria_Favorita', 'Canal_Principal'], horizontal=True,
                         format_func={'Pais': 'País', 'Categoria_Favorita': 'Categoría favorita',
                                      'Canal_Principal': 'Canal principal'}.get)
    izq, der = st.columns([3, 2])
    composicion = datos.groupby([dimension, 'Segmento']).size().reset_index(name='Clientes')
    fig_comp = px.bar(composicion, x=dimension, y='Clientes', color='Segmento', color_discrete_map=COLORES,
                      category_orders={'Segmento': ORDEN}, text_auto=True,
                      title='Clientes por segmento', labels={dimension: ''})
    izq.plotly_chart(fig_comp, width='stretch')
    ingresos = datos.groupby('Segmento')['Gasto_Total_USD'].sum().reset_index()
    fig_ing = px.pie(ingresos, names='Segmento', values='Gasto_Total_USD', color='Segmento', hole=0.45,
                     color_discrete_map=COLORES, category_orders={'Segmento': ORDEN},
                     title='Participación en los ingresos')
    der.plotly_chart(fig_ing, width='stretch')

# --------------------------------------------------------- Pestaña 2
with tab_perfiles:
    st.write('Ficha de cada segmento con su comportamiento promedio dentro de la selección actual, '
             'la descripción del perfil y la estrategia comercial propuesta.')
    for seg in [s for s in ORDEN if s in datos['Segmento'].unique()]:
        sub = datos[datos['Segmento'] == seg]
        with st.container(border=True):
            st.markdown(f"### <span style='color:{COLORES[seg]}'>●</span> {seg} · {miles(len(sub))} clientes",
                        unsafe_allow_html=True)
            m = st.columns(5)
            m[0].metric('Recencia', f"{miles(sub['Recencia_Dias'].mean(), 0)} días")
            m[1].metric('Gasto promedio', f"${miles(sub['Gasto_Total_USD'].mean(), 0)}")
            m[2].metric('Frecuencia', f"{miles(sub['Frecuencia_Compras'].mean(), 1)} compras")
            m[3].metric('Artículos por orden', miles(sub['Articulos_Por_Orden'].mean(), 1))
            m[4].metric('Satisfacción', f"{miles(sub['Puntaje_Satisfaccion'].mean(), 2)} / 5")
            a, b = st.columns(2)
            a.info(f"**Perfil**\n\n{POR_SEGMENTO[seg]['Descripcion']}")
            b.success(f"**Oferta comercial**\n\n{POR_SEGMENTO[seg]['Oferta']}")
