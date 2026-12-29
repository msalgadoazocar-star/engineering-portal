"""Engineering Portal — prototipo visual. Datos exclusivamente sintéticos."""
import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Engineering Portal", page_icon=":material/domain:", layout="wide", initial_sidebar_state="expanded")

PAGES = ["Inicio", "Proyectos", "CAPEX", "Análisis", "Reportes", "Usuarios", "Configuración"]
PROJECTS = [
    {"Código":"PR-001", "Proyecto":"Proyecto A", "Disciplina":"Multidisciplinario", "Etapa":"Ingeniería básica", "Estado":"En desarrollo"},
    {"Código":"PR-002", "Proyecto":"Proyecto B", "Disciplina":"Multidisciplinario", "Etapa":"Conceptual", "Estado":"Borrador"},
    {"Código":"PR-003", "Proyecto":"Proyecto C", "Disciplina":"Multidisciplinario", "Etapa":"Ingeniería básica", "Estado":"En revisión"},
]
ROWS = [
    ["01.01","Civil","Movimiento de tierras","m³",1200, 25, 30000],
    ["01.02","Civil","Fundaciones","m³",240,450,108000],
    ["02.01","Mecánica","Equipo de proceso A","un",2,180000,360000],
    ["02.02","Mecánica","Tuberías","m",450,160,72000],
    ["03.01","Electricidad","Transformador","un",1,85000,85000],
    ["03.02","Electricidad","Canalizaciones","m",800,45,36000],
    ["04.01","Instrumentación","Instrumentos de campo","un",24,1750,42000],
    ["05.01","Montaje","Servicios de montaje","gl",1,127000,127000],
]
COLUMNS = ["Código","Disciplina","Partida","Unidad","Cantidad","P. unitario USD","Total USD ilustrativo"]
# Datos fijos para diseño: no constituyen motor de estimación ni se recalculan.
SUMMARY = pd.DataFrame({"Disciplina":["Mecánica","Civil","Montaje","Electricidad","Instrumentación"], "USD":[432000,138000,127000,121000,42000]})
# Valores estáticos para evaluar la interfaz. No representan un cálculo de CAPEX.
DEMO_TOTAL = "USD 1.000.000"
DIRECT_TOTAL = 860000
INDIRECT_TOTAL = 110000
SUBTOTAL = 970000
CONTINGENCY = 30000
# Catálogo genérico de sistemas; únicamente la taxonomía se toma como referencia.
# Importes, HH y porcentajes son ficticios y se mantienen fijos.
SYS_ROWS = [
    ("10", "Mov. de tierras / Obras civiles", 0, 10000, 28000, 100000, 2400, 138000, "16,05%"),
    ("20", "Estanques, revestimientos", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("40", "Demolición, desarme y remoción de equipos", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("50", "Equipos mecánicos", 360000, 0, 0, 0, 0, 360000, "41,86%"),
    ("51", "Motores", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("52", "Paquete de equipamiento - EPS", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("53", "Paquete de equipamiento - EPC", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("54", "Descuentos (EPS o EPC)", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("60", "EPS: supervisión, comisionamiento y puesta en marcha", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("70", "Estructuras", 0, 0, 0, 100000, 1600, 100000, "11,63%"),
    ("81", "Protección al fuego", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("84", "HVAC (Building)", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("88", "Comunicaciones", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("89", "Iluminación", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("93", "Cañerías y aislación de cañerías", 0, 20000, 12000, 40000, 400, 72000, "8,37%"),
    ("94", "Electricidad", 85000, 10000, 6000, 20000, 400, 121000, "14,07%"),
    ("95", "Instrumentación y control", 20000, 10000, 2000, 10000, 200, 42000, "4,88%"),
    ("96", "Equipamiento de producción", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("97", "Aislación", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("98", "Arquitectura", 0, 0, 0, 0, 0, 0, "0,00%"),
    ("100", "Gastos generales y costo indirecto empresa montajista", 0, 0, 27000, 0, 0, 27000, "3,14%"),
]
SYS_TOTAL = ("", "TOTAL COSTOS DIRECTOS", 465000, 50000, 75000, 270000, 5000, 860000, "100,00%")
INDIRECT_ROWS = [
    ("CI-01", "Ingeniería y gestión", 50000),
    ("CI-02", "Administración de obra", 40000),
    ("CI-03", "Otros costos indirectos", 20000),
]

def number(value):
    return f"{value:,}".replace(",", ".")

def usd(value):
    return f"USD {number(value)}"

def set_capex_view(view):
    st.session_state.capex_view = view

def reset_capex_view():
    set_capex_view("summary")


st.markdown("""
<style>
:root { --ink:#153044; --teal:#0f766e; }
[data-testid="stAppViewContainer"] {background:#f3f6f8;}
[data-testid="stSidebar"] {background:#142b3e;}
[data-testid="stSidebar"] * {color:#f5f8fb;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#b4c6d3;}
[data-testid="stSidebar"] [role="radiogroup"] label {border-radius:7px;padding:8px 10px;margin:2px 0;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#285064;}
[data-testid="stSidebar"] [data-testid="stSelectbox"] * {color:#153044;}
[data-testid="stSidebar"] [data-testid="stSelectbox"] label p {color:#b4c6d3;}
[data-testid="stSidebar"] button[kind="header"] {color:#f5f8fb;}
.block-container {padding-top:4.1rem;padding-bottom:3rem;max-width:1500px;}
[data-testid="stMetric"] {background:white;border:1px solid #dce5eb;border-radius:12px;padding:18px 20px;}
[data-testid="stMetricValue"] {font-size:1.7rem;color:#153044;}
[data-testid="stVerticalBlockBorderWrapper"] {background:white;border-color:#dce5eb;border-radius:12px;}
h1,h2,h3 {color:#153044;letter-spacing:-.035em;}
[data-testid="stHeader"] {background:rgba(243,246,248,.9);}
[data-testid="stButton"] button {border-radius:7px;}
.brand {display:flex;gap:12px;align-items:center;margin-bottom:20px;}
.brandmark {background:#14b8a6;border-radius:9px;width:39px;height:39px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:18px;color:#fff!important;}
.brandname {font-weight:750;font-size:16px;line-height:1.25;letter-spacing:-.02em;}
.brandversion {font-size:11px;color:#b4c6d3!important;}
.eyebrow {color:#0f766e!important;font-weight:650;font-size:12px;letter-spacing:.07em;text-transform:uppercase;}
.meta {color:#526a7b;font-size:13px;}
.hero {padding:24px 26px;background:linear-gradient(117deg,#153044,#1f5360);border-radius:14px;margin-bottom:18px;}
.hero h2 {color:white;margin:0 0 8px;font-size:29px;}
.hero p {color:#d6e7ec;margin:0;font-size:15px;}
.capex-label {color:#153044;font-weight:650;padding:10px 0;}
.capex-amount {color:#153044;font-weight:700;text-align:right;padding:10px 0;font-variant-numeric:tabular-nums;}
.capex-total {display:flex;justify-content:space-between;align-items:center;gap:12px;background:#153044;color:white;padding:18px 20px;border-radius:9px;font-weight:700;font-size:1.1rem;}
.capex-total span:last-child {font-size:1.35rem;white-space:nowrap;}
.sys-scroll {overflow-x:auto;}
.sys-table {width:100%;border-collapse:collapse;font-size:12.5px;line-height:16px;font-variant-numeric:tabular-nums;white-space:nowrap;}
.sys-table th {background:#e8eef3;color:#153044;border:1px solid #dce5eb;padding:4px 7px;text-align:center;}
.sys-table td {padding:3px 7px;border:1px solid #dce5eb;text-align:right;}
.sys-table td:nth-child(-n+2) {text-align:left;}
.sys-table tbody tr:nth-child(even) {background:#f6f8fa;}
.sys-table tfoot td {background:#e3edf0;font-weight:700;color:#153044;padding:5px 7px;}
.direct-title {font-size:30px;line-height:1.15;font-weight:760;letter-spacing:-.035em;color:#153044;margin:0;}
.direct-total {text-align:right;color:#16704b;line-height:1.1;}
.direct-total strong {font-size:24px;font-variant-numeric:tabular-nums;white-space:nowrap;}
.direct-total small {display:block;font-size:12px;font-weight:600;margin-bottom:4px;}
.st-key-direct_detail [data-testid="stVerticalBlock"] {gap:0.5rem;}
.st-key-direct_detail [data-testid="stMarkdownContainer"] p {margin:0;}
.st-key-direct_detail [data-testid="stVerticalBlockBorderWrapper"] {padding:0.45rem 0.75rem;}
.st-key-direct_detail [data-testid="stHeading"] h3 {font-size:18px;margin:0;padding:0;}

</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "Inicio"

if "capex_view" not in st.session_state:
    st.session_state.capex_view = "summary"

def go(page):
    st.session_state.page = page
    reset_capex_view()

with st.sidebar:
    st.markdown('<div class="brand"><div class="brandmark">EP</div><div><div class="brandname">Engineering<br>Portal</div><div class="brandversion">V0.1 Alpha</div></div></div>', unsafe_allow_html=True)
    st.caption("ESPACIO DE TRABAJO")
    page = st.radio("Navegación", PAGES, key="page", label_visibility="collapsed", on_change=reset_capex_view)
    st.divider()
    st.caption("Proyecto activo")
    project = st.selectbox("Proyecto activo", [p["Proyecto"] for p in PROJECTS], key="project", label_visibility="collapsed")
    st.divider()
    st.markdown("**Usuario 01**")
    st.caption("Perfil de demostración · Sin autenticación")

if not (page == "CAPEX" and st.session_state.capex_view == "direct"):
    st.markdown('<div class="eyebrow">Engineering Portal / V0.1 Alpha</div>', unsafe_allow_html=True)
    st.caption("Ambiente de pruebas · Datos ficticios · Sin conexión a información corporativa")

def project_table():
    st.dataframe(pd.DataFrame(PROJECTS), hide_index=True, width="stretch")

def chart():
    bars = alt.Chart(SUMMARY).mark_bar(color="#148b84",cornerRadiusEnd=5).encode(
        x=alt.X("USD:Q",title="USD (demostración)",axis=alt.Axis(format="~s")),
        y=alt.Y("Disciplina:N",sort="-x",title=None),
        tooltip=[alt.Tooltip("Disciplina:N"),alt.Tooltip("USD:Q",format=",")],
    ).properties(height=245)
    st.altair_chart(bars,width="stretch")

def placeholder(title, description):
    st.subheader(title)
    st.info(description,icon=":material/info:")

if page == "Inicio":
    st.title("Panel de control")
    st.markdown('<div class="hero"><h2>Espacio de ingeniería</h2><p>Organiza proyectos, estimaciones y revisión económica en un mismo portal.</p></div>', unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    a.metric("Proyectos de ejemplo","3")
    b.metric("CAPEX de referencia",DEMO_TOTAL)
    c.metric("Partidas de ejemplo","8")
    d.metric("Estado del portal","Alpha")
    st.subheader("Aplicaciones")
    for col,(name,desc,icon) in zip(st.columns(3),[
        ("Proyectos","Cartera y estados de proyecto",":material/folder_open:"),
        ("CAPEX","Plantilla de estimación de costos",":material/calculate:"),
        ("Análisis","Distribución de costos y Pareto",":material/bar_chart:")
    ]):
        with col:
            with st.container(border=True):
                st.markdown(f"### {icon} {name}")
                st.caption(desc)
                st.button(f"Abrir {name}", key=f"go_{name}",on_click=go,args=(name,),width="stretch")
    st.subheader("Proyectos de ejemplo")
    project_table()

elif page == "Proyectos":
    st.title("Proyectos")
    st.caption("Cartera de prueba · Selecciona un proyecto en el menú lateral.")
    project_table()
    st.button("Ir a CAPEX",on_click=go,args=("CAPEX",),type="primary")

elif page == "CAPEX":
    view = st.session_state.capex_view

    def context():
        st.caption(f"{project} · Revisión 00 · Moneda USD · Datos ficticios · Solo consulta")

    def summary_line(label, value, target=None):
        left, amount, arrow = st.columns([5, 3, 0.8], vertical_alignment="center")
        with left:
            st.markdown(f'<div class="capex-label">{label}</div>', unsafe_allow_html=True)
        with amount:
            st.markdown(f'<div class="capex-amount">{number(value)}</div>', unsafe_allow_html=True)
        if target:
            with arrow:
                st.button("→", key=f"detail_{target}", help=f"Ver detalle: {label}",
                          on_click=set_capex_view, args=(target,), width="stretch")
        st.divider()

    if view == "summary":
        st.title("Area Summary")
        context()
        a, b, c = st.columns(3)
        a.metric("Costos directos", usd(DIRECT_TOTAL))
        b.metric("Costos indirectos", usd(INDIRECT_TOTAL))
        c.metric("CAPEX total", DEMO_TOTAL)
        with st.container(border=True):
            st.subheader("Resumen económico")
            summary_line("Total costos directos", DIRECT_TOTAL, "direct")
            summary_line("Total costos indirectos", INDIRECT_TOTAL, "indirect")
            summary_line("Subtotal directo + indirecto", SUBTOTAL)
            summary_line("Contingencia", CONTINGENCY)
            st.markdown(f'<div class="capex-total"><span>CAPEX TOTAL</span><span>{DEMO_TOTAL}</span></div>', unsafe_allow_html=True)
        st.caption("Los montos son fijos y demostrativos. La consolidación automática se incorporará después.")
        a,b = st.columns(2)
        with a:
            st.button("Registro de partidas", icon=":material/list_alt:", key="open_partidas",
                      on_click=set_capex_view, args=("partidas",), width="stretch")
        with b:
            st.button("Bases y supuestos", icon=":material/description:", key="open_bases",
                      on_click=set_capex_view, args=("bases",), width="stretch")
    else:
        if view != "direct":
            st.button("Volver a Area Summary", icon=":material/arrow_back:", key="back_summary",
                      on_click=reset_capex_view)
        if view == "direct":
            with st.container(key="direct_detail", gap="small"):
                back, title, total = st.columns([1.0, 4.5, 2.3], vertical_alignment="center")
                with back:
                    st.button("Volver", icon=":material/arrow_back:", key="back_summary",
                              help="Volver a Area Summary", on_click=reset_capex_view, width="stretch")
                with title:
                    st.markdown('<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Costos directos</h1>', unsafe_allow_html=True)
                with total:
                    st.markdown(f'<div class="direct-total"><small>Total costos directos</small><strong>{usd(DIRECT_TOTAL)}</strong></div>',unsafe_allow_html=True)
                context()
                with st.container(border=True, gap="small"):
                    st.markdown("**Resumen por sistema (SYS)**")
                    header = """<thead><tr><th rowspan="2">SYS</th><th rowspan="2">Descripción</th>
                    <th colspan="2">Compras directas</th><th>Compras contratista</th>
                    <th colspan="2">Construcción</th><th rowspan="2">Total USD</th><th rowspan="2">%</th></tr>
                    <tr><th>Foráneo USD</th><th>Local USD</th><th>Local USD</th><th>Costo USD</th><th>HH</th></tr></thead>"""
                    def html_row(values):
                        return "<tr>" + "".join(f"<td>{number(v) if isinstance(v,int) else v}</td>" for v in values) + "</tr>"
                    markup = ('<div class="sys-scroll"><table class="sys-table">' + header + "<tbody>"
                              + "".join(html_row(r) for r in SYS_ROWS) + "</tbody><tfoot>"
                              + html_row(SYS_TOTAL) + "</tfoot></table></div>")
                    st.markdown(markup, unsafe_allow_html=True)
                    st.caption("Datos de demostración · Importes, HH y porcentajes ficticios.")
        elif view == "indirect":
            st.title("Costos indirectos")
            context()
            st.metric("Total costos indirectos", usd(INDIRECT_TOTAL))
            with st.container(border=True):
                st.subheader("Resumen por concepto")
                df = pd.DataFrame(INDIRECT_ROWS, columns=["Código","Concepto","Total USD"])
                st.dataframe(df, hide_index=True, width="stretch",
                             column_config={"Total USD":st.column_config.NumberColumn(format="dollar")})
                st.markdown(f'<div class="capex-total"><span>TOTAL COSTOS INDIRECTOS</span><span>{usd(INDIRECT_TOTAL)}</span></div>',unsafe_allow_html=True)
                st.caption("La contingencia se presenta por separado en Area Summary.")
        elif view == "partidas":
            st.title("Registro de partidas")
            st.caption(f"{project} · Revisión 00 · Moneda USD · Ejemplo de ingreso")
            st.caption("Edición demostrativa de cantidades y precios. No se recalculan los resúmenes.")
            discipline=st.selectbox("Filtrar por disciplina",["Todas"]+sorted(SUMMARY["Disciplina"].tolist()))
            table=pd.DataFrame(ROWS,columns=COLUMNS)
            if discipline!="Todas":
                table=table[table["Disciplina"]==discipline].reset_index(drop=True)
            st.data_editor(table,hide_index=True,width="stretch",disabled=["Código","Disciplina","Partida","Unidad","Total USD ilustrativo"],key=f"editor_{project}_{discipline}",
                column_config={"Cantidad":st.column_config.NumberColumn(min_value=0),"P. unitario USD":st.column_config.NumberColumn(min_value=0,format="dollar"),"Total USD ilustrativo":st.column_config.NumberColumn(format="dollar")})
            st.caption("Cambios temporales de la sesión. No se guardan ni se comparten con otros usuarios.")
        elif view == "bases":
            st.title("Bases y supuestos")
            context()
            with st.container(border=True):
                st.dataframe(pd.DataFrame({"Concepto":["Escenario","Moneda","Revisión","Método"],
                    "Referencia":["Escenario de prueba","USD","00","Pendiente de definición con el instructivo"]}),hide_index=True,width="stretch")

elif page == "Análisis":
    st.title("Análisis económico")
    st.caption("Diseño preliminar de las herramientas de revisión.")
    with st.container(border=True):
        st.subheader("Estratificación por disciplina")
        chart()
    with st.container(border=True):
        placeholder("Pareto","El gráfico acumulado y el umbral editable se incorporarán con el motor de cálculo.")
    with st.container(border=True):
        placeholder("Sensibilidad","Simulación de escenarios pendiente de definición.")

elif page == "Reportes":
    st.title("Reportes")
    st.dataframe(pd.DataFrame({"Documento":["Resumen CAPEX","Detalle de partidas","Informe de análisis"],"Estado":["Pendiente de implementación"]*3}),hide_index=True,width="stretch")
    st.caption("La generación y exportación de entregables aún no están habilitadas.")

elif page == "Usuarios":
    st.title("Usuarios")
    st.caption("Perfiles ficticios para revisar la interfaz. No son cuentas ni permisos reales.")
    st.dataframe(pd.DataFrame({"Usuario":["Usuario 01","Usuario 02","Usuario 03"],"Rol propuesto":["Administrador","Especialista","Revisor"],"Estado":["Demostración"]*3}),hide_index=True,width="stretch")

else:
    st.title("Configuración")
    st.caption("Parámetros visuales. Configuración real pendiente.")
    st.text_input("Nombre del portal",value="Engineering Portal",disabled=True)
    st.selectbox("Moneda de visualización",["USD"],disabled=True)
    st.caption("La integración de autenticación, base de datos y colaboración será una etapa posterior.")
