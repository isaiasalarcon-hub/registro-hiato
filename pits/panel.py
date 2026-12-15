"""Visor sin acceso a las hojas del registro. Motor opcional y de carga diferida."""
import base64
import io
import json
import re
from pathlib import Path
import streamlit as st
from .sintetica import synthetic

ROOT=Path(__file__).parent

def show(case="", im=None, model=None, synthetic_demo=False):
    payload=dict(case=case if re.fullmatch(r"DEMO-[0-9]{1,12}",case) else "")
    if im is not None:
        buf=io.BytesIO()
        im.save(buf,'PNG')
        payload.update(model,synthetic_demo=synthetic_demo,image=base64.b64encode(buf.getvalue()).decode())
    html=(ROOT/'visor.html').read_text(encoding='utf8')
    html=html.replace('src="propuesta.js">','>'+(ROOT/'propuesta.js').read_text(encoding='utf8'))
    html=html.replace('/*INPUT*/',json.dumps(payload))
    if hasattr(st,'iframe'):
        st.iframe(html,height=690)
    else:
        import streamlit.components.v1 as components
        components.html(html,height=690,scrolling=True)

def render(case=""):
    if not case:
        st.subheader("PITS-IA")
    st.caption("Solo pruebas ficticias. Exporta antes de cambiar de modo o cerrar la ficha. No se escribe en la ficha ni en Google Sheets.")
    choice=st.radio("Modo",["Visor","Ejemplo MedSAM","MedSAM en vivo"],horizontal=True, key="pits_mode_"+case)
    if choice=="Visor":
        st.caption("Trazo manual o sugerencia por contraste. Abre una imagen para comenzar.")
        show(case)
    elif choice=="Ejemplo MedSAM":
        st.info("Resultado precalculado en una figura sintética. MedSAM propuso el contorno blanco. El diafragma amarillo procede del contraste. Referencia aproximada del 50 %. Prueba a corregir los puntos.")
        show("",synthetic(),json.loads((ROOT/'ejemplo.json').read_text()),True)
    else:
        try:
            from .pits_lab import render as run
        except (ImportError,OSError,RuntimeError):
            st.info("Este servidor no tiene el motor MedSAM disponible. Puedes abrir el ejemplo ya calculado o usar el visor.")
            return
        run(case)
