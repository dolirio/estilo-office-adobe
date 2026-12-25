# Instala (ou desfaz, com --restaurar) o estilo Photoshop no GIMP 3.x. O GIMP precisa estar fechado e ja ter sido aberto uma vez.
# Uso: python instalar.py --programa PASTA_DO_GIMP --perfil PASTA_DO_PERFIL --backup PASTA [--restaurar]
import argparse, os, re, runpy, shutil, sys, tempfile
P = argparse.ArgumentParser()
for x in ('--programa', '--perfil', '--backup'): P.add_argument(x, required=True)
P.add_argument('--restaurar', action='store_true'); P.add_argument('--so-programa', action='store_true', help='refaz so menus e nomes, sem mexer nas preferencias'); a = P.parse_args(); A = os.path.dirname(os.path.abspath(__file__)); BK = a.backup; perfil = a.perfil
dados = os.path.join(a.programa, 'share', 'gimp', '3.0'); loc = os.path.join(a.programa, 'share', 'locale')
PREFS = ['gimprc', 'sessionrc', 'toolrc', 'shortcutsrc', 'gimp.css']; MOS = ['gimp30.mo', 'gimp30-std-plug-ins.mo']
MENU = os.path.join(dados, 'menus', 'image-menu.ui'); MARCA = 'python-fu-color-lookup'; nosso = MARCA in open(MENU, encoding='utf-8').read()
bprog, bperf = os.path.join(BK, 'programa'), os.path.join(BK, 'perfil')
if a.restaurar:
    if not os.path.isdir(bperf): sys.exit('Sem copia de seguranca do GIMP; nada a desfazer.')
    if nosso: shutil.copytree(bprog, dados, dirs_exist_ok=True)
    for m in MOS:
        f = os.path.join(loc, 'en_US', 'LC_MESSAGES', m)
        if os.path.exists(f): os.remove(f)
    for f in PREFS+['pluginrc']:
        s, d = os.path.join(bperf, f), os.path.join(perfil, f)
        if os.path.exists(s): shutil.copyfile(s, d)
        elif os.path.exists(d): os.remove(d)
    for d in (('icons', 'Photoshop'), ('plug-ins', 'color-lookup')): shutil.rmtree(os.path.join(perfil, *d), ignore_errors=True)
    f = os.path.join(perfil, 'splashes', 'abertura.png')
    if os.path.exists(f): os.remove(f)
    print('GIMP restaurado.'); sys.exit()
if not os.path.exists(os.path.join(perfil, 'pluginrc')): sys.exit('Abra o GIMP uma vez, feche e rode de novo.')
if nosso and not os.path.isdir(bprog): sys.exit('Os menus do GIMP ja estao alterados e nao achei a copia original. Reinstale o GIMP e rode de novo.')
# ---- copia de seguranca: perfil so na primeira vez; menus de novo quando o GIMP foi atualizado
if not os.path.isdir(bperf):
    os.makedirs(bperf)
    for f in PREFS+['pluginrc']:
        if os.path.exists(os.path.join(perfil, f)): shutil.copyfile(os.path.join(perfil, f), os.path.join(bperf, f))
if not nosso:
    shutil.rmtree(bprog, ignore_errors=True); os.makedirs(os.path.join(bprog, 'menus'))
    shutil.copyfile(MENU, os.path.join(bprog, 'menus', 'image-menu.ui')); shutil.copytree(os.path.join(dados, 'scripts'), os.path.join(bprog, 'scripts')); print('Copia de seguranca:', BK)
# ---- menus, nomes e scripts, montados a parte e copiados no fim
T = tempfile.mkdtemp(); d, l, p = (os.path.join(T, x) for x in 'dlp'); shutil.copytree(bprog, d); os.makedirs(p); shutil.copyfile(os.path.join(bperf, 'pluginrc'), os.path.join(p, 'pluginrc'))
os.environ['GIMP_PREFIXO'] = a.programa      # roda no mesmo processo: o Python do LibreOffice nao consegue abrir outro
sys.argv = ['menus_adobe.py', os.path.join(bprog, 'menus', 'image-menu.ui'), d, l, p]; runpy.run_path(os.path.join(A, 'menus_adobe.py'), run_name='__main__')
if a.so_programa:      # parte da lista de plug-ins atual, e nao da copia antiga
    d2, l2, p2 = (os.path.join(T, x) for x in ('d2', 'l2', 'p2')); shutil.copytree(bprog, d2); os.makedirs(p2); shutil.copyfile(os.path.join(perfil, 'pluginrc'), os.path.join(p2, 'pluginrc'))
    sys.argv = ['menus_adobe.py', os.path.join(bprog, 'menus', 'image-menu.ui'), d2, l2, p2]; runpy.run_path(os.path.join(A, 'menus_adobe.py'), run_name='__main__'); p = p2
shutil.copytree(d, dados, dirs_exist_ok=True); shutil.copytree(l, loc, dirs_exist_ok=True); shutil.copyfile(os.path.join(p, 'pluginrc'), os.path.join(perfil, 'pluginrc'))
if a.so_programa: shutil.rmtree(T, ignore_errors=True); print('Pronto. Menus e nomes do GIMP refeitos.'); sys.exit()
# ---- icones, preferencias, abertura e filtro Color Lookup, no perfil
ic = os.path.join(perfil, 'icons', 'Photoshop'); shutil.rmtree(ic, ignore_errors=True); shutil.copytree(os.path.join(dados, 'icons', 'Default'), ic); shutil.copytree(os.path.join(A, 'icones'), ic, dirs_exist_ok=True)
x = os.path.join(ic, 'index.theme'); t = open(x, encoding='utf-8').read().replace('Name=Default', 'Name=Photoshop', 1); open(x, 'w', encoding='utf-8').write(t)
for f in PREFS: shutil.copyfile(os.path.join(A, f), os.path.join(perfil, f))
os.makedirs(os.path.join(perfil, 'splashes'), exist_ok=True); shutil.copyfile(os.path.join(A, 'abertura.png'), os.path.join(perfil, 'splashes', 'abertura.png'))
cl = os.path.join(perfil, 'plug-ins', 'color-lookup'); shutil.copytree(os.path.join(A, 'color-lookup'), cl, dirs_exist_ok=True); os.chmod(os.path.join(cl, 'color-lookup.py'), 0o755)
# mantem do gimprc anterior o que nao e aparencia (ex.: programa de RAW)
ant = os.path.join(bperf, 'gimprc')
if os.path.exists(ant):
    e = re.findall(r'^\((?:import-raw-plug-in|tile-cache-size|temp-path|swap-path|monitor-\S+|color-management)\b(?:[^\n]*|(?:\n .*)*)$', open(ant, encoding='utf-8').read(), re.M); e = [x for x in e if x.count('(') == x.count(')')]
    if e: open(os.path.join(perfil, 'gimprc'), 'a', encoding='utf-8').write('\n'.join(e)+'\n')
shutil.rmtree(T, ignore_errors=True); print('Pronto. GIMP no estilo Photoshop:', perfil)
