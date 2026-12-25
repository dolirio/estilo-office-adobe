# -*- coding: utf-8 -*-
"""
Configura o LibreOffice para ficar o mais parecido possivel com o Microsoft 365
(Word, Excel, PowerPoint): interface em abas, formatos do Office, modelos padrao
com Calibri / margens do Office, atalhos de teclado do Office.

Precisa rodar com um Python que tenha o modulo "uno":
  Windows : "C:\\Program Files\\LibreOffice\\program\\python.exe"
  Linux   : python3 (pacote python3-uno / libreoffice-pyuno) ou /opt/libreoffice*/program/python

Uso:
  python lo_config.py --soffice CAMINHO_DO_SOFFICE [--idioma pt-BR] [--sem-menu-classico]
                      [--perfil-teste PASTA] [--sem-formatos-office]

O LibreOffice precisa estar FECHADO. O script abre uma copia invisivel, aplica tudo e fecha.
"""
import argparse, glob, os, platform, shutil, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--soffice", required=True, help="caminho do executavel soffice")
ap.add_argument("--idioma", default="pt-BR", help="idioma de ortografia/atalhos (pt-BR ou en-US)")
ap.add_argument("--sem-menu-classico", action="store_true", help="esconde a barra de menus classica no modo abas")
ap.add_argument("--sem-formatos-office", action="store_true", help="nao salva por padrao em .docx/.xlsx/.pptx")
ap.add_argument("--perfil-teste", help="usa um perfil separado (para testes), em vez do perfil do usuario")
args = ap.parse_args()

import uno
from com.sun.star.beans import PropertyValue
from com.sun.star.lang import Locale
from com.sun.star.awt import KeyEvent, Point, Size
from com.sun.star.style import LineSpacing
from com.sun.star.table import BorderLine2

contagem = {"ok": 0, "falha": 0}
def ok(m):
    contagem["ok"] += 1; print("OK    " + m, flush=True)
def fail(m, e):
    contagem["falha"] += 1; print("AVISO " + m + " -> " + str(e).splitlines()[0][:200], flush=True)
def pv(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p

# ------------------------------------------------------------------ fontes
def fonte_instalada(nome):
    nome_l = nome.lower()
    if platform.system() == "Windows":
        pastas = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
                  os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
        arq = {"calibri": "calibri*.ttf", "calibri light": "calibril*.ttf", "cambria": "cambria*.tt*",
               "cambria math": "cambria*.tt*", "carlito": "carlito*.ttf"}.get(nome_l, nome_l.replace(" ", "") + "*.tt*")
        return any(glob.glob(os.path.join(p, arq)) for p in pastas if p)
    if shutil.which("fc-list"):
        try:
            out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, timeout=30).stdout.lower()
            return any(nome_l == f.strip() for linha in out.splitlines() for f in linha.split(","))
        except Exception:
            return False
    return False

# O LibreOffice ja troca Calibri->Carlito e Cambria->Caladea sozinho quando a fonte da
# Microsoft nao existe (as metricas sao identicas), entao os modelos sempre usam os nomes
# do Office: assim os arquivos .docx/.xlsx abrem iguais no Office de verdade.
TEXTO, TITULO = "Calibri", "Calibri Light"
if not fonte_instalada("Calibri") and not fonte_instalada("Carlito"):
    print("AVISO nem Calibri nem Carlito estao instalados: o texto vai sair em outra fonte. "
          "No Linux instale o pacote fonts-crosextra-carlito (ou google-carlito-fonts).", flush=True)

# ------------------------------------------------------------------ abre o LibreOffice invisivel
PIPE = "kit365_%d" % os.getpid()
cmd = [args.soffice, "--headless", "--invisible", "--norestore", "--nologo", "--nodefault", "--nolockcheck",
       "--accept=pipe,name=%s;urp;StarOffice.ComponentContext" % PIPE]
if args.perfil_teste:
    os.makedirs(args.perfil_teste, exist_ok=True)
    cmd.append("-env:UserInstallation=" + uno.systemPathToFileUrl(os.path.abspath(args.perfil_teste)))
proc = subprocess.Popen(cmd)
local = uno.getComponentContext()
resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
ctx = None
for _ in range(120):
    try:
        ctx = resolver.resolve("uno:pipe,name=%s;urp;StarOffice.ComponentContext" % PIPE); break
    except Exception:
        time.sleep(1)
