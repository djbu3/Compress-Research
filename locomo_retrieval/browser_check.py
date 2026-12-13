"""Local Windows Chrome smoke test under WSL with a temporary empty profile."""
import tempfile,subprocess,shutil,sys
from pathlib import Path
def win(p):return subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
app='/mnt/c/Program Files/Google/Chrome/Application/chrome.exe'
with tempfile.TemporaryDirectory(prefix='locomo-verify-',dir='/mnt/c/Users/Seok-Joo Kwak/AppData/Local/Temp') as td:
    root=Path(td);path=root/'check.html';pic=root/'view.png'
    src=Path(sys.argv[1]);data=src.read_text()
    if '--exercise' in sys.argv:
        data=data.replace('</script></body>',"""
        let num=0;
        for(let conv of Object.keys(data.histories)){
          $('conv').value=conv;
          for(let method of arms){
            $('method').value=method;
            for(let c of ['k1','k20','b128','b512','full']){
              $('cut').value=c;
              $('filter').value=['all','retrieval','success','missing','foil','excluded','conflict'][num%7];
              refresh();$('next').click();$('back').click();
              if(!$('plot').querySelector('svg')||$('summary').querySelectorAll('tr').length!==6)throw Error('incomplete chart')
              num++
            }
          }
        }
        document.body.innerHTML='<h1>PASS '+num+' combinations</h1>';
        </script></body>""")
    path.write_text(data)
    args=[app,'--headless=new','--disable-background-networking','--no-first-run','--disable-sync','--disable-extensions','--disable-component-update','--disable-gpu','--no-default-browser-check','--user-data-dir='+win(root/'profile'),'--window-size=1400,1000','--screenshot='+win(pic),'file:///'+win(path).replace(chr(92),'/').replace(' ','%20')]
    subprocess.run(args,check=True,timeout=100,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    dest=Path('/tmp',sys.argv[2]+'.png');shutil.copyfile(pic,dest);print(dest,dest.stat().st_size)
