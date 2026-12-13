from common import *
def main():
    root=Path('tables','main_test');root.mkdir(parents=True,exist_ok=True)
    for folder in ['known_test','generated_test']:
        src=Path('tables',folder)
        for x in (src/'audit').glob('*/*/*.gz'):
            p=root/x.relative_to(src);p.parent.mkdir(exist_ok=True,parents=True)
            if not p.exists():p.hardlink_to(x)
            assert gzip.decompress(x.read_bytes())==gzip.decompress(p.read_bytes())
    for file in TEST+['scores','summary']:
        f=file+'.csv';rs=sum([readcsv(Path('tables',g,f)) for g in ['known_test','generated_test']],[])
        assert len(set(r['arm'] for r in rs))==8
        table(root/f,rs)
if __name__=='__main__':main()
