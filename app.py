"""Engineering Portal V0.1 Alpha · Ajuste 14 · Datos sintéticos.
Supuestos de demostración
- Filtro por entrega inclusiva. Una revisión conserva código y copia borradores,
  contratos, responsables y tipos de cambio. Reinicia incidencias y aprobación.
- Los responsables SYS prevalecen sobre el contrato. Las cotizaciones son
  nombres de archivos simulados. La completitud solo informa.
- La emisión exige cerrar errores y justificar warnings. La aprobación exige
  además estado En revisión y validación técnica de la versión vigente.
- Análisis y fórmulas son ejemplos fijos. Los textos libres y nombres técnicos
  se conservan en su idioma de origen. Todo se pierde al cerrar la sesión.
"""

import streamlit as st
import pandas as pd
import altair as alt
from html import escape
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="Engineering Portal", page_icon=":material/domain:", layout="wide", initial_sidebar_state="expanded"
)

PAGES = [
    "Inicio",
    "Proyectos activos",
    "Historial de proyectos",
    "Análisis",
    "Reportes",
    "Usuarios",
    "Configuración",
]
PROJECTS = [
    {
        "Código": "PR-001",
        "Proyecto": "Proyecto A",
        "Disciplina": "Multidisciplinario",
        "Etapa": "Ingeniería básica",
        "Estado": "En desarrollo",
    },
    {
        "Código": "PR-002",
        "Proyecto": "Proyecto B",
        "Disciplina": "Multidisciplinario",
        "Etapa": "Conceptual",
        "Estado": "Borrador",
    },
    {
        "Código": "PR-003",
        "Proyecto": "Proyecto C",
        "Disciplina": "Multidisciplinario",
        "Etapa": "Ingeniería básica",
        "Estado": "En revisión",
    },
]


def today_cl():
    return datetime.now(ZoneInfo("America/Santiago")).date()


def project_records():
    if "project_records" not in st.session_state:
        today = today_cl()
        st.session_state.project_records = [
            {
                **p,
                "Inicio": today - timedelta(days=12 + i * 3),
                "Entrega": today + timedelta(days=[31, 5, 12][i]),
                "Responsable": f"Usuario 0{i+1}",
                "Avance": [65, 0, 85][i],
                "Alcance": "Estimado de demostración",
                "Demo": True,
                "Aprobación": None,
            }
            for i, p in enumerate(PROJECTS)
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
    if not record or record["Estado"] != "En revisión" or not valid(name):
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
    ["01.01", "Civil", "Movimiento de tierras", "m³", 1200, 25, 30000],
    ["01.02", "Civil", "Fundaciones", "m³", 240, 450, 108000],
    ["02.01", "Mecánica", "Equipo de proceso A", "un", 2, 180000, 360000],
    ["02.02", "Mecánica", "Tuberías", "m", 450, 160, 72000],
    ["03.01", "Electricidad", "Transformador", "un", 1, 85000, 85000],
    ["03.02", "Electricidad", "Canalizaciones", "m", 800, 45, 36000],
    ["04.01", "Instrumentación", "Instrumentos de campo", "un", 24, 1750, 42000],
    ["05.01", "Montaje", "Servicios de montaje", "gl", 1, 127000, 127000],
]
COLUMNS = ["Código", "Disciplina", "Partida", "Unidad", "Cantidad", "P. unitario USD", "Total USD ilustrativo"]
# Datos fijos para diseño: no constituyen motor de estimación ni se recalculan.
SUMMARY = pd.DataFrame(
    {
        "Disciplina": ["Mecánica", "Civil", "Montaje", "Electricidad", "Instrumentación"],
        "USD": [432000, 138000, 127000, 121000, 42000],
    }
)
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
    return (CONTRACT_ROWS if record and record["Demo"] else []) + st.session_state.get(
        "created_contracts", {}
    ).get(project, [])


def project_contract_rows(project):
    removed = st.session_state.get("removed_contracts", {}).get(project, {})
    names = st.session_state.get("contract_names", {}).get(project, {})
    return [
        (r[0], names.get(r[0], r[1]), *r[2:]) for r in all_project_contract_rows(project) if r[0] not in removed
    ]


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
    return any(
        any(r[i] != 0 for i in range(2, 8))
        for r in st.session_state.get("removed_contracts", {}).get(project, {}).values()
    )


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
        updated["frozen"][currency] = {"value": fx_reference(project)[currency], "sample": current["sample"]}
    elif action == "unfreeze":
        updated["frozen"].pop(currency, None)
    projects[project] = updated
    st.session_state.project_fx = projects


PART_COLUMNS = [
    "Descripción",
    "Cantidad",
    "Unidad",
    "Moneda",
    "Compra foránea",
    "Compra local",
    "Compra contratista",
    "Construcción",
    "Manhours (USGC)",
    "Horas hombre",
    "Total USD (ref.)",
]


def contract_sys_rows(contract):
    record = get_project(st.session_state.get("project", "Proyecto A"))
    assigned = CONTRACT_SYS.get(contract, ()) if record and record["Demo"] else ()
    return [r if r[0] in assigned else (r[0], r[1], 0, 0, 0, 0, 0, 0, "0,00%") for r in SYS_ROWS]


def example_parts(contract, sys_id, source=None):
    record = get_project(source or st.session_state.get("project", "Proyecto A"))
    if not record or not record["Demo"]:
        return []
    if (contract, sys_id) == ("001", "10"):
        return [
            ["Hormigón de fundaciones", 100.0, "m³", "USD", 0.0, 10000.0, 12000.0, 28000.0, 0.0, 700.0, 50000.0],
            ["Acero de refuerzo", 5000.0, "kg", "USD", 0.0, 0.0, 10000.0, 25000.0, 0.0, 700.0, 35000.0],
            ["Moldajes", 200.0, "m²", "USD", 0.0, 0.0, 6000.0, 27000.0, 0.0, 600.0, 33000.0],
            ["Rellenos compactados", 500.0, "m³", "USD", 0.0, 0.0, 0.0, 20000.0, 0.0, 400.0, 20000.0],
        ]
    if sys_id in CONTRACT_SYS.get(contract, ()):
        r = SYS_BY_ID[sys_id]
        return [
            [
                r[1],
                1.0,
                "gl",
                "USD",
                float(r[2]),
                float(r[3]),
                float(r[4]),
                float(r[5]),
                0.0,
                float(r[6]),
                float(r[7]),
            ]
        ]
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
    (
        "Fletes y seguros",
        15000,
        [
            ("Equipos importados (flete y seguro)", 10000),
            ("Transporte terrestre nacional (flete)", 5000),
        ],
    ),
    (
        "Permisos",
        10000,
        [
            ("Solicitud y tramitación para transformador", 1000),
            ("Declaración TE1 de instalaciones eléctricas interiores", 1500),
            ("Permiso en Dirección de Obras", 1000),
            ("Permiso de edificación de obra nueva", 3000),
            ("Permiso de demolición", 500),
            ("Expediente de permiso de edificación (proyecto estructural)", 1800),
            ("Arancel de proyecto sanitario", 200),
            ("Recepción sanitaria", 200),
            ("Elaboración de proyecto sanitario", 800),
        ],
    ),
    (
        "Estudios complementarios",
        5000,
        [
            ("Estudios geotécnicos / mecánica de suelos / calicatas", 3000),
            ("Análisis físico-bioquímico del agua", 1200),
            ("Prueba de bombeo", 800),
        ],
    ),
    (
        "Ingeniería",
        35000,
        [
            ("Ingeniería de detalle local", 35000),
        ],
    ),
    (
        "Administración de proyecto",
        35000,
        [
            ("Administración y oficinas temporales", 5000),
            ("Administración de ingeniería, adquisiciones y construcción", 30000),
        ],
    ),
    (
        "Otros",
        10000,
        [
            ("Instalación de faena", 7000),
            ("Repuestos", 3000),
        ],
    ),
]

# Catálogo PU ilustrativo en CLP; valores estáticos, no enlazados al CAPEX.
# SYS, ESP, descripción, unidad, compra foránea, local, contratista,
# equipos/herramientas, tarifa, HH, mano de obra, precio unitario.
PU_GROUPS = [
    (
        "COMUNICACIONES · 88",
        [
            ("88", "E", "Canalización PVC", "un", 0, 0, 5000, 100, 13000, "0,50", 6500, 11600),
            ("88", "E", "Caja de conexiones", "un", 0, 0, 18000, 360, 13000, "1,00", 13000, 31360),
            ("88", "E", "Gabinete de comunicaciones", "un", 0, 420000, 0, 0, 13000, "4,00", 52000, 472000),
            ("88", "E", "Cable de red industrial", "m", 0, 1800, 0, 0, 13000, "0,10", 1300, 3100),
            ("88", "E", "Antena inalámbrica", "un", 0, 95000, 0, 0, 13000, "2,00", 26000, 121000),
            ("88", "E", "Pruebas de comunicaciones", "gl", 0, 0, 0, 0, 13000, "8,00", 104000, 104000),
        ],
    ),
    (
        "EQUIPAMIENTO DE PRODUCCIÓN · 96",
        [
            ("96", "M", "Equipo de proceso", "un", 12000000, 0, 0, 0, 13000, "16,00", 208000, 12208000),
            ("96", "M", "Compresor industrial", "un", 0, 2900000, 0, 0, 13000, "8,00", 104000, 3004000),
            ("96", "M", "Secador de aire", "un", 0, 900000, 0, 0, 13000, "4,00", 52000, 952000),
            ("96", "M", "Mesa de trabajo", "un", 0, 250000, 0, 0, 13000, "1,00", 13000, 263000),
            ("96", "M", "Estantería metálica", "un", 0, 160000, 0, 0, 13000, "2,00", 26000, 186000),
            ("96", "M", "Puesta en marcha y capacitación", "gl", 0, 0, 0, 0, 13000, "24,00", 312000, 312000),
        ],
    ),
    (
        "INSTRUMENTACIÓN Y CONTROL · 95",
        [
            ("95", "E", "Tablero de control", "un", 0, 850000, 0, 0, 13000, "8,00", 104000, 954000),
            ("95", "E", "Sensor industrial", "un", 0, 125000, 0, 0, 13000, "2,00", 26000, 151000),
            ("95", "E", "Configuración de control", "gl", 0, 0, 0, 0, 13000, "12,00", 156000, 156000),
        ],
    ),
]
# Rates & Totals, tabla de referencia. No constituyen tarifas reales.
WAGE_ROWS = [
    ("Tarifa de cuadrilla civil / hormigón", 8000, 2400, 0, 0, 0, 0, 0, 0, 0, 10400),
    ("Tarifa de cuadrilla mecánica / electricidad y control", 10000, 3000, 0, 0, 0, 0, 0, 0, 0, 13000),
]


def number(value):
    return f"{value:,}".replace(",", ".")


def usd(value):
    return f"USD {number(value)}"


def set_capex_view(view):
    st.session_state.capex_view = view


def reset_capex_view():
    set_capex_view("summary")


# Incidencias estrictamente ficticias para validar el diseño de Console.
DEMO_ISSUES = [
    ("E01", "Error", "001", "10", "Hormigón de fundaciones", "Precio pendiente de verificación (simulación)"),
    ("E02", "Error", "003", "50", "Equipos mecánicos", "Respaldo obligatorio pendiente (simulación)"),
    ("W01", "Warning", "001", "10", "Acero de refuerzo", "Cotización por revisar (simulación)"),
]


def saved_parts(project, contract, sys_id):
    draft = st.session_state.get("sys_drafts", {}).get((project, contract, sys_id))
    return pd.DataFrame(example_parts(contract, sys_id, project) if draft is None else draft, columns=PART_COLUMNS)


def open_issues(project):
    record = get_project(project)
    if not record or not record["Demo"] or is_archived(project):
        return []
    resolved = st.session_state.get("resolved_issues", {}).get(project, [])
    active = project_contract_by_id(project)
    return [
        i
        for i in DEMO_ISSUES
        if i[0] not in resolved
        and i[2] in active
        and i[4] in saved_parts(project, i[2], i[3])["Descripción"].tolist()
    ]


def resolve_demo_issue(project, code, reason=""):
    issue = next((i for i in open_issues(project) if i[0] == code), None)
    if not issue or issue[1] == "Warning" and not reason.strip():
        return
    S.history.setdefault(project, []).append(
        {
            "Fecha": str(today_cl()),
            "ID": code,
            "Contrato": issue[2],
            "SYS": issue[3],
            "Partida": issue[4],
            "Justificación": reason or "Resuelta · Demo",
        }
    )
    S.technical.pop(project, None)
    if is_archived(project):
        return
    resolved = dict(st.session_state.get("resolved_issues", {}))
    resolved[project] = [*resolved.get(project, []), code]
    st.session_state.resolved_issues = resolved


def reset_demo_issues(project):
    if is_archived(project):
        return
    resolved = dict(st.session_state.get("resolved_issues", {}))
    resolved[project] = []
    st.session_state.resolved_issues = resolved


def validation_state(project):
    issues = open_issues(project)
    errors = sum(i[1] == "Error" for i in issues)
    warnings = sum(i[1] == "Warning" for i in issues)
    return errors, warnings, ("#b42332" if errors else "#9a650c" if warnings else "#16704b")


def open_overlay(view):
    stack = list(st.session_state.get("capex_overlay_stack", []))
    stack.append(
        (
            st.session_state.capex_view,
            st.session_state.get("active_contract"),
            st.session_state.get("active_sys"),
            st.session_state.get("focus_issue"),
        )
    )
    st.session_state.capex_overlay_stack = stack
    set_capex_view(view)


