"""Engineering Portal — prototipo visual. Datos exclusivamente sintéticos."""
import streamlit as st
import pandas as pd
import altair as alt
from html import escape
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

st.set_page_config(page_title="Engineering Portal", page_icon=":material/domain:", layout="wide", initial_sidebar_state="expanded")

PAGES = ["Inicio", "Proyectos activos", "Historial de proyectos", "Análisis", "Reportes", "Usuarios", "Configuración"]
PROJECTS = [
    {"Código":"PR-001", "Proyecto":"Proyecto A", "Disciplina":"Multidisciplinario", "Etapa":"Ingeniería básica", "Estado":"En desarrollo"},
    {"Código":"PR-002", "Proyecto":"Proyecto B", "Disciplina":"Multidisciplinario", "Etapa":"Conceptual", "Estado":"Borrador"},
    {"Código":"PR-003", "Proyecto":"Proyecto C", "Disciplina":"Multidisciplinario", "Etapa":"Ingeniería básica", "Estado":"En revisión"},
]
def today_cl():
    return datetime.now(ZoneInfo("America/Santiago")).date()

def project_records():
    if "project_records" not in st.session_state:
        today = today_cl()
        st.session_state.project_records = [
            {**p, "Inicio": today-timedelta(days=12+i*3),
             "Entrega": today+timedelta(days=[31,5,12][i]),
             "Responsable": f"Usuario 0{i+1}", "Avance": [65,0,85][i],
             "Alcance": "Estimado de demostración", "Demo": True, "Aprobación": None}
            for i,p in enumerate(PROJECTS)
        ]
    return st.session_state.project_records

def get_project(name):
    return next((p for p in project_records() if p["Proyecto"] == name), None)

def is_archived(name):
    record = get_project(name)
    return bool(record and record["Estado"] == "Aprobado")

def active_projects():
    return [p for p in project_records() if p["Estado"] != "Aprobado"]

def days_left(record):
    return (record["Entrega"] - (record["Aprobación"] or today_cl())).days

def update_project(name, status, progress):
    record = get_project(name)
    if record and not is_archived(name):
        record["Estado"] = status
        record["Avance"] = int(progress)

def archive_project(name):
    record = get_project(name)
    if not record or record["Estado"] != "En revisión":
        return
    # Bloquea las cotizaciones aplicadas, sin sustituir las ya congeladas.
    for currency in FX_NAMES:
        if currency not in fx_settings(name)["frozen"]:
            update_fx(name, "freeze", currency)
    record["Estado"] = "Aprobado"
    record["Avance"] = 100
    record["Aprobación"] = today_cl()
    go("Historial de proyectos")
    st.session_state.archive_notice = f"{record['Código']} archivado para consulta."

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
PROJECT_TOTAL = 1000000
RD_TOTAL = 0
# Contratos genéricos y valores estáticos, coherentes con el resumen SYS.
CONTRACT_ROWS = [
    ("001", "Obras tempranas - obras civiles", 0, 10000, 28000, 100000, 2400, 138000, "16,05%"),
    ("002", "Obras tempranas - conexión eléctrica", 85000, 10000, 6000, 20000, 400, 121000, "14,07%"),
    ("003", "Contrato EPS - paquete A", 360000, 0, 0, 0, 0, 360000, "41,86%"),
    ("004", "Contrato EPS - paquetes B y C", 20000, 10000, 2000, 10000, 200, 42000, "4,88%"),
    ("005", "Contrato general - BOP", 0, 20000, 39000, 140000, 2000, 199000, "23,14%"),
]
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
# Asignación de ejemplo: una única plantilla carga los SYS de cada contrato.
CONTRACT_SYS = {
    "001": ("10",),
    "002": ("94",),
    "003": ("50",),
    "004": ("95",),
    "005": ("70", "93", "100"),
}
def all_project_contract_rows(project):
    """Historial de códigos asignados: incluye contratos retirados."""
    record = get_project(project)
    return (CONTRACT_ROWS if record and record["Demo"] else []) + st.session_state.get("created_contracts", {}).get(project, [])

def project_contract_rows(project):
    removed = st.session_state.get("removed_contracts", {}).get(project, {})
    names = st.session_state.get("contract_names", {}).get(project, {})
    return [(r[0], names.get(r[0], r[1]), *r[2:]) for r in all_project_contract_rows(project) if r[0] not in removed]

def project_contract_by_id(project):
    return {r[0]: r for r in project_contract_rows(project)}

def next_contract_code(project):
    return str(max((int(r[0]) for r in all_project_contract_rows(project)), default=0) + 1).zfill(3)

def contract_name_error(project, name, ignore=None):
    if not name:
        return "Ingresa una descripción."
    if any(r[0] != ignore and r[1].casefold() == name.casefold() for r in project_contract_rows(project)):
        return "Ya existe un contrato con esa descripción."
    return None

def rename_contract(project, code, name):
    if is_archived(project) or code not in project_contract_by_id(project):
        return False
    if contract_name_error(project, name, ignore=code):
        return False
    names = dict(st.session_state.get("contract_names", {}))
    names[project] = {**names.get(project, {}), code: name}
    st.session_state.contract_names = names
    return True

def remove_contract(project, code):
    row = project_contract_by_id(project).get(code)
    if is_archived(project) or row is None:
        return False
    # Baja lógica: conserva código, datos y borradores asociados; no los expone en la cartera activa.
    removed = dict(st.session_state.get("removed_contracts", {}))
    removed[project] = {**removed.get(project, {}), code: row}
    st.session_state.removed_contracts = removed
    return True

def removed_reference_costs(project):
    return any(any(r[i] != 0 for i in range(2,8))
               for r in st.session_state.get("removed_contracts", {}).get(project, {}).values())
SYS_BY_ID = {r[0]: r for r in SYS_ROWS}
UNITS = ["un", "gl", "m", "m²", "m³", "kg", "t", "HH", "l", "set"]
CURRENCIES = ["USD", "CLP", "EUR", "UF"]

# Cotizaciones inventadas para ensayar el flujo, nunca consultadas en Internet.
FX_SAMPLES = (
    {"USD": 1000, "EUR": 1100, "UF": 40000},
    {"USD": 1010, "EUR": 1120, "UF": 40100},
    {"USD": 990, "EUR": 1090, "UF": 40200},
)
FX_NAMES = {"USD": "Dólar estadounidense", "EUR": "Euro", "UF": "Unidad de fomento"}

def fx_settings(project):
    return st.session_state.get("project_fx", {}).get(project, {"sample": 0, "frozen": {}})

def fx_reference(project):
    return FX_SAMPLES[fx_settings(project)["sample"]]

def fx_applied(project, currency):
    frozen = fx_settings(project)["frozen"].get(currency)
    return frozen["value"] if frozen is not None else fx_reference(project)[currency]

def update_fx(project, action, currency=None):
    if is_archived(project):
        return
    projects = dict(st.session_state.get("project_fx", {}))
    current = fx_settings(project)
    updated = {"sample": current["sample"], "frozen": dict(current["frozen"])}
    if action == "refresh":
        updated["sample"] = (current["sample"] + 1) % len(FX_SAMPLES)
    elif action == "freeze":
        updated["frozen"][currency] = {"value": fx_reference(project)[currency],
                                       "sample": current["sample"]}
    elif action == "unfreeze":
        updated["frozen"].pop(currency, None)
    projects[project] = updated
    st.session_state.project_fx = projects

PART_COLUMNS = ["Descripción", "Cantidad", "Unidad", "Moneda", "Compra foránea",
                "Compra local", "Compra contratista", "Construcción", "Manhours (USGC)",
                "Horas hombre", "Total USD (ref.)"]

