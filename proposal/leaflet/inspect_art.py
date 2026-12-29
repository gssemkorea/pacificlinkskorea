"""Visually proof exported A4 header colours and sharpness across PDF engines."""
from pathlib import Path
import fitz, shutil, subprocess,sys
import numpy as np
from assemble import home,HERE
QA=HERE/'qa'
def inspect(n):
    name='PLK-Membership' if n==8 else 'PLK-Membership-25'
    path=home.OUTPUT/'pdf'/(name+'.pdf')
    with fitz.open(path) as doc:
        assert len(doc)==n
        pink=0
        navies=set()
        for i,pg in enumerate(doc):
            px=pg.get_pixmap(matrix=fitz.Matrix(1,1),clip=fitz.Rect(40,70,545,177),alpha=False)
            img=np.frombuffer(px.samples,dtype=np.uint8).reshape((px.height,px.width,3))
            pink+=int(np.sum((img[:,:,0]>200)&(img[:,:,1]<160)&(img[:,:,2]>112)))
            navies.add(tuple(map(int,img[8,10,:3])))
            if '로터스' in pg.get_text() and (n==8 or i==21):
                print('lotus page',i+1,[(c['width'],c['height']) for c in pg.get_image_info()][:12])
                pg.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=fitz.Rect(29,57,566,207)).save(str(QA/f'band{n}.png'))
                pg.get_pixmap(matrix=fitz.Matrix(4.4,4.4),clip=fitz.Rect(350,61,556,201)).save(str(QA/f'card{n}.png'))
                if n==8:
                    pg.get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(str(home.OUTPUT/'PLK-Lotus-Valley.png'))
                    shutil.copyfile(QA/f'band{n}.png',home.OUTPUT/'PLK-Lotus-Preview.png')
        print(n,'navy samples',sorted(navies),'pink pixels',pink)
        print('shadings',sum(1 for i in range(1,doc.xref_length()) if '/ShadingType ' in doc.xref_object(i)))
        assert pink==0
        assert all(r<22 and g<76 and 38<b<112 for r,g,b in navies)
    if shutil.which('pdftoppm'):
        for p in [7] if n==8 else [22,23]:
            subprocess.run(['pdftoppm','-singlefile','-f',str(p),'-l',str(p),'-r','144','-x','55','-y','110','-W','1080','-H','305','-png',str(path),str(QA/f'poppler{n}-{p}')],check=True)
if __name__=='__main__':
    inspect(8)
    if '--all' in sys.argv:inspect(25)
