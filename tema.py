"""Tema visual compartido: oscuro y minimalista, inspirado en el modo oscuro de Apple."""
import plotly.graph_objects as go
import streamlit as st

# Paleta (colores del sistema en modo oscuro)
FONDO = '#000000'
SUPERFICIE = '#1C1C1E'
SUPERFICIE_2 = '#2C2C2E'
BORDE = 'rgba(255,255,255,0.08)'
TEXTO = '#F5F5F7'
TEXTO_SUAVE = '#8E8E93'
ACENTO = '#0A84FF'

# Un color por segmento, fácil de leer: verde = valor, azul claro = crecimiento, rojo = alerta
COLORES = {
    'Clientes VIP': '#30D158',
    'Clientes activos en desarrollo': '#64D2FF',
    'Clientes en riesgo': '#FF453A',
}

FUENTE = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Inter', 'Helvetica Neue', sans-serif"

_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea, select, label {{
    font-family: {FUENTE} !important; -webkit-font-smoothing: antialiased;
}}
.stApp {{ background: {FONDO}; }}
.block-container {{ padding-top: 2.5rem; padding-bottom: 3rem; max-width: 1320px; }}
h1, h2, h3 {{ color: {TEXTO}; font-weight: 600; letter-spacing: -0.025em; }}
h3 {{ font-size: 1.35rem; margin-top: 1.6rem; }}
p, li {{ color: {TEXTO_SUAVE}; }}
hr {{ border-color: {BORDE}; }}

/* Encabezado */
.hero {{ padding: .5rem 0 1.8rem 0; margin-bottom: 1.2rem; border-bottom: 1px solid {BORDE}; }}
.hero .kicker {{ color: {ACENTO}; font-size: .85rem; font-weight: 600; }}
.hero h1 {{ font-size: 2.6rem; font-weight: 700; letter-spacing: -0.035em; line-height: 1.08; margin: .3rem 0 .6rem 0; }}
.hero p {{ font-size: 1.05rem; line-height: 1.5; max-width: 820px; margin: 0; }}

/* Tarjetas de métricas */
[data-testid="stMetric"] {{
    background: {SUPERFICIE}; border: 1px solid {BORDE} !important; border-radius: 18px; padding: 1.1rem 1.2rem;
}}
[data-testid="stMetricLabel"] p {{ color: {TEXTO_SUAVE}; font-size: .82rem; font-weight: 500; }}
[data-testid="stMetricValue"] {{ color: {TEXTO}; font-weight: 600; letter-spacing: -0.02em; }}

/* Pestañas tipo control segmentado */
.stTabs [data-baseweb="tab-list"] {{
    gap: .25rem; background: {SUPERFICIE}; padding: .3rem; border-radius: 12px; width: fit-content; border: 0;
}}
.stTabs [data-baseweb="tab"] {{ border-radius: 9px; padding: .45rem 1.1rem; color: {TEXTO_SUAVE}; height: auto; }}
.stTabs [aria-selected="true"] {{ background: {SUPERFICIE_2} !important; color: {TEXTO} !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}

/* Barra lateral */
[data-testid="stSidebar"] {{ background: {SUPERFICIE}; border-right: 1px solid {BORDE}; }}
[data-testid="stSidebar"] h2 {{ font-size: 1.1rem; font-weight: 600; }}

/* Contenedores, tablas y botones */
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stForm"] {{
    border: 1px solid {BORDE} !important; border-radius: 18px !important; background: {SUPERFICIE};
}}
[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; }}
.stButton > button, .stDownloadButton > button {{
    border-radius: 980px; font-weight: 500; border: 1px solid {BORDE}; background: {SUPERFICIE_2}; color: {TEXTO};
}}
[data-testid="stFormSubmitButton"] > button {{
    border-radius: 980px; font-weight: 500; background: {ACENTO}; border: 0; color: white; padding: .5rem 1.4rem;
}}
[data-testid="stAlert"] {{ border-radius: 14px; }}

/* Insignia de segmento */
.pill {{ display: inline-flex; align-items: center; gap: .5rem; padding: .35rem .9rem; border-radius: 980px;
        font-weight: 600; font-size: .95rem; }}
.dot {{ width: .55rem; height: .55rem; border-radius: 50%; display: inline-block; }}
</style>
"""


def aplicar_estilo():
    st.markdown(_CSS, unsafe_allow_html=True)


def encabezado(kicker, titulo, descripcion):
    st.markdown(f"<div class='hero'><div class='kicker'>{kicker}</div><h1>{titulo}</h1><p>{descripcion}</p></div>",
                unsafe_allow_html=True)


def pill(segmento, texto=None):
    c = COLORES[segmento]
    return (f"<span class='pill' style='color:{c};background:{c}1F'>"
            f"<span class='dot' style='background:{c}'></span>{texto or segmento}</span>")


def estilizar(fig, alto=None):
    """Aplica el tema oscuro y minimalista a un gráfico de Plotly."""
    fig.update_layout(
        template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family=FUENTE, color=TEXTO, size=13),
        title_font=dict(size=15, color=TEXTO), legend=dict(bgcolor='rgba(0,0,0,0)', title_text='', orientation='h',
                                                           yanchor='bottom', y=1.02, x=0),
        margin=dict(l=8, r=8, t=60, b=8),
        hoverlabel=dict(bgcolor=SUPERFICIE_2, bordercolor=SUPERFICIE_2, font=dict(family=FUENTE, color=TEXTO)),
    )
    if alto:
        fig.update_layout(height=alto)
    fig.update_xaxes(gridcolor='rgba(255,255,255,0.06)', zeroline=False, linecolor='rgba(255,255,255,0.12)')
    fig.update_yaxes(gridcolor='rgba(255,255,255,0.06)', zeroline=False, linecolor='rgba(255,255,255,0.12)')
    if any(isinstance(t, go.Scatter3d) for t in fig.data):
        eje = dict(backgroundcolor='rgba(0,0,0,0)', gridcolor='rgba(255,255,255,0.08)', zerolinecolor='rgba(255,255,255,0.08)')
        fig.update_scenes(xaxis=eje, yaxis=eje, zaxis=eje)
    return fig
