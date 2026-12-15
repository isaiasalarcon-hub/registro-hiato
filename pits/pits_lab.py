from pathlib import Path
import io,base64,hashlib
from PIL import Image,ImageOps,ImageDraw
import streamlit as st
from .motor import load,segment,synthetic,REV

ROOT=Path(__file__).parent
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
    st.info('Ajusta el recuadro al estómago. Al cambiar la imagen o el recuadro se reinicia el visor. Exporta antes tus mediciones.')
    left,right=st.columns(2)
    with right:
        a,b=st.slider('Límites horizontales (%)',0,100,(25,75))
        d,e=st.slider('Límites verticales (%)',0,100,(13,87))
        box=[round(z*k/100) for z,k in zip([a,d,b,e],[im.width,im.height]*2)]
        run=st.button('Segmentar con MedSAM',type='primary',disabled=a>=b or d>=e)
    with left:
        preview=im.copy()
        ImageDraw.Draw(preview).rectangle(box,outline='#ffb300',width=max(2,im.width//160))
        preview.thumbnail((410,310))
        st.image(preview)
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