def contract_sys_rows(contract):
    record = get_project(st.session_state.get("project", "Proyecto A"))
    assigned = CONTRACT_SYS.get(contract, ()) if record and record["Demo"] else ()
    return [r if r[0] in assigned else (r[0], r[1], 0,0,0,0,0,0,"0,00%") for r in SYS_ROWS]

def example_parts(contract, sys_id):
    record = get_project(st.session_state.get("project", "Proyecto A"))
    if not record or not record["Demo"]:
        return []
    if (contract,sys_id)==("001","10"):
        return [
            ["Hormigón de fundaciones",100.0,"m³","USD",0.0,10000.0,12000.0,28000.0,0.0,700.0,50000.0],
            ["Acero de refuerzo",5000.0,"kg","USD",0.0,0.0,10000.0,25000.0,0.0,700.0,35000.0],
            ["Moldajes",200.0,"m²","USD",0.0,0.0,6000.0,27000.0,0.0,600.0,33000.0],
            ["Rellenos compactados",500.0,"m³","USD",0.0,0.0,0.0,20000.0,0.0,400.0,20000.0],
        ]
    if sys_id in CONTRACT_SYS.get(contract, ()):
        r=SYS_BY_ID[sys_id]
        return [[r[1],1.0,"gl","USD",float(r[2]),float(r[3]),float(r[4]),float(r[5]),0.0,float(r[6]),float(r[7])]]
    return []

SYS_TOTAL = ("", "TOTAL COSTOS DIRECTOS", 465000, 50000, 75000, 270000, 5000, 860000, "100,00%")
INDIRECT_ROWS = [
    ("CI-01", "Fletes", 15000),
    ("CI-02", "Permisos", 10000),
    ("CI-03", "Estudios complementarios", 5000),
    ("CI-04", "Ingeniería", 35000),
    ("CI-05", "Administración de proyecto", 35000),
    ("CI-06", "Otros", 10000),
]
# Partidas ficticias, agrupadas por los seis conceptos del Area Summary.
INDIRECT_DETAILS = [
    ("Fletes y seguros", 15000, [
        ("Equipos importados (flete y seguro)", 10000),
        ("Transporte terrestre nacional (flete)", 5000),
    ]),
    ("Permisos", 10000, [
        ("Solicitud y tramitación para transformador", 1000),
        ("Declaración TE1 de instalaciones eléctricas interiores", 1500),
        ("Permiso en Dirección de Obras", 1000),
        ("Permiso de edificación de obra nueva", 3000),
        ("Permiso de demolición", 500),
        ("Expediente de permiso de edificación (proyecto estructural)", 1800),
        ("Arancel de proyecto sanitario", 200),
        ("Recepción sanitaria", 200),
        ("Elaboración de proyecto sanitario", 800),
    ]),
    ("Estudios complementarios", 5000, [
        ("Estudios geotécnicos / mecánica de suelos / calicatas", 3000),
        ("Análisis físico-bioquímico del agua", 1200),
        ("Prueba de bombeo", 800),
    ]),
    ("Ingeniería", 35000, [
        ("Ingeniería de detalle local", 35000),
    ]),
    ("Administración de proyecto", 35000, [
        ("Administración y oficinas temporales", 5000),
        ("Administración de ingeniería, adquisiciones y construcción", 30000),
    ]),
    ("Otros", 10000, [
        ("Instalación de faena", 7000),
        ("Repuestos", 3000),
    ]),
]

