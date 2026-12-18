import streamlit as st
import hmac
import re
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

st.set_page_config(page_title="Registro de hernias de hiato", layout="wide")
st.markdown("""<style>
.stApp {background:#f0f5f8;color:#173b53;}
html,body,button,input,textarea,select,p,label,h1,h2,h3,h4 {font-family:Arial,Helvetica,sans-serif !important;}
[data-testid="stHeader"] {background:#173b53;}
[data-testid="stSidebar"] {background:#e8eef5;}
[data-testid="stMainBlockContainer"] {max-width:1180px;padding-top:1.4rem;}
h1,h2,h3,h4 {color:#173b53;}
.clinical-banner {background:#173b53;color:white;font-size:21px;font-weight:700;padding:17px 20px;border-radius:6px;margin-bottom:12px;}
[data-testid="stVerticalBlock"] {gap:.55rem;}
[data-testid="stWidgetLabel"] p {font-size:14px;font-weight:700;color:#173b53;}
[data-testid="stButton"] button {background:#166987;color:white;border:1px solid #166987;border-radius:7px;min-height:36px;font-size:14px;}
[data-testid="stButton"] button:hover {background:#104d65;color:white;}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stDateInput"] input {background:white;color:#172f40;font-size:14px;}
[data-baseweb="input"],[data-baseweb="select"] > div {border-radius:6px;border-color:#cbd6df;background:white;}
[data-testid="stTabs"] [role="tablist"] {gap:6px;flex-wrap:wrap;border:0;}
[data-testid="stTabs"] [role="tab"] {background:#dce8ee;color:#173b53;border-radius:7px;padding:8px 14px;height:auto;min-height:38px;}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {background:#166987;color:white;}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {color:white;}
[data-testid="stTabs"] [data-baseweb="tab-highlight"],[data-testid="stTabs"] [data-baseweb="tab-border"] {display:none;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#d4dfe6;border-radius:10px;background:white;}
[data-testid="stRadio"] [role="radiogroup"] {gap:6px;flex-wrap:wrap;}
[data-testid="stRadio"] [role="radiogroup"] label {background:#e8eef5;border:1px solid #cbd9e3;border-radius:6px;padding:6px 12px;margin:0;}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {background:#166987;color:white;border-color:#166987;}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p {color:white;}
[data-testid="stMetric"] {background:white;border:1px solid #d5e0e7;border-radius:8px;padding:10px 16px;}
@media(max-width:640px){.clinical-banner{font-size:16px;padding:12px;}[data-testid="stMainBlockContainer"]{padding-left:12px;padding-right:12px;}[data-testid="stTabs"] [role="tab"]{padding:7px 9px;font-size:12px;}}
.st-key-patient_list {max-width:740px;margin-inline:auto;gap:0!important;padding:0!important;background:white;overflow:hidden;}
.st-key-patient_list [data-testid="stVerticalBlock"] {gap:0!important;}
.st-key-patient_list [data-testid="stHorizontalBlock"] {
 display:grid!important;grid-template-columns:1.55fr 1.8fr .9fr .7fr 1fr .85fr;
 gap:3px!important;align-items:center;padding:0 6px;min-height:42px;
 border-bottom:1px solid #e1e8ed;background:white;
}
.st-key-patient_list [data-testid="stHorizontalBlock"]:has(strong) {background:#e8eef5;min-height:36px;}
.st-key-patient_list [data-testid="stHorizontalBlock"] > * {width:100%!important;min-width:0!important;max-width:100%!important;}
.st-key-patient_list [data-testid="stHorizontalBlock"] p {margin:0;line-height:1.35;text-align:center;white-space:nowrap;font-size:14px;}
.st-key-patient_list [data-testid="stHorizontalBlock"] [data-testid="stMarkdownContainer"] {width:100%;text-align:center;}
.st-key-patient_list [data-testid="stButton"] button {background:transparent;color:#086784;border:0;padding:0;min-height:41px;width:100%;}
.st-key-patient_list [data-testid="stButton"] button p {color:inherit;font-weight:600;white-space:normal;overflow-wrap:anywhere;}
.st-key-patient_list [data-testid="stButton"] button:hover {background:#e8eef5;text-decoration:underline;}
@media(max-width:640px){
 .st-key-patient_list [data-testid="stHorizontalBlock"] {padding:0 2px;gap:1px!important;}
 .st-key-patient_list [data-testid="stHorizontalBlock"] p {font-size:clamp(11px,3.2vw,14px);}
 .st-key-patient_list [data-testid="stHorizontalBlock"] strong {font-size:clamp(10px,3vw,13px);}
}


[data-testid="stRadio"] [role="radiogroup"] label > div:first-child {display:none !important;}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {background:#d5e7ee;color:#173b53;border:1px solid #6798ab;box-shadow:none;}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p {color:#173b53;font-weight:600;}
[data-testid="stRadio"] [role="radiogroup"] label:focus-within {outline:2px solid #6798ab;outline-offset:2px;}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {background:#d5e7ee;color:#173b53;border-bottom:2px solid #6798ab;}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {color:#173b53;}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {background:#6798ab !important;}
[data-testid="stTabs"] [role="tab"] {border-bottom:2px solid transparent;}

/* Campos pendientes: naranja suave, solo en el control que falta. */
[class*="st-key-pending_"]:has(.pending-field-marker) {
    background:#fff3e4;
    border:1px solid #e8b678;
    border-radius:8px;
    padding:6px 9px;
}
[class*="st-key-pending_"]:has(.pending-field-marker) [data-testid="stWidgetLabel"] p {
    color:#995619;
}
[class*="st-key-pending_"] [data-testid="stElementContainer"]:has(.pending-field-marker) {
    display:none;
}
</style>""",unsafe_allow_html=True)
st.markdown('<div class="clinical-banner">REGISTRO HERNIAS DE HIATO - EGB - VIRGEN DEL ROCÍO</div>',unsafe_allow_html=True)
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
    st.session_state.page = "PITS-AI" if st.query_params.get("modulo") == "pits" else "REGISTRO CLÍNICO"
