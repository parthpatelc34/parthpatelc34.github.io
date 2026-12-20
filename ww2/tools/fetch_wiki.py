import urllib.request,urllib.parse,json,time,os,sys
M='January February March April May June July August September October November December'.split()
titles=[f'List of shipwrecks in {m} {y}' for y in range(1939,1946) for i,m in enumerate(M) if (y,i)>=(1939,8) and (y,i)<=(1945,8)]
titles+=[f'Timeline of World War II ({y})' for y in range(1939,1946)]+['Timeline of the Second Sino-Japanese War']
titles+=sys.argv[1:]
for t in titles:
    fn='raw/wk/'+t.replace(' ','_').replace('/','_')+'.txt'
    if os.path.exists(fn): continue
    for k in range(8):
        try:
            u='https://en.wikipedia.org/w/index.php?'+urllib.parse.urlencode({'title':t,'action':'raw'})
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'ww2-explorer/0.1 (personal history site; contact via github parthpatelc34)'}),timeout=60).read().decode()
            if d.startswith('#REDIRECT'):
                t2=d.split('[[')[1].split(']]')[0];u='https://en.wikipedia.org/w/index.php?'+urllib.parse.urlencode({'title':t2,'action':'raw'})
                d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'ww2-explorer/0.1'}),timeout=60).read().decode()
            open(fn,'w').write(d);print(t,len(d),flush=True);break
        except Exception as e:
            print(t,'retry',e,flush=True);time.sleep(20*(k+1))
    time.sleep(2.5)
