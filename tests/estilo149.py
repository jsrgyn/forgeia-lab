"""Estilo sem uso e estilo antigo. Uso: python3 -B tests/estilo149.py [--defeito]   (--defeito planta uma classe morta e a quebra antiga)."""
import glob,re,sys
# Criadas pelos editores enquanto a pessoa escreve; não aparecem no código do portal.
DE_FORA={'cm-editor','ProseMirror-focused','ProseMirror-gapcursor','selectedCell'}
# Só quem mostra código, endereço ou impressão pode partir palavra.
PARTE=re.compile(r'codigo|code|pre\b|kbd|impressao|tecnico|diferenca|cm-|escrita|md84|hash')
def le(f):
    with open(f,encoding='utf-8') as x:return x.read()
def confere(folhas,fonte):
    ruins=[]
    for nome,css in folhas.items():
        css=re.sub(r'"[^"]*"|url\([^)]*\)','',re.sub(r'/\*.*?\*/','',css,flags=re.S))
        for c in sorted(set(re.findall(r'\.(-?[a-zA-Z_][\w-]*)',css))-DE_FORA):
            if not re.search(r'(?<![\w-])'+re.escape(c)+r'(?![\w-])',fonte):ruins.append(f'{nome}: classe sem uso .{c}')
        for sel,corpo in re.findall(r'([^{}]+)\{([^{}]*)\}',css):
            if re.search(r'overflow-wrap:\s*anywhere|word-break:\s*break-all',corpo) and not PARTE.search(sel):ruins.append(f'{nome}: quebra em qualquer letra em {sel.strip()[:80]}')
    return ruins
folhas={f:le(f) for f in sorted(glob.glob('apps/web/*.css'))}
fonte=''.join(le(f) for f in glob.glob('apps/web/**/*',recursive=True) if re.search(r'\.(jsx?|mjs|html)$',f) and 'node_modules' not in f)
if '--defeito' in sys.argv:
    achou=confere({'plantado.css':'body{overflow-wrap:anywhere}.classe-que-ninguem-usa-149{color:red}'},fonte)
    assert len(achou)==2,achou;print('estilo149 OK · os dois defeitos plantados foram acusados')
else:
    ruins=confere(folhas,fonte);print('\n'.join(ruins));assert not ruins,f'{len(ruins)} problema(s)'
    print(f'estilo149 OK · {len(folhas)} folhas, {sum(len(x.encode()) for x in folhas.values())} bytes')