def close_overlay():
    stack = list(st.session_state.get("capex_overlay_stack", []))
    if not stack:
        reset_capex_view()
        return
    view, contract, sys_id, focus = stack.pop()
    st.session_state.focus_issue = focus
    st.session_state.issue_return = bool(focus)
    st.session_state.capex_overlay_stack = stack
    if contract is not None:
        st.session_state.active_contract = contract
    if sys_id is not None:
        st.session_state.active_sys = sys_id
    set_capex_view(view)


def open_issue(contract, sys_id, issue):
    open_overlay("sys_detail")
    st.session_state.active_contract = contract
    st.session_state.active_sys = sys_id
    st.session_state.focus_issue = issue
    st.session_state.issue_return = True


def back_from_sys():
    if (
        st.session_state.get("capex_overlay_stack")
        and st.session_state.capex_overlay_stack[-1][0] == "console"
        and st.session_state.pop("issue_return", False)
    ):
        st.session_state.pop("focus_issue", None)
        close_overlay()
    else:
        set_capex_view("contract")


st.markdown(
    """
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
/* Solo la mesa de ingreso de partidas usa todo el espacio horizontal.
   Se mantiene la anchura nativa de columnas y controles del editor. */
.block-container:has(.st-key-sys_entry) {
    max-width:none;width:100%;padding-left:1.25rem;padding-right:1.25rem;
}
.st-key-sys_entry [data-testid="stVerticalBlock"] {gap:0.5rem;}
.st-key-sys_entry [data-testid="stMarkdownContainer"] p {margin:0;}
.st-key-sys_entry [data-testid="stVerticalBlockBorderWrapper"] {padding:0.45rem 0.75rem;}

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

.st-key-capex_document .doc-head {font-size:20px;font-weight:700;color:#153044;margin:10px 0 6px;line-height:1.3;}
.st-key-capex_document .doc-sub {font-size:13px;font-weight:650;margin:8px 0 4px;color:#153044;}
.st-key-capex_document .doc-table td {padding:4px 7px;vertical-align:middle;}
.st-key-capex_document .doc-table th {white-space:normal;}
.st-key-capex_document .doc-table .doc-group td {background:#e3edf0;font-weight:700;color:#153044;text-align:left;}
.st-key-capex_document .doc-table .doc-total td {background:#e3edf0;font-weight:700;}
.st-key-capex_document .doc-table .doc-grand td {background:#193043;color:#fff;font-weight:700;}
</style>
""",
    unsafe_allow_html=True,
)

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
    "engineering_area_table",
    html='<div class="area-root"></div>',
    css=AREA_CSS,
    js=AREA_JS,
)


def on_area_navigation():
    event = st.session_state.get("area_navigation", {})
    target = event.get("navigate")
    if target in ("direct", "indirect"):
        set_capex_view(target)
    elif isinstance(target, str) and target.startswith("contract:"):
        contract = target.split(":", 1)[1]
        if contract in project_contract_by_id(st.session_state.get("project", "Proyecto A")):
            st.session_state.active_contract = contract
            set_capex_view("contract")


def on_contract_navigation():
    event = st.session_state.get("contract_navigation", {})
    target = event.get("navigate")
    if isinstance(target, str) and target.startswith("sys:"):
        sys_id = target.split(":", 1)[1]
        if sys_id in SYS_BY_ID and st.session_state.get("active_contract") in project_contract_by_id(
            st.session_state.get("project", "Proyecto A")
        ):
            st.session_state.active_sys = sys_id
            set_capex_view("sys_detail")


def go(page):
    st.session_state.page = page
    st.session_state.capex_overlay_stack = []
    st.session_state.pop("issue_return", None)
    st.session_state.pop("focus_issue", None)
    reset_capex_view()


def open_project(name):
    if get_project(name):
        st.session_state.project = name
        go("CAPEX")


def back_projects():
    go("Historial de proyectos" if is_archived(st.session_state.get("project", "")) else "Proyectos activos")


def on_fx_navigation():
    event = st.session_state.get("fx_navigation", {})
    target = event.get("navigate", "")
    if isinstance(target, str) and target.startswith("fx:"):
        _, action, currency = target.split(":")
        if action in ("freeze", "unfreeze") and currency in FX_NAMES:
            update_fx(st.session_state.get("project", "Proyecto A"), action, currency)


# Ajuste 14. Las revisiones son copias independientes de sesión. Se conserva
# el código de familia y se usa el nombre único como clave del Ajuste 13.
from copy import deepcopy

S = st.session_state
users = ["Usuario 01", "Usuario 02", "Usuario 03"]
for key in ("owners", "notes", "history", "technical", "reports", "sys_drafts"):
    S.setdefault(key, {})
catalog = {
    f"PU-{i:03} · {r[2]} ({r[3]})": (r[2], r[3])
    for i, r in enumerate([r for _, items in PU_GROUPS for r in items] + [("", "", r[2], r[3]) for r in ROWS], 1)
}
proof = ["Estimada", "Cotizada", "Pendiente de cotización"]
attachments = ["—", "COT-001.pdf", "COT-002.pdf", "COT-003.xlsx"]
meta = {"Catálogo PU": "—", "Respaldo": proof[0], "Archivo": "—"}


def rev(p):
    return f"{p.get('Rev',0):02d}"


def clone(name, revision):
    p = get_project(name)
    code = p["Código"] if revision else f"PR-{max(int(r['Código'][3:]) for r in project_records())+1:03d}"
    n = 1 + max([r.get("Rev", 0) for r in project_records() if r["Código"] == code], default=-1)
    root = p.get("root", name) if revision else f"{name} · {code}"
    dest = f"{root} · R{n:02d}" if revision else root
    while any(r["Proyecto"].casefold() == dest.casefold() for r in project_records()):
        dest += " +"
    project_records().append(
        dict(p, Proyecto=dest, Código=code, Rev=n, root=root, Estado="Borrador", Avance=0, Aprobación=None)
    )
    for k in ("created_contracts", "removed_contracts", "contract_names", "project_fx", "owners"):
        if name in S.get(k, {}):
            S[k][dest] = deepcopy(S[k][name])
    for (q, c, s), rows in list(S.sys_drafts.items()):
        if q == name:
            S.sys_drafts[dest, c, s] = deepcopy(rows)
    open_project(dest)


def detail(p, c, s):
    raw = S.sys_drafts.get((p, c, s))
    if raw is None:
        raw = example_parts(c, s, p)
    df = pd.DataFrame(raw) if raw and isinstance(raw[0], dict) else pd.DataFrame(raw, columns=PART_COLUMNS)
    for col, val in meta.items():
        if col not in df:
            df[col] = val
        df[col] = df[col].fillna(val)
    return df


def lines(p):
    for c in project_contract_by_id(p):
        for s in SYS_BY_ID:
            if (p, c, s) in S.sys_drafts or s in CONTRACT_SYS.get(c, ()):
                for i, row in detail(p, c, s).iterrows():
                    yield {"Contrato": c, "SYS": s, "N°": i + 1, **row.to_dict()}


def signature(p):
    return repr(
        (
            project_contract_rows(p),
            list(lines(p)),
            fx_settings(p),
            S.owners.get(p),
            S.get("resolved_issues", {}).get(p),
        )
    )


def valid(p):
    return is_archived(p) or (not open_issues(p) and S.technical.get(p) == signature(p))


def management(p):
    name = p["Proyecto"]
    locked = is_archived(name)
    with st.expander(T("Revisiones · Responsables · Observaciones")):
        a, b = st.columns(2)
        a.button(T("Duplicar proyecto"), on_click=clone, args=(name, False))
        b.button(T("Nueva revisión"), on_click=clone, args=(name, True))
        others = [r["Proyecto"] for r in project_records() if r["Código"] == p["Código"] and r != p]
        if others:
            other = st.selectbox(T("Comparar con"), others, key="compare" + name, format_func=T)

            def snapshot(q):
                r = get_project(q)
                return {
                    "Estado": r["Estado"],
                    "Avance": str(r["Avance"]) + "%",
                    "Responsable": r["Responsable"],
                    **{c: t[1] for c, t in project_contract_by_id(q).items()},
                    **{f"{k[0]} / {k[1]}": v for k, v in S.owners.get(q, {}).items()},
                    **{
                        f"{x['Contrato']} / {x['SYS']} / {x['N°']}": " · ".join(
                            str(v) for v in list(x.values())[3:]
                        )
                        for x in lines(q)
                    },
                }

            left, right = snapshot(other), snapshot(name)
            st.dataframe(
                [
                    {
                        "Δ": "●" if left.get(k) != right.get(k) else "",
                        T("Campo"): T(k),
                        "A · " + other: left.get(k, "—"),
                        "B · " + name: right.get(k, "—"),
                    }
                    for k in dict.fromkeys([*left, *right])
                ],
                hide_index=True,
                width="stretch",
            )
        contracts = project_contract_by_id(name)
        owners = S.owners.setdefault(name, {})
        if contracts:
            a, b, c, d = st.columns([2, 2, 2, 1], vertical_alignment="bottom")
            ct = a.selectbox(T("Contrato"), list(contracts), format_func=lambda x: x + " · " + contracts[x][1])
            sy = b.selectbox(
                T("SYS"),
                ["—", *SYS_BY_ID],
                format_func=lambda x: "Contrato completo" if x == "—" else x + " · " + SYS_BY_ID[x][1],
            )
            who = c.selectbox(
                T("Responsable"),
                users,
                index=users.index(owners.get((ct, sy), owners.get((ct, "—"), p["Responsable"]))),
                key=str((name, ct, sy)),
                disabled=locked,
                format_func=T,
            )
            if d.button(T("Asignar"), disabled=locked):
                owners[ct, sy] = who
            if owners:
                st.dataframe(
                    [
                        {T("Contrato"): k, "SYS": s, T("Responsable"): v}
                        for (k, s), v in owners.items()
                        if k in contracts
                    ],
                    hide_index=True,
                )
        if not locked:
            with st.form("notes" + name, clear_on_submit=True):
                note = st.text_area(T("Observaciones del revisor"))
                if st.form_submit_button(T("Registrar")) and note.strip():
                    S.notes.setdefault(name, []).append(f"{today_cl()} · Usuario 01 · {note.strip()}")
        for note in S.notes.get(name, []):
            st.text(note)
    st.caption(T("Validación técnica ✓" if valid(name) else "Validación técnica pendiente · Console"))


def quality(p):
    if not is_archived(p):
        if st.button(T("Validar técnicamente"), disabled=bool(open_issues(p))):
            S.technical[p] = signature(p)
        st.caption(
            T(
                "Validación técnica ✓ · Aprobación formal en Area Summary"
                if valid(p)
                else "Validación técnica pendiente"
            )
        )
    with st.expander(T("Control de completitud"), expanded=True):
        data = list(lines(p))
        checks = []
        for c in project_contract_by_id(p):
            rows = [x for x in data if x["Contrato"] == c]
            checks.append(
                {
                    "Contrato": c,
                    "Partidas": len(rows),
                    "Con PU": sum(x["Catálogo PU"] != "—" for x in rows),
                    "Cotizadas": sum(x["Respaldo"] == proof[1] for x in rows),
                    "Pendientes": sum(x["Respaldo"] == proof[2] for x in rows),
                    "Con archivo": sum(x["Archivo"] != "—" for x in rows),
                }
            )
        if checks:
            st.dataframe(translated_table(checks), hide_index=True, width="stretch")
        st.caption(T("Control informativo · Solo las incidencias de Console bloquean la emisión."))
    with st.expander(T("Historial de incidencias resueltas")):
        if S.history.get(p):
            st.dataframe(translated_table(S.history[p]), hide_index=True, width="stretch")
        else:
            st.caption(T("Sin registros"))


def part_tools(editor, key, version):
    a, b, c = st.columns([3, 1, 1], vertical_alignment="bottom")
    pu = a.selectbox(T("Catálogo PU"), list(catalog), key=f"pu{key}", format_func=T)
    add = b.button(T("Añadir PU"))
    duplicate = c.button(T("Duplicar partida"), disabled=editor.empty)
    if not editor.empty:
        idx = st.selectbox(
            T("Partida"),
            range(len(editor)),
            format_func=lambda i: f"{i+1} · {editor.iloc[i]['Descripción']}",
            key=f"row{key}_{version}",
        )
        link = st.button(
            T("Vincular descripción y unidad"), help="Sustituye la descripción y unidad por las del catálogo."
        )
    else:
        link = False
    st.caption(
        T("Adjuntar cotización en Archivo · Documentos ficticios. Guardar el borrador para conservar los cambios.")
    )
    if add or duplicate or link:
        rows = editor.drop(columns="Validación").to_dict("records")
        if duplicate:
            rows.append(rows[idx].copy())
        else:
            if add:
                rows.append({**dict.fromkeys(PART_COLUMNS, 0.0), **meta, "Cantidad": 1.0, "Moneda": "USD"})
                idx = -1
            desc, unit = catalog[pu]
            rows[idx].update({"Descripción": desc, "Unidad": unit, "Catálogo PU": pu})
        save_rows(rows, key, version)


def save_rows(rows, key, version):
    for x in rows:
        if (
            pd.isna(x["Descripción"])
            or not str(x["Descripción"]).strip()
            or pd.isna(x["Cantidad"])
            or x["Unidad"] not in UNITS
            or x["Moneda"] not in CURRENCIES
        ):
            st.warning(T("Completa descripción, cantidad, unidad y moneda en cada partida."))
            return
        for field, default in meta.items():
            if pd.isna(x[field]):
                x[field] = default
        if catalog.get(x["Catálogo PU"]) != (x["Descripción"], x["Unidad"]):
            x["Catálogo PU"] = "—"
        if x["Respaldo"] == "Cotizada" and x["Archivo"] == "—":
            st.warning(T("Selecciona un archivo ficticio para cada partida cotizada."))
            return
    S.sys_drafts[key] = rows
    S.sys_draft_versions[key] = version + 1
    S.sys_saved_notice = key
    st.rerun()