if ctx is None:
    print("ERRO nao consegui conectar ao LibreOffice. Ele estava fechado?"); sys.exit(2)
smgr = ctx.ServiceManager
desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
cp = smgr.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", ctx)
ps_sub = smgr.createInstanceWithContext("com.sun.star.util.PathSubstitution", ctx)
USER = uno.fileUrlToSystemPath(ps_sub.substituteVariables("$(user)", True))
TPL_DIR = os.path.join(USER, "template"); os.makedirs(TPL_DIR, exist_ok=True)
print("Perfil do LibreOffice: " + USER, flush=True)

def upd(path):
    return cp.createInstanceWithArguments("com.sun.star.configuration.ConfigurationUpdateAccess", (pv("nodepath", path),))

def cfg_set(path, prop, value, quiet=False):
    try:
        a = upd(path); a.setPropertyValue(prop, value); a.commitChanges()
        if not quiet: ok(f"{path.split('/')[-1]} :: {prop} = {value}")
        return True
    except Exception as e:
        if not quiet: fail(f"{path} :: {prop}", e)
        return False

FAC = "/org.openoffice.Setup/Office/Factories/org.openoffice.Setup:Factory['%s']"
PT = 35.28                       # 1 ponto em 1/100 mm
lang = args.idioma.replace("_", "-")
lp = lang.split("-")
LOC = Locale(lp[0], lp[1] if len(lp) > 1 else "", "")
PTBR = lang.lower().startswith("pt")

def setp(st, label, **props):
    bad = 0
    for k, v in props.items():
        try:
            st.setPropertyValue(k, v)
        except Exception as e:
            bad += 1; fail(f"{label}.{k}", e)
    if not bad: ok(label)

def ls(h):
    l = LineSpacing(); l.Mode = 0; l.Height = h; return l

def save_tpl(doc, filename, filt, factory):
    path = os.path.join(TPL_DIR, filename)
    url = uno.systemPathToFileUrl(path)
    doc.storeToURL(url, (pv("FilterName", filt), pv("Overwrite", True)))
    doc.close(True)
    ok("modelo salvo: " + filename)
    cfg_set(FAC % factory, "ooSetupFactoryTemplateFile", url)

# =================================================================== 1. INTERFACE
print("\n== Interface ==", flush=True)
TM = "/org.openoffice.Office.UI.ToolbarMode"
for app in ("Writer", "Calc", "Impress", "Draw"):
    cfg_set(TM, "Active" + app, "notebookbar.ui")
    cfg_set(TM + "/Applications/org.openoffice.Office.UI.ToolbarMode:Application['%s']" % app, "Active", "notebookbar.ui")
    cfg_set(TM + "/Applications/org.openoffice.Office.UI.ToolbarMode:Application['%s']/Modes/"
                 "org.openoffice.Office.UI.ToolbarMode:ModeEntry['Tabbed']" % app,
            "HasMenubar", (not args.sem_menu_classico) and app == "Writer", quiet=True)
cfg_set("/org.openoffice.Office.Common/Misc", "SymbolStyle", "colibre")        # icones no estilo Office
cfg_set("/org.openoffice.Office.Common/Misc", "ShowTipOfTheDay", False)
cfg_set("/org.openoffice.Office.Common/Misc", "FirstRun", False, quiet=True)

# formatos do Office por padrao
if not args.sem_formatos_office:
    cfg_set(FAC % "com.sun.star.text.TextDocument", "ooSetupFactoryDefaultFilter", "MS Word 2007 XML")
    cfg_set(FAC % "com.sun.star.sheet.SpreadsheetDocument", "ooSetupFactoryDefaultFilter", "Calc MS Excel 2007 XML")
    cfg_set(FAC % "com.sun.star.presentation.PresentationDocument", "ooSetupFactoryDefaultFilter", "Impress MS PowerPoint 2007 XML")
    cfg_set("/org.openoffice.Office.Common/Save/Document", "WarnAlienFormat", False)

