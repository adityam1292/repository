import json,os,subprocess,glob,shutil,tempfile
from PIL import Image
REPO="/home/claude/repository/artist-website"; SRC="/mnt/user-data/uploads/AjayDhandare_Works/untitled folder/"
src=json.load(open(REPO+"/docs/image-sources-2026.json"))
for rel,s in src.items():
    if not rel.endswith(".pdf"): continue
    f=SRC+s; out=REPO+"/"+rel
    if os.path.getsize(f)<3e6: shutil.copy(f,out)
    else:
        d=tempfile.mkdtemp(); subprocess.run(["pdftoppm","-r","90","-jpeg","-jpegopt","quality=72",f,d+"/p"],check=True)
        ims=[Image.open(p).convert("RGB") for p in sorted(glob.glob(d+"/p*.jpg"))]
        ims[0].save(out,"PDF",save_all=True,append_images=ims[1:],resolution=90)
    print(rel, round(os.path.getsize(f)/1e6,1),"->",round(os.path.getsize(out)/1e6,1),"MB")
