from .motor import load,synthetic,segment
import numpy as np
from time import perf_counter
im=synthetic()
bundle=load()
t=perf_counter()
mask,points=segment(bundle,im,[120,52,360,348])
truth=np.asarray(im)[:,:,0]>150
assert mask.shape==truth.shape and len(points)>=3
print('CPU segundos',round(perf_counter()-t,2),'Dice sintético',round(2*(truth&mask).sum()/(truth.sum()+mask.sum()),4),'vértices',len(points))
try: segment(bundle,im,[15,0,10,20])
except ValueError: print('Recuadro inválido rechazado')
else: raise AssertionError
