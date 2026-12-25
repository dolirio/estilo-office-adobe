# Desenha as tres familias de icones em SVG. Uso: python icones.py  -> svg/ e modelos.html
import math, os
A = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(A, 'svg'), exist_ok=True)
# programa: (nome, sigla, claro, medio, escuro, bem escuro)
P = {'writer':('Writer','Wr','#7cc4ff','#2f7fe0','#1650ad','#07204d'), 'calc':('Calc','Ca','#7fe0a3','#22a162','#0d6b3e','#052e1b'), 'impress':('Impress','Im','#ffb38f','#ea6536','#b23a16','#451405'),
 'base':('Base','Ba','#f59ab0','#c23a5e','#861f40','#380a1a'), 'draw':('Draw','Dr','#ffdf85','#eda51c','#ad6a00','#402500'), 'math':('Math','Ma','#c9b2ff','#8257e0','#5630a8','#200d4a'),
 'gimp':('GIMP','Gi','#7fe9f5','#1aa6cf','#0a6594','#04263d'), 'darktable':('darktable','Dt','#a9b8ff','#5a6be8','#3340ab','#101645')}
def rad(x, y, r, a): a = math.radians(a); return f'{x+r*math.cos(a):.1f},{y+r*math.sin(a):.1f}'
def glifo(k, c='#fff', c2='#ffffff99'):
    """desenho central, numa area de 100 x 100"""
    s = f'fill="none" stroke="{c}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"'
    if k == 'writer': return f'<g {s}><path d="M12 20H88M12 42H88"/><path d="M12 64H60M12 86H44" stroke="{c2}"/></g><path d="M62 90l4-16 24-24 12 12-24 24z" fill="{c}"/>'
    if k == 'calc': return f'<rect x="10" y="12" width="80" height="76" rx="9" {s}/><path d="M10 37H90M37 37V88" {s}/><rect x="49" y="49" width="29" height="27" rx="4" fill="{c2}"/>'
    if k == 'impress': return f'<path d="M46 56V16A40 40 0 1 0 86 56Z" fill="{c}"/><path d="M57 45V6A39 39 0 0 1 96 45Z" fill="{c2}"/>'
    if k == 'base': return f'<path d="M14 24v52c0 9 16 16 36 16s36-7 36-16V24" fill="{c2}"/><ellipse cx="50" cy="23" rx="36" ry="15" fill="{c}"/><path d="M14 45c0 9 16 16 36 16s36-7 36-16M14 67c0 9 16 16 36 16s36-7 36-16" fill="none" stroke="{c}" stroke-width="7"/>'
    if k == 'draw': return f'<path d="M14 78C20 18 80 18 86 78" {s}/><path d="M18 24H82" fill="none" stroke="{c2}" stroke-width="6"/><circle cx="18" cy="24" r="8" fill="{c}"/><circle cx="82" cy="24" r="8" fill="{c}"/><rect x="4" y="70" width="20" height="20" rx="4" fill="{c}"/><rect x="76" y="70" width="20" height="20" rx="4" fill="{c}"/>'
    if k == 'math': return f'<path d="M6 56L20 50 36 86 54 14H94" {s}/><path d="M62 42L88 78M88 42L62 78" {s} style="stroke:{c2}"/>'
    if k == 'gimp': return f'<path d="M50 50L94 71 50 92 6 71Z" fill="{c2}"/><path d="M50 29L94 50 50 71 6 50Z" fill="{c}" opacity=".78"/><path d="M50 8L94 29 50 50 6 29Z" fill="{c}"/>'
    b = ''.join(f'<path d="M{rad(50,50,44,60*i)}A44 44 0 0 1 {rad(50,50,44,60*i+54)}L{rad(50,50,19,60*i+100)}Z" fill="{c if i%2 else c2}"/>' for i in range(6)); return b
