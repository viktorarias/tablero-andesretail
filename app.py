"""AndesRetail · Tablero comercial de segmentación de clientes."""
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

from tema import COLORES, aplicar_estilo, encabezado, estilizar, pill

CARPETA = Path(__file__).parent
st.set_page_config(page_title='AndesRetail · Tablero comercial', page_icon='🛍️', layout='wide')
aplicar_estilo()


@st.cache_resource
def cargar_modelo():
    return joblib.load(CARPETA / 'modelo_segmentacion.pkl')


@st.cache_data
def cargar_clientes():
    return pd.read_csv(CARPETA / 'clientes_segmentados.csv')


modelo = cargar_modelo()
base = cargar_clientes()
PERFILES = modelo['perfiles']
ORDEN = ['Clientes VIP', 'Clientes activos en desarrollo', 'Clientes en riesgo']
POR_SEGMENTO = {p['Segmento']: p for p in PERFILES.values()}


def miles(x, dec=0):
    """Formato colombiano: punto de miles y coma decimal."""
    return f'{x:,.{dec}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


encabezado('AndesRetail · Inteligencia comercial',
           'Conoce a tus clientes.',
           '1.196 clientes de Colombia, México, Chile, Perú y Argentina agrupados en tres segmentos con K-means, '
           'cada uno con una estrategia comercial propia. Usa los filtros de la izquierda para explorar la cartera.')

# ------------------------------------------------------- Filtros globales
with st.sidebar:
    st.header('Filtros')
    st.caption('Se aplican a todo el tablero.')
    segmentos = st.multiselect('Segmento', ORDEN, default=ORDEN)
    paises = st.multiselect('País', sorted(base['Pais'].unique()), default=sorted(base['Pais'].unique()))
    categorias = st.multiselect('Categoría favorita', sorted(base['Categoria_Favorita'].unique()),
                                default=sorted(base['Categoria_Favorita'].unique()))
    canales = st.multiselect('Canal principal', sorted(base['Canal_Principal'].unique()),
                             default=sorted(base['Canal_Principal'].unique()))
    g_min, g_max = float(base['Gasto_Total_USD'].min()), float(base['Gasto_Total_USD'].max())
    gasto = st.slider('Gasto total (USD)', g_min, g_max, (g_min, g_max), step=10.0)
    r_min, r_max = int(base['Recencia_Dias'].min()), int(base['Recencia_Dias'].max())
    recencia = st.slider('Días desde la última compra', r_min, r_max, (r_min, r_max))

filtro = (base['Segmento'].isin(segmentos) & base['Pais'].isin(paises)
          & base['Categoria_Favorita'].isin(categorias) & base['Canal_Principal'].isin(canales)
          & base['Gasto_Total_USD'].between(*gasto) & base['Recencia_Dias'].between(*recencia))
datos = base[filtro]

with st.sidebar:
    st.divider()
    st.caption(f'**{miles(len(datos))}** de {miles(len(base))} clientes seleccionados')
    st.download_button('Descargar selección (CSV)', datos.to_csv(index=False).encode('utf-8-sig'),
                       file_name='clientes_filtrados.csv', mime='text/csv', width='stretch')

if datos.empty:
    st.warning('Ningún cliente cumple los filtros. Amplía la selección en el panel de la izquierda.')
    st.stop()

tab_resumen, tab_perfiles = st.tabs(['Resumen ejecutivo', 'Perfiles y ofertas'])

