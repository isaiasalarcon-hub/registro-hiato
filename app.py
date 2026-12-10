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

can_write = True
with st.sidebar:
    st.caption("Modo de prueba sin contraseña. Solo casos ficticios DEMO.")

if "page" not in st.session_state:
    st.session_state.page = "REGISTRO CLÍNICO"
def navigate(page):
    st.session_state.page = page
    if page == "REGISTRO CLÍNICO":
        st.session_state.table_version = st.session_state.get("table_version",0) + 1
    st.session_state.scroll_top = True
if st.session_state.pop("scroll_top", False):
    import streamlit.components.v1 as components
    components.html("""<script>try { const d=window.parent.document; const e=d.querySelector('[data-testid="stMain"]') || d.querySelector('[data-testid="stAppViewContainer"]'); if(e) e.scrollTo(0,0); window.parent.scrollTo(0,0); } catch(e) {}</script>""", height=0)
if st.session_state.pop("saved_notice", False):
    st.success("Caso guardado permanentemente.")
if st.session_state.page == "REGISTRO CLÍNICO":
    a,b = st.columns(2)
    a.button("＋ Nuevo paciente", on_click=navigate, args=("PREOPERATORIO",), use_container_width=True)
    b.button("Actualizar", use_container_width=True)
    try:
        book = connect()
        patients = pd.DataFrame(book.worksheet("PACIENTES").get_all_records(numericise_ignore=["all"]))
        st.metric("Pacientes registrados", len(patients))
        if not patients.empty:
            patients["NHC"] = patients["NHC"].astype(str)
            patients["_fecha"] = pd.to_datetime(patients["FECHAINTERVENCION"], errors="coerce")
            patients = patients.sort_values("_fecha", ascending=False)
            query = st.text_input("Buscar NHC")
            tipos = st.multiselect("Tipo de hernia", ["I","II","III","IV"])
            if query:
                patients = patients[patients["NHC"].str.contains(query, regex=False, case=False)]
            if tipos:
                patients = patients[patients["TIPO_HERNIA"].astype(str).isin(tipos)]
            patients["FECHA IQ"] = patients["_fecha"].dt.strftime("%d/%m/%Y").fillna("")
            for name in ["PREOPERATORIO","OPERATORIO","POSTOPERATORIO","SEGUIMIENTO"]:
                rows = book.worksheet(name).get_all_records(numericise_ignore=["all"])
                present = {str(row.get("NHC")) for row in rows if any(v not in ("",None) for k,v in row.items() if k!="NHC")}
                patients[name] = patients["NHC"].map(lambda x: "🟠" if x in present else "⚪")
            st.caption("🟠 Datos existentes, pendientes de validar · ⚪ Sin datos")
            visible = patients[["NHC","FECHA IQ","PREOPERATORIO","OPERATORIO","POSTOPERATORIO","SEGUIMIENTO"]].rename(columns={"TIPO_HERNIA":"HERNIA","PREOPERATORIO":"PRE","OPERATORIO":"IQ","POSTOPERATORIO":"POST","SEGUIMIENTO":"SEG"})
            event = st.dataframe(visible, hide_index=True, use_container_width=True, on_select="rerun", selection_mode="single-row", key="patient_table_" + str(st.session_state.get("table_version",0)))
            if event.selection.rows:
                nhc_selected = str(visible.iloc[event.selection.rows[0]]["NHC"])
                st.session_state.selected_nhc = nhc_selected
                navigate("FICHA")
                st.rerun()
    except Exception as exc:
        st.error("No se pudo leer el registro: " + type(exc).__name__)
        import logging
        logging.exception("Error al leer registro")

