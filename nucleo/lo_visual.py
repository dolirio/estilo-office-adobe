# Visual do Microsoft 365 (tema claro) no LibreOffice, abertura mais rapida e tela de abertura. O LibreOffice precisa estar fechado.
# Uso: python lo_visual.py --perfil PASTA_user [--programa PASTA_program --originais PASTA --saida PASTA]
#   Os arquivos de PASTA_program nao sao trocados aqui: ficam prontos em --saida para o instalador copiar.
import argparse, os, re, shutil, sys
P = argparse.ArgumentParser(); P.add_argument('--perfil', required=True); P.add_argument('--programa'); P.add_argument('--originais'); P.add_argument('--saida'); P.add_argument('--so-programa', action='store_true', help='nao mexe no perfil'); a = P.parse_args()
A = os.path.dirname(os.path.abspath(__file__)); U = a.perfil
X = os.path.join(U, 'registrymodifications.xcu')
if not os.path.exists(X): sys.exit('Abra o LibreOffice uma vez, feche e rode de novo.')
t = open(X, encoding='utf-8').read(); n = 0
def por(path, prop, valor):
    global t, n
    v = f'<item oor:path="{path}"><prop oor:name="{prop}" oor:op="fuse"><value>{valor}</value></prop></item>'
    r = re.compile(r'<item oor:path="'+re.escape(path)+r'"><prop oor:name="'+re.escape(prop)+r'" oor:op="fuse">.*?</item>\n?', re.S); t = r.sub('', t); t = t.replace('</oor:items>', v+'\n</oor:items>'); n += 1
C = "/org.openoffice.Office.UI/ColorScheme/ColorSchemes/org.openoffice.Office.UI:ColorScheme['COLOR_SCHEME_LIBREOFFICE_LIGHT']/"
PAL = dict(WindowColor='F3F3F3', WindowTextColor='242424', BaseColor='FFFFFF', ButtonColor='FFFFFF', ButtonTextColor='242424', AccentColor='185ABD', DisabledColor='F3F3F3', DisabledTextColor='A6A6A6',
  ShadowColor='D1D1D1', SeparatorColor='E1E1E1', FaceColor='F3F3F3', ActiveColor='FFFFFF', ActiveTextColor='242424', ActiveBorderColor='D1D1D1', FieldColor='FFFFFF', MenuBarColor='F3F3F3', MenuBarTextColor='242424',
  MenuBarHighlightColor='E0E0E0', MenuBarHighlightTextColor='242424', MenuColor='FFFFFF', MenuTextColor='242424', MenuHighlightColor='EBEBEB', MenuHighlightTextColor='242424', MenuBorderColor='D1D1D1',
  InactiveColor='F3F3F3', InactiveTextColor='616161', InactiveBorderColor='F3F3F3', AppBackground='F3F3F3', DocBoundaries='E1E1E1', Shadow='C8C8C8')
for k, h in PAL.items(): por(C+k, 'Color', int(h, 16))
por('/org.openoffice.Office.Common/Appearance', 'LibreOfficeTheme', 0)          # 0 = desenho nativo do Windows 11 (cantos arredondados)
por('/org.openoffice.Office.Common/Misc', 'NotebookbarColorTransparency', 255)      # sem a faixa colorida atras das abas
por('/org.openoffice.Office.Common/Save/Document', 'LoadPrinter', 'false')      # nao espera a impressora de rede ao abrir
for app, url in (('Writer', 'findbar'), ('Writer', 'addon_org.languagetool.openoffice.Main.toolbar'), ('Calc', 'findbar'), ('Calc', 'addon_org.languagetool.openoffice.Main.toolbar'), ('Impress', 'findbar'), ('Impress', 'addon_org.languagetool.openoffice.Main.toolbar')):   # o LanguageTool continua no menu Ferramentas
    por(f"/org.openoffice.Office.UI.{app}WindowState/UIElements/States/org.openoffice.Office.UI.WindowState:WindowStateType['private:resource/toolbar/{url}']", 'Visible', 'false')
if not a.so_programa: open(X, 'w', encoding='utf-8', newline='\n').write(t); print(n, 'ajustes no perfil:', U)
if a.programa and a.saida and a.originais:
    ini = next((f for f in ('soffice.ini', 'sofficerc') if os.path.exists(os.path.join(a.programa, f))), None); os.makedirs(a.saida, exist_ok=True); os.makedirs(a.originais, exist_ok=True)
    if ini:
        s = open(os.path.join(a.programa, ini), encoding='utf-8').read()
        if 'ProgressPosition=0,436' not in s:       # programa original (ou recem-atualizado): guarda a copia
            for f in ('intro.png', 'intro-highres.png', ini):
                if os.path.exists(os.path.join(a.programa, f)): shutil.copyfile(os.path.join(a.programa, f), os.path.join(a.originais, f))
        for k, x in dict(ProgressBarColor='24,90,189', ProgressFrameColor='255,255,255', ProgressPosition='0,436', ProgressSize='759,3', ProgressPositionHigh='0,654', ProgressSizeHigh='1139,5').items():
            s = re.sub('(?m)^'+k+'=.*$', k+'='+x, s) if re.search('(?m)^'+k+'=', s) else s.rstrip('\n')+'\n'+k+'='+x+'\n'
        open(os.path.join(a.saida, ini), 'w', encoding='utf-8', newline='\n').write(s)
        for f in ('intro.png', 'intro-highres.png'): shutil.copyfile(os.path.join(A, 'abertura', f), os.path.join(a.saida, f))
        print('tela de abertura pronta em', a.saida)