# --------------------------------------------------------- Pestaña 1
with tab_resumen:
    st.write('')
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric('Clientes seleccionados', miles(len(datos)), f'{miles(len(datos) / len(base) * 100, 1)} % de la cartera',
              delta_color='off')
    k2.metric('Gasto promedio (USD)', f"${miles(datos['Gasto_Total_USD'].mean(), 0)}",
              f"{miles(datos['Gasto_Total_USD'].mean() - base['Gasto_Total_USD'].mean(), 0)} vs. total")
    k3.metric('Recencia media (días)', f"{miles(datos['Recencia_Dias'].mean(), 0)} días",
              f"{miles(datos['Recencia_Dias'].mean() - base['Recencia_Dias'].mean(), 0)} vs. total",
              delta_color='inverse')
    k4.metric('Satisfacción promedio', f"{miles(datos['Puntaje_Satisfaccion'].mean(), 2)} / 5",
              f"{miles(datos['Puntaje_Satisfaccion'].mean() - base['Puntaje_Satisfaccion'].mean(), 2)} vs. total")
    k5.metric('Ingresos acumulados (USD)', f"${miles(datos['Gasto_Total_USD'].sum() / 1000, 0)} mil",
              f"{miles(datos['Gasto_Total_USD'].sum() / base['Gasto_Total_USD'].sum() * 100, 1)} % del total",
              delta_color='off')

    st.subheader('Segmentos y estrategia comercial')
    st.caption('Cuántos clientes hay en cada segmento, cuánto aportan y qué hacer con ellos.')
    tabla = (datos.groupby('Segmento')
             .agg(Clientes=('CustomerID', 'count'), Gasto=('Gasto_Total_USD', 'mean'), Ingresos=('Gasto_Total_USD', 'sum'),
                  Frecuencia=('Frecuencia_Compras', 'mean'), Recencia=('Recencia_Dias', 'mean'),
                  Satisfaccion=('Puntaje_Satisfaccion', 'mean'))
             .reindex([s for s in ORDEN if s in datos['Segmento'].unique()]))
    tabla.insert(1, '% Clientes', tabla['Clientes'] / tabla['Clientes'].sum() * 100)
    tabla.insert(2, '% Ingresos', tabla['Ingresos'] / tabla['Ingresos'].sum() * 100)
    tabla['Perfil'] = [POR_SEGMENTO[s]['Descripcion'] for s in tabla.index]
    tabla['Oferta comercial'] = [POR_SEGMENTO[s]['Oferta'] for s in tabla.index]
    st.dataframe(
        tabla.drop(columns='Ingresos'), width='stretch',
        column_config={
            '% Clientes': st.column_config.ProgressColumn(format='%.1f %%', min_value=0, max_value=100),
            '% Ingresos': st.column_config.ProgressColumn(format='%.1f %%', min_value=0, max_value=100),
            'Gasto': st.column_config.NumberColumn('Gasto prom. (USD)', format='$%.0f'),
            'Frecuencia': st.column_config.NumberColumn('Compras', format='%.1f'),
            'Recencia': st.column_config.NumberColumn('Última compra (días)', format='%.0f'),
            'Satisfaccion': st.column_config.NumberColumn('Satisfacción', format='%.2f'),
            'Perfil': st.column_config.TextColumn(width='large'),
            'Oferta comercial': st.column_config.TextColumn(width='large'),
        })

    st.subheader('Composición de la cartera')
    st.caption('Cómo se reparten los segmentos y quién genera los ingresos.')
    dimension = st.radio('Ver por', ['Pais', 'Categoria_Favorita', 'Canal_Principal'], horizontal=True,
                         format_func={'Pais': 'País', 'Categoria_Favorita': 'Categoría',
                                      'Canal_Principal': 'Canal'}.get, label_visibility='collapsed')
    izq, der = st.columns([3, 2], gap='large')
    composicion = datos.groupby([dimension, 'Segmento']).size().reset_index(name='Clientes')
    fig_comp = px.bar(composicion, x=dimension, y='Clientes', color='Segmento', color_discrete_map=COLORES,
                      category_orders={'Segmento': ORDEN}, title='Clientes por segmento', labels={dimension: ''})
    fig_comp.update_traces(marker_line_width=0)
    fig_comp.update_layout(bargap=0.35)
    izq.plotly_chart(estilizar(fig_comp, 420), width='stretch')
    ingresos = datos.groupby('Segmento')['Gasto_Total_USD'].sum().reset_index()
    fig_ing = px.pie(ingresos, names='Segmento', values='Gasto_Total_USD', color='Segmento', hole=0.68,
                     color_discrete_map=COLORES, category_orders={'Segmento': ORDEN}, title='Participación en los ingresos')
    fig_ing.update_traces(textinfo='percent', marker=dict(line=dict(color='#000000', width=3)))
    der.plotly_chart(estilizar(fig_ing, 420), width='stretch')

# --------------------------------------------------------- Pestaña 2
with tab_perfiles:
    st.write('')
    st.caption('Una ficha por segmento con su comportamiento promedio dentro de la selección actual.')
    for seg in [s for s in ORDEN if s in datos['Segmento'].unique()]:
        sub = datos[datos['Segmento'] == seg]
        with st.container(border=True):
            st.markdown(f"{pill(seg)} &nbsp; <span style='color:#8E8E93'>{miles(len(sub))} clientes</span>",
                        unsafe_allow_html=True)
            m = st.columns(5)
            m[0].metric('Última compra', f"{miles(sub['Recencia_Dias'].mean(), 0)} días")
            m[1].metric('Gasto promedio', f"${miles(sub['Gasto_Total_USD'].mean(), 0)}")
            m[2].metric('Compras', miles(sub['Frecuencia_Compras'].mean(), 1))
            m[3].metric('Artículos por orden', miles(sub['Articulos_Por_Orden'].mean(), 1))
            m[4].metric('Satisfacción', f"{miles(sub['Puntaje_Satisfaccion'].mean(), 2)} / 5")
            a, b = st.columns(2, gap='large')
            a.markdown(f"**Perfil**  \n{POR_SEGMENTO[seg]['Descripcion']}")
            b.markdown(f"**Oferta comercial**  \n{POR_SEGMENTO[seg]['Oferta']}")
