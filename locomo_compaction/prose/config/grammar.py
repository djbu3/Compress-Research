"""Structural decoding only. No labels, content hints or hidden facts."""
import json,re
def grammar(kind,prompt):
    text=r'"[^"\\\n\r]+"'
    number=r'[1-9][0-9]?'
    def array(item,n=0):
        return r'\['+item+'(,'+item+')'+('{0,'+str(n-1)+'}' if n else '*')+r'\]'
    if kind in ('audit','V0','dense'):
        triples=json.loads(prompt.splitlines()[-1])
        def fmt(n):
            return '"[YNU]/'+'[YNU]'*n+'/'+'[YNU]'*n+'"'
        return r'\['+','.join(fmt(len(t[1])) for t in triples)+r'\]'
    if kind=='joint':
        atom=r'\['+number+','+text+r'\]'
        merge=r'\['+array(number,6)+','+text+r'\]'
        return r'\{"atoms":'+array(atom,24)+',"merges":('+array(merge,4)+r'|\[\])\}'
    if kind=='additional':
        n=len(json.loads(prompt.splitlines()[-1]))
        return r'\['+','.join([text]*n)+r'\]'
    if kind in ('direct','revision'):
        pre=r'\{'
        if 'Write the two-paragraph digest' in prompt:return pre+'"history":'+text+',"today":'+text+r'\}'
        if 'Condense history FIRST'  in prompt:return pre+'"history":'+array(text,12)+',"records":'+array(text,4)+r'\}'
        if 'write history FIRST'  in prompt:pre+='"history":'+array(text)+','
        if 'use a patch'  in prompt:pre+=r'"remove":(\[\]|'+array(r'[1-9][0-9]*',2)+'),'
        return pre+'"records":'+array(text)+r'\}'