def navigate(page):
    st.session_state.pop("case_snapshot",None)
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
            if query:
                patients = patients[patients["NHC"].str.contains(query, regex=False, case=False)]
            patients["FECHA IQ"] = patients["_fecha"].dt.strftime("%d/%m/%Y").fillna("")
            for name in ["PREOPERATORIO","OPERATORIO","POSTOPERATORIO","SEGUIMIENTO"]:
                rows = book.worksheet(name).get_all_records(numericise_ignore=["all"])
                present = {str(row.get("NHC")) for row in rows if any(v not in ("",None) for k,v in row.items() if k!="NHC")}
                patients[name] = patients["NHC"].map(lambda x: "🟠" if x in present else "⚪")
            st.caption("🟠 Datos existentes, pendientes de validar · ⚪ Sin datos")
            visible = patients[["NHC","FECHA IQ","PREOPERATORIO","OPERATORIO","POSTOPERATORIO","SEGUIMIENTO"]].rename(columns={"TIPO_HERNIA":"HERNIA","PREOPERATORIO":"PRE","OPERATORIO":"IQ","POSTOPERATORIO":"POST","SEGUIMIENTO":"SEG"})
            def open_patient(nhc):
                st.session_state.selected_nhc = str(nhc)
                navigate("FICHA")
            with st.container(border=True,key="patient_list"):
                header = st.columns([1.5,1.7,1,1,1,1])
                for col,label in zip(header,["NHC","FECHA IQ","PRE","IQ","POST","SEG"]):
                    col.markdown("**"+label+"**")
                for _, row in visible.iterrows():
                    c = st.columns([1.5,1.7,1,1,1,1],vertical_alignment="center")
                    c[0].button(str(row["NHC"]),key="open_"+str(row["NHC"]),on_click=open_patient,args=(row["NHC"],),use_container_width=True)
                    c[1].write(row["FECHA IQ"])
                    for col,k in zip(c[2:],["PRE","IQ","POST","SEG"]):
                        col.write(row[k])
            st.caption(f"{len(visible)} pacientes encontrados")
    except Exception as exc:
        st.error("No se pudo leer el registro: " + type(exc).__name__)
        import logging
        logging.exception("Error al leer registro")

def has_section_data(row):
    return any(v not in ("",None) for k,v in row.items() if k != "NHC")

def pending_widget(widget, label, *args, highlight=True, valid=None, **kwargs):
    """Mark an unanswered visible field, using its current widget value."""
    if not highlight:
        return widget(label, *args, **kwargs)
    with st.container(key="pending_"+kwargs["key"]):
        value=widget(label, *args, **kwargs)
        complete=valid(value) if valid is not None else (
            value is not None and (bool(value.strip()) if isinstance(value,str)
                                   else bool(value) if isinstance(value,(list,tuple)) else True))
        if not complete:
            st.markdown('<span class="pending-field-marker"></span>',unsafe_allow_html=True)
    return value

def pending_legend():
    st.caption("Los campos en naranja están pendientes de rellenar.")