# seguranca: copia de backup + autorrecuperacao a cada 3 minutos (Office usa 10, mas menos e melhor)
cfg_set("/org.openoffice.Office.Common/Save/Document", "CreateBackup", True)
cfg_set("/org.openoffice.Office.Recovery/AutoSave", "Enabled", True)
cfg_set("/org.openoffice.Office.Recovery/AutoSave", "TimeIntervall", 3)
# idioma / ortografia automatica
cfg_set("/org.openoffice.Office.Linguistic/General", "DefaultLocale", lang)
cfg_set("/org.openoffice.Office.Linguistic/SpellChecking", "IsSpellAuto", True)

# Writer: reguas, sem autocompletar palavras, sem marcas de limite do texto
cfg_set("/org.openoffice.Office.Writer/Layout/Window", "HorizontalRuler", True)
cfg_set("/org.openoffice.Office.Writer/Layout/Window", "VerticalRuler", True)
cfg_set("/org.openoffice.Office.Writer/AutoFunction/Completion", "Enable", False)
cfg_set("/org.openoffice.Office.Writer/Content/Display", "TextBoundaries", False)
cfg_set("/org.openoffice.Office.Writer/Content/Display", "SectionBoundaries", False, quiet=True)
try:
    schemes = cp.createInstanceWithArguments("com.sun.star.configuration.ConfigurationAccess",
                                             (pv("nodepath", "/org.openoffice.Office.UI/ColorScheme/ColorSchemes"),))
    for name in schemes.getElementNames():
        cfg_set(f"/org.openoffice.Office.UI/ColorScheme/ColorSchemes/{name}/WriterFieldShadings", "IsVisible", False, quiet=True)
    ok("sem sombreamento cinza nos campos")
except Exception as e:
    fail("sombreamento de campos", e)

# Calc: comportamento do Excel
cfg_set("/org.openoffice.Office.Calc/Calculate/Other", "CaseSensitive", False)
cfg_set("/org.openoffice.Office.Calc/Calculate/Other", "Wildcards", True)
cfg_set("/org.openoffice.Office.Calc/Calculate/Other", "RegularExpressions", False)
cfg_set("/org.openoffice.Office.Calc/Input", "ExpandFormatting", True)
cfg_set("/org.openoffice.Office.Calc/Defaults/Sheet", "SheetCount", 1)
cfg_set("/org.openoffice.Office.Calc/Layout/Line", "PageBreak", False, quiet=True)
# Impress: abre direto no slide (sem seletor de modelos)
cfg_set("/org.openoffice.Office.Impress/Misc/NewDoc", "AutoPilot", False)
cfg_set("/org.openoffice.Office.Impress/Layout/Display", "Ruler", False)

