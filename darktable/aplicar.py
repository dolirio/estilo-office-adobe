# Deixa o darktable com o layout e o uso do Lightroom Classic.
# Uso: python aplicar.py --config PASTA --programa PASTA [--restaurar]
import argparse, os, re, shutil, sqlite3, struct, sys, time, zipfile
sys.stdout.reconfigure(encoding='utf-8')
A = argparse.ArgumentParser()
A.add_argument('--config', required=True)
A.add_argument('--programa', required=True)
A.add_argument('--mo-saida', help='(teste) grava a traducao aqui em vez de no programa')
A.add_argument('--backup', help='pasta das copias de seguranca')
A.add_argument('--restaurar', action='store_true')
A.add_argument('--so-programa', action='store_true', help='refaz so os nomes, sem mexer nas preferencias')
a = A.parse_args()
AQUI = os.path.dirname(os.path.abspath(__file__))
BK = a.backup or os.path.join(AQUI, 'backup'); os.makedirs(BK, exist_ok=True)
MO = os.path.join(a.programa, 'share', 'locale', 'pt_BR', 'LC_MESSAGES', 'darktable.mo')
MO_ORIG = os.path.join(BK, 'darktable-original.mo')
ZIP = os.path.join(BK, 'perfil-original.zip')
ARQS = ['darktablerc', 'darktablerc-common', 'shortcutsrc', 'user.css', 'data.db', 'library.db']
MARCA = b'Lightroom-layout'
PRESET = 'Lightroom Classic'

if a.restaurar:
    # so configuracoes voltam; o catalogo (library.db) nunca e tocado
    # arquivos do programa so voltam se ainda forem os nossos (depois de uma atualizacao ja sao os originais, e mais novos)
    nosso = lambda f: os.path.exists(f) and MARCA in open(f, 'rb').read()
    if os.path.exists(MO_ORIG) and nosso(MO): shutil.copyfile(MO_ORIG, MO)
    en = os.path.join(a.programa, 'share', 'locale', 'en_GB', 'LC_MESSAGES', 'darktable.mo'); eo = os.path.join(BK, 'darktable-en_GB-original.mo')
    if nosso(en): shutil.copyfile(eo, en) if os.path.exists(eo) else os.remove(en)
    if not os.path.exists(ZIP): sys.exit('Sem copia de seguranca do darktable; nada a desfazer.')
    with zipfile.ZipFile(ZIP) as z:
        for f in ('darktablerc', 'darktablerc-common', 'shortcutsrc', 'user.css'):
            alvo = os.path.join(a.config, f)
            if f in z.namelist():
                with open(alvo, 'wb') as s: s.write(z.read(f))
            elif os.path.exists(alvo): os.remove(alvo)
    if os.path.exists(os.path.join(a.config, 'abertura.jpg')): os.remove(os.path.join(a.config, 'abertura.jpg'))
    con = sqlite3.connect(os.path.join(a.config, 'data.db'))
    con.execute("delete from presets where operation='modulegroups' and name=?", (PRESET,)); con.commit(); con.close()
    print('Restaurado.'); sys.exit()