# Los gráficos usan series ficticias aisladas. Los porcentajes solo sirven
# para trazar el Pareto. No hay vínculo de cálculo con los borradores.
def samples():
    return [
        [*zip(SUMMARY.Disciplina, SUMMARY.USD), ("Indirectos", 110000), ("Contingencia", 30000)],
        [("SYS " + r[0], r[7]) for r in SYS_ROWS if r[7]],
        [(r[0] + " · " + r[1], r[7]) for r in CONTRACT_ROWS],
        list(zip(SUMMARY.Disciplina, SUMMARY.USD)),
        [
            ("Equipos", -43200, 43200),
            ("Tipo de cambio", -30000, 30000),
            ("Horas hombre", -27000, 27000),
            ("Fletes", -1500, 1500),
        ],
        [("Optimista", 940000), ("Base", 1000000), ("Conservador", 1090000)],
        [("Directos", 810000, 860000), ("Indirectos", 105000, 110000), ("Contingencia", 35000, 30000)],
    ]


def analysis():
    st.title(T("Análisis económico"))
    modes = [
        "Pareto del CAPEX total",
        "Pareto de costos directos por SYS",
        "Pareto por contrato",
        "Estratificación por disciplina",
        "Sensibilidad",
        "Comparación de escenarios",
        "Comparación económica entre revisiones",
    ]
    i = modes.index(st.selectbox(T("Vista"), modes, format_func=T))
    st.caption(T("Series ficticias independientes del borrador · USD"))
    rows = [(T(row[0]), *row[1:]) for row in samples()[i]]
    if i < 3:
        limit = st.slider(T("Umbral (%)"), 50, 100, 80)
        df = (
            pd.DataFrame(rows, columns=["Grupo", "USD"]).sort_values("USD", ascending=False).reset_index(drop=True)
        )
        df["%"] = 100 * df.USD / df.USD.sum()
        df["Σ %"] = df["%"].cumsum()
        base = alt.Chart(df).encode(
            x=alt.X("Grupo:N", sort=df.Grupo.tolist(), axis=alt.Axis(labelAngle=-24, labelLimit=230), title=None),
            tooltip=["Grupo", "USD", alt.Tooltip("%:Q", format=".2f"), alt.Tooltip("Σ %:Q", format=".2f")],
        )
        bars = base.mark_bar(color="#148b84", size=36).encode(y=alt.Y("%:Q", scale=alt.Scale(domain=[0, 100])))
        line = base.mark_line(color="#174977", point=True).encode(y=alt.Y("Σ %:Q", title="% / Σ %"))
        rule = (
            alt.Chart(pd.DataFrame({"limit": [limit]}))
            .mark_rule(color="#d28419", strokeDash=[6, 4])
            .encode(y="limit:Q")
        )
        graph = bars + line + rule
        st.caption(T(f"🟩 % · 🔵 Σ % · 🟠 {limit}%"))
        df = df.round(2)
    elif i in (4, 6):
        cols = ["−10%", "+10%"] if i == 4 else ["Rev. 00", "Rev. 01"]
        df = pd.DataFrame(rows, columns=["Grupo", *cols])
        melted = df.melt("Grupo", var_name="Serie", value_name="USD")
        if i == 6:
            df["Δ USD"] = df[cols[1]] - df[cols[0]]
        graph = (
            alt.Chart(melted)
            .mark_bar()
            .encode(
                y="Grupo:N",
                yOffset="Serie:N",
                x="USD:Q",
                color=alt.Color("Serie:N", scale=alt.Scale(range=["#174977", "#148b84"])),
                tooltip=["Grupo", "Serie", "USD"],
            )
        )
    else:
        df = pd.DataFrame(rows, columns=["Grupo", "USD"])
        graph = (
            alt.Chart(df)
            .mark_bar(color="#148b84", cornerRadiusEnd=4)
            .encode(y=alt.Y("Grupo:N", sort="-x"), x="USD:Q", tooltip=["Grupo", "USD"])
        )
    st.altair_chart(graph.properties(height=285), width="stretch")
    st.dataframe(translated_table(df), hide_index=True, width="stretch")


def reports(p):
    r = get_project(p)
    doc = S.reports.setdefault(p, {})
    a, b = st.columns(2)
    kind = a.radio(T("Documento"), ["Excel", "PDF"], horizontal=True, format_func=T)
    lang = b.radio(
        "Idioma del entregable",
        ["Español", "English"],
        horizontal=True,
        index=doc.get("lang", 0),
        key="output" + p,
    )
    doc["lang"] = int(lang == "English")

    def L(s):
        return T(s, lang)

    with st.container(border=True):
        st.subheader(T(f"{r['Código']} · {p} · Rev. {rev(r)}"))
        st.caption(
            T(
                f"{L('Responsable')} · {L(r['Responsable'])}   |   {today_cl():%d-%m-%Y}   |   {L('Vista previa')} · {kind}"
            )
        )
        if kind == "Excel":
            tab1, tab2, tab3 = st.tabs(["Area Summary", L("Partidas"), L("Plantilla editable")])
            with tab1:
                df = pd.DataFrame(
                    project_contract_rows(p),
                    columns=["Contrato", "Descripción", *PART_COLUMNS[4:8], "HH", "USD", "%"],
                )
                df.columns = [L(x) for x in df.columns]
                st.dataframe(
                    df.style.set_properties(**{"background-color": "#e8f5f3", "color": "#13495b"}, subset=["USD"]),
                    hide_index=True,
                    width="stretch",
                )
                st.caption(L("Importes de referencia sin recálculo"))
            data = pd.DataFrame(list(lines(p)), columns=["Contrato", "SYS", "N°", *PART_COLUMNS, *meta])
            data["Respaldo"] = data["Respaldo"].map(L)
            data.columns = [L(x) for x in data.columns]
            with tab2:
                st.dataframe(data, hide_index=True, width="stretch")
            with tab3:
                st.caption(L("Ejemplo autónomo · Fórmulas como texto"))
                st.data_editor(
                    pd.DataFrame(
                        {L("Cantidad"): [10, 15], "PU USD": [230, 120], L("Fórmula"): ["=A2*B2", "=A3*B3"]}
                    ),
                    hide_index=True,
                    key="excel" + p + lang,
                )
                st.code("=SUM(C2:C3)")
        else:
            st.markdown(T("### " + L("Informe CAPEX")))
            st.markdown(T("**" + L("CAPEX de referencia") + " · " + (DEMO_TOTAL if r["Demo"] else "USD 0") + "**"))
            for field in ("Conclusiones", "Observaciones", "Recomendaciones"):
                doc[field + lang] = st.text_area(L(field), doc.get(field + lang, ""), key=p + field + lang)
    errors, warnings, _ = validation_state(p)
    st.caption(T(f"Console · 🔴 {errors} · 🟡 {warnings}"))
    if errors or warnings:
        st.warning(T("Emisión bloqueada · Revisar Console"))
    if st.button(T("Simular emisión"), disabled=bool(errors or warnings), type="primary"):
        st.success(T(f"{kind} · {lang} · " + T("Emisión simulada sin generar archivos")))


# Diccionario de presentación. Las claves internas permanecen en español.
import re

EN = dict(line.split("|", 1) for line in """Avance del CAPEX|CAPEX progress
Datos de demostración · Importes estáticos; sin motor de cálculo.|Demo data · Static amounts without a calculation engine.
Solo datos ficticios · Cambios temporales en este proyecto.|Fictional data only · Temporary changes to this project.
Avance declarado de demostración; no calculado.|Demo progress entered manually.
Datos de demostración · Importes, HH y porcentajes ficticios.|Demo data · Fictional amounts, hours and percentages.
Vista continua de solo lectura · Partidas de ejemplo y borradores SYS guardados. Importes estáticos sin motor de cálculo.|Read-only view · Sample items and saved SYS drafts. Static amounts.
Validación simulada · Incidencias ficticias para ensayar el flujo; no hay reglas automáticas todavía.|Simulated validation · Sample issues without automatic rules.
No hay incidencias en esta selección.|No issues in this selection.
Exportación bloqueada por errores simulados pendientes.|Export blocked by pending errors.
Exportación condicionada a la revisión de warnings simulados.|Review warnings before exporting.
Sin bloqueo de validación simulada. Exportación real pendiente de implementar.|Validation passed. Export is simulated.
Control informativo · Solo las incidencias de Console bloquean la emisión.|For information only · Only Console issues block release.
Adjuntar cotización en Archivo · Documentos ficticios. Guardar el borrador para conservar los cambios.|Attach a sample quote under File. Save the draft to retain changes.
Selecciona un archivo ficticio para cada partida cotizada.|Select a sample file for every quoted item.
Completa descripción, cantidad, unidad y moneda en cada partida.|Fill in description, quantity, unit and currency for every item.
Borrador guardado temporalmente en esta sesión.|Draft saved for this session.
Importes en la moneda de origen seleccionada. Los totales USD son referencias fijas: no se recalculan. El borrador no se guarda en una base de datos ni se comparte.|Amounts in source currency. USD totals are fixed references. Drafts are private to this session.
Datos ficticios · Selecciona un SYS para abrir su registro de partidas. Los importes aún no se recalculan.|Sample data · Select a SYS to open its items. Amounts are fixed.
Datos ficticios · La contingencia se presenta por separado en Area Summary.|Sample data · Contingency appears separately in Area Summary.
Cambios temporales de la sesión. No se guardan ni se comparten con otros usuarios.|Temporary session changes are neither stored nor shared.
Edición demostrativa de cantidades y precios. No se recalculan los resúmenes.|Edit sample quantities and prices. Summaries remain fixed.
Perfiles ficticios para revisar la interfaz. No son cuentas ni permisos reales.|Sample profiles for interface review only.
Parámetros visuales. Configuración real pendiente.|Visual settings for demonstration only.
La integración de autenticación, base de datos y colaboración será una etapa posterior.|Authentication, database and collaboration are planned for a later stage.
Ingresa un nombre.|Enter a name.
Ya existe un proyecto con ese nombre.|A project with that name already exists.
La entrega debe ser igual o posterior al inicio.|Delivery must be on or after the start date.
Nueva descripción|New description
Guardar descripción|Save description
Confirmo eliminar el contrato|Confirm deletion of contract
No hay contratos activos para gestionar.|No active contracts to manage.
Solo datos ficticios|Fictional data only
Campo|Field
Comparación|Comparison
Parámetros de referencia|Reference parameters
Parámetros de sesión|Session settings
Catálogo de precios unitarios|Unit price catalog
Tarifas de referencia|Reference rates
Tipos de cambio|Exchange rates
Parámetros del estimado|Estimate parameters
Resumen por sistema|Summary by system
Resumen del contrato por sistema|Contract summary by system
Detalle por concepto|Breakdown by category
Compras directas|Direct purchases
Compras contratista|Contractor purchases
Foráneo|Foreign
Costo|Cost
Total costos directos|Total direct costs
Total costos indirectos|Total indirect costs
Total SYS de referencia|SYS reference total
Plazo al aprobar|Time at approval
Estimada|Estimated
Cotizada|Quoted
Pendiente de cotización|Awaiting quote
Grupo|Group
Serie|Series
Fecha|Date
Mecánica|Mechanical
Electricidad|Electrical
Instrumentación|Instrumentation
Montaje|Assembly
Indirectos|Indirect
Directos|Direct
Equipos|Equipment
Tipo de cambio|Exchange rate
Fletes|Freight
Optimista|Optimistic
Conservador|Conservative
Precio pendiente de verificación (simulación)|Price verification pending (demo)
Respaldo obligatorio pendiente (simulación)|Required evidence pending (demo)
Cotización por revisar (simulación)|Quote under review (demo)
Inicio|Home
Proyectos activos|Active projects
Historial de proyectos|Project history
Análisis económico|Economic analysis
Análisis|Analysis
Reportes|Reports
Usuarios|Users
Configuración|Settings
ESPACIO DE TRABAJO|WORKSPACE
Perfil de demostración · Sin autenticación|Demo profile · No authentication
Ambiente de pruebas · Datos ficticios · Sin conexión a información corporativa|Test environment · Fictional data · No corporate data connection
Panel de control|Dashboard
Espacio de ingeniería|Engineering workspace
Organiza proyectos, estimaciones y revisión económica en un mismo portal.|Manage projects, estimates and economic reviews in one portal.
CAPEX de referencia|Reference CAPEX
Partidas de ejemplo|Sample items
Estado del portal|Portal status
Aplicaciones|Applications
Cartera y estados de proyecto|Portfolio and project status
Estimados aprobados|Approved estimates
Distribución de costos y Pareto|Cost distribution and Pareto
Nuevo proyecto|New project
Nombre del proyecto|Project name
Etapa de ingeniería|Engineering stage
Fecha de inicio|Start date
Fecha de entrega|Due date
Descripción del alcance|Scope description
Crear proyecto|Create project
Buscar por código o nombre|Search by code or name
Ordenar por|Sort by
Descendente|Descending
Responsable|Owner
Entrega|Due date
Estado|Status
Avance|Progress
Etapa|Stage
Código|Code
Proyecto|Project
Usuario|User
Abrir|Open
En desarrollo|In development
En revisión|In review
Borrador|Draft
Aprobado|Approved
Ingeniería básica|Basic engineering
Ingeniería de detalle|Detailed engineering
Prefactibilidad|Pre-feasibility
Selecciona un proyecto para abrir su Area Summary.|Select a project to open its Area Summary.
CAPEX aprobados · Consulta de la revisión archivada|Approved CAPEX · View archived revision
Datos de demostración · Almacenamiento temporal en la sesión.|Demo data · Temporary session storage.
días restantes|days left
días de atraso|days overdue
Archivado|Archived
No hay proyectos activos.|No active projects.
Todavía no hay CAPEX aprobados.|No approved CAPEX yet.
Proyecto activo|Active project
CAPEX en consulta|Viewing CAPEX
Volver a proyectos|Back to projects
Volver|Back
Visualizar|Preview
CAPEX completo|Full CAPEX
Gestionar contratos|Manage contracts
Acción|Action
Crear contrato|Create contract
Modificar contrato|Edit contract
Eliminar contrato|Delete contract
Crear|Create
Modificar|Edit
Eliminar|Delete
Descripción del contrato|Contract description
Contrato completo|Entire contract
Contrato|Contract
Revisiones|Revisions
Revisión|Revision
Observaciones del revisor|Reviewer comments
Observaciones|Comments
Responsables|Owners
Duplicar proyecto|Duplicate project
Nueva revisión|New revision
Comparar con|Compare with
Asignar|Assign
Registrar|Record
Validación técnica pendiente|Technical validation pending
Validación técnica|Technical validation
Validar técnicamente|Validate technically
Aprobación formal en Area Summary|Formal approval in Area Summary
Plazo restante|Time left
días|days
Avance del CAPEX|CAPEX progress
Guardar estado|Save status
Confirmo archivar esta revisión en solo consulta|Archive this revision as read-only
Aprobar y archivar|Approve and archive
Resuelve primero las incidencias simuladas en Console.|Resolve the simulated issues in Console first.
Registro de partidas|Item register
Bases y supuestos|Basis and assumptions
Actualizar referencias|Refresh rates
Congelar|Freeze
Descongelar|Unfreeze
Solo consulta|Read only
Datos ficticios|Fictional data
Ingreso de datos ficticios|Fictional data entry
Moneda|Currency
Descripción|Description
Cantidad|Quantity
Unidad|Unit
Compra foránea|Foreign purchase
Compra local|Local purchase
Compra contratista|Contractor purchase
Construcción|Construction
Horas hombre|Labor hours
Catálogo PU|Unit price catalog
Respaldo|Supporting evidence
Archivo|File
Validación|Validation
Partidas del sistema|System items
Partidas|Items
Partida|Item
Añadir PU|Add unit price
Duplicar partida|Duplicate item
Vincular descripción y unidad|Link description and unit
Guardar borrador de sesión|Save session draft
Justificación|Justification
Aceptar warning|Accept warning
Resolver prueba|Resolve test issue
Ir a partida|Go to item
Restablecer incidencias de prueba|Reset test issues
Control de completitud|Completeness check
Con PU|Linked
Cotizadas|Quoted
Pendientes|Pending
Con archivo|With file
Historial de incidencias resueltas|Resolved issue history
Sin registros|No records
Exportar Excel|Export Excel
Errores|Errors
errores|errors
Todas|All
Revisión pendiente|Review pending
Sin incidencias simuladas|No simulated issues
Vista|View
Pareto del CAPEX total|Total CAPEX Pareto
Pareto de costos directos por SYS|Direct cost Pareto by SYS
Pareto por contrato|Pareto by contract
Estratificación por disciplina|Breakdown by discipline
Sensibilidad|Sensitivity
Comparación de escenarios|Scenario comparison
Comparación económica entre revisiones|Economic revision comparison
Series ficticias independientes del borrador|Fictional series independent of draft
Umbral|Threshold
Documento|Document
Idioma del entregable|Deliverable language
Vista previa|Preview
Plantilla editable|Editable template
Importes de referencia sin recálculo|Reference amounts without recalculation
Ejemplo autónomo · Fórmulas como texto|Standalone example · Formulas as text
Fórmula|Formula
Informe CAPEX|CAPEX report
Conclusiones|Conclusions
Recomendaciones|Recommendations
Emisión bloqueada · Revisar Console|Issue blocked · Check Console
Simular emisión|Simulate issue
Emisión simulada sin generar archivos|Simulated issue without file generation
Resumen por contratos y costos indirectos|Contract and indirect cost summary
TOTAL COSTOS DIRECTOS|TOTAL DIRECT COSTS
TOTAL COSTOS INDIRECTOS|TOTAL INDIRECT COSTS
TOTAL COSTOS DEL PROYECTO|TOTAL PROJECT COSTS
Contingencia|Contingency
Costos directos|Direct costs
Costos indirectos|Indirect costs
Disciplina|Discipline
Filtrar por disciplina|Filter by discipline
Nombre del portal|Portal name
Moneda de visualización|Display currency""".splitlines())
pattern = re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, sorted(EN, key=len, reverse=True))) + r")(?!\w)")