# Catálogo PU ilustrativo en CLP; valores estáticos, no enlazados al CAPEX.
# SYS, ESP, descripción, unidad, compra foránea, local, contratista,
# equipos/herramientas, tarifa, HH, mano de obra, precio unitario.
PU_GROUPS = [
    ("COMUNICACIONES · 88", [
        ("88","E","Canalización PVC","un",0,0,5000,100,13000,"0,50",6500,11600),
        ("88","E","Caja de conexiones","un",0,0,18000,360,13000,"1,00",13000,31360),
        ("88","E","Gabinete de comunicaciones","un",0,420000,0,0,13000,"4,00",52000,472000),
        ("88","E","Cable de red industrial","m",0,1800,0,0,13000,"0,10",1300,3100),
        ("88","E","Antena inalámbrica","un",0,95000,0,0,13000,"2,00",26000,121000),
        ("88","E","Pruebas de comunicaciones","gl",0,0,0,0,13000,"8,00",104000,104000),
    ]),
    ("EQUIPAMIENTO DE PRODUCCIÓN · 96", [
        ("96","M","Equipo de proceso","un",12000000,0,0,0,13000,"16,00",208000,12208000),
        ("96","M","Compresor industrial","un",0,2900000,0,0,13000,"8,00",104000,3004000),
        ("96","M","Secador de aire","un",0,900000,0,0,13000,"4,00",52000,952000),
        ("96","M","Mesa de trabajo","un",0,250000,0,0,13000,"1,00",13000,263000),
        ("96","M","Estantería metálica","un",0,160000,0,0,13000,"2,00",26000,186000),
        ("96","M","Puesta en marcha y capacitación","gl",0,0,0,0,13000,"24,00",312000,312000),
    ]),
    ("INSTRUMENTACIÓN Y CONTROL · 95", [
        ("95","E","Tablero de control","un",0,850000,0,0,13000,"8,00",104000,954000),
        ("95","E","Sensor industrial","un",0,125000,0,0,13000,"2,00",26000,151000),
        ("95","E","Configuración de control","gl",0,0,0,0,13000,"12,00",156000,156000),
    ]),
]
# Rates & Totals, tabla de referencia. No constituyen tarifas reales.
WAGE_ROWS = [
    ("Tarifa de cuadrilla civil / hormigón",8000,2400,0,0,0,0,0,0,0,10400),
    ("Tarifa de cuadrilla mecánica / electricidad y control",10000,3000,0,0,0,0,0,0,0,13000),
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
/* Pestañas laterales: botones nativos, sin radios ni recarga del navegador. */
.st-key-sidebar_nav [data-testid="stVerticalBlock"] {gap:3px;}
.st-key-sidebar_nav [data-testid="stButton"] {margin:0;}
.st-key-sidebar_nav button {
    display:flex;justify-content:flex-start;align-items:center;text-align:left;
    width:100%;min-height:35px;padding:7px 12px;
    border:1px solid transparent;border-bottom:1px solid rgba(180,198,211,.12);
    border-left:3px solid transparent;border-radius:5px;
    background:transparent;color:#dbe7ef;font-size:13px;font-weight:400;line-height:1.25;
    box-shadow:none;transition:background-color .12s ease,border-color .12s ease;
}
.st-key-sidebar_nav button [data-testid="stMarkdownContainer"] {width:100%;}
.st-key-sidebar_nav button [data-testid="stMarkdownContainer"] p {
    color:#dbe7ef;font-size:13px;font-weight:400;text-align:left;line-height:1.25;
    margin:0;letter-spacing:.01em;
}
.st-key-sidebar_nav button:hover {
    background:#203f53;border-color:transparent;border-left-color:#43877f;color:#fff;
}
.st-key-sidebar_nav button[data-testid="stBaseButton-primary"],
.st-key-sidebar_nav button[kind="primary"] {
    background:#285064;border:1px solid #30596c;border-left:3px solid #34b6a5;color:#f5f8fb;
}
.st-key-sidebar_nav button[data-testid="stBaseButton-primary"] p,
.st-key-sidebar_nav button[kind="primary"] p {color:#f5f8fb;font-weight:400;}
.st-key-sidebar_nav button:focus-visible {outline:2px solid #34b6a5;outline-offset:1px;}
[data-testid="stSidebar"] hr {margin:0.75rem 0;border-color:rgba(180,198,211,.18);}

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

/* Tabla principal con la misma densidad visual de Costos directos. */
.st-key-area_summary [data-testid="stVerticalBlock"] {gap:0.5rem;}
.st-key-area_summary [data-testid="stMarkdownContainer"] p {margin:0;}
.st-key-area_summary [data-testid="stVerticalBlockBorderWrapper"] {padding:0.45rem 0.75rem;}
.area-table .section td {background:#edf2f5;color:#153044;font-weight:700;text-align:left;}
.area-table .subtotal td {background:#e3edf0;color:#153044;font-weight:700;}
.area-table .combined td {background:#e6efe6;color:#24573e;font-weight:700;}
.area-table .project-total td {background:#edf3f5;color:#153044;font-weight:700;}
.area-table .grand-total td {background:#153044;color:#fff;font-weight:750;padding:6px 7px;}
.area-table td:last-child {text-align:center;width:34px;}
.area-table a.detail-link {display:inline-flex;align-items:center;justify-content:center;border:1px solid #a8bac8;border-radius:5px;color:#153044;text-decoration:none;width:25px;height:19px;font-size:16px;line-height:1;background:#fff;}
.area-table a.detail-link:hover,.area-table a.detail-link:focus {background:#d7e8e6;color:#0f766e;outline:1px solid #0f766e;}

.table-heading {font-size:14px;line-height:20px;font-weight:650;margin:0 0 9px;}
.st-key-indirect_detail [data-testid="stVerticalBlock"] {gap:0.5rem;}
.st-key-indirect_detail [data-testid="stMarkdownContainer"] p {margin:0;}
.st-key-indirect_detail [data-testid="stVerticalBlockBorderWrapper"] {padding:0.45rem 0.75rem;}
.indirect-table th:first-child {width:8%;}
.indirect-table th:nth-child(3) {width:9%;}
.indirect-table th:last-child {width:15%;}
.indirect-table td:nth-child(3) {text-align:center;}
.indirect-table td.indirect-child {padding-left:26px;}
.indirect-table .indirect-group td {background:#e3edf0;font-weight:700;color:#153044;}

.st-key-reference_detail [data-testid="stVerticalBlock"] {gap:0.5rem;}
.st-key-reference_detail [data-testid="stMarkdownContainer"] p {margin:0;}
.st-key-reference_detail [data-testid="stVerticalBlockBorderWrapper"] {padding:0.45rem 0.75rem;}
.ref-params {display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;border:1px solid #dce5eb;background:#f6f8fa;padding:8px;border-radius:5px;}
.ref-params div {padding:3px 7px;}
.ref-params small {font-size:11.5px;color:#526a7b;display:block;}
.ref-params strong {font-size:16px;color:#153044;}
.ref-crew {display:flex;gap:12px;flex-wrap:wrap;padding:7px 0 0;font-size:12px;color:#526a7b;}
.ref-crew b {color:#153044;margin-left:5px;}
.ref-table .ref-group td {background:#e3edf0;color:#153044;font-weight:700;}
.ref-table th {white-space:normal;min-width:55px;}
.pu-table td:nth-child(3) {text-align:left;}
.pu-table td:nth-child(4) {text-align:center;}
.rate-table td:first-child {text-align:left;}
.rate-table td:not(:first-child) {text-align:right;}
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "Inicio"

if "capex_view" not in st.session_state:
    st.session_state.capex_view = "summary"

# Las flechas son botones internos. Envían un evento al mismo WebSocket
# de Streamlit, sin navegar a otra URL ni reiniciar la sesión.
AREA_CSS = """
:host {display:block;font-family:inherit;color:#153044;}
.fx-table td {height:36px;vertical-align:middle;padding:3px 8px;text-align:center!important;}
.fx-table td:first-child {text-align:left!important;}
.fx-table td:nth-child(3) {color:#16704b;font-weight:700;}
.fx-action {font:inherit;font-size:12px;color:#153044;background:#fff;border:1px solid #b6c6d0;border-radius:5px;padding:4px 12px;min-width:120px;cursor:pointer;line-height:18px;}
.fx-action:hover,.fx-action:focus-visible {background:#e1eeed;outline:1px solid #0f766e;}
.fx-locked {color:#986418;font-weight:600;}
.fx-auto {color:#16704b;}

.table-heading {font-size:14px;line-height:20px;font-weight:650;margin:0 0 8px;}
.sys-scroll {overflow-x:auto;}
.sys-table {width:100%;border-collapse:collapse;font-size:12.5px;line-height:16px;font-variant-numeric:tabular-nums;white-space:nowrap;}
.sys-table th {background:#e8eef3;color:#153044;border:1px solid #dce5eb;padding:4px 7px;text-align:center;}
.sys-table td {padding:3px 7px;border:1px solid #dce5eb;text-align:right;}
.sys-table td:nth-child(-n+2) {text-align:left;}
.sys-table tbody tr:nth-child(even) {background:#f6f8fa;}
.area-table .section td {background:#edf2f5;color:#153044;font-weight:700;text-align:center;}
.area-table .subtotal td {background:#e3edf0;color:#153044;font-weight:700;}
.area-table .combined td {background:#e6efe6;color:#24573e;font-weight:700;}
.area-table .project-total td {background:#edf3f5;color:#153044;font-weight:700;}
.area-table .grand-total td {background:#153044;color:#fff;font-weight:750;padding:6px 7px;}
.area-table td:last-child {text-align:center;width:34px;}
.detail-link {display:inline-flex;align-items:center;justify-content:center;border:1px solid #a8bac8;border-radius:5px;color:#153044;width:25px;height:19px;font-size:16px;line-height:1;background:#fff;cursor:pointer;padding:0;}
.detail-link:hover,.detail-link:focus-visible {background:#d7e8e6;color:#0f766e;outline:1px solid #0f766e;}
"""
AREA_JS = """
export default function(component) {
    const { data, parentElement, setTriggerValue } = component;
    const root = parentElement.querySelector('.area-root');
    root.innerHTML = typeof data === 'string' ? data : '';
    const handler = (event) => {
        const button = event.target.closest('button[data-view]');
        if (!button || !root.contains(button)) return;
        event.preventDefault();
        const target = button.dataset.view;
        if (target === 'direct' || target === 'indirect' || /^contract:[0-9]+$/.test(target) || /^sys:[0-9]+$/.test(target) || /^fx:(freeze|unfreeze):(USD|EUR|UF)$/.test(target)) {
            setTriggerValue('navigate', target);
        }
    };
    root.addEventListener('click', handler);
    return () => root.removeEventListener('click', handler);
}
"""
area_table_component = st.components.v2.component(
    "engineering_area_table", html='<div class="area-root"></div>',
    css=AREA_CSS, js=AREA_JS,
)

def on_area_navigation():
    event = st.session_state.get("area_navigation", {})
    target = event.get("navigate")
    if target in ("direct", "indirect"):
        set_capex_view(target)
    elif isinstance(target,str) and target.startswith("contract:"):
        contract=target.split(":",1)[1]
        if contract in project_contract_by_id(st.session_state.get("project", "Proyecto A")):
            st.session_state.active_contract=contract
            set_capex_view("contract")

def on_contract_navigation():
    event=st.session_state.get("contract_navigation", {})
    target=event.get("navigate")
    if isinstance(target,str) and target.startswith("sys:"):
        sys_id=target.split(":",1)[1]
        if sys_id in SYS_BY_ID and st.session_state.get("active_contract") in project_contract_by_id(st.session_state.get("project", "Proyecto A")):
            st.session_state.active_sys=sys_id
            set_capex_view("sys_detail")

def go(page):
    st.session_state.page = page
    reset_capex_view()

def open_project(name):
    if get_project(name):
        st.session_state.project = name
        go("CAPEX")

def back_projects():
    go("Historial de proyectos" if is_archived(st.session_state.get("project","")) else "Proyectos activos")

def on_fx_navigation():
    event = st.session_state.get("fx_navigation", {})
    target = event.get("navigate", "")
    if isinstance(target,str) and target.startswith("fx:"):
        _, action, currency = target.split(":")
        if action in ("freeze","unfreeze") and currency in FX_NAMES:
            update_fx(st.session_state.get("project","Proyecto A"),action,currency)


with st.sidebar:
    st.markdown('<div class="brand"><div class="brandmark">EP</div><div><div class="brandname">Engineering<br>Portal</div><div class="brandversion">V0.1 Alpha</div></div></div>', unsafe_allow_html=True)
    st.caption("ESPACIO DE TRABAJO")
    page = st.session_state.page
    with st.container(key="sidebar_nav", gap=None):
        for entry in PAGES:
            st.button(entry, key=f"nav_{entry}", width="stretch",
                      type="primary" if entry == (("Historial de proyectos" if is_archived(st.session_state.get("project","")) else "Proyectos activos") if page=="CAPEX" else page) else "secondary",
                      on_click=go, args=(entry,))
    st.divider()
    project = st.session_state.get("project","Proyecto A")
    if page == "CAPEX":
        st.caption("CAPEX en consulta" if is_archived(project) else "Proyecto activo")
        st.markdown(f"**{escape(project)}**")
        st.button("Volver a proyectos",key="sidebar_back_projects",icon=":material/arrow_back:",on_click=back_projects,width="stretch")
        st.divider()
    st.markdown("**Usuario 01**")
    st.caption("Perfil de demostración · Sin autenticación")

if not (page == "CAPEX" and st.session_state.capex_view in ("direct", "summary", "indirect", "pu", "rates", "contract", "sys_detail", "bases")):
    st.markdown('<div class="eyebrow">Engineering Portal / V0.1 Alpha</div>', unsafe_allow_html=True)
    st.caption("Ambiente de pruebas · Datos ficticios · Sin conexión a información corporativa")

def project_table():
    rows = [{k:p[k] for k in ("Código","Proyecto","Etapa","Estado","Responsable","Entrega","Avance")} for p in active_projects()]
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    else:
        st.caption("No hay proyectos activos.")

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
    a.metric("Proyectos activos",len(active_projects()))
    b.metric("CAPEX de referencia",DEMO_TOTAL)
    c.metric("Partidas de ejemplo","8")
    d.metric("Estado del portal","Alpha")
    st.subheader("Aplicaciones")
    for col,(name,desc,icon) in zip(st.columns(3),[
        ("Proyectos activos","Cartera y estados de proyecto",":material/folder_open:"),
        ("Historial de proyectos","Estimados aprobados",":material/inventory_2:"),
        ("Análisis","Distribución de costos y Pareto",":material/bar_chart:")
    ]):
        with col:
            with st.container(border=True):
                st.markdown(f"### {icon} {name}")
                st.caption(desc)
                st.button(f"Abrir {name}", key=f"go_{name}",on_click=go,args=(name,),width="stretch")
    st.subheader("Proyectos activos")
    project_table()

elif page in ("Proyectos activos", "Historial de proyectos"):
    historical = page == "Historial de proyectos"
    title, create = st.columns([5,2],vertical_alignment="center")
    with title:
        st.title(page)
    if not historical:
        with create:
            with st.popover("Nuevo proyecto",icon=":material/add:",width="stretch"):
                code = f"PR-{max((int(p['Código'].split('-')[1]) for p in project_records()),default=0)+1:03d}"
                st.caption(f"{code} · Solo datos ficticios")
                with st.form("new_project_form",clear_on_submit=True):
                    name = st.text_input("Nombre del proyecto",max_chars=100,key="new_project_name")
                    stage = st.selectbox("Etapa de ingeniería",["FEL 1 · Conceptual","FEL 2 · Prefactibilidad","FEL 3 · Ingeniería básica","Ingeniería de detalle"],index=2)
                    a,b=st.columns(2)
                    with a:
                        start=st.date_input("Fecha de inicio",value=today_cl(),key="new_project_start")
                    with b:
                        delivery=st.date_input("Fecha de entrega",value=today_cl()+timedelta(days=30),key="new_project_delivery")
                    manager=st.selectbox("Responsable",["Usuario 01","Usuario 02","Usuario 03"])
                    scope=st.text_area("Descripción del alcance",max_chars=500)
                    if st.form_submit_button("Crear proyecto",type="primary",width="stretch"):
                        if not name.strip():
                            st.error("Ingresa un nombre.")
                        elif any(p["Proyecto"].casefold()==name.strip().casefold() for p in project_records()):
                            st.error("Ya existe un proyecto con ese nombre.")
                        elif delivery<start:
                            st.error("La entrega debe ser igual o posterior al inicio.")
                        else:
                            project_records().append({"Código":code,"Proyecto":name.strip(),"Disciplina":"Multidisciplinario","Etapa":stage,"Estado":"Borrador","Inicio":start,"Entrega":delivery,"Responsable":manager,"Avance":0,"Alcance":scope,"Demo":False,"Aprobación":None})
                            st.session_state.project_notice=f"{code} creado."
                            st.rerun()
    st.caption("CAPEX aprobados · Consulta de la revisión archivada" if historical else "Selecciona un proyecto para abrir su Area Summary.")
    for notice in ("project_notice","archive_notice"):
        if notice in st.session_state:
            st.toast(st.session_state.pop(notice),icon=":material/check_circle:")
    records = [p for p in project_records() if (p["Estado"]=="Aprobado")==historical]
    if not records:
        st.info("Todavía no hay CAPEX aprobados." if historical else "No hay proyectos activos.")
    else:
        widths=[3.2,1.45,1.5,1.1,1.4,1.05]
        for c,label in zip(st.columns(widths),["Proyecto","Responsable","Entrega","Avance","Estado","Abrir"]):
            c.markdown(f'<div class="table-heading" style="font-size:12px;">{label}</div>',unsafe_allow_html=True)
        for record in records:
            with st.container(border=True,gap="small"):
                a,b,c,d,e,f=st.columns(widths,vertical_alignment="center")
                with a:
                    st.markdown(f"**{escape(record['Proyecto'])}**")
                    st.caption(f"{record['Código']} · {record['Etapa']} · Rev. 00")
                with b: st.write(record["Responsable"])
                with c:
                    st.write(record["Entrega"].strftime("%d-%m-%Y"))
                    remaining=days_left(record)
                    if historical:
                        st.caption("Archivado "+record["Aprobación"].strftime("%d-%m-%Y"))
                    else:
                        color="#b23d38" if remaining<0 else "#a66b16" if remaining<=5 else "#16704b"
                        label=f"{abs(remaining)} días de atraso" if remaining<0 else f"{remaining} días restantes"
                        st.markdown(f'<span style="font-size:12px;color:{color};">{label}</span>',unsafe_allow_html=True)
                with d:
                    st.progress(record["Avance"],text=f"{record['Avance']}%")
                with e: st.write(record["Estado"])
                with f:
                    st.button("Abrir",icon=":material/arrow_forward:",key=f"open_{record['Código']}",width="stretch",on_click=open_project,args=(record["Proyecto"],))
    st.caption("Datos de demostración · Almacenamiento temporal en la sesión.")


elif page == "CAPEX":
    view = st.session_state.capex_view
    record = get_project(project)
    archived = is_archived(project)
    if not record:
        go("Proyectos activos")
        st.rerun()
    if not record["Demo"]:
        DEMO_TOTAL = "USD 0"
        DIRECT_TOTAL = INDIRECT_TOTAL = SUBTOTAL = CONTINGENCY = PROJECT_TOTAL = RD_TOTAL = 0
        SYS_TOTAL = ("","TOTAL COSTOS DIRECTOS",0,0,0,0,0,0,"0,00%")
        SYS_ROWS = [(r[0],r[1],0,0,0,0,0,0,"0,00%") for r in SYS_ROWS]
        INDIRECT_ROWS = [(r[0],r[1],0) for r in INDIRECT_ROWS]
        INDIRECT_DETAILS = [(g,0,[(label,0) for label,_ in children]) for g,_,children in INDIRECT_DETAILS]

    def context():
        st.caption(f"{project} · Revisión 00 · Moneda USD · Datos ficticios · Solo consulta")

    if view == "summary":
        with st.container(key="area_summary", gap="small"):
            title, create, total = st.columns([4.0, 1.7, 2.1], vertical_alignment="center")
            with title:
                st.markdown('<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Area Summary</h1>', unsafe_allow_html=True)
            with create:
                if not archived:
                    with st.popover("Gestionar contratos", icon=":material/settings:", width="stretch"):
                        st.caption("Solo datos ficticios · Cambios temporales en este proyecto.")
                        action = st.radio("Acción", ["Crear", "Modificar", "Eliminar"], horizontal=True,
                                          key=f"contract_action_{record['Código']}", label_visibility="collapsed")
                        if action == "Crear":
                            st.markdown(f"**Código:** {next_contract_code(project)}")
                            with st.form("new_contract_form", clear_on_submit=True):
                                name = st.text_input("Descripción del contrato", max_chars=120,
                                                     key="new_contract_name", placeholder="Ej.: Paquete de equipos D")
                                if st.form_submit_button("Crear contrato", type="primary", width="stretch"):
                                    name = name.strip()
                                    error = contract_name_error(project, name)
                                    if error:
                                        st.error(error)
                                    elif not archived:
                                        code = next_contract_code(project)
                                        created = dict(st.session_state.get("created_contracts", {}))
                                        created[project] = [*created.get(project, []),
                                                            (code, name, 0, 0, 0, 0, 0, 0, "0,00%")]
                                        st.session_state.created_contracts = created
                                        st.session_state.contract_notice = f"Contrato {code} creado en {project}."
                                        st.rerun()
                        else:
                            available = project_contract_by_id(project)
                            if not available:
                                st.caption("No hay contratos activos para gestionar.")
                            else:
                                code = st.selectbox("Contrato", list(available),
                                                     format_func=lambda key: f"{key} · {available[key][1]}",
                                                     key=f"contract_selected_{record['Código']}_{action}")
                                if action == "Modificar":
                                    with st.form("rename_contract_form"):
                                        name = st.text_input("Nueva descripción", value=available[code][1], max_chars=120,
                                                             key=f"rename_{record['Código']}_{code}")
                                        if st.form_submit_button("Guardar descripción", type="primary", width="stretch"):
                                            name=name.strip()
                                            error=contract_name_error(project,name,ignore=code)
                                            if error:
                                                st.error(error)
                                            elif rename_contract(project,code,name):
                                                st.session_state.contract_notice=f"Contrato {code} modificado."
                                                st.rerun()
                                else:
                                    st.warning("El contrato se retirará del resumen junto con sus partidas. Su código y borradores se conservarán como historial temporal. Los totales de referencia no se recalculan todavía.")
                                    confirmed=st.checkbox(f"Confirmo eliminar el contrato {code}",
                                                          key=f"confirm_remove_{record['Código']}_{code}")
                                    if st.button("Eliminar contrato",icon=":material/delete:",type="primary",
                                                 key="delete_contract",disabled=not confirmed,width="stretch"):
                                        if remove_contract(project,code):
                                            st.session_state.contract_notice=f"Contrato {code} retirado del proyecto."
                                            st.rerun()
            with total:
                if removed_reference_costs(project):
                    st.markdown('<div class="direct-total"><small>CAPEX total · Referencia anterior</small><strong>'+DEMO_TOTAL+'</strong></div>',unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="direct-total"><small>CAPEX total</small><strong>{DEMO_TOTAL}</strong></div>',unsafe_allow_html=True)
            if "contract_notice" in st.session_state:
                st.toast(st.session_state.pop("contract_notice"), icon=":material/check_circle:")
            context()
            with st.container(border=True,gap="small"):
                a,b,c,d=st.columns([1.5,1.65,1.6,1.8],vertical_alignment="center")
                with a:
                    st.markdown(f'<div class="ref-crew" style="padding:0">Entrega</div><strong>{record["Entrega"].strftime("%d-%m-%Y")}</strong>',unsafe_allow_html=True)
                with b:
                    remaining=days_left(record)
                    color="#b23d38" if remaining<0 else "#a66b16" if remaining<=5 else "#16704b"
                    label="Plazo al aprobar" if archived else "Plazo restante"
                    remaining_label=f"{abs(remaining)} días de atraso" if remaining<0 else f"{remaining} días"
                    st.markdown(f'<div class="ref-crew" style="padding:0">{label}</div><strong style="color:{color};">{remaining_label}</strong>',unsafe_allow_html=True)
                with c:
                    st.progress(record["Avance"],text=f'Avance del CAPEX · {record["Avance"]}%')
                with d:
                    if archived:
                        st.markdown("**Aprobado · Solo consulta**")
                    else:
                        with st.popover(record["Estado"],icon=":material/edit_note:",width="stretch"):
                            st.caption("Avance declarado de demostración; no calculado.")
                            statuses=["Borrador","En desarrollo","En revisión"]
                            status=st.selectbox("Estado",statuses,index=statuses.index(record["Estado"]),key=f"status_{record['Código']}")
                            progress=st.slider("Avance (%)",0,100,record["Avance"],key=f"progress_{record['Código']}")
                            if st.button("Guardar estado",key="save_project_state",width="stretch"):
                                update_project(project,status,progress)
                                st.rerun()
                            if record["Estado"]=="En revisión":
                                confirm=st.checkbox("Confirmo archivar esta revisión en solo consulta",key=f"archive_confirm_{record['Código']}")
                                st.button("Aprobar y archivar",key="archive_project",type="primary",disabled=not confirm,width="stretch",on_click=archive_project,args=(project,))
            with st.container(border=True, gap="small"):
                header = """<thead><tr><th rowspan="2">Contrato</th><th rowspan="2">Descripción</th>
                <th colspan="2">Compras directas</th><th>Compras contratista</th>
                <th colspan="2">Construcción</th><th rowspan="2">Total USD</th><th rowspan="2">%</th><th rowspan="2" title="Ver detalle"></th></tr>
                <tr><th>Foráneo USD</th><th>Local USD</th><th>Local USD</th><th>Costo USD</th><th>HH</th></tr></thead>"""
                def link_to(target, label):
                    return f'<button type="button" class="detail-link" data-view="{target}" aria-label="{label}" title="{label}">→</button>'
                def area_row(values, css="", target=None, link_label=""):
                    cells = "".join(f"<td>{number(v) if isinstance(v,int) else escape(str(v))}</td>" for v in values)
                    return f'<tr class="{css}">' + cells + "<td>" + (link_to(target,link_label) if target else "") + "</td></tr>"
                def section(label):
                    return f'<tr class="section"><td colspan="10">{escape(label)}</td></tr>'
                def money_row(label,value,css="",target=None,link_label=""):
                    return area_row(("",label,"","","","","",value,""),css,target,link_label)
                table_rows = section("COSTOS DIRECTOS / CONTRATOS")
                table_rows += "".join(area_row(item,target=f"contract:{item[0]}",link_label=f"Ver contrato {item[0]}") for item in project_contract_rows(project))
                table_rows += area_row(SYS_TOTAL,"subtotal","direct","Ver costos directos por SYS")
                table_rows += section("COSTOS INDIRECTOS")
                table_rows += "".join(money_row(item[1], item[2]) for item in INDIRECT_ROWS)
                table_rows += money_row("TOTAL COSTOS INDIRECTOS", INDIRECT_TOTAL,"subtotal","indirect","Ver costos indirectos")
                table_rows += money_row("TOTAL COSTOS DIRECTOS E INDIRECTOS",SUBTOTAL,"combined")
                table_rows += money_row("Contingencia",CONTINGENCY)
                table_rows += money_row("TOTAL COSTOS DEL PROYECTO",PROJECT_TOTAL,"project-total")
                table_rows += money_row("TOTAL COSTOS EQUIPAMIENTOS I+D",RD_TOTAL)
                table_rows += money_row("CAPEX TOTAL",PROJECT_TOTAL+RD_TOTAL,"grand-total")
                markup = ('<div class="table-heading">Resumen por contratos y costos indirectos</div>'
                          '<div class="sys-scroll"><table class="sys-table area-table">'+header+"<tbody>"+table_rows+"</tbody></table></div>")
                area_table_component(key="area_navigation",data=markup,on_navigate_change=on_area_navigation)
                if removed_reference_costs(project):
                    st.warning("Se retiraron contratos con importes de ejemplo. Los subtotales y porcentajes son referencias anteriores y están pendientes de recalcular.")
                else:
                    st.caption("Datos de demostración · Importes estáticos; sin motor de cálculo.")
            a,b,c,d = st.columns(4)
            with a:
                st.button("Registro de partidas", icon=":material/list_alt:", key="open_partidas",
                          on_click=set_capex_view, args=("partidas",), width="stretch")
            with b:
                st.button("PU", icon=":material/price_check:", key="open_pu",
                          on_click=set_capex_view, args=("pu",), width="stretch")
            with c:
                st.button("Rates & Totals", icon=":material/request_quote:", key="open_rates",
                          on_click=set_capex_view, args=("rates",), width="stretch")
            with d:
                st.button("Bases y supuestos", icon=":material/description:", key="open_bases",
                          on_click=set_capex_view, args=("bases",), width="stretch")
    else:
        if view not in ("direct", "indirect", "pu", "rates", "contract", "sys_detail", "bases"):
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
                    header = """<thead><tr><th rowspan="2">SYS</th><th rowspan="2">Descripción</th>
                    <th colspan="2">Compras directas</th><th>Compras contratista</th>
                    <th colspan="2">Construcción</th><th rowspan="2">Total USD</th><th rowspan="2">%</th></tr>
                    <tr><th>Foráneo USD</th><th>Local USD</th><th>Local USD</th><th>Costo USD</th><th>HH</th></tr></thead>"""
                    def html_row(values):
                        return "<tr>" + "".join(f"<td>{number(v) if isinstance(v,int) else v}</td>" for v in values) + "</tr>"
                    markup = ('<div class="table-heading">Resumen por sistema (SYS)</div>'
                              '<div class="sys-scroll"><table class="sys-table">' + header + "<tbody>"
                              + "".join(html_row(r) for r in SYS_ROWS) + "</tbody><tfoot>"
                              + html_row(SYS_TOTAL) + "</tfoot></table></div>")
                    st.markdown(markup, unsafe_allow_html=True)
                    if removed_reference_costs(project):
                        st.warning("Resumen SYS de referencia anterior: no refleja las bajas de contratos hasta implementar el motor de cálculo.")
                    else:
                        st.caption("Datos de demostración · Importes, HH y porcentajes ficticios.")
        elif view == "contract":
            contract=st.session_state.get("active_contract","001")
            info=project_contract_by_id(project)[contract]
            with st.container(key="reference_detail",gap="small"):
                back,title,total=st.columns([1.0,5.0,2.0],vertical_alignment="center")
                with back:
                    st.button("Volver",icon=":material/arrow_back:",key="back_summary",
                              help="Volver a Area Summary",on_click=reset_capex_view,width="stretch")
                with title:
                    st.markdown(f'<h1 class="direct-title" style="padding:0;margin:0;font-size:26px;">{escape(contract)} · {escape(info[1])}</h1>',unsafe_allow_html=True)
                with total:
                    st.markdown(f'<div class="direct-total"><small>Total contrato</small><strong>{usd(info[7])}</strong></div>',unsafe_allow_html=True)
                context()
                with st.container(border=True,gap="small"):
                    header="""<thead><tr><th rowspan="2">SYS</th><th rowspan="2">Descripción</th>
                    <th rowspan="2">Cantidad</th><th rowspan="2">Unidad</th>
                    <th colspan="2">Compras directas</th><th>Compras contratista</th>
                    <th colspan="3">Construcción</th><th rowspan="2">Total USD</th><th rowspan="2" title="Ver partidas"></th></tr>
                    <tr><th>Foráneo USD</th><th>Local USD</th><th>Local USD</th><th>Costo USD</th>
                    <th>Manhours (USGC)</th><th>Horas hombre</th></tr></thead>"""
                    def contract_cells(r):
                        return (r[0],r[1],"","",r[2],r[3],r[4],r[5],"",r[6],r[7])
                    def contract_row(values, target=None, css=""):
                        cells="".join(f"<td>{number(v) if isinstance(v,int) else escape(str(v))}</td>" for v in values)
                        control=f'<button type="button" class="detail-link" data-view="sys:{target}" aria-label="Abrir SYS {target}" title="Abrir SYS {target}">→</button>' if target else ""
                        return f'<tr class="{css}">'+cells+"<td>"+control+"</td></tr>"
                    body="".join(contract_row(contract_cells(row),row[0]) for row in contract_sys_rows(contract))
                    total_row=("", "TOTAL COSTOS DIRECTOS","","",info[2],info[3],info[4],info[5],"",info[6],info[7])
                    body+=contract_row(total_row,css="subtotal")
                    markup=('<div class="table-heading">Resumen del contrato por sistema (SYS)</div>'
                            '<div class="sys-scroll"><table class="sys-table area-table">'+header+"<tbody>"+body+"</tbody></table></div>")
                    area_table_component(key="contract_navigation",data=markup,on_navigate_change=on_contract_navigation)
                    st.caption("Datos ficticios · Selecciona un SYS para abrir su registro de partidas. Los importes aún no se recalculan.")
        elif view == "sys_detail":
            contract=st.session_state.get("active_contract","001")
            sys_id=st.session_state.get("active_sys","10")
            sys_row=next(row for row in contract_sys_rows(contract) if row[0]==sys_id)
            with st.container(key="reference_detail",gap="small"):
                back,title,total=st.columns([1.0,5.0,2.0],vertical_alignment="center")
                with back:
                    st.button("Volver",icon=":material/arrow_back:",key="back_contract",
                              help="Volver al contrato",on_click=set_capex_view,args=("contract",),width="stretch")
                with title:
                    st.markdown(f'<h1 class="direct-title" style="padding:0;margin:0;font-size:26px;">SYS {sys_id} · {escape(sys_row[1])}</h1>',unsafe_allow_html=True)
                with total:
                    st.markdown(f'<div class="direct-total"><small>Total SYS de referencia</small><strong>{usd(sys_row[7])}</strong></div>',unsafe_allow_html=True)
                st.caption(f"{project} · Contrato {contract} · Revisión 00 · "+("Solo consulta · Aprobado" if archived else "Ingreso de datos ficticios"))
                draft_key=(project,contract,sys_id)
                if "sys_drafts" not in st.session_state:
                    st.session_state.sys_drafts={}
                if "sys_draft_versions" not in st.session_state:
                    st.session_state.sys_draft_versions={}
                draft_version=st.session_state.sys_draft_versions.get(draft_key,0)
                draft=st.session_state.sys_drafts.get(draft_key)
                initial=pd.DataFrame(example_parts(contract,sys_id),columns=PART_COLUMNS)
                if draft is not None:
                    initial=pd.DataFrame(draft,columns=PART_COLUMNS)
                for c in PART_COLUMNS:
                    if c not in ("Descripción","Unidad","Moneda"):
                        initial[c]=pd.to_numeric(initial[c],errors="coerce").astype(float)
                with st.container(border=True,gap="small"):
                    st.markdown('<div class="table-heading">Partidas del sistema</div>',unsafe_allow_html=True)
                    editor=st.data_editor(initial,
                        key=f"sys_editor_{project}_{contract}_{sys_id}_{draft_version}",width="stretch",hide_index=True,
                        num_rows="fixed" if archived else "dynamic",row_height=30,disabled=True if archived else ["Total USD (ref.)"],
                        column_config={
                            "Descripción":st.column_config.TextColumn(required=True,width="large"),
                            "Cantidad":st.column_config.NumberColumn(min_value=0.0,required=True),
                            "Unidad":st.column_config.SelectboxColumn(options=UNITS,required=True),
                            "Moneda":st.column_config.SelectboxColumn(options=CURRENCIES,required=True,default="USD"),
                            **{c:st.column_config.NumberColumn(min_value=0.0,format="localized") for c in PART_COLUMNS[4:10]},
                            "Total USD (ref.)":st.column_config.NumberColumn(format="localized"),
                        })
                    if not archived and st.button("Guardar borrador de sesión",icon=":material/save:",key="save_sys",type="primary"):
                        if editor.empty or (editor["Descripción"].fillna("").str.strip().ne("").all()
                                            and editor["Unidad"].isin(UNITS).all()
                                            and editor["Moneda"].isin(CURRENCIES).all()
                                            and editor["Cantidad"].notna().all()):
                            st.session_state.sys_drafts[draft_key]=editor.to_dict("records")
                            st.session_state.sys_draft_versions[draft_key]=draft_version+1
                            st.session_state.sys_saved_notice=draft_key
                            st.rerun()
                        else:
                            st.warning("Completa descripción, cantidad, unidad y moneda en cada partida.")
                    if st.session_state.get("sys_saved_notice")==draft_key:
                        st.success("Borrador guardado temporalmente en esta sesión.")
                        del st.session_state.sys_saved_notice
                    st.caption("Importes en la moneda de origen seleccionada. Los totales USD son referencias fijas: no se recalculan. El borrador no se guarda en una base de datos ni se comparte.")
        elif view == "indirect":
            with st.container(key="indirect_detail", gap="small"):
                back, title, total = st.columns([1.0, 4.5, 2.3], vertical_alignment="center")
                with back:
                    st.button("Volver", icon=":material/arrow_back:", key="back_summary",
                              help="Volver a Area Summary", on_click=reset_capex_view, width="stretch")
                with title:
                    st.markdown('<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Costos indirectos</h1>', unsafe_allow_html=True)
                with total:
                    st.markdown(f'<div class="direct-total"><small>Total costos indirectos</small><strong>{usd(INDIRECT_TOTAL)}</strong></div>',unsafe_allow_html=True)
                context()
                with st.container(border=True, gap="small"):
                    header = '<thead><tr><th>SYS</th><th>Descripción</th><th>Unidad</th><th>Total USD</th></tr></thead>'
                    body = ""
                    for group, group_total, children in INDIRECT_DETAILS:
                        body += f'<tr class="indirect-group"><td></td><td>{escape(group)}</td><td></td><td>{number(group_total)}</td></tr>'
                        for label, cost in children:
                            body += f'<tr><td></td><td class="indirect-child">{escape(label)}</td><td>gl</td><td>{number(cost)}</td></tr>'
                    footer = f'<tfoot><tr><td></td><td>SUBTOTAL COSTOS INDIRECTOS</td><td></td><td>{number(INDIRECT_TOTAL)}</td></tr></tfoot>'
                    markup = ('<div class="table-heading">Detalle por concepto</div>'
                              '<div class="sys-scroll"><table class="sys-table indirect-table">' + header + "<tbody>" + body + "</tbody>" + footer + "</table></div>")
                    st.markdown(markup,unsafe_allow_html=True)
                    st.caption("Datos ficticios · La contingencia se presenta por separado en Area Summary.")
        elif view in ("pu", "rates"):
            with st.container(key="reference_detail",gap="small"):
                back,title,unit = st.columns([1.0,4.5,2.3],vertical_alignment="center")
                with back:
                    st.button("Volver",icon=":material/arrow_back:",key="back_summary",
                              help="Volver a Area Summary",on_click=reset_capex_view,width="stretch")
                with title:
                    heading = "PU · Precios unitarios" if view=="pu" else "Rates &amp; Totals"
                    st.markdown(f'<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">{heading}</h1>',unsafe_allow_html=True)
                with unit:
                    units = "CLP / HH" if view=="rates" else "CLP"
                    st.markdown(f'<div class="direct-total"><small>Moneda de referencia</small><strong>{units}</strong></div>',unsafe_allow_html=True)
                st.caption(f"{project} · Revisión 00 · Datos ficticios · Solo consulta")
                def cells(values):
                    return "".join(f"<td>{number(x) if isinstance(x,int) else escape(str(x))}</td>" for x in values)
                if view == "pu":
                    with st.container(border=True,gap="small"):
                        parameters = [
                            ("Factor equipos y herramientas","2,00%"),
                            ("Factor utilidad compras contratista","5,00%"),
                            ("Dólar / CLP", number(fx_applied(project,"USD"))),
                            ("Euro / CLP", number(fx_applied(project,"EUR"))),
                            ("UF / CLP", number(fx_applied(project,"UF"))),
                        ]
                        factors = '<div class="ref-params">'+"".join(f'<div><small>{escape(k)}</small><strong>{escape(v)}</strong></div>' for k,v in parameters)+"</div>"
                        crews = '<div class="ref-crew"><span>Civil (S) <b>10.400 CLP/HH</b></span><span>Mecánica (M) <b>13.000 CLP/HH</b></span><span>Electricidad / control (E) <b>13.000 CLP/HH</b></span></div>'
                        st.markdown('<div class="table-heading">Parámetros de referencia</div>'+factors+crews,unsafe_allow_html=True)
                    with st.container(border=True,gap="small"):
                        header = """<thead><tr><th rowspan="2">CODE</th><th rowspan="2">ESP</th>
                        <th rowspan="2">DESCRIPCIÓN</th><th rowspan="2">UNIDAD</th>
                        <th colspan="2">DIRECT PURCHASE</th><th>CONTRACTOR PURCHASE</th>
                        <th colspan="4">LABOR COST</th><th rowspan="2">PRECIO UNITARIO</th></tr>
                        <tr><th>Foráneo</th><th>Local</th><th>Local</th><th>Equipos / herramientas</th>
                        <th>Tarifa</th><th>HH</th><th>Mano de obra</th></tr></thead>"""
                        body = ""
                        for group,rows in PU_GROUPS:
                            body += f'<tr class="ref-group"><td colspan="12">{escape(group)}</td></tr>'
                            body += "".join("<tr>"+cells(r)+"</tr>" for r in rows)
                        st.markdown('<div class="table-heading">Catálogo de precios unitarios</div>'
                                    '<div class="sys-scroll"><table class="sys-table ref-table pu-table">'+header+"<tbody>"+body+"</tbody></table></div>",unsafe_allow_html=True)
                        st.caption("Catálogo ilustrativo y parcial · Moneda CLP · Las cotizaciones muestran la selección de Bases y supuestos; el catálogo aún no se recalcula.")
                else:
                    with st.container(border=True,gap="small"):
                        header = """<thead><tr><th rowspan="2">Disciplina</th><th rowspan="2">Base Rate</th>
                        <th rowspan="2">Social Charges</th><th colspan="6">Additional Costs</th>
                        <th rowspan="2">Small Tools</th><th rowspan="2">Total Direct Labor<br>CLP / HH</th></tr>
                        <tr><th>Housing</th><th>Zone</th><th>Mob/Demob &amp; Travel</th><th>Food</th>
                        <th>Consumables / Safety</th><th>Office Supplies</th></tr></thead>"""
                        percentage_row = ("(% de la base)","—","30%","0%","0%","0%","0%","0%","0%","0%","—")
                        body = '<tr class="ref-group">'+cells(percentage_row)+'</tr>'
                        body += "".join("<tr>"+cells(row)+"</tr>" for row in WAGE_ROWS)
                        st.markdown('<div class="table-heading">Table 1 · Labour Charge Out Rate — Direct Costs</div>'
                                    '<div class="sys-scroll"><table class="sys-table ref-table rate-table">'+header+"<tbody>"+body+"</tbody></table></div>",unsafe_allow_html=True)
                    with st.container(border=True,gap="small"):
                        result_rows = [("TOTAL CIVIL WAGE RATE","10.400","10,40"),("TOTAL MECHANICAL WAGE RATE","13.000","13,00"),("Tarifa media de referencia","11.700","11,70")]
                        body = "".join('<tr class="'+("ref-group" if i==2 else "")+'">'+cells(row)+'</tr>' for i,row in enumerate(result_rows))
                        st.markdown('<div class="table-heading">Tarifas de referencia</div><div class="sys-scroll">'
                                    '<table class="sys-table ref-table"><thead><tr><th>Concepto</th><th>CLP / HH</th><th>USD / HH</th></tr></thead><tbody>'+body+'</tbody></table></div>',unsafe_allow_html=True)
                        st.caption("Valores estáticos con un dólar ficticio de CLP 1.000. Tabla 2 y motor de cálculo pendientes de definición.")
        elif view == "partidas":
            st.title("Registro de partidas")
            st.caption(f"{project} · Revisión 00 · Moneda USD · "+("Solo consulta · Aprobado" if archived else "Ejemplo de ingreso"))
            st.caption("Edición demostrativa de cantidades y precios. No se recalculan los resúmenes.")
            discipline=st.selectbox("Filtrar por disciplina",["Todas"]+sorted(SUMMARY["Disciplina"].tolist()))
            table=pd.DataFrame(ROWS if record["Demo"] else [],columns=COLUMNS)
            if discipline!="Todas":
                table=table[table["Disciplina"]==discipline].reset_index(drop=True)
            st.data_editor(table,hide_index=True,width="stretch",disabled=True if archived else ["Código","Disciplina","Partida","Unidad","Total USD ilustrativo"],key=f"editor_{project}_{discipline}",
                column_config={"Cantidad":st.column_config.NumberColumn(min_value=0),"P. unitario USD":st.column_config.NumberColumn(min_value=0,format="dollar"),"Total USD ilustrativo":st.column_config.NumberColumn(format="dollar")})
            st.caption("Cambios temporales de la sesión. No se guardan ni se comparten con otros usuarios.")
        elif view == "bases":
            with st.container(key="reference_detail", gap="small"):
                back, title, unit = st.columns([1.0,5.0,2.0], vertical_alignment="center")
                with back:
                    st.button("Volver", icon=":material/arrow_back:", key="back_summary",
                              on_click=reset_capex_view, width="stretch")
                with title:
                    st.markdown('<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Bases y supuestos</h1>', unsafe_allow_html=True)
                with unit:
                    st.markdown('<div class="direct-total"><small>Moneda del estimado</small><strong>USD</strong></div>', unsafe_allow_html=True)
                st.caption(f"{project} · Revisión 00 · Datos ficticios · Parámetros de sesión")
                with st.container(border=True, gap="small"):
                    heading, refresh = st.columns([5,2], vertical_alignment="center")
                    with heading:
                        st.markdown('<div class="table-heading">Tipos de cambio</div>', unsafe_allow_html=True)
                        st.caption(f"Fuente de demostración · Muestra {fx_settings(project)['sample']+1:02d}")
                    with refresh:
                        st.button("Actualizar referencias", icon=":material/refresh:", key="fx_refresh",
                                  width="stretch", disabled=archived, on_click=update_fx, args=(project,"refresh"),
                                  help="Alterna entre cotizaciones ficticias para probar el comportamiento.")
                    settings = fx_settings(project)
                    body = ""
                    for currency,name in FX_NAMES.items():
                        frozen=settings["frozen"].get(currency)
                        mode=f'<span class="fx-locked">Congelado · Muestra {frozen["sample"]+1:02d}</span>' if frozen else '<span class="fx-auto">Automático (simulado)</span>'
                        action="" if archived else f'<button class="fx-action" type="button" data-view="fx:{"unfreeze" if frozen else "freeze"}:{currency}">{"Descongelar" if frozen else "Congelar valor"}</button>'
                        body+=f'<tr><td><b>{currency}</b> · {escape(name)}</td><td>{number(fx_reference(project)[currency])}</td><td>{number(fx_applied(project,currency))}</td><td>{mode}</td><td>{action or "—"}</td></tr>'
                    markup='<div class="sys-scroll"><table class="sys-table fx-table"><thead><tr><th>Moneda / unidad</th><th>Referencia CLP</th><th>Aplicado CLP</th><th>Modalidad</th><th>Acción</th></tr></thead><tbody>'+body+'</tbody></table></div>'
                    area_table_component(key="fx_navigation",data=markup,on_navigate_change=on_fx_navigation)
                    st.caption("Valores por 1 USD, 1 EUR o 1 UF, expresados en CLP. Actualizar referencias no modifica los valores congelados. No hay consulta real ni conversión de importes todavía.")
                with st.container(border=True,gap="small"):
                    st.markdown('<div class="table-heading">Parámetros del estimado</div>',unsafe_allow_html=True)
                    parameters = [
                        ("Escenario","Estimado de demostración"),
                        ("Moneda base","USD"),
                        ("Revisión","00"),
                        ("Equipos y herramientas","2,00%"),
                        ("Utilidad compras contratista","5,00%"),
                        ("Contingencia",usd(CONTINGENCY)+" (referencia fija)"),
                        ("Método de cálculo","Pendiente de implementación según instructivo"),
                    ]
                    body = "".join(f"<tr><td>{escape(k)}</td><td>{escape(v)}</td></tr>" for k,v in parameters)
                    st.markdown('<div class="sys-scroll"><table class="sys-table ref-table"><thead><tr><th>Concepto</th><th>Referencia</th></tr></thead><tbody>'+body+'</tbody></table></div>',unsafe_allow_html=True)
                    st.caption("Factores ilustrativos de solo consulta. La selección de cotizaciones se conserva por proyecto durante la sesión; sin persistencia ni motor de cálculo.")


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
