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
    st.caption('Los filtros se aplican a todo el tablero. Un filtro vacío incluye todas las opciones.')
    segmentos = st.multiselect('Segmento / clúster', ORDEN, placeholder='Todos los segmentos')
    paises = st.multiselect('País', sorted(base['Pais'].unique()), placeholder='Todos los países')
    categorias = st.multiselect('Categoría favorita', sorted(base['Categoria_Favorita'].unique()),
                                placeholder='Todas las categorías')
    canales = st.multiselect('Canal principal', sorted(base['Canal_Principal'].unique()),
                             placeholder='Todos los canales')
    g_min, g_max = float(base['Gasto_Total_USD'].min()), float(base['Gasto_Total_USD'].max())
    gasto = st.slider('Gasto total (USD)', g_min, g_max, (g_min, g_max), step=10.0)
    r_min, r_max = int(base['Recencia_Dias'].min()), int(base['Recencia_Dias'].max())
    recencia = st.slider('Recencia (días)', r_min, r_max, (r_min, r_max))


def incluye(columna, seleccion):
    """Un filtro vacío no restringe: incluye todas las opciones."""
    return base[columna].isin(seleccion) if seleccion else pd.Series(True, index=base.index)


filtro = (incluye('Segmento', segmentos) & incluye('Pais', paises)
          & incluye('Categoria_Favorita', categorias) & incluye('Canal_Principal', canales)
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


tab_resumen, tab_perfiles, tab_comparar, tab_clientes = st.tabs(
    ['📊 1. Resumen ejecutivo y KPIs', '🧩 2. Perfiles y ofertas comerciales',
     '🔎 3. Comparar y responder preguntas', '👥 4. Clientes'])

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

# --------------------------------------------------------- Pestaña 3
DIMENSIONES = {'País': 'Pais', 'Categoría favorita': 'Categoria_Favorita', 'Canal principal': 'Canal_Principal',
               'Segmento': 'Segmento'}
# indicador: (decimales, prefijo, sufijo, ¿más alto es mejor?)
INDICADORES = {
    'Satisfacción promedio': (2, '', ' / 5', True),
    'Gasto promedio (USD)': (0, '$', '', True),
    'Recencia media (días)': (0, '', ' días', False),
    'Frecuencia de compras': (1, '', ' compras', True),
    'Artículos por orden': (1, '', '', True),
    'Descuento promedio (%)': (1, '', ' %', None),
    'Antigüedad (meses)': (1, '', ' meses', None),
    'Clientes': (0, '', '', None),
    'Ingresos (USD)': (0, '$', '', True),
    '% de los ingresos': (1, '', ' %', True),
    '% Clientes VIP': (1, '', ' %', True),
    '% Clientes en riesgo': (1, '', ' %', False),
    '% con satisfacción de 4 o más': (1, '', ' %', True),
}


def indicadores(df, por):
    """Tabla con todos los indicadores para cada grupo de la dimensión `por` (una o varias columnas)."""
    g = df.groupby(por, observed=True)
    t = pd.DataFrame({
        'Clientes': g.size(),
        'Satisfacción promedio': g['Puntaje_Satisfaccion'].mean(),
        'Gasto promedio (USD)': g['Gasto_Total_USD'].mean(),
        'Recencia media (días)': g['Recencia_Dias'].mean(),
        'Frecuencia de compras': g['Frecuencia_Compras'].mean(),
        'Artículos por orden': g['Articulos_Por_Orden'].mean(),
        'Descuento promedio (%)': g['Descuento_Promedio_Pct'].mean(),
        'Antigüedad (meses)': g['Antiguedad_Meses'].mean(),
        'Ingresos (USD)': g['Gasto_Total_USD'].sum(),
        '% Clientes VIP': g['Segmento'].apply(lambda x: (x == 'Clientes VIP').mean() * 100),
        '% Clientes en riesgo': g['Segmento'].apply(lambda x: (x == 'Clientes en riesgo').mean() * 100),
        '% con satisfacción de 4 o más': g['Puntaje_Satisfaccion'].apply(lambda x: (x >= 4).mean() * 100),
    })
    t.insert(9, '% de los ingresos', t['Ingresos (USD)'] / df['Gasto_Total_USD'].sum() * 100)
    return t


def fmt(valor, indicador):
    dec, pre, suf, _ = INDICADORES[indicador]
    return f'{pre}{miles(valor, dec)}{suf}'


with tab_comparar:
    st.write('Elija **qué comparar** y **qué indicador** ver. Todo respeta los filtros del panel lateral. '
             'Ejemplo: para saber qué tan satisfechos están los chilenos, compare por *País* con el indicador '
             '*Satisfacción promedio*.')
    c1, c2 = st.columns(2)
    nombre_dim = c1.selectbox('Comparar por', list(DIMENSIONES))
    indicador = c2.selectbox('Indicador', list(INDICADORES))
    dim = DIMENSIONES[nombre_dim]

    comp = indicadores(datos, dim)
    global_ = indicadores(datos.assign(_todo='Selección'), '_todo').iloc[0]
    serie = comp[indicador].sort_values(ascending=False)
    es_parte = indicador in ('Clientes', 'Ingresos (USD)', '% de los ingresos')  # no tienen "promedio" comparable

    # Respuesta en una frase
    frase = (f"**{serie.index[0]}** tiene el valor más alto de *{indicador.lower()}* ({fmt(serie.iloc[0], indicador)})"
             + (f" y **{serie.index[-1]}** el más bajo ({fmt(serie.iloc[-1], indicador)})." if len(serie) > 1 else '.'))
    if not es_parte:
        frase += f" El valor de toda la selección es {fmt(global_[indicador], indicador)}."
    mejor = INDICADORES[indicador][3]
    if mejor is not None and len(serie) > 1:
        frase += f" En este indicador, un valor más {'alto' if mejor else 'bajo'} es mejor."
    st.info(frase)

    graf = serie.reset_index()
    graf.columns = [nombre_dim, indicador]
    graf['Etiqueta'] = [fmt(v, indicador) for v in graf[indicador]]
    fig_cmp = px.bar(graf, x=nombre_dim, y=indicador, text='Etiqueta', title=f'{indicador} por {nombre_dim.lower()}',
                     color=nombre_dim if dim == 'Segmento' else None, color_discrete_map=COLORES)
    fig_cmp.update_traces(textposition='outside')
    fig_cmp.update_layout(showlegend=False, xaxis_title='')
    if not es_parte:
        fig_cmp.add_hline(y=global_[indicador], line_dash='dash',
                          annotation_text=f'Selección: {fmt(global_[indicador], indicador)}')
    st.plotly_chart(fig_cmp, width='stretch')

    st.markdown(f'**Todos los indicadores por {nombre_dim.lower()}**')
    st.dataframe(comp.sort_values(indicador, ascending=False), width='stretch', column_config={
        k: st.column_config.NumberColumn(format=f"{v[1]}%.{v[0]}f") for k, v in INDICADORES.items()})

    st.subheader('Estrategia comercial para esta selección')
    st.write('Qué hacer con los clientes seleccionados, según el segmento al que pertenecen.')
    mezcla = datos['Segmento'].value_counts()
    for seg in [s for s in ORDEN if s in mezcla.index]:
        st.markdown(f"<span style='color:{COLORES[seg]}'>●</span> **{seg}** · {miles(mezcla[seg])} clientes "
                    f"({miles(mezcla[seg] / len(datos) * 100, 1)} %)  \n{POR_SEGMENTO[seg]['Oferta']}",
                    unsafe_allow_html=True)

    st.subheader('Cruce de dos dimensiones')
    st.write('Para preguntas con dos condiciones. Ejemplo: ¿qué tan satisfechos están los clientes de cada país '
             'según el canal que usan?')
    otras = [d for d in DIMENSIONES if d != nombre_dim]
    nombre_dim2 = st.selectbox('Cruzar con', otras, index=otras.index('Segmento') if 'Segmento' in otras else 0)
    cruce = indicadores(datos, [dim, DIMENSIONES[nombre_dim2]])[indicador].unstack()
    dec = INDICADORES[indicador][0]
    fig_cruce = px.imshow(cruce.round(dec), text_auto=True, aspect='auto', color_continuous_scale='Blues',
                          labels=dict(x=nombre_dim2, y=nombre_dim, color=indicador),
                          title=f'{indicador}: {nombre_dim.lower()} × {nombre_dim2.lower()}')
    st.plotly_chart(fig_cruce, width='stretch')
    st.caption('Cada celda es el indicador calculado solo con los clientes de esa combinación. '
               'Una celda vacía significa que no hay clientes en ella.')

# --------------------------------------------------------- Pestaña 4
with tab_clientes:
    st.write('Lista de los clientes de la selección actual. Sirve para preguntas como «¿quién es el cliente que más '
             'gasta en Perú?» o para consultar un cliente por su código.')
    c1, c2, c3 = st.columns([2, 2, 1])
    buscar = c1.text_input('Buscar por CustomerID', placeholder='Ejemplo: CLI-10801')
    COLUMNAS_ORDEN = {'Gasto total (USD)': 'Gasto_Total_USD', 'Recencia (días)': 'Recencia_Dias',
                      'Frecuencia de compras': 'Frecuencia_Compras', 'Satisfacción': 'Puntaje_Satisfaccion',
                      'Antigüedad (meses)': 'Antiguedad_Meses', 'Artículos por orden': 'Articulos_Por_Orden',
                      'Descuento promedio (%)': 'Descuento_Promedio_Pct'}
    ordenar = c2.selectbox('Ordenar por', list(COLUMNAS_ORDEN))
    sentido = c3.radio('Orden', ['Mayor a menor', 'Menor a mayor'])
    lista = datos[datos['CustomerID'].str.contains(buscar.strip(), case=False, regex=False)] if buscar.strip() else datos
    lista = lista.sort_values(COLUMNAS_ORDEN[ordenar], ascending=sentido == 'Menor a mayor')
    st.caption(f'{miles(len(lista))} clientes')
    st.dataframe(lista.drop(columns='Cluster'), width='stretch', hide_index=True)