def translated_table(data):
    return pd.DataFrame(data).rename(columns=T)


def T(value, language=S.get("language", "Español")):
    if language != "English" or not isinstance(value, str):
        return value
    return pattern.sub(lambda m: EN[m.group()], value)


with st.sidebar:
    st.markdown(
        T(
            '<div class="brand"><div class="brandmark">EP</div><div><div class="brandname">Engineering<br>Portal</div><div class="brandversion">V0.1 Alpha</div></div></div>'
        ),
        unsafe_allow_html=True,
    )
    st.radio("Idioma / Language", ["Español", "English"], horizontal=True, key="language")
    st.caption(T("ESPACIO DE TRABAJO"))
    page = st.session_state.page
    with st.container(key="sidebar_nav", gap=None):
        for entry in PAGES:
            st.button(
                T(entry),
                key=f"nav_{entry}",
                width="stretch",
                type=(
                    "primary"
                    if entry
                    == (
                        (
                            "Historial de proyectos"
                            if is_archived(st.session_state.get("project", ""))
                            else "Proyectos activos"
                        )
                        if page == "CAPEX"
                        else page
                    )
                    else "secondary"
                ),
                on_click=go,
                args=(entry,),
            )
    st.divider()
    project = st.session_state.get("project", "Proyecto A")
    if page == "CAPEX":
        st.caption(T("CAPEX en consulta" if is_archived(project) else "Proyecto activo"))
        st.markdown(T(f"**{escape(project)}**"))
        st.button(
            T("Volver a proyectos"),
            key="sidebar_back_projects",
            icon=":material/arrow_back:",
            on_click=back_projects,
            width="stretch",
        )
        st.divider()
    st.markdown(T("**Usuario 01**"))
    st.caption(T("Perfil de demostración · Sin autenticación"))

if not (
    page == "CAPEX"
    and st.session_state.capex_view
    in (
        "direct",
        "summary",
        "indirect",
        "pu",
        "rates",
        "contract",
        "sys_detail",
        "bases",
        "visualize",
        "console",
        "partidas",
    )
):
    st.markdown(T('<div class="eyebrow">Engineering Portal / V0.1 Alpha</div>'), unsafe_allow_html=True)
    st.caption(T("Ambiente de pruebas · Datos ficticios · Sin conexión a información corporativa"))


def project_table():
    rows = [
        {k: p[k] for k in ("Código", "Proyecto", "Etapa", "Estado", "Responsable", "Entrega", "Avance")}
        for p in active_projects()
    ]
    if rows:
        st.dataframe(translated_table(pd.DataFrame(rows)), hide_index=True, width="stretch")
    else:
        st.caption(T("No hay proyectos activos."))


def chart():
    bars = (
        alt.Chart(SUMMARY)
        .mark_bar(color="#148b84", cornerRadiusEnd=5)
        .encode(
            x=alt.X("USD:Q", title="USD (demostración)", axis=alt.Axis(format="~s")),
            y=alt.Y("Disciplina:N", sort="-x", title=None),
            tooltip=[alt.Tooltip("Disciplina:N"), alt.Tooltip("USD:Q", format=",")],
        )
        .properties(height=245)
    )
    st.altair_chart(bars, width="stretch")


def placeholder(title, description):
    st.subheader(T(title))
    st.info(T(description), icon=":material/info:")


if page == "Inicio":
    st.title(T("Panel de control"))
    st.markdown(
        T(
            '<div class="hero"><h2>Espacio de ingeniería</h2><p>Organiza proyectos, estimaciones y revisión económica en un mismo portal.</p></div>'
        ),
        unsafe_allow_html=True,
    )
    a, b, c, d = st.columns(4)
    a.metric(T("Proyectos activos"), len(active_projects()))
    b.metric(T("CAPEX de referencia"), DEMO_TOTAL)
    c.metric(T("Partidas de ejemplo"), "8")
    d.metric(T("Estado del portal"), "Alpha")
    st.subheader(T("Aplicaciones"))
    for col, (name, desc, icon) in zip(
        st.columns(3),
        [
            ("Proyectos activos", "Cartera y estados de proyecto", ":material/folder_open:"),
            ("Historial de proyectos", "Estimados aprobados", ":material/inventory_2:"),
            ("Análisis", "Distribución de costos y Pareto", ":material/bar_chart:"),
        ],
    ):
        with col:
            with st.container(border=True):
                st.markdown(T(f"### {icon} {name}"))
                st.caption(T(desc))
                st.button(T(f"Abrir {name}"), key=f"go_{name}", on_click=go, args=(name,), width="stretch")
    st.subheader(T("Proyectos activos"))
    project_table()

