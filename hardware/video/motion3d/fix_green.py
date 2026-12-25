# Run once, when chapter 8 has FINISHED: the top side has one green light (G-LED) and one red (R-LED); both were drawn red.
s=open('board.py',encoding='utf8').read()
def sub(a,b):
    global s; assert s.count(a)==1,a; s=s.replace(a,b)
sub("if kind in ('red','white'):","if kind in ('red','white','green'):")
sub("LENS if kind=='red' else WLENS","LENS if kind=='red' else GLENS if kind=='green' else WLENS")
sub("part_('red' if n.endswith('LED')","part_('green' if n=='G-LED' else 'red' if n.endswith('LED')")
sub("def place_top(","GLENS=mat('glens',(.10,.62,.18),.12,coat=1)\ndef place_top(")
open('board.py','w',encoding='utf8').write(s); print('green light in')