# =================================================================== 2. WRITER = "Normal.dotx"
print("\n== Modelo do Writer (Normal do Word) ==", flush=True)
try:
    doc = desktop.loadComponentFromURL("private:factory/swriter", "_blank", 0, (pv("Hidden", True),))
    fam = doc.StyleFamilies
    ps = fam.getByName("ParagraphStyles")

    def style(names):
        for n in names:
            if ps.hasByName(n):
                return ps.getByName(n), n
        raise Exception("estilo nao encontrado: " + "/".join(names))

    st, n = style(["Standard"])
    setp(st, "Normal: Calibri 11, 8 pt depois, 1,08", CharFontName=TEXTO, CharFontNameAsian=TEXTO, CharHeight=11.0,
         CharHeightAsian=11.0, CharLocale=LOC, ParaTopMargin=0, ParaBottomMargin=int(8 * PT), ParaLineSpacing=ls(108))
    for names in (["Body Text", "Text body"],):
        try:
            st, n = style(names)
            setp(st, "Corpo de texto", ParaTopMargin=0, ParaBottomMargin=int(8 * PT), ParaLineSpacing=ls(108))
        except Exception as e:
            fail("Corpo de texto", e)
    try:
        st, n = style(["List"]); setp(st, "Lista", CharFontName=TEXTO)
    except Exception as e:
        fail("Lista", e)

    blue, dark = 0x2F5496, 0x1F3763
    st, n = style(["Heading"])
    setp(st, "Titulos (base)", CharFontName=TITULO, CharFontNameAsian=TITULO, CharWeight=100.0, CharColor=blue,
         ParaLineSpacing=ls(100), ParaKeepTogether=True)
    for names, size, top, color in ((["Heading 1"], 16.0, 12, blue), (["Heading 2"], 13.0, 2, blue),
                                    (["Heading 3"], 12.0, 2, dark), (["Heading 4"], 11.0, 2, blue),
                                    (["Heading 5"], 11.0, 2, blue), (["Heading 6"], 11.0, 2, dark)):
        try:
            st, n = style(names)
            setp(st, n, CharFontName=TITULO, CharHeight=size, CharWeight=100.0, CharColor=color,
                 CharPosture=uno.Enum("com.sun.star.awt.FontSlant", "ITALIC" if n == "Heading 4" else "NONE"),
                 ParaTopMargin=int(top * PT), ParaBottomMargin=0)
        except Exception as e:
            fail(str(names), e)
    try:
        st, n = style(["Title"])
        setp(st, "Titulo", CharFontName=TITULO, CharHeight=28.0, CharWeight=100.0, CharColor=0x000000,
             CharKerning=int(-0.5 * PT), ParaAdjust=0, ParaTopMargin=0, ParaBottomMargin=0, ParaLineSpacing=ls(100))
    except Exception as e:
        fail("Titulo", e)
    try:
        st, n = style(["Subtitle"])
        setp(st, "Subtitulo", CharFontName=TEXTO, CharHeight=11.0, CharColor=0x5A5A5A, CharKerning=int(0.75 * PT),
             ParaAdjust=0, ParaTopMargin=0, ParaBottomMargin=int(8 * PT))
    except Exception as e:
        fail("Subtitulo", e)
    try:
        st, n = style(["Quotations", "Quote"])
        setp(st, "Citacao", CharColor=0x404040, CharPosture=uno.Enum("com.sun.star.awt.FontSlant", "ITALIC"),
             ParaAdjust=3, ParaTopMargin=int(10 * PT), ParaBottomMargin=int(8 * PT))
    except Exception as e:
        fail("Citacao", e)

    pg = fam.getByName("PageStyles").getByName("Standard")
    if PTBR:   # Word pt-BR: A4, margens 2,5 / 3 cm
        setp(pg, "pagina A4, margens 2,5/3 cm", Width=21000, Height=29700, TopMargin=2500, BottomMargin=2500,
             LeftMargin=3000, RightMargin=3000)
    else:      # Word en-US: Carta, margens de 1 polegada
        setp(pg, "pagina Carta, margens 2,54 cm", Width=21590, Height=27940, TopMargin=2540, BottomMargin=2540,
             LeftMargin=2540, RightMargin=2540)
    try:
        d = doc.createInstance("com.sun.star.text.Defaults")
        d.setPropertyValue("TabStopDistance", 1250); ok("tabulacao padrao 1,25 cm")
    except Exception as e:
        fail("tabulacao", e)
    save_tpl(doc, "Normal (estilo Word).ott", "writer8_template", "com.sun.star.text.TextDocument")
except Exception as e:
    fail("modelo Writer", e)

# =================================================================== 3. CALC = "Pasta1.xltx"
print("\n== Modelo do Calc (Excel) ==", flush=True)
try:
    doc = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, (pv("Hidden", True),))
    cs = doc.StyleFamilies.getByName("CellStyles")
    setp(cs.getByName("Default"), "Celula padrao Calibri 11", CharFontName=TEXTO, CharFontNameAsian=TEXTO,
         CharHeight=11.0, CharHeightAsian=11.0, CharLocale=LOC)
    def border(color, w):
        b = BorderLine2(); b.Color = color; b.LineWidth = w; b.OuterLineWidth = w; b.LineStyle = 0; return b
    slate = 0x44546A
    def cell(name, label, **kw):
        if cs.hasByName(name): setp(cs.getByName(name), label, **kw)
    cell("Heading", "Estilo Titulo", CharFontName=TITULO, CharHeight=18.0, CharWeight=100.0, CharColor=slate)
    cell("Heading 1", "Estilo Titulo 1", CharFontName=TEXTO, CharHeight=15.0, CharWeight=150.0, CharColor=slate,
         BottomBorder=border(0x4472C4, 53))
    cell("Heading 2", "Estilo Titulo 2", CharFontName=TEXTO, CharHeight=13.0, CharWeight=150.0, CharColor=slate,
         BottomBorder=border(0xA2B8E1, 53))
    for name, bg, fg in (("Good", 0xC6EFCE, 0x006100), ("Neutral", 0xFFEB9C, 0x9C5700), ("Bad", 0xFFC7CE, 0x9C0006)):
        cell(name, "Estilo " + name, CellBackColor=bg, IsCellBackgroundTransparent=False, CharColor=fg, CharWeight=100.0)
    cell("Note", "Estilo Nota", CellBackColor=0xFFFFCC, IsCellBackgroundTransparent=False)
    cell("Result", "Estilo Total", CharWeight=150.0, CharUnderline=0, TopBorder=border(0x4472C4, 18),
         BottomBorder=border(0x4472C4, 53))
    doc.Sheets.getByIndex(0).getColumns().setPropertyValue("Width", 1693); ok("largura de coluna do Excel (8,43)")
    pg = doc.StyleFamilies.getByName("PageStyles").getByName("Default")
    setp(pg, "pagina com margens Normal do Excel", TopMargin=1900, BottomMargin=1900, LeftMargin=1800,
         RightMargin=1800, HeaderIsOn=False, FooterIsOn=False)
    save_tpl(doc, "Pasta (estilo Excel).ots", "calc8_template", "com.sun.star.sheet.SpreadsheetDocument")