if st.session_state.page == "FICHA":
    nhc_selected = st.session_state.get("selected_nhc","")
    st.subheader("Paciente " + nhc_selected)
    st.button("Cerrar", on_click=navigate, args=("REGISTRO CLÍNICO",))
    try:
        book = connect()
        for tab, name in zip(st.tabs(["PREOPERATORIO","OPERATORIO","POSTOPERATORIO","SEGUIMIENTO"]), ["PREOPERATORIO","OPERATORIO","POSTOPERATORIO","SEGUIMIENTO"]):
            with tab:
                sheets = ["PACIENTES",name] if name=="PREOPERATORIO" else [name]
                for sheet in sheets:
                    rows = [r for r in book.worksheet(sheet).get_all_records(numericise_ignore=["all"]) if str(r.get("NHC"))==nhc_selected]
                    if rows:
                        for row in rows:
                            st.dataframe(pd.DataFrame([{"Campo":k,"Valor":str(v)} for k,v in row.items() if k!="NHC"]),hide_index=True,use_container_width=True)
                    else:
                        st.info("Sin datos registrados.")
                st.caption("Consulta de datos. Edición de este bloque pendiente.")
    except Exception:
        st.error("No se pudo abrir la ficha.")

if st.session_state.page == "PREOPERATORIO":
    with st.container():
        nhc = st.text_input("Identificador ficticio (NHC)", placeholder="DEMO-001")
        a,b = st.columns(2)
        fecha = a.date_input("Fecha de cirugía")
        lugar = b.radio("Lugar de cirugía", ["HOSPITAL GENERAL","HOSPITAL MILITAR"], index=None)
        a,b = st.columns(2)
        tipo = a.radio("Tipo de hernia de hiato", ["I","II","III","IV"], horizontal=True, index=None)
        volvulo = b.radio("Vólvulo gástrico", ["SÍ","NO"], horizontal=True, index=None)
        urgente = st.radio("Ingreso urgente", ["SÍ","NO"], horizontal=True, index=None, key="ingreso_urgente") if volvulo == "SÍ" else None
        a,b,c,d = st.columns(4)
        edad = a.number_input("Edad", min_value=0,max_value=120,value=None)
        sexo = b.radio("Sexo", ["HOMBRE","MUJER"], horizontal=True, index=None)
        imc = c.number_input("IMC",min_value=0.0,value=None)
        asa = d.selectbox("ASA", ["I","II","III","IV"],index=None)
        indicacion = st.pills("Indicación", ["ERGE","DISFAGIA","DOLOR","ANEMIA","OTRO"], selection_mode="multi")
        otro = st.text_input("Especificar otra indicación") if "OTRO" in indicacion else ""
        sintomas = [st.radio(s,["SÍ","NO","NS"],horizontal=True,index=None) for s in ["Disfagia","Pirosis","Regurgitación"]]
        guardar, cerrar = st.columns(2)
        cerrar.button("Cerrar", on_click=navigate, args=("REGISTRO CLÍNICO",), use_container_width=True)
        if guardar.button("Guardar caso ficticio", disabled=not can_write, use_container_width=True):
            if not re.fullmatch(r"DEMO-[0-9]{1,12}", nhc) or not all([lugar,tipo,volvulo]):
                st.error("Utiliza un identificador DEMO- y completa hospital, tipo y vólvulo.")
            elif "OTRO" in indicacion and not otro.strip():
                st.error("Especifica la otra indicación.")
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
                            {"appendCells": {"sheetId": p.id, "rows": [{"values": cells([nhc, str(fecha), lugar, tipo, volvulo, sexo, edad, imc, asa, "", "", "", urgente])}], "fields": "userEnteredValue"}},
                            {"appendCells": {"sheetId": pre.id, "rows": [{"values": cells([nhc, otro.strip(), "; ".join(indicacion), *sintomas])}], "fields": "userEnteredValue"}}
                        ]})
                        st.session_state.saved_notice = True
                        navigate("REGISTRO CLÍNICO")
                        st.rerun()
                except Exception:
                    st.error("No se pudo guardar. Comprueba permisos de escritura y configuración.")

if st.session_state.page == "PITS-AI":
    st.info("Módulo de segmentación pendiente de desarrollo.")