elif page in ("Proyectos activos", "Historial de proyectos"):
    historical = page == "Historial de proyectos"
    title, create = st.columns([5, 2], vertical_alignment="center")
    with title:
        st.title(T(page))
    if not historical:
        with create:
            with st.popover(T("Nuevo proyecto"), icon=":material/add:", width="stretch"):
                code = f"PR-{max((int(p['Código'].split('-')[1]) for p in project_records()),default=0)+1:03d}"
                st.caption(T(f"{code} · Solo datos ficticios"))
                with st.form("new_project_form", clear_on_submit=True):
                    name = st.text_input(T("Nombre del proyecto"), max_chars=100, key="new_project_name")
                    stage = st.selectbox(
                        T("Etapa de ingeniería"),
                        [
                            "FEL 1 · Conceptual",
                            "FEL 2 · Prefactibilidad",
                            "FEL 3 · Ingeniería básica",
                            "Ingeniería de detalle",
                        ],
                        index=2,
                        format_func=T,
                    )
                    a, b = st.columns(2)
                    with a:
                        start = st.date_input(T("Fecha de inicio"), value=today_cl(), key="new_project_start")
                    with b:
                        delivery = st.date_input(
                            T("Fecha de entrega"),
                            value=today_cl() + timedelta(days=30),
                            key="new_project_delivery",
                        )
                    manager = st.selectbox(
                        T("Responsable"), ["Usuario 01", "Usuario 02", "Usuario 03"], format_func=T
                    )
                    scope = st.text_area(T("Descripción del alcance"), max_chars=500)
                    if st.form_submit_button(T("Crear proyecto"), type="primary", width="stretch"):
                        if not name.strip():
                            st.error(T("Ingresa un nombre."))
                        elif any(p["Proyecto"].casefold() == name.strip().casefold() for p in project_records()):
                            st.error(T("Ya existe un proyecto con ese nombre."))
                        elif delivery < start:
                            st.error(T("La entrega debe ser igual o posterior al inicio."))
                        else:
                            project_records().append(
                                {
                                    "Código": code,
                                    "Proyecto": name.strip(),
                                    "Disciplina": "Multidisciplinario",
                                    "Etapa": stage,
                                    "Estado": "Borrador",
                                    "Inicio": start,
                                    "Entrega": delivery,
                                    "Responsable": manager,
                                    "Avance": 0,
                                    "Alcance": scope,
                                    "Demo": False,
                                    "Aprobación": None,
                                }
                            )
                            st.session_state.project_notice = f"{code} creado."
                            st.rerun()
    st.caption(
        T(
            "CAPEX aprobados · Consulta de la revisión archivada"
            if historical
            else "Selecciona un proyecto para abrir su Area Summary."
        )
    )
    for notice in ("project_notice", "archive_notice"):
        if notice in st.session_state:
            st.toast(T(st.session_state.pop(notice)), icon=":material/check_circle:")
    records = [p for p in project_records() if (p["Estado"] == "Aprobado") == historical]
    a, b, c = st.columns([3, 2, 1])
    query = a.text_input(T("Buscar por código o nombre"), key="query" + page).strip().casefold()
    order = b.selectbox(
        T("Ordenar por"), ["Código", "Proyecto", "Entrega", "Avance", "Estado", "Responsable"], format_func=T
    )
    desc = c.checkbox(T("Descendente"))
    filters = st.columns(4)
    for col, field in zip(filters, ["Responsable", "Estado", "Etapa"]):
        chosen = col.multiselect(
            T(field), sorted({r[field] for r in project_records()}), key=page + field, format_func=T
        )
        if chosen:
            records = [r for r in records if r[field] in chosen]
    dates = filters[3].date_input(T("Entrega"), value=(), key=page + "dates")
    records = sorted(
        [
            r
            for r in records
            if query in (r["Código"] + " " + r["Proyecto"]).casefold()
            and (not dates or dates[0] <= r["Entrega"] <= dates[-1])
        ],
        key=lambda r: (r[order], rev(r)),
        reverse=desc,
    )
    if not records:
        st.info(T("Sin registros"))
    else:
        widths = [3.2, 1.45, 1.5, 1.1, 1.4, 1.05]
        for c, label in zip(
            st.columns(widths), ["Proyecto", "Responsable", "Entrega", "Avance", "Estado", "Abrir"]
        ):
            c.markdown(
                T(f'<div class="table-heading" style="font-size:12px;">{label}</div>'), unsafe_allow_html=True
            )
        for record in records:
            with st.container(border=True, gap="small"):
                a, b, c, d, e, f = st.columns(widths, vertical_alignment="center")
                with a:
                    st.markdown(T(f"**{escape(record['Proyecto'])}**"))
                    st.caption(T(f"{record['Código']} · {record['Etapa']} · Rev. {rev(record)}"))
                with b:
                    st.write(T(record["Responsable"]))
                with c:
                    st.write(T(record["Entrega"].strftime("%d-%m-%Y")))
                    remaining = days_left(record)
                    if historical:
                        st.caption(T("Archivado " + record["Aprobación"].strftime("%d-%m-%Y")))
                    else:
                        color = "#b23d38" if remaining < 0 else "#a66b16" if remaining <= 5 else "#16704b"
                        label = (
                            f"{abs(remaining)} días de atraso" if remaining < 0 else f"{remaining} días restantes"
                        )
                        st.markdown(
                            T(f'<span style="font-size:12px;color:{color};">{label}</span>'),
                            unsafe_allow_html=True,
                        )
                with d:
                    st.progress(record["Avance"], text=f"{record['Avance']}%")
                with e:
                    st.write(T(record["Estado"]))
                with f:
                    st.button(
                        T("Abrir"),
                        icon=":material/arrow_forward:",
                        key=f"open_{record['Proyecto']}",
                        width="stretch",
                        on_click=open_project,
                        args=(record["Proyecto"],),
                    )
    st.caption(T("Datos de demostración · Almacenamiento temporal en la sesión."))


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
        SYS_TOTAL = ("", "TOTAL COSTOS DIRECTOS", 0, 0, 0, 0, 0, 0, "0,00%")
        SYS_ROWS = [(r[0], r[1], 0, 0, 0, 0, 0, 0, "0,00%") for r in SYS_ROWS]
        INDIRECT_ROWS = [(r[0], r[1], 0) for r in INDIRECT_ROWS]
        INDIRECT_DETAILS = [(g, 0, [(label, 0) for label, _ in children]) for g, _, children in INDIRECT_DETAILS]

    def context():
        st.caption(
            T(
                f"{project} · Revisión {rev(record)} · Moneda USD · Datos ficticios"
                + (" · Solo consulta" if archived or view == "visualize" else "")
            )
        )

    def tool_buttons(visual_col, console_col):
        with visual_col:
            st.button(
                T("Visualizar"),
                icon=":material/visibility:",
                key="open_visualize",
                width="stretch",
                on_click=open_overlay,
                args=("visualize",),
            )
        with console_col:
            errors, warnings, color = validation_state(project)
            badge = "🔴" if errors else "🟡" if warnings else "🟢"
            st.button(
                T(f"{badge} Console"),
                key="open_console",
                width="stretch",
                on_click=open_overlay,
                args=("console",),
                help=f"{errors} errores y {warnings} warnings simulados",
            )

    def doc_cell(value):
        if value is None or pd.isna(value):
            return ""
        if isinstance(value, (int, float)):
            return (
                number(int(value))
                if float(value).is_integer()
                else f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
            )
        return escape(str(value))

    def doc_table(headers, rows, styles=None):
        body = ""
        for i, row in enumerate(rows):
            css = (styles or {}).get(i, "")
            if css == "doc-group":
                body += f'<tr class="doc-group"><td colspan="{len(headers)}">{doc_cell(row[0])}</td></tr>'
            else:
                body += f'<tr class="{css}">' + "".join(f"<td>{doc_cell(x)}</td>" for x in row) + "</tr>"
        head = "".join(f"<th>{escape(h)}</th>" for h in headers)
        st.markdown(
            T(
                '<div class="sys-scroll"><table class="sys-table doc-table"><thead><tr>'
                + head
                + "</tr></thead><tbody>"
                + body
                + "</tbody></table></div>"
            ),
            unsafe_allow_html=True,
        )

    def doc_heading(title):
        st.markdown(T(f'<div class="doc-head">{escape(title)}</div>'), unsafe_allow_html=True)

    def doc_sub(title):
        st.markdown(T(f'<div class="doc-sub">{escape(title)}</div>'), unsafe_allow_html=True)

    if view == "visualize":
        with st.container(key="capex_document", gap="small"):
            back, title, total = st.columns([1.0, 5.0, 2.0], vertical_alignment="center")
            with back:
                st.button(
                    T("Volver"),
                    icon=":material/arrow_back:",
                    key="back_overlay",
                    width="stretch",
                    on_click=close_overlay,
                )
            with title:
                st.markdown(
                    T('<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">CAPEX completo</h1>'),
                    unsafe_allow_html=True,
                )
            with total:
                _, _, color = validation_state(project)
                st.markdown(
                    T(
                        f'<div class="direct-total" style="color:{color}"><small>CAPEX de referencia</small><strong>{DEMO_TOTAL}</strong></div>'
                    ),
                    unsafe_allow_html=True,
                )
            context()
            st.caption(
                T(
                    f"{record['Código']} · {record['Etapa']} · {record['Estado']} · Entrega {record['Entrega'].strftime('%d-%m-%Y')} · Avance declarado {record['Avance']}%"
                )
            )
            st.caption(
                T(
                    "Vista continua de solo lectura · Partidas de ejemplo y borradores SYS guardados. Importes estáticos sin motor de cálculo."
                )
            )
            if removed_reference_costs(project):
                st.warning(
                    T(
                        "Se retiraron contratos con importes ficticios: los totales y porcentajes de referencia aún no reflejan las bajas."
                    )
                )
            summary_headers = [
                "Contrato",
                "Descripción",
                "Compra foránea USD",
                "Compra local USD",
                "Compra contratista USD",
                "Construcción USD",
                "HH",
                "Total USD",
                "%",
            ]
            direct_headers = ["SYS", *summary_headers[1:]]
            with st.container(border=True, gap="small"):
                doc_heading("Area Summary")
                rows = [
                    ("COSTOS DIRECTOS / CONTRATOS",),
                    *project_contract_rows(project),
                    SYS_TOTAL,
                    ("COSTOS INDIRECTOS",),
                ]
                styles = {0: "doc-group", len(rows) - 2: "doc-total", len(rows) - 1: "doc-group"}
                rows.extend([("", r[1], "", "", "", "", "", r[2], "") for r in INDIRECT_ROWS])
                for title, val in [
                    ("TOTAL COSTOS INDIRECTOS", INDIRECT_TOTAL),
                    ("TOTAL COSTOS DIRECTOS E INDIRECTOS", SUBTOTAL),
                    ("Contingencia", CONTINGENCY),
                    ("TOTAL COSTOS DEL PROYECTO", PROJECT_TOTAL),
                    ("TOTAL COSTOS EQUIPAMIENTOS I+D", RD_TOTAL),
                    ("CAPEX TOTAL", PROJECT_TOTAL + RD_TOTAL),
                ]:
                    if title.startswith("TOTAL"):
                        styles[len(rows)] = "doc-total"
                    if title == "CAPEX TOTAL":
                        styles[len(rows)] = "doc-grand"
                    rows.append(("", title, "", "", "", "", "", val, ""))
                doc_table(summary_headers, rows, styles)
            with st.container(border=True, gap="small"):
                doc_heading("Costos directos por SYS")
                doc_table(direct_headers, [*SYS_ROWS, SYS_TOTAL], {len(SYS_ROWS): "doc-total"})
            for contract_info in project_contract_rows(project):
                contract = contract_info[0]
                with st.container(border=True, gap="small"):
                    doc_heading(f"Contrato {contract} · {contract_info[1]}")
                    contract_rows = contract_sys_rows(contract)
                    contract_values = [
                        (r[0], r[1], "", "", r[2], r[3], r[4], r[5], "", r[6], r[7]) for r in contract_rows
                    ]
                    contract_values.append(
                        (
                            "",
                            "TOTAL COSTOS DIRECTOS",
                            "",
                            "",
                            contract_info[2],
                            contract_info[3],
                            contract_info[4],
                            contract_info[5],
                            "",
                            contract_info[6],
                            contract_info[7],
                        )
                    )
                    doc_table(
                        [
                            "SYS",
                            "Descripción",
                            "Cantidad",
                            "Unidad",
                            "Foráneo USD",
                            "Local USD",
                            "Contratista USD",
                            "Construcción USD",
                            "Manhours (USGC)",
                            "HH",
                            "Total USD",
                        ],
                        contract_values,
                        {len(contract_values) - 1: "doc-total"},
                    )
                    any_parts = False
                    for row in contract_rows:
                        data = saved_parts(project, contract, row[0])
                        if data.empty:
                            continue
                        any_parts = True
                        doc_sub(f"SYS {row[0]} · {row[1]} — Partidas")
                        doc_table(PART_COLUMNS, data.itertuples(index=False, name=None))
                    if not any_parts:
                        st.caption(
                            T("Sin partidas registradas. Los SYS vacíos se muestran en el resumen anterior.")
                        )
            with st.container(border=True, gap="small"):
                doc_heading("Costos indirectos")
                rows = []
                styles = {}
                for group, total_cost, children in INDIRECT_DETAILS:
                    styles[len(rows)] = "doc-total"
                    rows.append(("", group, "", total_cost))
                    rows.extend(("", label, "gl", cost) for label, cost in children)
                styles[len(rows)] = "doc-total"
                rows.append(("", "SUBTOTAL COSTOS INDIRECTOS", "", INDIRECT_TOTAL))
                doc_table(["SYS", "Descripción", "Unidad", "Total USD"], rows, styles)
            with st.container(border=True, gap="small"):
                doc_heading("Registro de partidas · Plantilla de referencia")
                st.caption(
                    T("Registro demostrativo independiente de los borradores SYS; no se utiliza para consolidar.")
                )
                doc_table(COLUMNS, ROWS if record["Demo"] else [])
            with st.container(border=True, gap="small"):
                doc_heading("PU · Precios unitarios")
                doc_table(
                    ["Parámetro", "Referencia"],
                    [
                        ("Factor equipos y herramientas", "2,00%"),
                        ("Factor utilidad compras contratista", "5,00%"),
                        ("Dólar / CLP", fx_applied(project, "USD")),
                        ("Euro / CLP", fx_applied(project, "EUR")),
                        ("UF / CLP", fx_applied(project, "UF")),
                    ],
                )
                doc_sub("Cuadrillas de referencia")
                doc_table(
                    ["Cuadrilla", "CLP / HH"],
                    [("Civil (S)", 10400), ("Mecánica (M)", 13000), ("Electricidad / control (E)", 13000)],
                )
                rows = []
                styles = {}
                for group, items in PU_GROUPS:
                    styles[len(rows)] = "doc-group"
                    rows.append((group,))
                    rows.extend(items)
                doc_table(
                    [
                        "CODE",
                        "ESP",
                        "Descripción",
                        "Unidad",
                        "Foráneo",
                        "Local",
                        "Contratista",
                        "Equipos / herramientas",
                        "Tarifa",
                        "HH",
                        "Mano de obra",
                        "Precio unitario CLP",
                    ],
                    rows,
                    styles,
                )
            with st.container(border=True, gap="small"):
                doc_heading("Rates & Totals")
                doc_sub("Table 1 · Labour Charge Out Rate — Direct Costs")
                doc_table(
                    [
                        "Disciplina",
                        "Base Rate",
                        "Social Charges",
                        "Housing",
                        "Zone",
                        "Mob/Demob & Travel",
                        "Food",
                        "Consumables / Safety",
                        "Office Supplies",
                        "Small Tools",
                        "Total Direct Labor CLP/HH",
                    ],
                    [("(% de la base)", "—", "30%", "0%", "0%", "0%", "0%", "0%", "0%", "0%", "—"), *WAGE_ROWS],
                    {0: "doc-total"},
                )
                doc_sub("Tarifas de referencia")
                doc_table(
                    ["Concepto", "CLP / HH", "USD / HH"],
                    [
                        ("TOTAL CIVIL WAGE RATE", "10.400", "10,40"),
                        ("TOTAL MECHANICAL WAGE RATE", "13.000", "13,00"),
                        ("Tarifa media de referencia", "11.700", "11,70"),
                    ],
                )
            with st.container(border=True, gap="small"):
                doc_heading("Bases y supuestos")
                settings = fx_settings(project)
                doc_table(
                    ["Moneda / unidad", "Referencia CLP", "Aplicado CLP", "Modalidad"],
                    [
                        (
                            f"{currency} · {name}",
                            fx_reference(project)[currency],
                            fx_applied(project, currency),
                            (
                                f"Congelado · Muestra {settings['frozen'][currency]['sample']+1:02d}"
                                if currency in settings["frozen"]
                                else "Automático (simulado)"
                            ),
                        )
                        for currency, name in FX_NAMES.items()
                    ],
                )
                doc_table(
                    ["Concepto", "Referencia"],
                    [
                        ("Escenario", "Estimado de demostración"),
                        ("Moneda base", "USD"),
                        ("Revisión", rev(record)),
                        ("Equipos y herramientas", "2,00%"),
                        ("Utilidad compras contratista", "5,00%"),
                        ("Contingencia", usd(CONTINGENCY) + " (referencia fija)"),
                        ("Método de cálculo", "Pendiente de implementación según instructivo"),
                    ],
                )
            st.button(
                T("Volver"),
                icon=":material/arrow_back:",
                key="back_overlay_bottom",
                width="content",
                on_click=close_overlay,
            )

    elif view == "console":
        back, title, visual, total = st.columns([1, 4, 1.4, 2], vertical_alignment="center")
        with back:
            st.button(
                T("Volver"),
                icon=":material/arrow_back:",
                key="back_overlay",
                width="stretch",
                on_click=close_overlay,
            )
        with title:
            st.markdown(
                T('<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Console</h1>'),
                unsafe_allow_html=True,
            )
        with visual:
            st.button(
                T("Visualizar"),
                icon=":material/visibility:",
                key="open_visualize",
                width="stretch",
                on_click=open_overlay,
                args=("visualize",),
            )
        with total:
            errors, warnings, color = validation_state(project)
            st.markdown(
                T(
                    f'<div class="direct-total" style="color:{color}"><small>CAPEX de referencia</small><strong>{DEMO_TOTAL}</strong></div>'
                ),
                unsafe_allow_html=True,
            )
        context()
        st.caption(
            T(
                "Validación simulada · Incidencias ficticias para ensayar el flujo; no hay reglas automáticas todavía."
            )
        )
        errors, warnings, _ = validation_state(project)
        with st.container(border=True, gap="small"):
            a, b, c = st.columns(3)
            with a:
                st.markdown(
                    T(f'<div style="color:#b42332;font-weight:650">🔴 {errors} errores</div>'),
                    unsafe_allow_html=True,
                )
            with b:
                st.markdown(
                    T(f'<div style="color:#9a650c;font-weight:650">🟡 {warnings} warnings</div>'),
                    unsafe_allow_html=True,
                )
            with c:
                st.markdown(
                    T(
                        f'<div style="color:#16704b;font-weight:650">{"Sin incidencias simuladas" if not errors and not warnings else "Revisión pendiente"}</div>'
                    ),
                    unsafe_allow_html=True,
                )
            filt = st.radio(
                T("Mostrar"),
                ["Todas", "Errores", "Warnings"],
                horizontal=True,
                key="console_filter",
                label_visibility="collapsed",
                format_func=T,
            )
            issues = [
                i
                for i in open_issues(project)
                if filt == "Todas"
                or (filt == "Errores" and i[1] == "Error")
                or (filt == "Warnings" and i[1] == "Warning")
            ]
            if not issues:
                st.caption(T("No hay incidencias en esta selección."))
            for code, severity, contract, sys_id, description, message in issues:
                col1, col2, col3 = st.columns([5, 1.2, 1.7], vertical_alignment="center")
                with col1:
                    color = "#b42332" if severity == "Error" else "#9a650c"
                    st.markdown(
                        T(
                            f'<div style="font-size:14px;color:{color};font-weight:650">⚠ {escape(severity)} · {escape(message)}</div>'
                        ),
                        unsafe_allow_html=True,
                    )
                    st.caption(T(f"Contrato {contract} · SYS {sys_id} · {description}"))
                with col2:
                    st.button(
                        T("Ir a partida"),
                        icon=":material/arrow_forward:",
                        key=f"issue_go_{code}",
                        width="stretch",
                        on_click=open_issue,
                        args=(contract, sys_id, code),
                    )
                with col3:
                    if not archived:
                        if severity == "Warning":
                            reason = st.text_input(T("Justificación"), key="why" + project + code)
                            st.button(
                                T("Aceptar warning"),
                                disabled=not reason.strip(),
                                key="accept" + code,
                                on_click=resolve_demo_issue,
                                args=(project, code, reason.strip()),
                            )
                        else:
                            st.button(
                                T("Resolver prueba"),
                                key=f"issue_resolve_{code}",
                                width="stretch",
                                on_click=resolve_demo_issue,
                                args=(project, code),
                            )
                st.divider()
            if record["Demo"] and not archived:
                st.button(
                    T("Restablecer incidencias de prueba"),
                    key="reset_console",
                    on_click=reset_demo_issues,
                    args=(project,),
                )
        quality(project)
        st.button(
            T("Exportar Excel"),
            key="export_excel_demo",
            disabled=bool(errors or warnings),
            on_click=open_overlay,
            args=("reports",),
        )
        if errors:
            st.error(T("Exportación bloqueada por errores simulados pendientes."))
        elif warnings:
            st.warning(T("Exportación condicionada a la revisión de warnings simulados."))
        else:
            st.success(T("Sin bloqueo de validación simulada. Exportación real pendiente de implementar."))
    elif view == "reports":
        st.button(T("Volver"), on_click=close_overlay)
        reports(project)
    elif view == "summary":
        with st.container(key="area_summary", gap="small"):
            title, create, visual, console, total = st.columns(
                [3.0, 1.9, 1.25, 1.25, 1.9], vertical_alignment="center"
            )
            tool_buttons(visual, console)
            with title:
                st.markdown(
                    T('<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Area Summary</h1>'),
                    unsafe_allow_html=True,
                )
            with create:
                if not archived:
                    with st.popover(T("Gestionar contratos"), icon=":material/settings:", width="stretch"):
                        st.caption(T("Solo datos ficticios · Cambios temporales en este proyecto."))
                        action = st.radio(
                            T("Acción"),
                            ["Crear", "Modificar", "Eliminar"],
                            horizontal=True,
                            key=f"contract_action_{record['Código']}",
                            label_visibility="collapsed",
                            format_func=T,
                        )
                        if action == "Crear":
                            st.markdown(T(f"**Código:** {next_contract_code(project)}"))
                            with st.form("new_contract_form", clear_on_submit=True):
                                name = st.text_input(
                                    T("Descripción del contrato"),
                                    max_chars=120,
                                    key="new_contract_name",
                                    placeholder="Ej.: Paquete de equipos D",
                                )
                                if st.form_submit_button(T("Crear contrato"), type="primary", width="stretch"):
                                    name = name.strip()
                                    error = contract_name_error(project, name)
                                    if error:
                                        st.error(T(error))
                                    elif not archived:
                                        code = next_contract_code(project)
                                        created = dict(st.session_state.get("created_contracts", {}))
                                        created[project] = [
                                            *created.get(project, []),
                                            (code, name, 0, 0, 0, 0, 0, 0, "0,00%"),
                                        ]
                                        st.session_state.created_contracts = created
                                        st.session_state.contract_notice = f"Contrato {code} creado en {project}."
                                        st.rerun()
                        else:
                            available = project_contract_by_id(project)
                            if not available:
                                st.caption(T("No hay contratos activos para gestionar."))
                            else:
                                code = st.selectbox(
                                    T("Contrato"),
                                    list(available),
                                    format_func=lambda key: f"{key} · {available[key][1]}",
                                    key=f"contract_selected_{record['Código']}_{action}",
                                )
                                if action == "Modificar":
                                    with st.form("rename_contract_form"):
                                        name = st.text_input(
                                            T("Nueva descripción"),
                                            value=available[code][1],
                                            max_chars=120,
                                            key=f"rename_{record['Código']}_{code}",
                                        )
                                        if st.form_submit_button(
                                            T("Guardar descripción"), type="primary", width="stretch"
                                        ):
                                            name = name.strip()
                                            error = contract_name_error(project, name, ignore=code)
                                            if error:
                                                st.error(T(error))
                                            elif rename_contract(project, code, name):
                                                st.session_state.contract_notice = f"Contrato {code} modificado."
                                                st.rerun()
                                else:
                                    st.warning(
                                        T(
                                            "El contrato se retirará del resumen junto con sus partidas. Su código y borradores se conservarán como historial temporal. Los totales de referencia no se recalculan todavía."
                                        )
                                    )
                                    confirmed = st.checkbox(
                                        T(f"Confirmo eliminar el contrato {code}"),
                                        key=f"confirm_remove_{record['Código']}_{code}",
                                    )
                                    if st.button(
                                        T("Eliminar contrato"),
                                        icon=":material/delete:",
                                        type="primary",
                                        key="delete_contract",
                                        disabled=not confirmed,
                                        width="stretch",
                                    ):
                                        if remove_contract(project, code):
                                            st.session_state.contract_notice = (
                                                f"Contrato {code} retirado del proyecto."
                                            )
                                            st.rerun()
            with total:
                errors, warnings, color = validation_state(project)
                label = "CAPEX total · Ref. anterior" if removed_reference_costs(project) else "CAPEX total"
                status = (
                    f"{errors} errores · {warnings} warnings"
                    if errors or warnings
                    else "Sin incidencias simuladas"
                )
                st.markdown(
                    T(
                        f'<div class="direct-total" style="color:{color}"><small>{label}</small><strong>{DEMO_TOTAL}</strong><small style="margin-top:4px;">{status}</small></div>'
                    ),
                    unsafe_allow_html=True,
                )
            if "contract_notice" in st.session_state:
                st.toast(T(st.session_state.pop("contract_notice")), icon=":material/check_circle:")
            context()
            management(record)
            with st.container(border=True, gap="small"):
                a, b, c, d = st.columns([1.5, 1.65, 1.6, 1.8], vertical_alignment="center")
                with a:
                    st.markdown(
                        T(
                            f'<div class="ref-crew" style="padding:0">Entrega</div><strong>{record["Entrega"].strftime("%d-%m-%Y")}</strong>'
                        ),
                        unsafe_allow_html=True,
                    )
                with b:
                    remaining = days_left(record)
                    color = "#b23d38" if remaining < 0 else "#a66b16" if remaining <= 5 else "#16704b"
                    label = "Plazo al aprobar" if archived else "Plazo restante"
                    remaining_label = f"{abs(remaining)} días de atraso" if remaining < 0 else f"{remaining} días"
                    st.markdown(
                        T(
                            f'<div class="ref-crew" style="padding:0">{label}</div><strong style="color:{color};">{remaining_label}</strong>'
                        ),
                        unsafe_allow_html=True,
                    )
                with c:
                    st.progress(record["Avance"], text=T(f'Avance del CAPEX · {record["Avance"]}%'))
                with d:
                    if archived:
                        st.markdown(T("**Aprobado · Solo consulta**"))
                    else:
                        with st.popover(T(record["Estado"]), icon=":material/edit_note:", width="stretch"):
                            st.caption(T("Avance declarado de demostración; no calculado."))
                            statuses = ["Borrador", "En desarrollo", "En revisión"]
                            status = st.selectbox(
                                T("Estado"),
                                statuses,
                                index=statuses.index(record["Estado"]),
                                key=f"status_{record['Código']}",
                                format_func=T,
                            )
                            progress = st.slider(
                                T("Avance (%)"), 0, 100, record["Avance"], key=f"progress_{record['Código']}"
                            )
                            if st.button(T("Guardar estado"), key="save_project_state", width="stretch"):
                                update_project(project, status, progress)
                                st.rerun()
                            if record["Estado"] == "En revisión":
                                confirm = st.checkbox(
                                    T("Confirmo archivar esta revisión en solo consulta"),
                                    key=f"archive_confirm_{record['Código']}",
                                )
                                errors, warnings, _ = validation_state(project)
                                st.button(
                                    T("Aprobar y archivar"),
                                    key="archive_project",
                                    type="primary",
                                    disabled=not confirm or not valid(project),
                                    width="stretch",
                                    on_click=archive_project,
                                    args=(project,),
                                )
                                if errors or warnings:
                                    st.caption(T("Resuelve primero las incidencias simuladas en Console."))
            with st.container(border=True, gap="small"):
                header = """<thead><tr><th rowspan="2">Contrato</th><th rowspan="2">Descripción</th>
                <th colspan="2">Compras directas</th><th>Compras contratista</th>
                <th colspan="2">Construcción</th><th rowspan="2">Total USD</th><th rowspan="2">%</th><th rowspan="2" title="Ver detalle"></th></tr>
                <tr><th>Foráneo USD</th><th>Local USD</th><th>Local USD</th><th>Costo USD</th><th>HH</th></tr></thead>"""

                def link_to(target, label):
                    return f'<button type="button" class="detail-link" data-view="{target}" aria-label="{label}" title="{label}">→</button>'

                def area_row(values, css="", target=None, link_label=""):
                    cells = "".join(
                        f"<td>{number(v) if isinstance(v,int) else escape(str(v))}</td>" for v in values
                    )
                    return (
                        f'<tr class="{css}">'
                        + cells
                        + "<td>"
                        + (link_to(target, link_label) if target else "")
                        + "</td></tr>"
                    )

                def section(label):
                    return f'<tr class="section"><td colspan="10">{escape(label)}</td></tr>'

                def money_row(label, value, css="", target=None, link_label=""):
                    return area_row(("", label, "", "", "", "", "", value, ""), css, target, link_label)

                table_rows = section("COSTOS DIRECTOS / CONTRATOS")
                table_rows += "".join(
                    area_row(item, target=f"contract:{item[0]}", link_label=f"Ver contrato {item[0]}")
                    for item in project_contract_rows(project)
                )
                table_rows += area_row(SYS_TOTAL, "subtotal", "direct", "Ver costos directos por SYS")
                table_rows += section("COSTOS INDIRECTOS")
                table_rows += "".join(money_row(item[1], item[2]) for item in INDIRECT_ROWS)
                table_rows += money_row(
                    "TOTAL COSTOS INDIRECTOS", INDIRECT_TOTAL, "subtotal", "indirect", "Ver costos indirectos"
                )
                table_rows += money_row("TOTAL COSTOS DIRECTOS E INDIRECTOS", SUBTOTAL, "combined")
                table_rows += money_row("Contingencia", CONTINGENCY)
                table_rows += money_row("TOTAL COSTOS DEL PROYECTO", PROJECT_TOTAL, "project-total")
                table_rows += money_row("TOTAL COSTOS EQUIPAMIENTOS I+D", RD_TOTAL)
                table_rows += money_row("CAPEX TOTAL", PROJECT_TOTAL + RD_TOTAL, "grand-total")
                markup = (
                    '<div class="table-heading">Resumen por contratos y costos indirectos</div>'
                    '<div class="sys-scroll"><table class="sys-table area-table">'
                    + header
                    + "<tbody>"
                    + table_rows
                    + "</tbody></table></div>"
                )
                area_table_component(key="area_navigation", data=T(markup), on_navigate_change=on_area_navigation)
                if removed_reference_costs(project):
                    st.warning(
                        T(
                            "Se retiraron contratos con importes de ejemplo. Los subtotales y porcentajes son referencias anteriores y están pendientes de recalcular."
                        )
                    )
                else:
                    st.caption(T("Datos de demostración · Importes estáticos; sin motor de cálculo."))
            a, b, c, d = st.columns(4)
            with a:
                st.button(
                    T("Registro de partidas"),
                    icon=":material/list_alt:",
                    key="open_partidas",
                    on_click=set_capex_view,
                    args=("partidas",),
                    width="stretch",
                )
            with b:
                st.button(
                    T("PU"),
                    icon=":material/price_check:",
                    key="open_pu",
                    on_click=set_capex_view,
                    args=("pu",),
                    width="stretch",
                )
            with c:
                st.button(
                    T("Rates & Totals"),
                    icon=":material/request_quote:",
                    key="open_rates",
                    on_click=set_capex_view,
                    args=("rates",),
                    width="stretch",
                )
            with d:
                st.button(
                    T("Bases y supuestos"),
                    icon=":material/description:",
                    key="open_bases",
                    on_click=set_capex_view,
                    args=("bases",),
                    width="stretch",
                )
    else:
        if view not in ("direct", "indirect", "pu", "rates", "contract", "sys_detail", "bases"):
            st.button(
                T("Volver a Area Summary"),
                icon=":material/arrow_back:",
                key="back_summary",
                on_click=reset_capex_view,
            )
        if view == "direct":
            with st.container(key="direct_detail", gap="small"):
                back, title, visual, console, total = st.columns(
                    [1.0, 3.5, 1.25, 1.25, 2.0], vertical_alignment="center"
                )
                tool_buttons(visual, console)
                with back:
                    st.button(
                        T("Volver"),
                        icon=":material/arrow_back:",
                        key="back_summary",
                        help="Volver a Area Summary",
                        on_click=reset_capex_view,
                        width="stretch",
                    )
                with title:
                    st.markdown(
                        T(
                            '<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Costos directos</h1>'
                        ),
                        unsafe_allow_html=True,
                    )
                with total:
                    st.markdown(
                        T(
                            f'<div class="direct-total"><small>Total costos directos</small><strong>{usd(DIRECT_TOTAL)}</strong></div>'
                        ),
                        unsafe_allow_html=True,
                    )
                context()
                with st.container(border=True, gap="small"):
                    header = """<thead><tr><th rowspan="2">SYS</th><th rowspan="2">Descripción</th>
                    <th colspan="2">Compras directas</th><th>Compras contratista</th>
                    <th colspan="2">Construcción</th><th rowspan="2">Total USD</th><th rowspan="2">%</th></tr>
                    <tr><th>Foráneo USD</th><th>Local USD</th><th>Local USD</th><th>Costo USD</th><th>HH</th></tr></thead>"""

                    def html_row(values):
                        return (
                            "<tr>"
                            + "".join(f"<td>{number(v) if isinstance(v,int) else v}</td>" for v in values)
                            + "</tr>"
                        )

                    markup = (
                        '<div class="table-heading">Resumen por sistema (SYS)</div>'
                        '<div class="sys-scroll"><table class="sys-table">'
                        + header
                        + "<tbody>"
                        + "".join(html_row(r) for r in SYS_ROWS)
                        + "</tbody><tfoot>"
                        + html_row(SYS_TOTAL)
                        + "</tfoot></table></div>"
                    )
                    st.markdown(T(markup), unsafe_allow_html=True)
                    if removed_reference_costs(project):
                        st.warning(
                            T(
                                "Resumen SYS de referencia anterior: no refleja las bajas de contratos hasta implementar el motor de cálculo."
                            )
                        )
                    else:
                        st.caption(T("Datos de demostración · Importes, HH y porcentajes ficticios."))
        elif view == "contract":
            contract = st.session_state.get("active_contract", "001")
            info = project_contract_by_id(project)[contract]
            with st.container(key="reference_detail", gap="small"):
                back, title, visual, console, total = st.columns(
                    [1.0, 3.8, 1.25, 1.25, 1.9], vertical_alignment="center"
                )
                tool_buttons(visual, console)
                with back:
                    st.button(
                        T("Volver"),
                        icon=":material/arrow_back:",
                        key="back_summary",
                        help="Volver a Area Summary",
                        on_click=reset_capex_view,
                        width="stretch",
                    )
                with title:
                    st.markdown(
                        T(
                            f'<h1 class="direct-title" style="padding:0;margin:0;font-size:26px;">{escape(contract)} · {escape(info[1])}</h1>'
                        ),
                        unsafe_allow_html=True,
                    )
                with total:
                    st.markdown(
                        T(
                            f'<div class="direct-total"><small>Total contrato</small><strong>{usd(info[7])}</strong></div>'
                        ),
                        unsafe_allow_html=True,
                    )
                context()
                with st.container(border=True, gap="small"):
                    header = """<thead><tr><th rowspan="2">SYS</th><th rowspan="2">Descripción</th>
                    <th rowspan="2">Cantidad</th><th rowspan="2">Unidad</th>
                    <th colspan="2">Compras directas</th><th>Compras contratista</th>
                    <th colspan="3">Construcción</th><th rowspan="2">Total USD</th><th rowspan="2" title="Ver partidas"></th></tr>
                    <tr><th>Foráneo USD</th><th>Local USD</th><th>Local USD</th><th>Costo USD</th>
                    <th>Manhours (USGC)</th><th>Horas hombre</th></tr></thead>"""

                    def contract_cells(r):
                        return (r[0], r[1], "", "", r[2], r[3], r[4], r[5], "", r[6], r[7])

                    def contract_row(values, target=None, css=""):
                        cells = "".join(
                            f"<td>{number(v) if isinstance(v,int) else escape(str(v))}</td>" for v in values
                        )
                        control = (
                            f'<button type="button" class="detail-link" data-view="sys:{target}" aria-label="Abrir SYS {target}" title="Abrir SYS {target}">→</button>'
                            if target
                            else ""
                        )
                        return f'<tr class="{css}">' + cells + "<td>" + control + "</td></tr>"

                    body = "".join(
                        contract_row(contract_cells(row), row[0]) for row in contract_sys_rows(contract)
                    )
                    total_row = (
                        "",
                        "TOTAL COSTOS DIRECTOS",
                        "",
                        "",
                        info[2],
                        info[3],
                        info[4],
                        info[5],
                        "",
                        info[6],
                        info[7],
                    )
                    body += contract_row(total_row, css="subtotal")
                    markup = (
                        '<div class="table-heading">Resumen del contrato por sistema (SYS)</div>'
                        '<div class="sys-scroll"><table class="sys-table area-table">'
                        + header
                        + "<tbody>"
                        + body
                        + "</tbody></table></div>"
                    )
                    area_table_component(
                        key="contract_navigation", data=T(markup), on_navigate_change=on_contract_navigation
                    )
                    st.caption(
                        T(
                            "Datos ficticios · Selecciona un SYS para abrir su registro de partidas. Los importes aún no se recalculan."
                        )
                    )
        elif view == "sys_detail":
            contract = st.session_state.get("active_contract", "001")
            sys_id = st.session_state.get("active_sys", "10")
            sys_row = next(row for row in contract_sys_rows(contract) if row[0] == sys_id)
            with st.container(key="sys_entry", gap="small"):
                back, title, visual, console, total = st.columns(
                    [1.0, 3.8, 1.25, 1.25, 1.9], vertical_alignment="center"
                )
                tool_buttons(visual, console)
                with back:
                    st.button(
                        T("Volver"),
                        icon=":material/arrow_back:",
                        key="back_contract",
                        help="Volver al origen",
                        on_click=back_from_sys,
                        width="stretch",
                    )
                with title:
                    st.markdown(
                        T(
                            f'<h1 class="direct-title" style="padding:0;margin:0;font-size:26px;">SYS {sys_id} · {escape(sys_row[1])}</h1>'
                        ),
                        unsafe_allow_html=True,
                    )
                with total:
                    st.markdown(
                        T(
                            f'<div class="direct-total"><small>Total SYS de referencia</small><strong>{usd(sys_row[7])}</strong></div>'
                        ),
                        unsafe_allow_html=True,
                    )
                st.caption(
                    T(
                        f"{project} · Contrato {contract} · Revisión {rev(record)} · "
                        + ("Solo consulta · Aprobado" if archived else "Ingreso de datos ficticios")
                    )
                )
                draft_key = (project, contract, sys_id)
                if "sys_drafts" not in st.session_state:
                    st.session_state.sys_drafts = {}
                if "sys_draft_versions" not in st.session_state:
                    st.session_state.sys_draft_versions = {}
                draft_version = st.session_state.sys_draft_versions.get(draft_key, 0)
                draft = st.session_state.sys_drafts.get(draft_key)
                initial = detail(project, contract, sys_id)
                for c in PART_COLUMNS:
                    if c not in ("Descripción", "Unidad", "Moneda"):
                        initial[c] = pd.to_numeric(initial[c], errors="coerce").astype(float)
                row_issues = [i for i in open_issues(project) if i[2] == contract and i[3] == sys_id]

                def part_indicator(description):
                    matches = [i for i in row_issues if i[4] == description]
                    return "🔴 ⚠" if any(i[1] == "Error" for i in matches) else "🟡 ⚠" if matches else ""

                initial.insert(0, "Validación", initial["Descripción"].map(part_indicator))
                with st.container(border=True, gap="small"):
                    st.markdown(T('<div class="table-heading">Partidas del sistema</div>'), unsafe_allow_html=True)
                    if row_issues:
                        for issue in row_issues:
                            if S.get("focus_issue") == issue[0]:
                                st.info(T("➜ " + issue[4]))
                            color = "#b42332" if issue[1] == "Error" else "#9a650c"
                            st.markdown(
                                T(
                                    f'<div style="color:{color};font-size:13px;font-weight:600">⚠ {escape(issue[4])} · {escape(issue[5])}</div>'
                                ),
                                unsafe_allow_html=True,
                            )
                    editor = st.data_editor(
                        initial,
                        key=f"sys_editor_{project}_{contract}_{sys_id}_{draft_version}",
                        width="stretch",
                        hide_index=True,
                        num_rows="fixed" if archived else "dynamic",
                        row_height=30,
                        disabled=True if archived else ["Validación", "Total USD (ref.)", "Catálogo PU"],
                        column_config={
                            "Catálogo PU": st.column_config.TextColumn(T("Catálogo PU"), width="medium"),
                            "Respaldo": st.column_config.SelectboxColumn(
                                T("Respaldo"), options=proof, default=proof[0], required=True
                            ),
                            "Archivo": st.column_config.SelectboxColumn(
                                T("Archivo"), options=attachments, default="—", required=True
                            ),
                            "Validación": st.column_config.TextColumn(T("Validación"), width="small"),
                            "Descripción": st.column_config.TextColumn(
                                T("Descripción"), required=True, width="large"
                            ),
                            "Cantidad": st.column_config.NumberColumn(T("Cantidad"), min_value=0.0, required=True),
                            "Unidad": st.column_config.SelectboxColumn(T("Unidad"), options=UNITS, required=True),
                            "Moneda": st.column_config.SelectboxColumn(
                                T("Moneda"), options=CURRENCIES, required=True, default="USD"
                            ),
                            **{
                                c: st.column_config.NumberColumn(T(c), min_value=0.0, format="localized")
                                for c in PART_COLUMNS[4:10]
                            },
                            "Total USD (ref.)": st.column_config.NumberColumn(
                                T("Total USD (ref.)"), format="localized"
                            ),
                        },
                    )
                    if not archived and st.button(
                        T("Guardar borrador de sesión"), icon=":material/save:", key="save_sys", type="primary"
                    ):
                        if editor.empty or (
                            editor["Descripción"].fillna("").str.strip().ne("").all()
                            and editor["Unidad"].isin(UNITS).all()
                            and editor["Moneda"].isin(CURRENCIES).all()
                            and editor["Cantidad"].notna().all()
                        ):
                            save_rows(
                                editor.drop(columns="Validación").to_dict("records"), draft_key, draft_version
                            )
                        else:
                            st.warning(T("Completa descripción, cantidad, unidad y moneda en cada partida."))
                    if not archived:
                        part_tools(editor, draft_key, draft_version)
                    if st.session_state.get("sys_saved_notice") == draft_key:
                        st.success(T("Borrador guardado temporalmente en esta sesión."))
                        del st.session_state.sys_saved_notice
                    st.caption(
                        T(
                            "Importes en la moneda de origen seleccionada. Los totales USD son referencias fijas: no se recalculan. El borrador no se guarda en una base de datos ni se comparte."
                        )
                    )
        elif view == "indirect":
            with st.container(key="indirect_detail", gap="small"):
                back, title, visual, console, total = st.columns(
                    [1.0, 3.5, 1.25, 1.25, 2.0], vertical_alignment="center"
                )
                tool_buttons(visual, console)
                with back:
                    st.button(
                        T("Volver"),
                        icon=":material/arrow_back:",
                        key="back_summary",
                        help="Volver a Area Summary",
                        on_click=reset_capex_view,
                        width="stretch",
                    )
                with title:
                    st.markdown(
                        T(
                            '<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Costos indirectos</h1>'
                        ),
                        unsafe_allow_html=True,
                    )
                with total:
                    st.markdown(
                        T(
                            f'<div class="direct-total"><small>Total costos indirectos</small><strong>{usd(INDIRECT_TOTAL)}</strong></div>'
                        ),
                        unsafe_allow_html=True,
                    )
                context()
                with st.container(border=True, gap="small"):
                    header = (
                        "<thead><tr><th>SYS</th><th>Descripción</th><th>Unidad</th><th>Total USD</th></tr></thead>"
                    )
                    body = ""
                    for group, group_total, children in INDIRECT_DETAILS:
                        body += f'<tr class="indirect-group"><td></td><td>{escape(group)}</td><td></td><td>{number(group_total)}</td></tr>'
                        for label, cost in children:
                            body += f'<tr><td></td><td class="indirect-child">{escape(label)}</td><td>gl</td><td>{number(cost)}</td></tr>'
                    footer = f"<tfoot><tr><td></td><td>SUBTOTAL COSTOS INDIRECTOS</td><td></td><td>{number(INDIRECT_TOTAL)}</td></tr></tfoot>"
                    markup = (
                        '<div class="table-heading">Detalle por concepto</div>'
                        '<div class="sys-scroll"><table class="sys-table indirect-table">'
                        + header
                        + "<tbody>"
                        + body
                        + "</tbody>"
                        + footer
                        + "</table></div>"
                    )
                    st.markdown(T(markup), unsafe_allow_html=True)
                    st.caption(T("Datos ficticios · La contingencia se presenta por separado en Area Summary."))
        elif view in ("pu", "rates"):
            with st.container(key="reference_detail", gap="small"):
                back, title, visual, console, unit = st.columns(
                    [1.0, 3.5, 1.25, 1.25, 2.0], vertical_alignment="center"
                )
                tool_buttons(visual, console)
                with back:
                    st.button(
                        T("Volver"),
                        icon=":material/arrow_back:",
                        key="back_summary",
                        help="Volver a Area Summary",
                        on_click=reset_capex_view,
                        width="stretch",
                    )
                with title:
                    heading = "PU · Precios unitarios" if view == "pu" else "Rates &amp; Totals"
                    st.markdown(
                        T(f'<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">{heading}</h1>'),
                        unsafe_allow_html=True,
                    )
                with unit:
                    units = "CLP / HH" if view == "rates" else "CLP"
                    st.markdown(
                        T(
                            f'<div class="direct-total"><small>Moneda de referencia</small><strong>{units}</strong></div>'
                        ),
                        unsafe_allow_html=True,
                    )
                st.caption(T(f"{project} · Revisión {rev(record)} · Datos ficticios · Solo consulta"))

                def cells(values):
                    return "".join(
                        f"<td>{number(x) if isinstance(x,int) else escape(str(x))}</td>" for x in values
                    )

                if view == "pu":
                    with st.container(border=True, gap="small"):
                        parameters = [
                            ("Factor equipos y herramientas", "2,00%"),
                            ("Factor utilidad compras contratista", "5,00%"),
                            ("Dólar / CLP", number(fx_applied(project, "USD"))),
                            ("Euro / CLP", number(fx_applied(project, "EUR"))),
                            ("UF / CLP", number(fx_applied(project, "UF"))),
                        ]
                        factors = (
                            '<div class="ref-params">'
                            + "".join(
                                f"<div><small>{escape(k)}</small><strong>{escape(v)}</strong></div>"
                                for k, v in parameters
                            )
                            + "</div>"
                        )
                        crews = '<div class="ref-crew"><span>Civil (S) <b>10.400 CLP/HH</b></span><span>Mecánica (M) <b>13.000 CLP/HH</b></span><span>Electricidad / control (E) <b>13.000 CLP/HH</b></span></div>'
                        st.markdown(
                            T('<div class="table-heading">Parámetros de referencia</div>' + factors + crews),
                            unsafe_allow_html=True,
                        )
                    with st.container(border=True, gap="small"):
                        header = """<thead><tr><th rowspan="2">CODE</th><th rowspan="2">ESP</th>
                        <th rowspan="2">DESCRIPCIÓN</th><th rowspan="2">UNIDAD</th>
                        <th colspan="2">DIRECT PURCHASE</th><th>CONTRACTOR PURCHASE</th>
                        <th colspan="4">LABOR COST</th><th rowspan="2">PRECIO UNITARIO</th></tr>
                        <tr><th>Foráneo</th><th>Local</th><th>Local</th><th>Equipos / herramientas</th>
                        <th>Tarifa</th><th>HH</th><th>Mano de obra</th></tr></thead>"""
                        body = ""
                        for group, rows in PU_GROUPS:
                            body += f'<tr class="ref-group"><td colspan="12">{escape(group)}</td></tr>'
                            body += "".join("<tr>" + cells(r) + "</tr>" for r in rows)
                        st.markdown(
                            T(
                                '<div class="table-heading">Catálogo de precios unitarios</div>'
                                '<div class="sys-scroll"><table class="sys-table ref-table pu-table">'
                                + header
                                + "<tbody>"
                                + body
                                + "</tbody></table></div>"
                            ),
                            unsafe_allow_html=True,
                        )
                        st.caption(
                            T(
                                "Catálogo ilustrativo y parcial · Moneda CLP · Las cotizaciones muestran la selección de Bases y supuestos; el catálogo aún no se recalcula."
                            )
                        )
                else:
                    with st.container(border=True, gap="small"):
                        header = """<thead><tr><th rowspan="2">Disciplina</th><th rowspan="2">Base Rate</th>
                        <th rowspan="2">Social Charges</th><th colspan="6">Additional Costs</th>
                        <th rowspan="2">Small Tools</th><th rowspan="2">Total Direct Labor<br>CLP / HH</th></tr>
                        <tr><th>Housing</th><th>Zone</th><th>Mob/Demob &amp; Travel</th><th>Food</th>
                        <th>Consumables / Safety</th><th>Office Supplies</th></tr></thead>"""
                        percentage_row = (
                            "(% de la base)",
                            "—",
                            "30%",
                            "0%",
                            "0%",
                            "0%",
                            "0%",
                            "0%",
                            "0%",
                            "0%",
                            "—",
                        )
                        body = '<tr class="ref-group">' + cells(percentage_row) + "</tr>"
                        body += "".join("<tr>" + cells(row) + "</tr>" for row in WAGE_ROWS)
                        st.markdown(
                            T(
                                '<div class="table-heading">Table 1 · Labour Charge Out Rate — Direct Costs</div>'
                                '<div class="sys-scroll"><table class="sys-table ref-table rate-table">'
                                + header
                                + "<tbody>"
                                + body
                                + "</tbody></table></div>"
                            ),
                            unsafe_allow_html=True,
                        )
                    with st.container(border=True, gap="small"):
                        result_rows = [
                            ("TOTAL CIVIL WAGE RATE", "10.400", "10,40"),
                            ("TOTAL MECHANICAL WAGE RATE", "13.000", "13,00"),
                            ("Tarifa media de referencia", "11.700", "11,70"),
                        ]
                        body = "".join(
                            '<tr class="' + ("ref-group" if i == 2 else "") + '">' + cells(row) + "</tr>"
                            for i, row in enumerate(result_rows)
                        )
                        st.markdown(
                            T(
                                '<div class="table-heading">Tarifas de referencia</div><div class="sys-scroll">'
                                '<table class="sys-table ref-table"><thead><tr><th>Concepto</th><th>CLP / HH</th><th>USD / HH</th></tr></thead><tbody>'
                                + body
                                + "</tbody></table></div>"
                            ),
                            unsafe_allow_html=True,
                        )
                        st.caption(
                            T(
                                "Valores estáticos con un dólar ficticio de CLP 1.000. Tabla 2 y motor de cálculo pendientes de definición."
                            )
                        )
        elif view == "partidas":
            title, visual, console = st.columns([5, 1.25, 1.25], vertical_alignment="center")
            with title:
                st.title(T("Registro de partidas"))
            tool_buttons(visual, console)
            st.caption(
                T(
                    f"{project} · Revisión {rev(record)} · Moneda USD · "
                    + ("Solo consulta · Aprobado" if archived else "Ejemplo de ingreso")
                )
            )
            st.caption(T("Edición demostrativa de cantidades y precios. No se recalculan los resúmenes."))
            discipline = st.selectbox(
                T("Filtrar por disciplina"), ["Todas"] + sorted(SUMMARY["Disciplina"].tolist()), format_func=T
            )
            table = pd.DataFrame(ROWS if record["Demo"] else [], columns=COLUMNS)
            if discipline != "Todas":
                table = table[table["Disciplina"] == discipline].reset_index(drop=True)
            st.data_editor(
                table,
                hide_index=True,
                width="stretch",
                disabled=(
                    True if archived else ["Código", "Disciplina", "Partida", "Unidad", "Total USD ilustrativo"]
                ),
                key=f"editor_{project}_{discipline}",
                column_config={
                    "Cantidad": st.column_config.NumberColumn(T("Cantidad"), min_value=0),
                    "P. unitario USD": st.column_config.NumberColumn(
                        T("P. unitario USD"), min_value=0, format="dollar"
                    ),
                    "Total USD ilustrativo": st.column_config.NumberColumn(
                        T("Total USD ilustrativo"), format="dollar"
                    ),
                },
            )
            st.caption(T("Cambios temporales de la sesión. No se guardan ni se comparten con otros usuarios."))
        elif view == "bases":
            with st.container(key="reference_detail", gap="small"):
                back, title, visual, console, unit = st.columns(
                    [1.0, 3.8, 1.25, 1.25, 1.9], vertical_alignment="center"
                )
                tool_buttons(visual, console)
                with back:
                    st.button(
                        T("Volver"),
                        icon=":material/arrow_back:",
                        key="back_summary",
                        on_click=reset_capex_view,
                        width="stretch",
                    )
                with title:
                    st.markdown(
                        T(
                            '<h1 class="direct-title" style="padding:0;margin:0;font-size:30px;">Bases y supuestos</h1>'
                        ),
                        unsafe_allow_html=True,
                    )
                with unit:
                    st.markdown(
                        T(
                            '<div class="direct-total"><small>Moneda del estimado</small><strong>USD</strong></div>'
                        ),
                        unsafe_allow_html=True,
                    )
                st.caption(T(f"{project} · Revisión {rev(record)} · Datos ficticios · Parámetros de sesión"))
                with st.container(border=True, gap="small"):
                    heading, refresh = st.columns([5, 2], vertical_alignment="center")
                    with heading:
                        st.markdown(T('<div class="table-heading">Tipos de cambio</div>'), unsafe_allow_html=True)
                        st.caption(T(f"Fuente de demostración · Muestra {fx_settings(project)['sample']+1:02d}"))
                    with refresh:
                        st.button(
                            T("Actualizar referencias"),
                            icon=":material/refresh:",
                            key="fx_refresh",
                            width="stretch",
                            disabled=archived,
                            on_click=update_fx,
                            args=(project, "refresh"),
                            help="Alterna entre cotizaciones ficticias para probar el comportamiento.",
                        )
                    settings = fx_settings(project)
                    body = ""
                    for currency, name in FX_NAMES.items():
                        frozen = settings["frozen"].get(currency)
                        mode = (
                            f'<span class="fx-locked">Congelado · Muestra {frozen["sample"]+1:02d}</span>'
                            if frozen
                            else '<span class="fx-auto">Automático (simulado)</span>'
                        )
                        action = (
                            ""
                            if archived
                            else f'<button class="fx-action" type="button" data-view="fx:{"unfreeze" if frozen else "freeze"}:{currency}">{"Descongelar" if frozen else "Congelar valor"}</button>'
                        )
                        body += f'<tr><td><b>{currency}</b> · {escape(name)}</td><td>{number(fx_reference(project)[currency])}</td><td>{number(fx_applied(project,currency))}</td><td>{mode}</td><td>{action or "—"}</td></tr>'
                    markup = (
                        '<div class="sys-scroll"><table class="sys-table fx-table"><thead><tr><th>Moneda / unidad</th><th>Referencia CLP</th><th>Aplicado CLP</th><th>Modalidad</th><th>Acción</th></tr></thead><tbody>'
                        + body
                        + "</tbody></table></div>"
                    )
                    area_table_component(key="fx_navigation", data=T(markup), on_navigate_change=on_fx_navigation)
                    st.caption(
                        T(
                            "Valores por 1 USD, 1 EUR o 1 UF, expresados en CLP. Actualizar referencias no modifica los valores congelados. No hay consulta real ni conversión de importes todavía."
                        )
                    )
                with st.container(border=True, gap="small"):
                    st.markdown(
                        T('<div class="table-heading">Parámetros del estimado</div>'), unsafe_allow_html=True
                    )
                    parameters = [
                        ("Escenario", "Estimado de demostración"),
                        ("Moneda base", "USD"),
                        ("Revisión", rev(record)),
                        ("Equipos y herramientas", "2,00%"),
                        ("Utilidad compras contratista", "5,00%"),
                        ("Contingencia", usd(CONTINGENCY) + " (referencia fija)"),
                        ("Método de cálculo", "Pendiente de implementación según instructivo"),
                    ]
                    body = "".join(f"<tr><td>{escape(k)}</td><td>{escape(v)}</td></tr>" for k, v in parameters)
                    st.markdown(
                        T(
                            '<div class="sys-scroll"><table class="sys-table ref-table"><thead><tr><th>Concepto</th><th>Referencia</th></tr></thead><tbody>'
                            + body
                            + "</tbody></table></div>"
                        ),
                        unsafe_allow_html=True,
                    )
                    st.caption(
                        T(
                            "Factores ilustrativos de solo consulta. La selección de cotizaciones se conserva por proyecto durante la sesión; sin persistencia ni motor de cálculo."
                        )
                    )


elif page == "Análisis":
    analysis()
elif page == "Reportes":
    st.title(T("Reportes"))
    options = [r["Proyecto"] for r in project_records()]
    selected = st.selectbox(T("Proyecto"), options, index=options.index(project))
    reports(selected)

elif page == "Usuarios":
    st.title(T("Usuarios"))
    st.caption(T("Perfiles ficticios para revisar la interfaz. No son cuentas ni permisos reales."))
    st.dataframe(
        pd.DataFrame(
            {
                "Usuario": ["Usuario 01", "Usuario 02", "Usuario 03"],
                "Rol propuesto": ["Administrador", "Especialista", "Revisor"],
                "Estado": ["Demostración"] * 3,
            }
        ),
        hide_index=True,
        width="stretch",
    )

else:
    st.title(T("Configuración"))
    st.caption(T("Parámetros visuales. Configuración real pendiente."))
    st.text_input(T("Nombre del portal"), value="Engineering Portal", disabled=True)
    st.selectbox(T("Moneda de visualización"), ["USD"], disabled=True, format_func=T)
    st.caption(T("La integración de autenticación, base de datos y colaboración será una etapa posterior."))