def preop_fields(p, pre, prefix, highlight=False):
    p,pre=dict(p),dict(pre)
    def radio(d,k,label,choices,mapping=None):
        raw=str(d.get(k,"") or "").strip()
        norm=raw[:-2] if raw.endswith(".0") else raw
        norm=(mapping or {}).get(norm,norm.upper())
        value=pending_widget(st.radio,label,choices,index=choices.index(norm) if norm in choices else None,horizontal=True,key=prefix+k,highlight=highlight)
        if value is not None: d[k]=value
        return value
    def yn(d,k,label):
        return radio(d,k,label,["SÍ","NO"],{"0":"NO","1":"SÍ","SI":"SÍ"})
    with st.container(border=True):
        st.markdown("#### Datos generales")
        dt=pd.to_datetime(p.get("FECHAINTERVENCION",""),errors="coerce")
        date=pending_widget(st.date_input,"Fecha de cirugía",value=None if pd.isna(dt) else dt.date(),format="DD/MM/YYYY",key=prefix+"date",highlight=highlight)
        if date is not None: p["FECHAINTERVENCION"]=str(date)
        a,b,c,d=st.columns([2,1,1,2])
        with a: radio(p,"SEXO","Género",["HOMBRE","MUJER"],{"0":"MUJER","1":"HOMBRE"})
        with b:
            age=pending_widget(st.text_input,"Edad",value=str(p.get("EDAD","")).removesuffix(".0"),key=prefix+"age",highlight=highlight,valid=lambda x: x.isdigit() and 0<=int(x)<=120)
            if age and (not age.isdigit() or not 0<=int(age)<=120): st.error("Edad no válida")
            elif age: p["EDAD"]=age
        with c:
            imc=pending_widget(st.text_input,"IMC",value=str(p.get("IMC","")),key=prefix+"imc",highlight=highlight)
            if imc: p["IMC"]=imc
        with d: radio(p,"ASA","ASA",["I","II","III","IV"],{"1":"I","2":"II","3":"III","4":"IV"})
    with st.container(border=True):
        st.markdown("#### Hernia e indicación quirúrgica")
        left,right=st.columns([2,1])
        with left:
            radio(p,"TIPO_HERNIA","Tipo de hernia",["I","II","III","IV"],{"1":"I","2":"II","3":"III","4":"IV"})
        with right:
            yn(p,"VOLVULO_GASTRICO","Vólvulo gástrico")
        choices=["ERGE","DISFAGIA","DOLOR","ANEMIA","OTRO"]
        raw=str(pre.get("INDICACIÓN",""))
        initial=[x.strip() for x in raw.split(";") if x.strip() in choices]
        selected=pending_widget(st.pills,"Indicación",choices,default=initial,selection_mode="multi",key=prefix+"ind",highlight=highlight) or []
        if selected or initial: pre["INDICACIÓN"]="; ".join(selected)
        if "OTRO" in selected: pre["MOTIVO_INDICACIÓN"]=pending_widget(st.text_input,"Especificar otra indicación",value=str(pre.get("MOTIVO_INDICACIÓN","")),key=prefix+"otro",highlight=highlight)
    with st.container(border=True):
        st.markdown("#### Pruebas complementarias")
        yn(pre,"ENDOSCOPIA","Endoscopia")
        left,right=st.columns([1,3])
        with left:
            egd=yn(pre,"EGD","EGD")
        if egd=="SÍ":
            with right:
                with st.container(border=True):
                    yn(pre,"TRASTORNO_MOTOR_EGD","Trastorno motor")
                    radio(pre,"PORCENT_ESTOMAGO","Tamaño de la hernia",["<25%","25–50%","50–75%","75–100%"],{"1":"<25%","2":"25–50%","3":"50–75%","4":"75–100%"})
        left,right=st.columns([1,3])
        with left:
            mano=yn(pre,"MANOMETRIA","Manometría")
        if mano=="SÍ":
            with right:
                with st.container(border=True):
                    yn(pre,"TRASTORNO_MOTOR_MANO","Trastorno motor en manometría")
        left,right=st.columns([1,3])
        with left:
            ph=yn(pre,"PHMETRIA","pHmetría")
        if ph=="SÍ":
            with right:
                with st.container(border=True):
                    yn(pre,"RGE_PHMETRÍA","RGE en pHmetría")
        left,right=st.columns([1,3])
        with left:
            tac=yn(pre,"TC_PREOPERATORIO","TAC")
        if tac=="SÍ":
            with right:
                with st.container(border=True):
                    if yn(pre,"OTROS_ORGANOS","Otros órganos")=="SÍ":
                        choices=["COLON","DELGADO","PANCREAS","BAZO"]
                        initial=[x.strip() for x in str(pre.get("ORGANOS_HERNIADOS","")).split(";") if x.strip() in choices]
                        pre["ORGANOS_HERNIADOS"]="; ".join(pending_widget(st.pills,"Órganos herniados",choices,default=initial,selection_mode="multi",key=prefix+"organos",highlight=highlight) or [])
    return p,pre