except Exception as e:
    fail("modelo Calc", e)

# =================================================================== 4. IMPRESS = tema Office 16:9
print("\n== Modelo do Impress (PowerPoint) ==", flush=True)
try:
    doc = desktop.loadComponentFromURL("private:factory/simpress", "_blank", 0, (pv("Hidden", True),))
    for i in range(doc.MasterPages.Count):
        m = doc.MasterPages.getByIndex(i); m.Width = 33867; m.Height = 19050
    p = doc.DrawPages.getByIndex(0); p.Width = 33867; p.Height = 19050
    ok("slide 16:9 do PowerPoint (33,867 x 19,05 cm)")
    fams = doc.StyleFamilies
    ms = fams.getByName(doc.MasterPages.getByIndex(0).Name)
    setp(ms.getByName("title"), "titulo Calibri Light 44", CharFontName=TITULO, CharFontNameAsian=TITULO,
         CharHeight=44.0, CharWeight=100.0, CharColor=0x000000)
    setp(ms.getByName("subtitle"), "subtitulo Calibri 24", CharFontName=TEXTO, CharHeight=24.0, CharColor=0x595959)
    for lvl in range(1, 10):
        try:
            st = ms.getByName(f"outline{lvl}")
            for k, v in (("CharFontName", TEXTO), ("CharFontNameAsian", TEXTO),
                         ("CharHeight", {1: 28.0, 2: 24.0}.get(lvl, 20.0)), ("CharColor", 0x000000)):
                st.setPropertyValue(k, v)
        except Exception as e:
            fail(f"topico nivel {lvl}", e)
    ok("topicos Calibri 28/24/20")
    setp(fams.getByName("graphics").getByName("standard"), "caixas de texto Calibri 18", CharFontName=TEXTO,
         CharFontNameAsian=TEXTO, CharHeight=18.0, CharLocale=LOC)
    # posicao das caixas do mestre igual ao tema Office do PowerPoint
    for i in range(doc.MasterPages.Count):
        m = doc.MasterPages.getByIndex(i)
        for j in range(m.Count):
            s = m.getByIndex(j); t = s.ShapeType
            for suf, pos, siz in (("TitleTextShape", (2328, 1014), (29210, 3683)),
                                  ("OutlinerShape", (2328, 5069), (29210, 12088)),
                                  ("DateTimeShape", (2328, 17657), (7620, 1014)),
                                  ("FooterShape", (11218, 17657), (11430, 1014)),
                                  ("SlideNumberShape", (23918, 17657), (7620, 1014))):
                if t.endswith(suf):
                    s.Position = Point(*pos); s.Size = Size(*siz)
    ok("caixas do slide mestre reposicionadas")
    pg = doc.DrawPages.getByIndex(0)
    while pg.Count:
        pg.remove(pg.getByIndex(0))
    pg.Layout = 1
    pg.Layout = 0   # slide de titulo, como o PowerPoint
    for j in range(pg.Count):
        s = pg.getByIndex(j)
        if s.ShapeType.endswith("TitleTextShape"):
            s.Position = Point(4233, 3118); s.Size = Size(25400, 6631)
        elif s.ShapeType.endswith("SubtitleShape"):
            s.Position = Point(4233, 10003); s.Size = Size(25400, 4599)
    ok("primeiro slide = Slide de Titulo")
    save_tpl(doc, "Apresentacao (estilo PowerPoint).otp", "impress8_template", "com.sun.star.presentation.PresentationDocument")
