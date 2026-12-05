# AndesRetail · Tablero comercial

Tablero interactivo en Streamlit para que el equipo comercial de AndesRetail explore la cartera de clientes y sus segmentos.

## Funcionalidades
- **Filtros globales (barra lateral):** segmento, país, categoría favorita y canal principal (selección múltiple); rangos de gasto total y recencia; y descarga en CSV de la base filtrada.
- **Pestaña 1 · Resumen ejecutivo y KPIs:**
  - métricas dinámicas: clientes seleccionados, gasto promedio, recencia media, satisfacción promedio e ingresos acumulados;
  - tabla comparativa por segmento con la descripción del perfil y la oferta comercial;
  - composición de la cartera por país, categoría o canal, y participación de cada segmento en los ingresos.
- **Pestaña 2 · Perfiles y ofertas comerciales:** una ficha por segmento.

## Segmentos (K-means, k = 3)
| Segmento | Clientes | Oferta comercial |
|---|---|---|
| Clientes VIP | 228 | Programa de fidelización premium |
| Clientes activos en desarrollo | 680 | Aumentar el ticket con combos y venta cruzada |
| Clientes en riesgo | 288 | Campaña de reactivación |

## Archivos
| Archivo | Contenido |
|---|---|
| `app.py` | Tablero Streamlit (archivo principal) |
| `clientes_segmentados.csv` | 1.196 clientes limpios con su segmento |
| `modelo_segmentacion.pkl` | Perfiles, descripciones, ofertas y colores de los segmentos |
| `requirements.txt` | Dependencias con versiones fijas |

## Ejecución local
```bash
pip install -r requirements.txt
streamlit run app.py
```