def operator_fields(old,prefix,patient,highlight=False):
    d=dict(old)
    def pick(k,label,choices,mapping=None,dropdown=False):
        raw=str(d.get(k,"") or "").strip()
        norm=raw[:-2] if raw.endswith(".0") else raw
        norm=(mapping or {}).get(norm,norm.upper())
        index=choices.index(norm) if norm in choices else None
        if dropdown: val=pending_widget(st.selectbox,label,choices,index=index,key=prefix+k,highlight=highlight)
        else: val=pending_widget(st.radio,label,choices,index=index,horizontal=True,key=prefix+k,highlight=highlight)
        if val is not None: d[k]=val
        return val
    def yn(k,label):
        return pick(k,label,["SÍ","NO"],{"0":"NO","1":"SÍ","SI":"SÍ"})
    with st.container(border=True):
        st.markdown("#### Datos de la intervención")
        d["LUGAR_CIRUGIA"]=patient.get("LUGAR_CIRUGIA","")
        pick("LUGAR_CIRUGIA","Lugar de intervención",["GENERAL","MILITAR"],{"HOSPITAL GENERAL":"GENERAL","HOSPITAL MILITAR":"MILITAR"})
        pick("REDO","Cirugía de revisión",["SÍ","NO"],{"0":"NO","1":"SÍ","2":"SÍ","REDO":"SÍ","TRIDO":"SÍ"})
        pick("CIRUJANO","Cirujano responsable",["SOCAS","LÓPEZ BERNAL","ALARCÓN","LOZANO","SENENT","DOMÍNGUEZ","MORALES","PEREZ-ANDRES","DE JESUS","BARRANCO","NEVADO","OTRO"])
        yn("OPERADO_RESIDENTE","Operado por residente")
    with st.container(border=True):
        st.markdown("#### Ingreso urgente")
        d["INGRESO_URGENTE"]=patient.get("INGRESO_URGENTE","")
        yn("INGRESO_URGENTE","Ingreso urgente previo a la cirugía")
    with st.container(border=True):
        st.markdown("#### Cierre del hiato")
        pick("CIERRE_HIATO","Cierre de hiato",["PUNTOS SUELTOS","VLOC"])
        a,b=st.columns(2)
        for col,k,label in [(a,"PUNTOS_ANTERIORES","Puntos anteriores"),(b,"PUNTOS_POSTERIORES","Puntos posteriores")]:
            raw=str(d.get(k,"") or "")
            with col:
                val=pending_widget(st.text_input,label,value=raw.removesuffix(".0"),key=prefix+k,highlight=highlight,valid=lambda x: x.isdigit())
                if val.isdigit(): d[k]=val
                elif val: st.error("Introduce un número entero de puntos.")
    with st.container(border=True):
        st.markdown("#### Malla")
        left,right=st.columns([1,3])
        with left: mesh=yn("MALLA","Malla")
        if mesh=="SÍ":
            with right:
                with st.container(border=True):
                    pick("TIPO_MALLA","Tipo de malla",["BIOA","PHASIX","OMYRA"],{"1":"BIOA","2":"OMYRA","BIO-A":"BIOA"})
                    pick("FORMA_MALLA","Forma de colocación",["U","C","C INVERTIDA"])
                    yn("TISSUCOL","Tissucol")
    with st.container(border=True):
        st.markdown("#### Técnica antirreflujo")
        left,right=st.columns([2,2])
        with left: fund=pick("FUNDUPLICATURA","Funduplicatura",["NISSEN","TOUPET","DOR","NO"],{"0":"NO","1":"NISSEN","2":"TOUPET","3":"DOR"})
        if fund=="NISSEN":
            with right:
                with st.container(border=True):
                    yn("FIJACIÓN_VALVA","Fijación de valva")
                    yn("FIJACION_ESOFAGO","Fijación de esófago")
        if fund=="TOUPET":
            with right:
                with st.container(border=True):
                    pick("SUTURA_TOUPET","Sutura de funduplicatura",["PUNTOS SUELTOS","VLOC"])
        yn("GASTROPEXIA","Gastropexia")
    return d

def read_case(book,sheet,nhc):
    matrix=book.worksheet(sheet).get_all_values()
    headers=matrix[0]
    for i,row in enumerate(matrix[1:],2):
        if row and str(row[0])==nhc: return i,headers,dict(zip(headers,row))
    return None,headers,{"NHC":nhc}

def load_case(nhc):
    cached=st.session_state.get("case_snapshot")
    if cached and cached[0]==nhc:
        return cached[1]
    book=connect()
    sheets=("PACIENTES","PREOPERATORIO","OPERATORIO","POSTOPERATORIO","SEGUIMIENTO")
    rows={name:read_case(book,name,nhc) for name in sheets}
    st.session_state.case_snapshot=(nhc,rows)
    return rows

class CaseChanged(Exception):
    pass

def check_row(original,latest):
    if original[1:]!=latest[1:] or (original[0] is None)!=(latest[0] is None):
        raise CaseChanged

def save_preop(nhc,p,pre,original=None):
    book=connect(write=True)
    requests=[]
    for sheet,values in [("PACIENTES",p),("PREOPERATORIO",pre)]:
        idx,headers,current=read_case(book,sheet,nhc)
        if original is not None: check_row(original[sheet],(idx,headers,current))
        ws=book.worksheet(sheet)
        if idx is None:
            current.update(values)
            current["NHC"]=nhc
            requests.append({"appendCells":{"sheetId":ws.id,"rows":[{"values":[{"userEnteredValue":{"stringValue":str(current.get(k,""))}} for k in headers]}],"fields":"userEnteredValue"}})
        else:
            for j,k in enumerate(headers):
                if k!="NHC" and k in values and str(values[k])!=str(current.get(k,"")):
                    requests.append({"updateCells":{"start":{"sheetId":ws.id,"rowIndex":idx-1,"columnIndex":j},"rows":[{"values":[{"userEnteredValue":{"stringValue":str(values[k])}}]}],"fields":"userEnteredValue"}})
    if requests: book.batch_update({"requests":requests})
    st.session_state.pop("case_snapshot",None)