except Exception as e:
    fail("modelo Impress", e)

# =================================================================== 5. DRAW
print("\n== Modelo do Draw ==", flush=True)
try:
    doc = desktop.loadComponentFromURL("private:factory/sdraw", "_blank", 0, (pv("Hidden", True),))
    setp(doc.StyleFamilies.getByName("graphics").getByName("standard"), "Draw Calibri 18", CharFontName=TEXTO,
         CharFontNameAsian=TEXTO, CharHeight=18.0, CharLocale=LOC)
    save_tpl(doc, "Desenho (estilo Office).otg", "draw8_template", "com.sun.star.drawing.DrawingDocument")
except Exception as e:
    fail("modelo Draw", e)

# =================================================================== 6. MATH = Cambria Math
print("\n== Math ==", flush=True)
if fonte_instalada("Cambria Math") or fonte_instalada("Cambria"):
    try:
        base = "/org.openoffice.Office.Math"
        fl = upd(base + "/FontFormatList")
        node = "OfficeCambriaMath"
        if not fl.hasByName(node):
            fl.insertByName(node, fl.createInstance())
        n = fl.getByName(node)
        info = n.getPropertySetInfo()
        for k, v in {"Name": "Cambria Math", "CharSet": 1, "Family": 3, "Pitch": 2, "Weight": 0, "Italic": 0}.items():
            if info.hasPropertyByName(k):
                if info.getPropertyByName(k).Type.typeName == "short":
                    uno.invoke(n, "setPropertyValue", (k, uno.Any("short", v)))
                else:
                    n.setPropertyValue(k, v)
        fl.commitChanges()
        sf = upd(base + "/StandardFormat")
        for k in ("VariableFont", "FunctionFont", "NumberFont", "TextFont", "SerifFont"):
            sf.setPropertyValue(k, node)
        sf.commitChanges()
        ok("fonte das formulas = Cambria Math")
    except Exception as e:
        fail("Math", e)
else:
    print("pulado: fonte Cambria Math nao instalada (o Math segue com a fonte padrao)", flush=True)

# =================================================================== 7. ATALHOS DO OFFICE
print("\n== Atalhos de teclado do Office ==", flush=True)
K = lambda n: uno.getConstantByName("com.sun.star.awt.Key." + n)
C = uno.getConstantByName("com.sun.star.awt.KeyModifier.MOD1")
S = uno.getConstantByName("com.sun.star.awt.KeyModifier.SHIFT")
A = uno.getConstantByName("com.sun.star.awt.KeyModifier.MOD2")
if PTBR:   # Office em portugues: Ctrl+N negrito, Ctrl+B salvar, Ctrl+E centralizar...
    letras = [("N", C, ".uno:Bold"), ("I", C, ".uno:Italic"), ("S", C, ".uno:Underline"), ("B", C, ".uno:Save"),
              ("O", C, ".uno:AddDirect"), ("A", C, ".uno:Open"), ("T", C, ".uno:SelectAll"), ("P", C, ".uno:Print"),
              ("L", C, ".uno:SearchDialog"), ("U", C, ".uno:SearchDialog"), ("K", C, ".uno:HyperlinkDialog")]
    alinhar = [("E", C, ".uno:CenterPara"), ("Q", C, ".uno:LeftPara"), ("G", C, ".uno:RightPara"), ("J", C, ".uno:JustifyPara")]
else:      # Office em ingles: Ctrl+B bold, Ctrl+S save, Ctrl+E center...
    letras = [("B", C, ".uno:Bold"), ("I", C, ".uno:Italic"), ("U", C, ".uno:Underline"), ("S", C, ".uno:Save"),
              ("N", C, ".uno:AddDirect"), ("O", C, ".uno:Open"), ("A", C, ".uno:SelectAll"), ("P", C, ".uno:Print"),
              ("F", C, ".uno:SearchDialog"), ("H", C, ".uno:SearchDialog"), ("K", C, ".uno:HyperlinkDialog")]
    alinhar = [("E", C, ".uno:CenterPara"), ("L", C, ".uno:LeftPara"), ("R", C, ".uno:RightPara"), ("J", C, ".uno:JustifyPara")]
