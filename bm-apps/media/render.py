import pathlib, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
OUT=pathlib.Path("bm-apps/media")
OUT.mkdir(exist_ok=True)
REG="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n,b=False): return ImageFont.truetype(BOLD if b else REG,n)
def card(i, title, sub, data, tag, lang, out):
    im=Image.new("RGB",(1080,1920),"#101820"); d=ImageDraw.Draw(im)
    d.rounded_rectangle((72,150,242,320),radius=36,fill="#b7e5d4")
    d.text((94,187),"BM",font=font(60,True),fill="#101820")
    d.text((275,176),"BM-APPS",font=font(49,True),fill="#e8eef4")
    d.text((275,242),"BUSINESS AUTOMATION",font=font(23),fill="#b7e5d4")
    d.text((80,430),tag,font=font(30,True),fill="#b7e5d4")
    y=520
    for ln in title.split("|"):
        d.text((80,y),ln,font=font(70,True),fill="#ffffff"); y+=94
    d.rounded_rectangle((72,920,1008,1450),radius=28,fill="#192630",outline="#344450",width=3)
    y=960
    for ln in data.split("|"):
        d.text((104,y),ln,font=font(40,True if y==960 else False),fill="#b7e5d4" if y==960 else "#ffffff"); y+=78
    y=1500
    for ln in sub.split("|"):
        d.text((80,y),ln,font=font(33),fill="#d1dbe3");y+=52
    d.text((80,1730),"BM-APPS  /  APIFY",font=font(28,True),fill="#b7e5d4")
    d.text((80,1780),"Examples are fictional / Datos ficticios",font=font(25),fill="#d1dbe3")
    d.text((940,1730),f"0{i+1}",font=font(36,True),fill="#b7e5d4")
    im.save(out)
VIDEOS={
"catalog-audit-es":[
("Tu catálogo,|bajo control","Auditá un CSV autorizado|antes de actualizar tu tienda.","EJEMPLO FICTICIO|SKU A  |  $20|SKU A  |  $25|¿Duplicado?","E-COMMERCE"),
("Detectá errores|antes de importar","Revisá los avisos.|No modifica tu tienda.","CONTROLES|SKU repetidos|Precios inválidos|Campos faltantes","SHOPIFY CSV"),
("Automatizá|con BM-Apps","8 herramientas empresariales.|Desde USD 0,01 por ejecución + uso.","EMPEZÁ EN APIFY|BM Shopify Catalog Analyzer|Ejemplos y guías|Plantillas n8n","BM-APPS")],
"seo-audit-en":[
("Website migration?|Check the changes.","Compare authorized XML snapshots.|Review before and after release.","FICTIONAL EXAMPLE|/old   → removed|/new  → added|/home → lastmod changed","SEO OPERATIONS"),
("Audit important|pages next.","Page-level checks only.|No ranking guarantees.","CHECK METADATA|Title and description|Canonical and robots|Missing image alt text","WEBSITE QA"),
("Build a repeatable|SEO workflow.","8 business tools on Apify.|From US$0.01 per execution + usage.","GET STARTED|BM Sitemap Diff|BM SEO Page Audit|n8n starter templates","BM-APPS")]
}
for slug,slides in VIDEOS.items():
    with tempfile.TemporaryDirectory() as td:
        tmp=pathlib.Path(td); files=[]
        for i,(title,sub,data,tag) in enumerate(slides):
            png=tmp/f"{i}.png"; card(i,title,sub,data,tag,slug,png)
            mp=tmp/f"{i}.mp4"
            subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-i",str(png),"-t","5","-vf","scale=1080:1920,format=yuv420p","-r","30","-c:v","libx264","-preset","fast","-crf","25",str(mp)],check=True); files.append(mp)
        lst=tmp/"concat.txt";lst.write_text("\n".join("file '"+str(p)+"'" for p in files))
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(lst),"-c","copy","-movflags","+faststart",str(OUT/(slug+".mp4"))],check=True)
        print("VIDEO_OK",slug,(OUT/(slug+".mp4")).stat().st_size,flush=True)
