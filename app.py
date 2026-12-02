import streamlit as st
import hmac
import re
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

st.set_page_config(page_title="Registro de hernias de hiato", layout="wide")
st.title("Registro de hernias de hiato")
st.warning("Entorno público de demostración. Solo datos ficticios. No introducir datos de pacientes reales.")
cols = ["NHC","FECHA_IQ","LUGAR_CIRUGIA","TIPO_HERNIA","VOLVULO_GASTRICO","EDAD","SEXO","IMC","ASA","INDICACION","DISFAGIA_PRE","PIROSIS_PRE","REGURGITACION_PRE"]
def connect(write=False):
    scope = "https://www.googleapis.com/auth/spreadsheets" + ("" if write else ".readonly")
    creds = Credentials.from_service_account_info(dict(st.secrets["gcp_service_account"]), scopes=[scope])
    return gspread.authorize(creds).open_by_key(st.secrets["spreadsheet_id"])

expected = str(st.secrets.get("editor_password", ""))
if "editor_authenticated" not in st.session_state:
    st.session_state.editor_authenticated = False
with st.sidebar:
    if not expected:
        st.warning("Falta configurar editor_password en Secrets.")
    elif not st.session_state.editor_authenticated:
        with st.form("editor_login", clear_on_submit=True):
            password = st.text_input("Clave de edición", type="password")
            submitted = st.form_submit_button("Iniciar sesión")
        if submitted:
            if hmac.compare_digest(password.encode("utf-8"), expected.encode("utf-8")):
                st.session_state.editor_authenticated = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
    else:
        if st.button("Cerrar sesión"):
            st.session_state.editor_authenticated = False
            st.rerun()
    can_write = bool(expected) and st.session_state.editor_authenticated
    if can_write:
        st.success("Edición habilitada")
    else:
        st.caption("Modo de solo lectura")

tab, form, pits = st.tabs(["REGISTRO CLÍNICO","PREOPERATORIO","PITS-AI"])
with tab:
    if st.button("Comprobar conexión con Google Sheets"):
        try:
            creds = Credentials.from_service_account_info(dict(st.secrets["gcp_service_account"]), scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"])
            client = gspread.authorize(creds)
            client.open_by_key(st.secrets["spreadsheet_id"])
            st.success("Conexión de lectura correcta.")
        except Exception:
            st.error("No se pudo conectar. Comprueba los secretos y permisos.")
    try:
        book = connect()
        patients = pd.DataFrame(book.worksheet("PACIENTES").get_all_records())
        st.metric("Pacientes registrados", len(patients))
        if not patients.empty:
            patients = patients.sort_values("FECHAINTERVENCION", ascending=False)
        st.dataframe(patients, hide_index=True, use_container_width=True)
    except Exception:
        st.error("No se pudo leer el registro.")

with form:
    with st.form("preop"):
        nhc = st.text_input("Identificador ficticio (NHC)", placeholder="DEMO-001")
        a,b = st.columns(2)
        fecha = a.date_input("Fecha de cirugía")
        lugar = b.radio("Lugar de cirugía", ["HOSPITAL GENERAL","HOSPITAL MILITAR"], index=None)
        a,b = st.columns(2)
        tipo = a.radio("Tipo de hernia de hiato", ["I","II","III","IV"], horizontal=True, index=None)
        volvulo = b.radio("Vólvulo gástrico", ["SÍ","NO"], horizontal=True, index=None)
        a,b,c,d = st.columns(4)
        edad = a.number_input("Edad", min_value=0,max_value=120,value=None)
        sexo = b.selectbox("Sexo", ["Hombre","Mujer"], index=None)
        imc = c.number_input("IMC",min_value=0.0,value=None)
        asa = d.selectbox("ASA", ["I","II","III","IV"],index=None)
        indicacion = st.selectbox("Indicación", ["ERGE","Hernia de hiato","Hernia + ERGE","Anemia","Intolerancia oral","Otros"],index=None)
        sintomas = [st.radio(s,["SÍ","NO","NS"],horizontal=True,index=None) for s in ["Disfagia","Pirosis","Regurgitación"]]
        if st.form_submit_button("Guardar caso ficticio", disabled=not can_write):
            if not re.fullmatch(r"DEMO-[0-9]{1,12}", nhc) or not all([lugar,tipo,volvulo]):
                st.error("Utiliza un identificador DEMO- y completa hospital, tipo y vólvulo.")
            elif can_write:
                try:
                    book = connect(write=True)
                    p = book.worksheet("PACIENTES")
                    pre = book.worksheet("PREOPERATORIO")
                    if nhc in p.col_values(1) or nhc in pre.col_values(1):
                        st.error("Identificador duplicado.")
                    else:
                        def cells(values):
                            return [{"userEnteredValue": {"numberValue": v} if isinstance(v, (int, float)) else {"stringValue": str(v or "")}} for v in values]
                        book.batch_update({"requests": [
                            {"appendCells": {"sheetId": p.id, "rows": [{"values": cells([nhc, str(fecha), lugar, tipo, volvulo, sexo, edad, imc, asa])}], "fields": "userEnteredValue"}},
                            {"appendCells": {"sheetId": pre.id, "rows": [{"values": cells([nhc, "", indicacion, *sintomas])}], "fields": "userEnteredValue"}}
                        ]})
                        st.success("Caso guardado permanentemente. Recarga para verlo en el registro.")
                except Exception:
                    st.error("No se pudo guardar. Comprueba permisos de escritura y configuración.")

with pits:
    st.info("Módulo de segmentación pendiente de desarrollo.")