common = letras + [("F12", 0, ".uno:SaveAs"), ("F12", C, ".uno:Open"), ("W", C, ".uno:CloseDoc"),
                   ("Z", C, ".uno:Undo"), ("Y", C, ".uno:Redo")]
text_fmt = alinhar + [("BRACKETRIGHT", C, ".uno:Grow"), ("BRACKETLEFT", C, ".uno:Shrink"),
                      ("GREATER", C | S, ".uno:Grow"), ("LESS", C | S, ".uno:Shrink"),
                      ("POINT", C | S, ".uno:Grow"), ("COMMA", C | S, ".uno:Shrink"),
                      ("SPACE", C, ".uno:ResetAttributes"), ("F7", 0, ".uno:SpellingAndGrammarDialog")]
writer = common + text_fmt + [
    ("NUM1", C, ".uno:SpacePara1"), ("NUM2", C, ".uno:SpacePara2"), ("NUM5", C, ".uno:SpacePara15"),
    ("M", C, ".uno:IncrementIndent"), ("M", C | S, ".uno:DecrementIndent"),
    ("EQUAL", C, ".uno:SubScript"), ("EQUAL", C | S, ".uno:SuperScript"),
    ("C", C | S, ".uno:FormatPaintbrush"), ("L", C | S, ".uno:DefaultBullet"), ("D", C, ".uno:FontDialog"),
    ("F3", S, ".uno:ChangeCaseRotateCase"), ("RETURN", C, ".uno:InsertPagebreak"),
    ("D", A | S, ".uno:InsertDateField"), ("T", A | S, ".uno:InsertTimeField")]
calc = common + [
    ("NUM1", C, ".uno:FormatCellDialog"), ("NUM5", C, ".uno:Strikeout"),
    ("SEMICOLON", C, ".uno:InsertCurrentDate"), ("SEMICOLON", C | S, ".uno:InsertCurrentTime"),
    ("D", C, ".uno:FillDown"), ("R", C, ".uno:FillRight"), ("L", C | S, ".uno:DataFilterAutoFilter"),
    ("EQUAL", A, ".uno:AutoSum"), ("F4", 0, ".uno:ToggleRelative"), ("NUM9", C, ".uno:HideRow"),
    ("NUM0", C, ".uno:HideColumn"), ("F11", 0, ".uno:InsertObjectChart"), ("F7", 0, ".uno:SpellDialog")]
impress = common + text_fmt + [("M", C, ".uno:InsertPage"), ("F5", 0, ".uno:Presentation"),
                               ("F5", S, ".uno:PresentationCurrentSlide")]
draw = common + text_fmt
sup = smgr.createInstanceWithContext("com.sun.star.ui.ModuleUIConfigurationManagerSupplier", ctx)
for nome, module, keys in (("Writer", "com.sun.star.text.TextDocument", writer),
                           ("Calc", "com.sun.star.sheet.SpreadsheetDocument", calc),
                           ("Impress", "com.sun.star.presentation.PresentationDocument", impress),
                           ("Draw", "com.sun.star.drawing.DrawingDocument", draw)):
    try:
        mgr = sup.getUIConfigurationManager(module)
        sc = mgr.getShortCutManager()
        bad = []
        for key, mod, cmd_ in keys:
            try:
                ev = KeyEvent(); ev.KeyCode = K(key); ev.Modifiers = mod
                sc.setKeyEvent(ev, cmd_)
            except Exception as e:
                bad.append(key)
        sc.store(); mgr.store()
        ok(f"atalhos do {nome}: {len(keys) - len(bad)} gravados" + (f" (ignorados: {bad})" if bad else ""))
    except Exception as e:
        fail("atalhos " + nome, e)

# =================================================================== fim
try: cp.flush()
except Exception: pass
try: desktop.terminate()
except Exception: pass
try: proc.wait(timeout=60)
except Exception: pass
print(f"\nLibreOffice: {contagem['ok']} ajustes aplicados, {contagem['falha']} avisos.", flush=True)
