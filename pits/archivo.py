"""Archivo DEMO en Drive. Una fila inmutable por versión, con carga binaria en P:XP."""
import base64, hashlib, hmac, io, json, re, time
from datetime import datetime, timezone
from PIL import Image
import gspread
from google.oauth2.service_account import Credentials
import streamlit as st

LIMIT=24_000_000
BLOCK=40000

def connect(password):
    creds=Credentials.from_service_account_info(dict(st.secrets["gcp_service_account"]),
        scopes=["https://www.googleapis.com/auth/spreadsheets"])
    client=gspread.authorize(creds)
    config=client.open_by_key(st.secrets["spreadsheet_id"]).worksheet("PITS_DRIVE")
    key,book=[row[0] for row in config.get("B2:B3")]
    if len(key)<20 or not hmac.compare_digest(key.encode(),password.strip().encode()):
        raise PermissionError()
    return client.open_by_key(book).worksheet("MEDICIONES")

def access(case):
    if not case:return None
    state=st.session_state
    if state.get('_egd_until',0)<time.time():
        state.pop('_egd_ws',None)
    if '_egd_ws' not in state:
        with st.expander("🔒 Conectar Google Drive · antes de cargar la imagen"):
            with st.form('unlock_egd',clear_on_submit=True):
                key=st.text_input('Clave privada de PITS_DRIVE · B2',type='password')
                go=st.form_submit_button('Conectar')
            if go:
                try:
                    state['_egd_ws']=connect(key)
                    state['_egd_until']=time.time()+1800
                    st.rerun()
                except PermissionError:
                    st.error('Clave incorrecta.')
                except Exception:
                    st.error('No se pudo acceder al archivo privado. Comprueba los permisos y la configuración.')
        return None
    return state['_egd_ws']

def identifier(case):
    return case if re.fullmatch(r'DEMO-[0-9]{1,12}',case) else 'CASO-'+hashlib.sha256(case.encode()).hexdigest()[:20]

def digest(data):
    return hashlib.sha256(data.encode('utf8')).hexdigest()

def validate(payload):
    if len(payload)>LIMIT:raise ValueError('Archivo demasiado grande')
    doc=json.loads(payload)
    rec=doc['record']
    d=rec['data']
    if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9_-]{0,19}',d['lector']):raise ValueError()
    if d['metodo'] not in ('manual','asistida_experimental','experimental_externa'):raise ValueError()
    if d['origen']=='Sintética':raise ValueError()
    w,h=d['ancho'],d['alto']
    if w*h>8000000 or not 0<=d['torax_px']<=d['total_px']<=w*h or d['total_px']==0:raise ValueError()
    if abs(d['PITS_pct']-100*d['torax_px']/d['total_px'])>.006:raise ValueError()
    for field in ('original','overlay'):
        raw=base64.b64decode(doc[field],validate=True)
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in ('PNG','JPEG','WEBP') or im.width*im.height>8000000:raise ValueError()
            if field=='overlay' and (im.format!='PNG' or im.size!=(w,h)):raise ValueError()
            im.verify()
    return doc

def history(ws,case):
    rows=ws.get('A2:M',value_render_option='UNFORMATTED_VALUE')
    return [(n,row) for n,row in enumerate(rows,2) if len(row)>=13 and row[1]==case][::-1]

def read(ws,case,n,uid):
    row=ws.row_values(n)
    if len(row)<16 or row[:2]!=[uid,case]:raise ValueError()
    payload=''.join(row[15:15+int(row[14])])
    if digest(payload)!=row[13]:raise ValueError()
    return validate(payload)

def save(ws,case,uid,payload):
    if not re.fullmatch('[a-f0-9-]{36}',uid):raise ValueError()
    doc=validate(payload)
    d=doc['record']['data']
    if d['estudio']!=case:raise ValueError()
    for n,r in history(ws,case):
        if r[0]==uid:
            if ws.cell(n,14).value!=digest(payload):raise ValueError()
            return
    chunks=[payload[i:i+BLOCK] for i in range(0,len(payload),BLOCK)]
    row=[uid,case,d['lector'],datetime.now(timezone.utc).isoformat(),d['metodo'],
         doc.get('baseline') if doc.get('baseline') is not None else '',d['PITS_pct'],
         d['torax_px'],d['total_px'],d['ancho'],d['alto'],d['asistencia'],d['diafragma'],
         digest(payload),len(chunks),*chunks]
    result=ws.append_row(row,value_input_option='RAW',table_range='A1:O',insert_data_option='INSERT_ROWS')
    if result['updates']['updatedCells']!=len(row):raise ValueError()
    where=result['updates']['updatedRange'].split('!')[-1]
    n=int(re.search(r'A([0-9]+)',where)[1])
    read(ws,case,n,uid)
