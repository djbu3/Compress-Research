from pathlib import Path
p=Path(__file__).with_name('render.py')
s=p.read_text()
s=s[:s.index('chapters=')]+"""chapters={'FINDING':'Decision','EXPLORER':'Explore results','RESULTS':'All results','EXPERIMENTS':'Experiment and audit','MATH':'Why risk can fail','diagnostics/DIAGNOSIS':'Uncapped acquisition','diagnostics/OPPORTUNITY':'Repair feasibility','graph/README':'Synthetic generator','literature/RELATED':'Related work','LOG':'Execution log','COMMANDS':'Commands','README':'Archive guide'}
"""+s[s.index("links='"):]
s=s.replace('Evidence under a memory budget','Learning what a writer forgets').replace("        for y in chapters:", """        if '/' in k:
            import posixpath
            body=re.sub(r'href="(?!#|https?://)([^"]+)"',lambda x:'href="'+posixpath.normpath(posixpath.join(posixpath.dirname(k),x[1]))+'"',body)
        for y in chapters:""")
p.write_text(s)
