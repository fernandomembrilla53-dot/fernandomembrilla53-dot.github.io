from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess,tempfile
O=Path("bm-apps/media/feed");O.mkdir(parents=True,exist_ok=True)
F="/usr/share/fonts/truetype/dejavu/DejaVuSans"
def font(s,b=False):return ImageFont.truetype(F+("-Bold" if b else "")+".ttf",s)
topics={
"auditor":[("¿Cuánto queda por cobrar?","Factura DEMO-01: $100|Pago recibido: $40|Saldo pendiente: $60","Conciliación por ID"),("Detectá diferencias","Facturas parciales|Pagos sin factura|Excedentes de pago","BM Auditor · Apify"),("Controlá antes de cerrar","CSV autorizado, una moneda|Sin conexión bancaria|USD 0,02 por ejecución + uso","BM-Apps")],
"csv-quality":[("¿Tu CSV está listo?","SKU A · categoría Herramientas|SKU A · categoría vacía|Clave duplicada + dato faltante","Calidad de datos"),("Detectá problemas","Claves repetidas|Campos obligatorios vacíos|Revisá antes de importar","BM CSV Quality Audit"),("Controlá tus datos","No modifica tu archivo|Ejemplos disponibles|USD 0,02 por ejecución + uso","BM-Apps")],
"tender-watch":[("Seguimiento de licitaciones","Aviso DEMO-01|Página pública autorizada|Palabras clave: obra, compra","Compras públicas"),("Compará cambios","Primera visita: línea base|Siguiente visita: diferencias|Revisá la fuente oficial","BM Tender Watch"),("Organizá tu monitoreo","Páginas HTTPS autorizadas|Sin garantía de cobertura total|USD 0,01 por ejecución + uso","BM-Apps")],
}
def fit(d,s,maxw,size,b=False):
    while size>20 and d.textlength(s,font=font(size,b))>maxw:size-=1
    return font(size,b)
for slug,slides in topics.items():
    clips=[]
    with tempfile.TemporaryDirectory() as td:
        for i,(title,rows,tag) in enumerate(slides):
            im=Image.new("RGB",(1080,1080),"#101820");d=ImageDraw.Draw(im)
            d.rounded_rectangle((64,62,176,174),radius=25,fill="#b7e5d4");d.text((85,91),"BM",font=font(39,True),fill="#101820")
            d.text((202,72),"BM-APPS",font=font(44,True),fill="#ffffff");d.text((202,128),"BUSINESS AUTOMATION",font=font(23),fill="#b7e5d4")
            d.text((65,230),tag.upper(),font=fit(d,tag.upper(),940,31,True),fill="#b7e5d4")
            d.text((65,304),title,font=fit(d,title,950,64,True),fill="#ffffff")
            d.rounded_rectangle((65,430,1015,820),radius=26,fill="#192630",outline="#344450",width=3)
            for j,s in enumerate(rows.split("|")):d.text((96,478+j*100),s,font=fit(d,s,890,42,j==0),fill="#b7e5d4" if j==0 else "#ffffff")
            d.text((65,880),"Ejemplo ilustrativo · Datos ficticios",font=font(27),fill="#d1dbe3")
            d.text((65,955),"Encontranos en Apify: BM-Apps",font=font(31,True),fill="#b7e5d4")
            d.text((965,955),str(i+1)+"/3",font=font(26),fill="#d1dbe3")
            jpg=O/f"{slug}-{i+1}.jpg";im.save(jpg,quality=92)
            clip=Path(td)/f"{i}.mp4";subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-i",str(jpg),"-t","5","-vf","format=yuv420p","-r","30","-c:v","libx264","-preset","fast","-crf","24",str(clip)],check=True);clips.append(clip)
        ls=Path(td)/"concat.txt";ls.write_text("\n".join("file '"+str(p)+"'" for p in clips))
        out=O/f"{slug}.mp4";subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(ls),"-c","copy","-movflags","+faststart",str(out)],check=True)
        subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height,codec_name:format=duration","-of","json",str(out)],check=True)
        print("FEED_ASSET_OK",slug,flush=True)
