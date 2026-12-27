"""Extract real U8g2 ASCII metrics from a pinned firmware checkout."""
import argparse,hashlib,json,re,subprocess,tempfile
from pathlib import Path
FONTS={"FontPrimary":"u8g2_font_helvB08_tr","FontSecondary":"u8g2_font_haxrcorp4089_tr","FontKeyboard":"u8g2_font_profont11_mr","FontBigNumbers":"u8g2_font_profont22_tn","FontBatteryPercent":"u8g2_font_5x7_tr"}
REV="8419d4acfaa03dcecdcf0bf263b31abcacda96c7"
def extract(root):
    rev=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    if rev!=REV:raise ValueError("Unexpected firmware revision")
    paths=["applications/services/gui/canvas.c","lib/u8g2/u8g2_fonts.c","lib/u8g2/u8g2_font.c","lib/u8g2/u8g2.h","lib/u8g2/u8x8.h","lib/u8g2/u8x8_8x8.c"]
    hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
    canvas=(root/paths[0]).read_text()
    source=(root/paths[1]).read_text(encoding="latin-1")
    arrays=[]
    for name,symbol in FONTS.items():
        if not re.search(r"font\s*==\s*"+name+r"\s*\)\s*\{[^}]*u8g2_SetFont\(&canvas->fb,\s*"+symbol+r"\)",canvas):raise ValueError("Font mapping changed: "+name)
        m=re.search(r"\bconst\s+uint8_t\s+"+symbol+r"\s*\[\d+\]\s*[^=;]*=\s*((?:\"(?:\\.|[^\"\\])*\"\s*)+);",source)
        if not m:raise ValueError("Missing font array: "+symbol)
        arrays.append("const uint8_t "+symbol+"[]="+m.group(1)+";")
    code=['#include "u8g2.h"','#include <stdio.h>','#include <string.h>',*arrays,'int main(void){u8g2_t u;']
    for name,symbol in FONTS.items():
        code.append('memset(&u,0,sizeof(u)); u8g2_SetFont(&u,'+symbol+');')
        code.append('for(int c=32;c<=126;c++){int d=u8g2_GetGlyphWidth(&u,c); if(d>0) printf("'+name+' %d %d %d %d\\n",c,d,u.font_decode.glyph_width,u.glyph_x_offset);}')
    code.append('return 0;}')
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);(tmp/"probe.c").write_text("\n".join(code),encoding="latin-1")
        lib=root/"lib/u8g2"
        subprocess.run(["cc","-std=c99","-O2","-ffunction-sections","-fdata-sections","-I",str(lib),str(tmp/"probe.c"),str(lib/"u8g2_font.c"),"-Wl,--gc-sections","-o",str(tmp/"probe")],check=True)
        output=subprocess.check_output([str(tmp/"probe")],text=True)
    metrics={name:{} for name in FONTS}
    for line in output.splitlines():
        name,c,d,w,x=line.split()
        metrics[name][chr(int(c))]={"advance":int(d),"width":int(w),"offset":int(x)}
    for name in ("FontPrimary","FontSecondary","FontKeyboard","FontBatteryPercent"):
        if len(metrics[name])!=95:raise ValueError("Incomplete ASCII metrics: "+name)
    if not all(str(n) in metrics["FontBigNumbers"] for n in range(10)):raise ValueError("Missing numeric glyphs")
    return {"firmware_revision":rev,"source_sha256":hashes,"fonts":metrics,"method":"native u8g2_GetGlyphWidth"}
def width(text,glyphs):
    if not text:return 0
    values=[glyphs[c] for c in text]
    last=values[-1]
    return sum(v["advance"] for v in values[:-1])+(last["width"]+last["offset"] if last["width"] else last["advance"])
def main():
    p=argparse.ArgumentParser();p.add_argument("firmware",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    a.output.write_text(json.dumps(extract(a.firmware.resolve()),indent=2))
if __name__=="__main__":main()
