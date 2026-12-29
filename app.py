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
DEMO_TOTAL = "USD 860.000"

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
.block-container {padding-top:2.2rem;padding-bottom:3rem;max-width:1500px;}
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
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "Inicio"

def go(page):
    st.session_state.page = page

with st.sidebar:
    st.markdown('<div class="brand"><div class="brandmark">EP</div><div><div class="brandname">Engineering<br>Portal</div><div class="brandversion">V0.1 Alpha</div></div></div>', unsafe_allow_html=True)
    st.caption("ESPACIO DE TRABAJO")
    page = st.radio("Navegación", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    st.caption("Proyecto activo")
    project = st.selectbox("Proyecto activo", [p["Proyecto"] for p in PROJECTS], key="project", label_visibility="collapsed")
    st.divider()
    st.markdown("**Usuario 01**")
    st.caption("Perfil de demostración · Sin autenticación")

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
    st.title("Estimación CAPEX")
    st.caption(f"{project} · Revisión 00 · Moneda USD · Vista de referencia")
    a,b,c = st.columns(3)
    a.metric("CAPEX ilustrativo",DEMO_TOTAL)
    b.metric("Costos directos ilustrativos",DEMO_TOTAL)
    c.metric("Revisión","00")
    overview,details,indirects,assumptions=st.tabs(["Resumen","Partidas directas","Costos indirectos","Bases y supuestos"])
    with overview:
        left,right=st.columns([1.5,1])
        with left:
            with st.container(border=True):
                st.subheader("Distribución preliminar")
                chart()
        with right:
            with st.container(border=True):
                st.subheader("Resumen económico")
                st.dataframe(SUMMARY,hide_index=True,width="stretch",column_config={"USD":st.column_config.NumberColumn("USD",format="dollar")})
                st.caption("Montos fijos de demostración. No se recalculan.")
    with details:
        st.subheader("Registro de partidas")
        st.caption("Prueba la edición de cantidad y precio. Los importes son ilustrativos y no se actualizan.")
        discipline=st.selectbox("Filtrar por disciplina",["Todas"]+sorted(SUMMARY["Disciplina"].tolist()))
        table=pd.DataFrame(ROWS,columns=COLUMNS)
        if discipline!="Todas":
            table=table[table["Disciplina"]==discipline].reset_index(drop=True)
        st.data_editor(table,hide_index=True,width="stretch",disabled=["Código","Disciplina","Partida","Unidad","Total USD ilustrativo"],key=f"editor_{project}_{discipline}",
            column_config={"Cantidad":st.column_config.NumberColumn(min_value=0),"P. unitario USD":st.column_config.NumberColumn(min_value=0,format="dollar"),"Total USD ilustrativo":st.column_config.NumberColumn(format="dollar")})
        st.caption("Cambios temporales de la sesión. No se guardan ni se comparten con otros usuarios.")
    with indirects:
        placeholder("Costos indirectos","Pendiente de definir la estructura, bases y fórmulas con el instructivo.")
        st.dataframe(pd.DataFrame({"Concepto":["Ingeniería","Administración","Contingencia","Otros"],"Base de cálculo":["Por definir"]*4,"Monto USD":[None]*4}),hide_index=True,width="stretch")
    with assumptions:
        st.subheader("Bases de la estimación")
        st.text_input("Nombre del escenario",value="Escenario de prueba",key=f"scenario_{project}")
        st.text_area("Supuestos y observaciones",placeholder="Introduce únicamente información ficticia.",key=f"notes_{project}")
        st.caption("Campos demostrativos de sesión; no existe almacenamiento persistente.")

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
