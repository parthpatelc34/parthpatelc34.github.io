"""Split a PDF's text into chunks of ~TARGET chars, cutting only at a page boundary
or before a heading line, with '===== <SRC> PDF PAGE n =====' markers. Usage:
python3 -I chunk.py <pdf> <source_id> <outdir> [target_chars]"""
import re,subprocess,sys,os
pdf,src,out=sys.argv[1:4];TARGET=int(sys.argv[4]) if len(sys.argv)>4 else 90000
txt=subprocess.run(['pdftotext','-layout',pdf,'-'],capture_output=True,text=True).stdout
pages=txt.split('\f');os.makedirs(out,exist_ok=True)
head=re.compile(r'^\s*([0-9]+(st|nd|rd|th)\s+(REGIMENT|BATTALION|BATTERY|INDEPENDENT)|[A-Z][A-Z .,&\'()-]{5,}$|BATTERY "|[A-Z]+ INDEPENDENT)')
lines=[]
for i,p in enumerate(pages,1):
    lines.append((f'===== {src} PDF PAGE {i} =====',True))
    lines+= [(l,bool(head.match(l))) for l in p.split('\n')]
chunks=[];cur=[];size=0
for l,h in lines:
    if size>=TARGET and h: chunks.append(cur);cur=[];size=0
    cur.append(l);size+=len(l)+1
if cur: chunks.append(cur)
# carry the last page marker into each chunk so page numbers stay attributable
last=None
for n,c in enumerate(chunks,1):
    if last and not c[0].startswith('====='): c.insert(0,last+' (continued)')
    for l in c:
        if l.startswith('====='): last=l.split(' (')[0]
    open(f'{out}/{src}_{n:03d}.txt','w').write('\n'.join(c))
print(len(chunks),'chunks')
