"""Reproducir la demostración local sin utilizar imágenes externas."""
from .motor import synthetic,load,segment,REV
import json
from pathlib import Path
if __name__=='__main__':
    box=[120,52,360,348]
    mask,points=segment(load(),synthetic(),box)
    Path(__file__).with_name('ejemplo.json').write_text(json.dumps(dict(points=points,box=box,revision=REV)))
