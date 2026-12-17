from pathlib import Path
import io,base64,hashlib
from PIL import Image,ImageOps,ImageDraw
import streamlit as st
import streamlit.components.v1 as components
from .motor import load,segment,synthetic,REV

ROOT=Path(__file__).parent
box_editor=components.declare_component("pits_box_editor",path=str(ROOT/"box_editor"))
get_model=st.cache_resource(show_spinner=False)(load)

def render(case):
    from .panel import show
    st.subheader('PITS · MedSAM experimental')
    st.caption('Solo imágenes sintéticas o públicas sin identificadores. Sin conexión al registro clínico. La inferencia se realiza donde se ejecuta Python.')
    file=st.file_uploader('Imagen opcional. Se inicia con un ejemplo sintético.',type=['jpg','jpeg','png','webp'])
    if file:
        try:
            src=Image.open(file)
            if src.width*src.height>8000000 or min(src.size)<64: raise ValueError()
            im=ImageOps.exif_transpose(src).convert('RGB')
        except Exception:
            st.error('Imagen inválida. Usa de 64 píxeles por lado a 8 megapíxeles.')
            return
    else: im=synthetic()
    st.info('Dibuja el recuadro alrededor del estómago arrastrando con el ratón o el dedo. Pulsa Segmentar con MedSAM.')
    buf=io.BytesIO()
    im.save(buf,format="PNG")
    image_id=hashlib.sha256(im.tobytes()).hexdigest()
    box=[round(im.width*.25),round(im.height*.13),round(im.width*.75),round(im.height*.87)]
    event=box_editor(image=base64.b64encode(buf.getvalue()).decode(),box=box,key="box_"+case+image_id,default=None)
    run=False
    if event:
        box=event["box"]
        token=(case,image_id,event["nonce"])
        run=st.session_state.get("_egd_box_token")!=token
        if run: st.session_state["_egd_box_token"]=token
    key=(case,tuple(box),hashlib.sha256(im.tobytes()).hexdigest(),bool(file))
    if st.session_state.get('_egd_segkey')!=key:
        st.session_state.pop('_egd_seg',None)
    if run:
        try:
            with st.spinner('Calculando la máscara gástrica…'):
                mask,points=segment(get_model(),im,box)
        except Exception as exc:
            st.error('No se pudo ejecutar MedSAM. Comprueba los pesos, la memoria y el recuadro.')
            return
        st.session_state['_egd_segkey']=key
        st.session_state['_egd_seg']=(mask,points)
    if '_egd_seg' in st.session_state:
        mask,points=st.session_state['_egd_seg']
        st.caption('Blanco · contorno simplificado de la región mayor de MedSAM. Amarillo · diafragma por contraste o manual. Revisa ambos.')
        show(case if file else '',im,dict(points=points,box=box,revision=REV,original=base64.b64encode(file.getvalue()).decode() if file else None),synthetic_demo=file is None)
        raw=io.BytesIO()
        Image.fromarray(mask.astype('uint8')*255).save(raw,format='PNG')
        st.download_button('Descargar máscara original',raw.getvalue(),'mascara.png','image/png',on_click='ignore')

