import os,hashlib
from pathlib import Path
import numpy as np
from .sintetica import synthetic
from skimage.measure import approximate_polygon,find_contours
import torch
from transformers import SamModel,SamProcessor

REV='de8488bca37bb1d4fb190f612c516126d739ce3b'
SHA='0ef67838fba16f16c0e308eaf7a3ae6fbf4fe8e13d7a120ca932671ed9c47db0'

def load():
    root=os.getenv('MEDSAM_DIR')
    if not root:
        from huggingface_hub import snapshot_download
        root=snapshot_download('wanglab/medsam-vit-base',revision=REV,allow_patterns=['config.json','preprocessor_config.json','pytorch_model.bin'])
    with open(Path(root)/'pytorch_model.bin','rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SHA:
            raise ValueError('Los pesos no coinciden con la versión esperada.')
    torch.set_num_threads(min(4,torch.get_num_threads()))
    return SamProcessor.from_pretrained(root,local_files_only=True),SamModel.from_pretrained(root,local_files_only=True,weights_only=True).eval()

@torch.inference_mode()
def segment(bundle,im,box):
    proc,model=bundle
    x,y,u,v=box
    if not (0<=x<u<=im.width and 0<=y<v<=im.height):
        raise ValueError('Revisa los límites del recuadro.')
    inputs=proc(images=im,input_boxes=[[box]],return_tensors='pt')
    out=model(pixel_values=inputs.pixel_values,input_boxes=inputs.input_boxes,multimask_output=False)
    mask=proc.image_processor.post_process_masks(out.pred_masks.cpu(),inputs.original_sizes,inputs.reshaped_input_sizes)[0][0,0].numpy()
    contours=find_contours(np.pad(mask.astype(float),1),.5)
    if not contours or mask.all():
        raise ValueError('Sin contorno utilizable. Ajusta el recuadro.')
    def area(c):
        return abs(np.dot(c[:-1,0],c[1:,1])-np.dot(c[:-1,1],c[1:,0]))
    c=max(contours,key=area)-.5
    tolerance=max(im.size)*.004
    while True:
        poly=approximate_polygon(c,tolerance)[:-1]
        if len(poly)<=42: break
        tolerance*=1.3
    if len(poly)<3: raise ValueError('Contorno degenerado.')
    return mask,poly[:,::-1].round().astype(int).tolist()