# ---------------------------------------------------------------- backup
if a.so_programa and not os.path.exists(ZIP): sys.exit('O estilo ainda nao foi instalado neste perfil.')
destino = ZIP if not os.path.exists(ZIP) else os.path.join(BK, time.strftime('perfil-%Y%m%d-%H%M%S.zip'))
if not a.so_programa:
    with zipfile.ZipFile(destino, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in ARQS:
            p = os.path.join(a.config, f)
            if os.path.exists(p): z.write(p, f)
    print('Backup:', destino)

# ---------------------------------------------------------------- nomes
def ler(p):
    d = open(p, 'rb').read(); m, r, n, o, t = struct.unpack('<5I', d[:20])
    if m != 0x950412de: sys.exit('Arquivo de traducao em formato inesperado')
    e = {}
    for i in range(n):
        l, x = struct.unpack('<2I', d[o+8*i:o+8*i+8]); l2, y = struct.unpack('<2I', d[t+8*i:t+8*i+8])
        e[d[x:x+l]] = d[y:y+l2]
    return e
def gravar(e, p):
    ks = sorted(e); n = len(ks); o = 28; t = o+8*n; pos = t+8*n; to = b''; tt = b''; corpo = b''
    for k in ks: to += struct.pack('<2I', len(k), pos+len(corpo)); corpo += k+b'\0'
    for k in ks: tt += struct.pack('<2I', len(e[k]), pos+len(corpo)); corpo += e[k]+b'\0'
    open(p, 'wb').write(struct.pack('<7I', 0x950412de, 0, n, o, t, 0, o)+to+tt+corpo)

NOMES = {
 'lighttable':'Library','darkroom':'Develop','other':'More','map':'Map','slideshow':'Slideshow','print':'Print','tethering':'Tethered Capture',
 'collections':'Catalog & Folders','collection filters':'Library Filter','import':'Import','export':'Export',
 'selection':'Select','actions on selection':'Photo','history stack':'Quick Develop','styles':'Presets',
 'metadata editor':'Edit Metadata','image information':'Metadata','tagging':'Keywording','geotagging':'Location (GPS)',
 'navigation':'Navigator','snapshots':'Snapshots','history':'History','duplicate manager':'Virtual Copies',
 'mask manager':'Masking','scopes':'Histogram','quick access panel':'Basic','quick access':'Basic',
 'take snapshot':'Create Snapshot','compress history stack':'Compress History','neural restore':'AI Denoise & Restore',
 'exposure':'Exposure','white balance':'White Balance','modulename\x04white balance':'White Balance',
 'temperature':'Temp','tint':'Tint','rgb curve':'Tone Curve','tone curve':'Tone Curve (Lab)','rgb levels':'Levels',
 'tone equalizer':'Tone','color equalizer':'Color Mixer (HSL)','color balance rgb':'Color Grading',
 'color calibration':'Color Calibration','rgb primaries':'Calibration','sharpen':'Sharpening','modulename\x04sharpen':'Sharpening',
 'denoise (profiled)':'Noise Reduction','lens correction':'Lens Corrections','chromatic aberrations':'Defringe',
 'raw chromatic aberrations':'Remove Chromatic Aberration (raw)','rotate and perspective':'Transform','crop':'Crop',
 'orientation':'Rotate & Flip','retouch':'Remove (Healing)','vignetting':'Post-Crop Vignetting','grain':'Grain',
 'contrast & texture':'Texture','local contrast':'Clarity','haze removal':'Dehaze','monochrome':'Black & White',
 'graduated density':'Linear Gradient','sigmoid':'Profile & Contrast','split-toning':'Split Toning',
 '-8 EV':'Blacks','-6 EV':'Shadows','-2 EV':'Highlights','-1 EV':'Whites','simple':'Tone',
 'global vibrance':'Vibrance','global saturation':'Saturation','fine details':'Texture','strength':'Amount',
}
# A interface fica em ingles: criamos um "ingles do Lightroom" (en_GB); as chaves saem de uma traducao qualquer do programa.
MO_PT = MO; MO_EN = os.path.join(a.programa, 'share', 'locale', 'en_GB', 'LC_MESSAGES', 'darktable.mo')
if os.path.exists(MO_EN) and MARCA not in open(MO_EN, 'rb').read(): shutil.copyfile(MO_EN, os.path.join(BK, 'darktable-en_GB-original.mo'))
if os.path.exists(MO_PT) and MARCA in open(MO_PT, 'rb').read() and os.path.exists(MO_ORIG): shutil.copyfile(MO_ORIG, MO_PT)   # desfaz a versao anterior em portugues
if not os.path.exists(MO_PT): print('AVISO: sem traducoes no programa; nomes nao alterados')
else:
    chaves = ler(MO_PT); e = {}
    for k in chaves:
        m = k.split(b'\x04')[-1]
        if re.match(rb'[a-z]', m) and len(m) <= 60 and b'\0' not in k and b'\n' not in m and b'%' not in m and b'<' not in m:
            e[k] = m[:1].upper()+m[1:]
    falta = [k for k in NOMES if k.encode() not in chaves]
    for k, v in NOMES.items(): e[k.encode()] = v.encode()
    e[b''] = b'Content-Type: text/plain; charset=UTF-8\nLanguage: en_GB\nPlural-Forms: nplurals=2; plural=(n != 1);\n'
    e[MARCA] = MARCA
    alvo = a.mo_saida or MO_EN; os.makedirs(os.path.dirname(alvo) or '.', exist_ok=True); gravar(e, alvo)
    print('Nomes:', len(NOMES)-len(falta), 'do Lightroom; nao existem nesta versao:', falta or 'nenhum')

if a.so_programa: print('Pronto. Nomes do Lightroom refeitos.'); sys.exit()
# ---------------------------------------------------------------- layout de modulos
S = 'ꬹ'
BASICO = '''temperature/temperature|temperature/tint|exposure/exposure|sigmoid/contrast
toneequal/highlights|toneequal/shadows|toneequal/whites|toneequal/blacks
contrastntexture/fine details|bilat/detail|hazeremoval/strength
colorbalancergb/global vibrance|colorbalancergb/global saturation'''.replace('\n', '|')
GRUPOS = [  # (nome, icone, modulos) na ordem dos paineis do Lightroom
 ('Basic','basic','temperature|exposure|sigmoid|agx|filmicrgb|toneequal|contrastntexture|bilat|hazeremoval|monochrome|highlights'),
 ('Tone Curve','tone','rgbcurve|rgblevels|tonecurve'),
 ('Color','color','colorequal|colorbalancergb|colorzones|colorharmonizer|satcurvergb|lut3d|splittoning'),
 ('Detail','technical','sharpen|denoiseprofile|diffuse|hotpixels|cacorrect|cacorrectrgb'),
 ('Lens & Transform','correct','lens|ashift|crop|flip|retouch|liquify'),
 ('Effects','effect','vignette|grain|graduatednd|borders|watermark|blurs|bloom|soften|overlay|spektrafilm'),
 ('Calibration','grading','primaries|channelmixerrgb|colorin|colorchecker|demosaic'),
]
params = '1|0'+S+'1|||'+BASICO+''.join(S+n+'|'+i+'||'+m for n, i, m in GRUPOS)
con = sqlite3.connect(os.path.join(a.config, 'data.db'))
cols = [r[1] for r in con.execute('pragma table_info(presets)')]
r = con.execute("select * from presets where operation='modulegroups' order by length(op_params) desc limit 1").fetchone()
if not r: sys.exit('Abra o darktable uma vez antes, para ele criar o perfil.')
n = dict(zip(cols, r)); tipo = type(n['op_params'])
n.update(name=PRESET, description='Panels in Lightroom Classic order', op_params=params.encode() if tipo is bytes else params, writeprotect=0)
con.execute("delete from presets where operation='modulegroups' and name=?", (PRESET,))
con.execute(f"insert into presets ({','.join(cols)}) values ({','.join('?'*len(cols))})", [n[c] for c in cols])
con.commit(); con.close(); print('Layout de modulos criado:', PRESET)

# ---------------------------------------------------------------- preferencias
P = {
 'ui_last/gui_language':'en_GB',
 'plugins/darkroom/modulegroups_preset':PRESET, 'plugins/darkroom/groups':'9999',
 'plugins/darkroom/modulegroups_basics_sections_labels':'true',
 'ui_last/theme':'darktable-elegant-darker','themes/usercss':'true','themes/condensed':'true',
 'use_system_font':'false','font_size':'10.0','ui/show_welcome_screen':'FALSE',
 'darkroom/ui/single_module':'false','darkroom/ui/single_module_group_only':'false','darkroom/ui/scroll_to_module':'false',
 'plugins/darkroom/histogram/panel_position':'right','plugins/darkroom/histogram/mode':'histogram',
 'plugins/darkroom/histogram/histogram':'linear','plugins/darkroom/panel_swap':'false',
 'plugins/darkroom/workflow':'scene-referred (sigmoid)','bauhaus/marker_shape':'triangle',
 'plugins/lighttable/collect/single-click':'true','accel/load_defaults':'false',
 'lighttable/ui/1/bottom_visible':'FALSE',
 'plugins/lighttable/layout':'1','plugins/lighttable/images_in_row':'5',
 'lighttable/ui/1/left_size':'300','lighttable/ui/1/right_size':'300',
 'darkroom/ui/0/left_size':'280','darkroom/ui/0/right_size':'340',
}
# valor maior = mais alto no painel; negativo = passa para o lado oposto ao padrao
for lib, pos in dict(collect=90, filtering=80, **{'import':70}, export=-60,
                     copy_history=95, styles=85, tagging=75, metadata_view=-65, metadata=55, geotagging=45,
                     image=35, select=25, neural_restore=15, script_manager=5).items():
    P[f'plugins/lighttable/{lib}_position'] = str(pos)
P['plugins/lighttable/script_manager_visible'] = 'FALSE'
for lib in ('collect', 'copy_history', 'tagging', 'metadata_view'): P[f'plugins/lighttable/{lib}/expanded'] = 'TRUE'
for lib in ('navigation', 'histogram', 'history'): P[f'plugins/darkroom/{lib}/expanded'] = 'TRUE'

COMUNS = set()
rc, comum = (os.path.join(a.config, x) for x in ('darktablerc', 'darktablerc-common'))
def lerc(p): return dict(l.rstrip('\n').split('=', 1) for l in open(p, encoding='utf-8') if '=' in l) if os.path.exists(p) else {}
ca, cb = lerc(rc), lerc(comum)
for k, v in P.items(): (cb if k in cb else ca)[k] = v
for p, c in ((rc, ca), (comum, cb)):
    if c:
        with open(p, 'w', encoding='utf-8', newline='\n') as s: s.writelines(f'{k}={c[k]}\n' for k in sorted(c))
print('Preferencias:', len(P))

# ---------------------------------------------------------------- atalhos: padroes do darktable, menos as teclas do Lightroom
novos = [l.strip() for l in open(os.path.join(AQUI, 'atalhos.txt'), encoding='utf-8') if l.strip() and not l.startswith('#')]
teclas = {l.split('=', 1)[0] for l in novos}
LIVRES = {'F1','F2','F3','F4','b','l','p;ctrl'}                               # nao existem no Lightroom
base = os.path.join(a.config, 'shortcutsrc.defaults')
if not os.path.exists(base): base = os.path.join(a.config, 'shortcutsrc')
def norm(t): p = t.split(';'); return p[0]+';'+';'.join(sorted(p[1:]))
usa = {norm(t) for t in teclas} | {norm(t) for t in LIVRES}
OUTRAS = ('slideshow', 'map', 'live_view', 'map_settings', 'print_settings', 'tethering')
fica = [l.rstrip('\n') for l in open(base, encoding='utf-8') if '=' in l
        and (norm(l.split('=', 1)[0]) not in usa or l.split('=', 1)[1].split('/')[1:2] and l.split('=', 1)[1].split('/')[1] in OUTRAS)]
with open(os.path.join(a.config, 'shortcutsrc'), 'w', encoding='utf-8', newline='\n') as s: s.write('\n'.join(dict.fromkeys(fica+novos))+'\n')
print('Atalhos do Lightroom:', len(novos))
shutil.copyfile(os.path.join(AQUI, 'user.css'), os.path.join(a.config, 'user.css'))
shutil.copyfile(os.path.join(AQUI, 'abertura.jpg'), os.path.join(a.config, 'abertura.jpg'))
print('Pronto.')
