"""Static, dependency-free scientific figure built exclusively from the aggregate results."""
from html import escape
from jobs import get


def chart(d):
    layers=list(map(int,d["layers"]))
    xs=[97+(k-1)*501/41 for k in layers]
    navy,slate,grid="#122b40","#4a6070","#dbe4ea"
    blue,red,green="#145da0","#b34128","#007360"
    doc=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="614" viewBox="0 0 1000 614" role="img" aria-labelledby="title description">',
         '<title id="title">Gemma 4 E4B on controlled state changes</title>',
         '<desc id="description">Both operands are linearly decodable at layer 30 even as the initial-state contrast reverses across actions. A late matched swap moves the answer toward the counterfactual. An edit from the other action moves it away.</desc>',
         '<rect width="1000" height="614" fill="#fff"/>',
         '<g font-family="DejaVu Sans, sans-serif" font-size="14">']
    def label(x,y,txt,sz=14,c=navy,anchor="start",weight=400):
        doc.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{sz}" font-weight="{weight}" text-anchor="{anchor}" fill="{c}">{escape(str(txt))}</text>')
    def line(x,y,u,v,c=grid,size=1,dotted=False):
        dash=' stroke-dasharray="5 4"' if dotted else ''
        doc.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{c}" stroke-width="{size}"{dash}/>')
    def series(x,y,c,kind):
        for a,b,u,v in zip(x,y,x[1:],y[1:]):
            line(a,b,u,v,c,2.6)
        for a,b in zip(x,y,strict=True):
            if kind=="square":
                doc.append(f'<rect x="{a-4:.2f}" y="{b-4:.2f}" width="8" height="8" fill="{c}"/>')
            elif kind=="circle":
                doc.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="4.5" fill="white" stroke="{c}" stroke-width="2.2"/>')
            else:
                doc.append(f'<path d="M{a:.2f} {b-5:.2f}l5 5 -5 5 -5 -5Z" fill="{c}"/>')
    def key(x,y,c,kind,name):
        series([x,x+15],[y,y],c,kind)
        label(x+26,y+5,name,14)
    label(34,37,"Gemma 4 E4B  /  State tracking across decoder layers",23,weight=700)
    label(34,65,"512 binary prompts  ·  128 contrast pairs  ·  256 single-device interventions",15,slate)
    line(34,82,966,82)
    label(34,114,"A   Accuracy of linear probes",17,weight=700)
    key(48,139,green,"circle","Both operands correct")
    key(270,139,blue,"square","Final property correct")
    label(34,366,"B   Cosine of the two initial-state changes across actions",17,weight=700)
    line(635,104,635,556)
    for top,bot,ticks,fmt in [(167,316,[0,.25,.5,.75,1],lambda t:f"{t:.0%}"),
                                (392,525,[-1,-.5,0,.5,1],lambda t:f"{t:g}")]:
        axis=lambda n:bot-(n-ticks[0])/(ticks[-1]-ticks[0])*(bot-top)
        for v in ticks:
            y=axis(v)
            line(89,y,607,y,slate if v==0 else grid)
            label(78,y+5,fmt(v),13,slate,"end")
        for k,x in zip(layers,xs):
            label(x,bot+20,k,13,navy if k==30 else slate,"middle",700 if k==30 else 400)
        line(xs[5],top,xs[5],bot,slate,1,True)
        if top==167:
            line(89,axis(d["native_binary_correct"]/d["n"]),607,axis(d["native_binary_correct"]/d["n"]),slate,1,True)
            for name,color,shape in [("both",green,"circle"),("final",blue,"square")]:
                series(xs,[axis(z[name]/d["n"]) for z in d["layers"].values()],color,shape)
        else:
            series(xs,[axis(z["contrast_cos"]) for z in d["layers"].values()],red,"diamond")
    label(352,567,"Decoder layer",14,slate,"middle")
    label(660,114,"C   Change in target margin",17,weight=700)
    label(660,137,"Mean signed logit change",14,slate)
    key(668,170,green,"circle","Matched donor")
    key(668,196,red,"diamond","Opposite-action difference")
    key(668,222,blue,"square","Rotated control")
    axis=lambda n:525-(n+15)*258/35
    for v in range(-15,21,5):
        line(712,axis(v),943,axis(v),slate if v==0 else grid)
        label(702,axis(v)+4,v,13,slate,"end")
    pos=[724,827,930]
    for x,k in zip(pos,d["patch"]["effects"]):
        label(x,545,k,13,slate,"middle")
    for keyname,color,shape in [("matched",green,"circle"),("transported",red,"diamond"),("rotated",blue,"square")]:
        y=[a[keyname]["avg_signed_change"] for a in d["patch"]["effects"].values()]
        series(pos,list(map(axis,y)),color,shape)
        label(945,axis(y[-1])+4,f"{y[-1]:+.1f}",13,color,"end" if abs(y[-1])>18 else "start")
    label(827,567,"Intervention layer",14,slate,"middle")
    label(34,598,"Dashed guides mark the native answer accuracy and the prespecified probe layer. Lines connect measured sites.",14,slate)
    return "\n".join(doc+["</g></svg>"])


if __name__=="__main__":
    print(chart(get("latent_semantic.json")))
