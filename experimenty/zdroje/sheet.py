import fitz,sys
d=fitz.open(sys.argv[1]); n=len(d); cols=5; rows=(n+cols-1)//cols
out=fitz.open(); pg=out.new_page(width=cols*425,height=rows*585)
for k,p in enumerate(d):
    pix=p.get_pixmap(dpi=50)
    pg.insert_image(fitz.Rect((k%cols)*425,(k//cols)*585,(k%cols+1)*425,(k//cols+1)*585),pixmap=pix)
pg.get_pixmap(dpi=72).save(sys.argv[2])
