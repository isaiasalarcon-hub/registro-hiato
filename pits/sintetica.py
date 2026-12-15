from PIL import Image,ImageDraw

def synthetic():
    im=Image.new('RGB',(480,400),(36,41,46))
    d=ImageDraw.Draw(im)
    d.rectangle((0,200,479,399),fill=(76,81,86))
    d.ellipse((140,70,340,330),fill=(211,216,221))
    return im

