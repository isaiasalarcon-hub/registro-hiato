"""Visor de casos ficticios. El archivo requiere una sesión autorizada."""
import base64, hashlib, io, json, re
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from .sintetica import synthetic
from . import archivo

ROOT=Path(__file__).parent
editor=components.declare_component("pits_drive",path=str(ROOT/"editor"))

def show(case="", im=None, model=None, synthetic_demo=False, restored=None, version="new"):
    ws=st.session_state.get('_egd_ws') if case and not synthetic_demo else None
    code=archivo.identifier(case) if ws is not None else (case if re.fullmatch(r'DEMO-[0-9]{1,12}',case) else '')
    payload=dict(case=code,cloud=ws is not None,restored=restored)
    if im is not None:
        buf=io.BytesIO()
        im.save(buf,'PNG')
        payload.update(model,synthetic_demo=synthetic_demo,image=base64.b64encode(buf.getvalue()).decode())
    html=(ROOT/'visor.html').read_text(encoding='utf8')
    html=html.replace('src="propuesta.js">','>'+(ROOT/'propuesta.js').read_text(encoding='utf8'))
    html=html.replace('/*INPUT*/',json.dumps(payload,ensure_ascii=True).replace('<',r'\u003c'))
    if ws is None:
        if hasattr(st,'iframe'): st.iframe(html,height=690)
        else: components.html(html,height=690,scrolling=True)
        return
    uid=hashlib.sha256((version+html).encode()).hexdigest()
    ack=st.session_state.get('_egd_ack')
    event=editor(id=uid,html=html,ack=ack,key='pits_'+uid,default=None)
    if event and event.get('id')!=(ack or {}).get('id'):
        result=dict(id=event['id'],ok=False)
        try:
            archivo.save(ws,code,event['id'],event['payload'])
            result['ok']=True
        except Exception:
            pass
        st.session_state['_egd_ack']=result
        st.rerun()

def archive_view(ws,case):
    code=archivo.identifier(case)
    try:
        rows=archivo.history(ws,code)
    except Exception:
        st.error("No se pudo consultar el historial privado.")
        return
    if not rows:
        st.info("Aún no hay lecturas guardadas para esta ficha.")
        return
    name=lambda r:f"{r[1][3][:16].replace('T',' ')} UTC · {r[1][2]} · {r[1][6]} % · {r[1][0][:6]}"
    n,row=st.selectbox('Versión guardada',rows,format_func=name,key='hist_'+code)
    try:
        doc=archivo.read(ws,code,n,row[0])
    except Exception:
        st.error('No se pudo verificar esta versión. Vuelve a abrir el historial.')
        return
    raw=base64.b64decode(doc['original'])
    ext='png' if raw.startswith(b'\x89PNG') else 'webp' if raw.startswith(b'RIFF') else 'jpg'
    with st.expander('Descargar imágenes guardadas'):
        st.download_button('Original',raw,'original.'+ext,key='original_egd')
        st.download_button('Vista con trazos',base64.b64decode(doc['overlay']),'trazos.png','image/png')
        st.download_button('Medición y puntos',json.dumps(doc['record']),'pits.json','application/json')
    show(case,restored=doc,version=row[0])

def render(case=""):
    if not case: st.subheader("PITS-IA")
    ws=archivo.access(case)
    options=["Visor","Ejemplo MedSAM","MedSAM en vivo"]
    if ws is not None:
        options.insert(1,"Historial")
        def logout():
            for k in list(st.session_state):
                if k.startswith('_egd_'):del st.session_state[k]
        st.button("Desconectar Drive",on_click=logout)
        st.caption("Drive conectado · Solo casos ficticios. Guarda antes de cambiar de modo. Cada lectura genera una versión.")
    else:
        st.caption("Solo pruebas ficticias. Sin Drive, las lecturas quedan en memoria hasta salir.")
    choice=st.radio("Modo",options,horizontal=True,key="pits_mode_"+case+str(ws is not None))
    if choice=="Visor":
        if ws is None:
            show(case)
        else:
            code=archivo.identifier(case)
            try:
                saved=archivo.history(ws,code)
                if saved:
                    n,row=saved[0]
                    doc=archivo.read(ws,code,n,row[0])
                else:
                    doc=None
            except Exception:
                st.error("No se pudo recuperar la última lectura guardada. Reintenta antes de crear otra.")
                st.button("Reintentar lectura",key="retry_pits_"+code)
                return
            if doc is not None:
                st.caption("Última lectura guardada · "+str(row[3])[:16].replace("T"," ")+" UTC")
                show(case,restored=doc,version=row[0])
            else:
                show(case)
    elif choice=="Historial":
        archive_view(ws,case)
    elif choice=="Ejemplo MedSAM":
        st.info("Ejemplo sintético precalculado. Solo práctica, sin guardado en Drive.")
        show("",synthetic(),json.loads((ROOT/'ejemplo.json').read_text()),True)
    else:
        try:
            from .pits_lab import render as run
        except (ImportError,OSError,RuntimeError):
            st.info("Motor MedSAM no disponible. Usa el visor o el ejemplo.")
            return
        run(case)