if st.session_state.page == "FICHA":
    nhc_selected = st.session_state.get("selected_nhc","")
    try:
        rows=load_case(nhc_selected)
        _,_,head=rows["PACIENTES"]
        dt=pd.to_datetime(head.get("FECHAINTERVENCION",""),errors="coerce")
        date_label="" if pd.isna(dt) else "  ·  FECHA DE CIRUGÍA: "+dt.strftime("%d/%m/%Y")
    except Exception as exc:
        code=getattr(getattr(exc,"response",None),"status_code","")
        st.error(f"No se pudo cargar la ficha ({type(exc).__name__} {code}). " +
                 ("Espera un minuto antes de reintentar." if code==429 else "Vuelve a intentarlo."))
        st.button("Reintentar")
        st.button("Cerrar",on_click=navigate,args=("REGISTRO CLÍNICO",))
        st.stop()
    st.subheader("Paciente " + nhc_selected + date_label)
    st.button("Cerrar", on_click=navigate, args=("REGISTRO CLÍNICO",))
    yesno = ["NO","SÍ"]
    binary = "OPERADO_RESIDENTE VOLVULO_GASTRICO INGRESO_URGENTE MALLA TISSUCOL VLOK_PILARES FIJACIÓN_VALVA GASTROPEXIA CONVERSION REINTERVENCION_MISMO_INGRESO REINGRESONOPROG UCI REINGRESOUCI EXITUS REINTERVENCIÓN RECIDIVA_CLÍNICA NECESIDAD_IBP_POST RECIDIVA_RX EGD__POST1 RECIDIVA_EGD1 EGD_POST2 RECIDIVA_EGDPOST2 PHMETRIA_POST COMPLICACIÓN_MALLA TC_PREOPERATORIO".split()
    opts = {k:yesno for k in binary}
    opts.update({k:["NO","SÍ","NS"] for k in ["DISFAGIA_PRE","PIROSIS_PRE","REGURGITACION_PRE"]})
    opts.update({k:["NO","SÍ","NO REALIZADA"] for k in ["TRASTORNO_MOTOR_MANO","TRASTORNO_MOTOR_EGD","RGE_PHMETRÍA"]})
    opts.update({"TIPO_HERNIA":["I","II","III","IV"],"LUGAR_CIRUGIA":["HOSPITAL GENERAL","HOSPITAL MILITAR"],"SEXO":["HOMBRE","MUJER"],"ASA":["I","II","III","IV"],"FUNDUPLICATURA":["NO","NISSEN","TOUPET","DOR"],"ABORDAJE":["LAPAROSCÓPICO","ROBÓTICO","ABIERTO"],"TIPO_MALLA":["NO","BIO-A","OMYRA","OTRA","PHASIX"],"REDO":["NO","REDO","TRIDO"],"CIRUJANO":["SOCAS","LÓPEZ BERNAL","ALARCÓN","LOZANO","SENENT","DOMÍNGUEZ","MORALES","PEREZ-ANDRES","DE JESUS","BARRANCO","NEVADO","OTRO"]})
    maps = {k:{"0":"NO","1":"SÍ"} for k in binary}
    for k in ["DISFAGIA_PRE","PIROSIS_PRE","REGURGITACION_PRE"]: maps[k]={"0":"NO","1":"SÍ","2":"NS"}
    for k in ["TRASTORNO_MOTOR_MANO","TRASTORNO_MOTOR_EGD","RGE_PHMETRÍA"]: maps[k]={"0":"NO","1":"SÍ","2":"NO REALIZADA"}
    maps.update({"TIPO_MALLA":{"0":"NO","1":"BIO-A","2":"OMYRA","3":"OTRA"},"REDO":{"0":"NO","1":"REDO","2":"TRIDO"}})
    numbers = "EDAD IMC DISTANCIA_EGD DISTANCIA_EDA PUNTOS_POSTERIORES PUNTOS_ANTERIORES ESTTOT ESTPOST SEGUIMIENTO_MESES TAMAÑO_RECIDIVA TAMAÑO_EGD1 TAMAÑO_EGD2".split()
    labels={"CIRUJANO":"Cirujano responsable","OPERADO_RESIDENTE":"Operado por residente","FECHAINTERVENCION":"Fecha de cirugía","TIPO_HERNIA":"Tipo de hernia de hiato","VOLVULO_GASTRICO":"Vólvulo gástrico","INDICACIÓN":"Indicación","MOTIVO_INDICACIÓN":"Otra indicación / motivo","TRASTORNO_MOTOR_EGD":"Trastorno motor en tránsito baritado","TRASTORNO_MOTOR_MANO":"Trastorno motor en manometría","RGE_PHMETRÍA":"RGE en pHmetría"}
    try:
        sections = ["PREOPERATORIO", "PITS-IA", "OPERATORIO", "POSTOPERATORIO", "SEGUIMIENTO"]
        for tab, name in zip(st.tabs(sections), sections):
            with tab:
                if name == "PITS-IA":
                    try:
                        from pits.panel import render
                        render(nhc_selected)
                    except Exception:
                        st.warning("No se pudo abrir PITS-IA. Las demás pestañas siguen disponibles.")
                    continue
                if name=="PREOPERATORIO":
                    _,_,p=rows["PACIENTES"]
                    _,_,pre=rows["PREOPERATORIO"]
                    highlight=has_section_data(pre)
                    if highlight: pending_legend()
                    pnew,prenew=preop_fields(p,pre,"pre_"+nhc_selected+"_",highlight=highlight)
                    if st.button("Guardar preoperatorio",key="save_preop_new",use_container_width=True):
                        save_preop(nhc_selected,pnew,prenew,rows)
                        st.session_state.saved_notice=True
                        st.rerun()
                    continue
                if name=="OPERATORIO":
                    idx,headers,old=rows[name]
                    highlight=has_section_data(old)
                    if highlight: pending_legend()
                    new=operator_fields(old,"op_"+nhc_selected+"_",rows["PACIENTES"][2],highlight=highlight)
                    place=new.pop("LUGAR_CIRUGIA","")
                    urgent=new.pop("INGRESO_URGENTE","")
                    if st.button("Guardar operatorio",key="save_op_new",use_container_width=True):
                        writable=connect(write=True)
                        ws=writable.worksheet(name)
                        idx,headers,current=read_case(writable,name,nhc_selected)
                        check_row(rows[name],(idx,headers,current))
                        pi,ph,pc=read_case(writable,"PACIENTES",nhc_selected)
                        check_row(rows["PACIENTES"],(pi,ph,pc))
                        if place in ["GENERAL","MILITAR"] and pi is not None:
                            canonical="HOSPITAL "+place
                            if pc.get("LUGAR_CIRUGIA")!=canonical:
                                writable.worksheet("PACIENTES").update_cell(pi,ph.index("LUGAR_CIRUGIA")+1,canonical)
                        if urgent in ["SÍ","NO"] and pi is not None and pc.get("INGRESO_URGENTE")!=urgent:
                            writable.worksheet("PACIENTES").update_cell(pi,ph.index("INGRESO_URGENTE")+1,urgent)
                        if idx is None:
                            ws.append_row([nhc_selected if k=="NHC" else new.get(k,"") for k in headers],value_input_option="RAW")
                        else:
                            requests=[]
                            for j,k in enumerate(headers):
                                if k!="NHC" and k in new and str(new[k])!=str(old.get(k,"")):
                                    requests.append({"updateCells":{"start":{"sheetId":ws.id,"rowIndex":idx-1,"columnIndex":j},"rows":[{"values":[{"userEnteredValue":{"stringValue":str(new[k])}}]}],"fields":"userEnteredValue"}})
                            if requests: writable.batch_update({"requests":requests})
                        st.session_state.pop("case_snapshot",None)
                        st.success("Datos guardados.")
                    continue
                if name=="POSTOPERATORIO":
                    idx,headers,old=rows[name]
                    new=dict(old)
                    highlight=has_section_data(old)
                    if highlight: pending_legend()
                    with st.container(border=True):
                        st.markdown("#### Postoperatorio")
                        raw=str(old.get("FECHAALTA","") or "")
                        dt=pd.to_datetime(raw,errors="coerce",dayfirst="/" in raw)
                        date=pending_widget(st.date_input,"Fecha de alta",value=None if pd.isna(dt) else dt.date(),format="DD/MM/YYYY",key="post_date_"+nhc_selected,highlight=highlight)
                        if date is not None: new["FECHAALTA"]=str(date)
                        def post_yn(k,label):
                            raw=str(old.get(k,"") or "").strip().upper().removesuffix(".0")
                            norm={"0":"NO","1":"SÍ","SI":"SÍ"}.get(raw,raw)
                            choices=["SÍ","NO"]
                            val=pending_widget(st.radio,label,choices,index=choices.index(norm) if norm in choices else None,horizontal=True,key="post_"+nhc_selected+"_"+k,highlight=highlight)
                            if val is not None: new[k]=val
                            return val
                        left,right=st.columns([1,2])
                        with left:
                            comp=post_yn("COMPLICACION","Complicación")
                        if comp=="SÍ":
                            with right:
                                with st.container(border=True):
                                    post_yn("REINTERVENCION_MISMO_INGRESO","REIQ")
                    if st.button("Guardar postoperatorio",key="save_post_new",use_container_width=True):
                        writable=connect(write=True)
                        ws=writable.worksheet(name)
                        idx,headers,current=read_case(writable,name,nhc_selected)
                        check_row(rows[name],(idx,headers,current))
                        if idx is None:
                            ws.append_row([nhc_selected if k=="NHC" else new.get(k,"") for k in headers],value_input_option="RAW")
                        else:
                            requests=[]
                            for j,k in enumerate(headers):
                                if k!="NHC" and k in new and str(new[k])!=str(old.get(k,"")):
                                    requests.append({"updateCells":{"start":{"sheetId":ws.id,"rowIndex":idx-1,"columnIndex":j},"rows":[{"values":[{"userEnteredValue":{"stringValue":str(new[k])}}]}],"fields":"userEnteredValue"}})
                            if requests: writable.batch_update({"requests":requests})
                        st.session_state.pop("case_snapshot",None)
                        st.success("Datos guardados.")
                    continue
                if name=="SEGUIMIENTO":
                    idx,headers,old=rows[name]
                    symptoms=[("VOMITOS","Vómitos"),("DISFAGIA","Disfagia"),("RGE","RGE"),("REGURGITACION","Regurgitación"),("GAS_BLOATING","Gas bloating")]
                    def follow_no(keys):
                        for key in keys: st.session_state[key]="NO"
                    for sub,m in zip(st.tabs(["6 MESES","12 MESES","24 MESES","36 MESES","48 MESES","60 MESES"]),[6,12,24,36,48,60]):
                        with sub:
                            suffix=f"_{m}M"
                            prefix=f"seg_{nhc_selected}_{m}_"
                            # Do not mark future reviews unless they already contain data.
                            review_data=any(k.endswith(suffix) and v not in ("",None) for k,v in old.items())
                            raw_surgery=str(rows["PACIENTES"][2].get("FECHAINTERVENCION","") or "")
                            surgery=pd.to_datetime(raw_surgery,errors="coerce",dayfirst="/" in raw_surgery)
                            due=not pd.isna(surgery) and surgery.normalize()+pd.DateOffset(months=m)<=pd.Timestamp.now(tz="Europe/Madrid").tz_localize(None).normalize()
                            highlight=review_data or (has_section_data(old) and due)
                            if highlight: pending_legend()
                            new=dict(old)
                            def follow_yn(k,label):
                                field=k+suffix
                                raw=str(old.get(field,"") or "").strip().upper().removesuffix(".0")
                                norm={"0":"NO","1":"SÍ","SI":"SÍ"}.get(raw,raw)
                                choices=["SÍ","NO"]
                                val=pending_widget(st.radio,label,choices,index=choices.index(norm) if norm in choices else None,horizontal=True,key=prefix+k,highlight=highlight)
                                if val is not None: new[field]=val
                                return val
                            with st.container(border=True):
                                st.markdown("#### Síntomas y complicaciones")
                                st.button("TODO NO",key=prefix+"todo",on_click=follow_no,args=([prefix+k for k,_ in symptoms],))
                                cols=st.columns(2)
                                for j,(k,label) in enumerate(symptoms):
                                    with cols[j%2]: follow_yn(k,label)
                                new["OTRA_COMPLICACION"+suffix]=st.text_area("Otra complicación",value=str(old.get("OTRA_COMPLICACION"+suffix,"") or ""),key=prefix+"otra")
                            with st.container(border=True):
                                st.markdown("#### Pruebas complementarias")
                                left,right=st.columns([1,3])
                                with left: egd=follow_yn("EGD","EGD")
                                if egd=="SÍ":
                                    with right:
                                        with st.container(border=True):
                                            choices=["NORMAL","RECIDIVA","ESTENOSIS","GASTROPARESIA"]
                                            raw=str(old.get("RESULTADO_EGD"+suffix,"") or "")
                                            val=pending_widget(st.radio,"Resultado EGD",choices,index=choices.index(raw) if raw in choices else None,horizontal=True,key=prefix+"resultado",highlight=highlight)
                                            if val is not None: new["RESULTADO_EGD"+suffix]=val
                                left,right=st.columns([1,3])
                                with left: eda=follow_yn("ENDOSCOPIA","Endoscopia")
                                if eda=="SÍ":
                                    with right:
                                        with st.container(border=True):
                                            new["RESULTADO_ENDOSCOPIA"+suffix]=pending_widget(st.text_area,"Hallazgos endoscópicos",value=str(old.get("RESULTADO_ENDOSCOPIA"+suffix,"") or ""),key=prefix+"eda_text",highlight=highlight)
                            with st.container(border=True):
                                st.markdown("#### Recidiva")
                                left,right=st.columns(2)
                                with left: follow_yn("RECIDIVA_RADIOLOGICA","Recidiva radiológica")
                                with right: follow_yn("RECIDIVA_CLINICA","Recidiva clínica")
                            if st.button(f"Guardar seguimiento {m} meses",key=prefix+"save",use_container_width=True):
                                writable=connect(write=True)
                                ws=writable.worksheet(name)
                                latest=read_case(writable,name,nhc_selected)
                                check_row(rows[name],latest)
                                ri,rh,current=latest
                                if ri is None:
                                    ws.append_row([nhc_selected if k=="NHC" else new.get(k,"") for k in rh],value_input_option="RAW")
                                else:
                                    requests=[]
                                    for j,k in enumerate(rh):
                                        if k.endswith(suffix) and k in new and str(new[k])!=str(old.get(k,"")):
                                            requests.append({"updateCells":{"start":{"sheetId":ws.id,"rowIndex":ri-1,"columnIndex":j},"rows":[{"values":[{"userEnteredValue":{"stringValue":str(new[k])}}]}],"fields":"userEnteredValue"}})
                                    if requests: writable.batch_update({"requests":requests})
                                st.session_state.pop("case_snapshot",None)
                                st.success("Datos guardados.")
                    continue
                edits=[]
                for sheet in (["PACIENTES",name] if name=="PREOPERATORIO" else [name]):
                    idx,headers,old=rows[sheet]
                    new=dict(old)
                    st.markdown("#### "+("Datos generales" if sheet=="PACIENTES" else sheet.capitalize()))
                    display_headers=list(headers)
                    if sheet=="OPERATORIO" and "OPERADO_RESIDENTE" in display_headers:
                        display_headers.remove("OPERADO_RESIDENTE")
                        display_headers.insert(display_headers.index("CIRUJANO")+1,"OPERADO_RESIDENTE")
                    display_headers=[k for k in display_headers if k not in ["NHC","DISTANCIA_EDA","DISTANCIA_EGD"]]
                    with st.container(border=True):
                        field_columns=st.columns(2)
                        for j,k in enumerate(display_headers):
                            with field_columns[j%2]:
                                if k in ["NHC","DISTANCIA_EDA","DISTANCIA_EGD"]: continue
                                raw=str(old.get(k,"") or "")
                                key=f"edit_{nhc_selected}_{sheet}_{k}"
                                label=labels.get(k,k.replace("_"," ").capitalize())
                                if k=="INGRESO_URGENTE" and new.get("VOLVULO_GASTRICO")!="SÍ": continue
                                if k=="TIPO_MALLA" and new.get("MALLA")=="NO": continue
                                if k=="CONVERSION" and new.get("ABORDAJE")=="ABIERTO": continue
                                if k=="FECHA_REINTERVENCIÓN" and new.get("REINTERVENCION_MISMO_INGRESO")!="SÍ": continue
                                if k=="FECHAEXITUS" and new.get("EXITUS")!="SÍ": continue
                                if k in ["FECHA_REDO","MOTIVO_REDO"] and new.get("REINTERVENCIÓN")!="SÍ": continue
                                if k=="INDICACIÓN":
                                    choices=["ERGE","DISFAGIA","DOLOR","ANEMIA","OTRO"]
                                    initial=[x.strip() for x in raw.split(";") if x.strip() in choices]
                                    val="; ".join(st.pills(label,choices,default=initial,selection_mode="multi",key=key))
                                elif k in opts:
                                    norm=raw[:-2] if raw.endswith(".0") else raw
                                    norm=maps.get(k,{}).get(norm,norm.upper())
                                    choices=list(opts[k])
                                    if norm and norm not in choices: choices.append(norm)
                                    index=choices.index(norm) if norm in choices else None
                                    if len(choices)<=4: val=st.radio(label,choices,index=index,horizontal=True,key=key)
                                    else: val=st.selectbox(label,choices,index=index,key=key)
                                elif k.startswith("FECHA"):
                                    dt=pd.to_datetime(raw,errors="coerce")
                                    val=st.date_input(label,value=None if pd.isna(dt) else dt.date(),format="DD/MM/YYYY",key=key)
                                elif k in numbers:
                                    try: initial=float(raw)
                                    except (ValueError,TypeError): initial=None
                                    val=st.number_input(label,value=initial,key=key)
                                else:
                                    val=st.text_input(label,value=raw,key=key)
                                new[k]="" if val is None else str(val)
                    edits.append((sheet,idx,headers,new))
                if st.button("Guardar "+name.lower(),key="save_"+name,use_container_width=True):
                    writable=connect(write=True)
                    for sheet,idx,headers,new in edits:
                        latest=read_case(writable,sheet,nhc_selected)
                        check_row(rows[sheet],latest)
                        idx=latest[0]
                        ws=writable.worksheet(sheet)
                        values=[new.get(k,"") for k in headers]
                        if idx is None: ws.append_row(values,value_input_option="RAW")
                        else: ws.update(range_name=f"A{idx}",values=[values],value_input_option="RAW")
                        st.session_state.pop("case_snapshot",None)
                    st.success("Datos guardados.")
    except CaseChanged:
        st.warning("La ficha ha cambiado desde que la abriste. Revisa los cambios antes de cerrar y volver a abrir.")
    except gspread.exceptions.APIError as exc:
        code=getattr(exc.response,"status_code","")
        st.error(f"No se pudo confirmar el guardado (Google Sheets {code}). " +
                 ("Espera un minuto antes de reintentar." if code==429 else "Comprueba los datos antes de repetir el guardado."))
    except Exception as exc:
        st.error("No se pudo abrir o guardar la ficha: "+type(exc).__name__)
        import logging
        logging.exception("Error ficha")

if st.session_state.page == "PREOPERATORIO":
    nhc=st.text_input("Identificador ficticio (NHC)",placeholder="DEMO-001")
    p,pre=preop_fields({},{},"new_pre_")
    a,b=st.columns(2)
    b.button("Cerrar",on_click=navigate,args=("REGISTRO CLÍNICO",),use_container_width=True)
    if a.button("Guardar caso ficticio",use_container_width=True):
        if not re.fullmatch(r"DEMO-[0-9]{1,12}",nhc) or not p.get("FECHAINTERVENCION"):
            st.error("Introduce un NHC DEMO válido y la fecha de cirugía.")
        elif read_case(connect(),"PACIENTES",nhc)[0] is not None:
            st.error("Identificador duplicado.")
        else:
            save_preop(nhc,p,pre)
            st.session_state.saved_notice=True
            st.session_state.selected_nhc=nhc
            navigate("FICHA")
            st.rerun()

if st.session_state.page == "PITS-AI":
    st.button("Volver al registro", on_click=navigate, args=("REGISTRO CLÍNICO",))
    from pits.panel import render
    render()

