import streamlit as st
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

st.set_page_config(page_title="Registro de hernias de hiato", layout="wide")
st.title("Registro de hernias de hiato")
st.warning("Entorno público de demostración. Solo datos ficticios. No introducir datos de pacientes reales.")
cols = ["NHC","FECHA_IQ","LUGAR_CIRUGIA","TIPO_HERNIA","VOLVULO_GASTRICO","EDAD","SEXO","IMC","ASA","INDICACION","DISFAGIA_PRE","PIROSIS_PRE","REGURGITACION_PRE"]
if "demo" not in st.session_state:
    st.session_state.demo = []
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
    st.dataframe(pd.DataFrame(st.session_state.demo, columns=cols), hide_index=True, use_container_width=True)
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
        if st.form_submit_button("Guardar caso ficticio"):
            if not nhc.startswith("DEMO-") or not all([lugar,tipo,volvulo]):
                st.error("Utiliza un identificador DEMO- y completa hospital, tipo y vólvulo.")
            elif any(r[0]==nhc for r in st.session_state.demo):
                st.error("Identificador duplicado.")
            else:
                st.session_state.demo.append([nhc,str(fecha),lugar,tipo,volvulo,edad,sexo,imc,asa,indicacion,*sintomas])
                st.success("Caso guardado temporalmente en esta sesión.")
with pits:
    st.info("Módulo de segmentación pendiente de desarrollo.")