def doc(id_, defs, corpo): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs>{defs}</defs>{corpo}</svg>'
def grad(i, a, b, v='x1="0" y1="0" x2="1" y2="1"'): return f'<linearGradient id="{i}" {v}><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
def folhas(k):                      # A: duas folhas sobrepostas, com dobra
    n, s, l, m, e, d = P[k]; i = 'a'+k
    df = grad(i+'1', l, m)+grad(i+'2', m, e)+f'<filter id="{i}s" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="{d}" flood-opacity=".45"/></filter>'
    return doc(i, df, f'<rect x="62" y="16" width="164" height="196" rx="26" fill="url(#{i}1)" transform="rotate(7 144 114)"/><g filter="url(#{i}s)"><path d="M54 40H146L204 98V214A26 26 0 0 1 178 240H54A26 26 0 0 1 28 214V66A26 26 0 0 1 54 40Z" fill="url(#{i}2)"/></g><path d="M146 40L204 98H168A22 22 0 0 1 146 76Z" fill="{l}"/><g transform="translate(62 116) scale(1.06)">{glifo(k)}</g>')
def siglas(k):                      # B: sigla de duas letras, com faixa de cor
    n, s, l, m, e, d = P[k]; i = 'b'+k
    df = grad(i+'1', e, d)+grad(i+'2', l, m)+f'<clipPath id="{i}c"><rect x="14" y="14" width="228" height="228" rx="52"/></clipPath>'
    return doc(i, df, f'<g clip-path="url(#{i}c)"><rect width="256" height="256" fill="url(#{i}1)"/><path d="M256 150C200 172 150 214 128 256H256Z" fill="url(#{i}2)" opacity=".95"/><path d="M256 118C184 146 122 196 96 256H128C150 214 200 172 256 150Z" fill="{m}" opacity=".45"/></g><text x="34" y="150" font-family="Segoe UI Semibold,Segoe UI" font-weight="600" font-size="124" letter-spacing="-4" fill="{l}">{s}</text>')
def vidro(k):                       # C: vidro colorido com o simbolo grande
    n, s, l, m, e, d = P[k]; i = 'c'+k
    df = grad(i+'1', m, e, 'x1="0" y1="0" x2="0" y2="1"')+grad(i+'2', l, m)+f'<clipPath id="{i}c"><rect x="14" y="14" width="228" height="228" rx="62"/></clipPath>'+grad(i+'3', '#ffffff80', '#ffffff10')
    return doc(i, df, f'<g clip-path="url(#{i}c)"><rect width="256" height="256" fill="url(#{i}1)"/><circle cx="58" cy="44" r="128" fill="url(#{i}2)" opacity=".75"/><circle cx="222" cy="232" r="104" fill="{d}" opacity=".28"/></g><rect x="16" y="16" width="224" height="224" rx="60" fill="none" stroke="url(#{i}3)" stroke-width="4"/><g transform="translate(66 66) scale(1.24)">{glifo(k)}</g>')
F = [('A', 'Folhas', 'Documento em camadas, com dobra: lembra o Office', folhas), ('B', 'Siglas', 'Duas letras sobre fundo escuro: lembra a Adobe', siglas), ('C', 'Vidro', 'Só o símbolo, em vidro colorido: lembra o Windows 11', vidro)]
h = '<meta charset="utf-8"><style>body{margin:0;width:1400px;background:#f6f7f9;font:16px "Segoe UI";color:#1f2328}section{margin:26px 34px;background:#fff;border-radius:18px;padding:20px 28px 16px;box-shadow:0 1px 4px #0002}h2{font:600 25px "Segoe UI";margin:0}p{margin:2px 0 14px;color:#57606a}.g{display:grid;grid-template-columns:repeat(8,1fr);text-align:center}.g svg{width:118px;height:118px;display:block;margin:0 auto 6px}.t{display:flex;gap:16px;align-items:center;margin-top:14px;padding:9px 16px;border-radius:12px;background:#202124;color:#bbb;font-size:14px}.t svg{width:32px;height:32px}.t.b svg{width:20px;height:20px}</style>'
for L, nome, desc, f in F:
    for k in P: open(os.path.join(A, 'svg', f'{L}-{k}.svg'), 'w', encoding='utf-8').write(f(k))
    ic = ''.join(f(k) for k in P)
    h += f'<section><h2>{L} · {nome}</h2><p>{desc}</p><div class="g">'+''.join(f'<div>{f(k)}{P[k][0]}</div>' for k in P)+f'</div><div class="t">Barra de tarefas {ic}<span style="width:40px"></span><span class="t b" style="margin:0;padding:0">pequeno {ic}</span></div></section>'
open(os.path.join(A, 'modelos.html'), 'w', encoding='utf-8').write(h)
