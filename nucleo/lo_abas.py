# -*- coding: utf-8 -*-
"""
Remonta as abas (notebookbar.ui) do Writer, Calc e Impress na estrutura do Word, Excel e
PowerPoint do Microsoft 365 (Arquivo, Pagina Inicial, Inserir, Desenhar, Design, Layout...).

So usa a biblioteca padrao do Python (3.9+). Gera os arquivos novos em --saida; quem copia
para a pasta do LibreOffice e o instalador (precisa de administrador / sudo).

Uso: python lo_abas.py --lo-raiz PASTA_DO_LIBREOFFICE --originais PASTA --saida PASTA
"""
import argparse, copy, os, re, shutil, sys, glob
import xml.etree.ElementTree as ET

ap = argparse.ArgumentParser()
ap.add_argument("--lo-raiz", required=True, help="pasta que contem share/config/soffice.cfg")
ap.add_argument("--originais", required=True, help="onde guardar/ler os notebookbar.ui originais")
ap.add_argument("--saida", required=True)
args = ap.parse_args()
LO = args.lo_raiz
UI = os.path.join(LO, "share", "config", "soffice.cfg", "modules")
OUT = args.saida
MARCA = "msGrid"   # ids criados por este script: indicam que o arquivo instalado ja foi trocado

# --- comandos que existem nesta versao do LibreOffice (botoes de comandos ausentes sao ignorados) ---
cmds = set()
for f in glob.glob(os.path.join(LO, "share", "registry", "*.xcd")):
    cmds.update(re.findall(r'oor:name="\.uno:([^"?]+)', open(f, encoding="utf-8", errors="ignore").read()))
if not cmds:
    print("aviso: nao achei share/registry/*.xcd; nenhum botao sera filtrado")

def existe(cmd):
    return not cmds or cmd.split("?")[0] in cmds

def original(module):
    """Guarda o notebookbar.ui original (se o instalado ainda for o original) e devolve o caminho dele."""
    inst = os.path.join(UI, module, "ui", "notebookbar.ui")
    bkp = os.path.join(args.originais, module, "notebookbar.ui")
    if os.path.isfile(inst):
        if MARCA not in open(inst, encoding="utf-8", errors="ignore").read():
            os.makedirs(os.path.dirname(bkp), exist_ok=True)
            shutil.copyfile(inst, bkp)
    return bkp if os.path.isfile(bkp) else None

B, S = "big", "small"

def gridlabel(g):
    for lab in g.iter("object"):
        if lab.get("class") == "GtkLabel":
            p = lab.find("property[@name='label']")
            if p is not None and "|label" in (p.get("context") or "").lower():
                return p
    return None

def settext(prop, text):
    prop.attrib.pop("translatable", None); prop.attrib.pop("context", None); prop.text = text

def P(parent, name, value):
    e = ET.SubElement(parent, "property", name=name); e.text = value; return e

class Builder:
    def __init__(self, module):
        self.module = module
        self.src = original(module)
        self.ok = self.src is not None
        if not self.ok:
            print(f"{module}: notebookbar.ui original nao encontrado, pulando"); return
        self.tree = ET.parse(self.src)
        self.root = self.tree.getroot()
        self.n = 0
        self.dropdown = {p.text for o in self.root.iter("object") if o.get("class") == "GtkMenuToolButton"
                         for p in o.findall("property[@name='action-name']")}
        self.nb = [o for o in self.root.iter("object") if o.get("class") == "sfxlo-NotebookbarTabControl"][0]
        kids = self.nb.findall("child")
        self.pages, self.tail = {}, []
        i = 0
        while i < len(kids):
            c = kids[i]
            o = c.find("object")
            if o is None or c.get("type") == "tab":
                self.tail.append(c); i += 1; continue
            tab = kids[i + 1]
            self.pages[o.get("id")] = (c, tab)
            i += 2
        self.groups = {}
        for pid, (c, t) in self.pages.items():
            pm = [x for x in c.iter("object") if x.get("class") == "sfxlo-PriorityMergedHBox"]
            if pm:
                for gc in pm[0].findall("child"):
                    g = gc.find("object")
                    if g is not None:
                        self.groups[g.get("id")] = gc
        self.missing = []

    def uid(self, kind):
        self.n += 1
        return f"ms{kind}{self.n}"

    def new_group(self, label, items):
        items = [(k, c) for k, c in items if existe(c) or self.missing.append(c)]
        child = ET.Element("child")
        g = ET.SubElement(child, "object", {"class": "GtkGrid", "id": self.uid("Grid")})
        for k, v in (("visible", "True"), ("can-focus", "False"), ("margin-start", "6"), ("margin-end", "3"),
                     ("margin-top", "6"), ("margin-bottom", "6"), ("row-spacing", "3"), ("column-spacing", "3")):
            P(g, k, v)
        col, row = 0, 0
        cols = 0
        for kind, cmd in items:
            if kind == B and row == 1:
                col += 1; row = 0
            ch = ET.SubElement(g, "child")
            tb = ET.SubElement(ch, "object", {"class": "sfxlo-NotebookbarToolBox", "id": self.uid("Box")})
            P(tb, "visible", "True"); P(tb, "can-focus", "False")
            if kind == B:
                P(tb, "valign", "center"); P(tb, "vexpand", "True")
                P(tb, "toolbar-style", "both"); P(tb, "show-arrow", "False"); P(tb, "icon_size", "3")
            else:
                P(tb, "toolbar-style", "both-horiz"); P(tb, "show-arrow", "False")
            bc = ET.SubElement(tb, "child")
            cls = "GtkMenuToolButton" if ".uno:" + cmd in self.dropdown else "GtkToolButton"
            bt = ET.SubElement(bc, "object", {"class": cls, "id": self.uid("Btn")})
            P(bt, "visible", "True"); P(bt, "can-focus", "False"); P(bt, "action-name", ".uno:" + cmd)
            pk = ET.SubElement(bc, "packing"); P(pk, "expand", "False"); P(pk, "homogeneous", "False")
            pk = ET.SubElement(ch, "packing")
            P(pk, "left-attach", str(col)); P(pk, "top-attach", str(row))
            cols = max(cols, col + 1)
            if kind == B:
                P(pk, "height", "2"); col += 1; row = 0
            else:
                row += 1
                if row == 2:
                    row = 0; col += 1
        lc = ET.SubElement(g, "child")
        lab = ET.SubElement(lc, "object", {"class": "GtkLabel", "id": self.uid("Lbl")})
        P(lab, "visible", "True"); P(lab, "can-focus", "False"); P(lab, "valign", "end"); P(lab, "vexpand", "True")
        P(lab, "label", label)
        at = ET.SubElement(lab, "attributes")
        ET.SubElement(at, "attribute", name="style", value="italic")
        ET.SubElement(at, "attribute", name="scale", value="0.9")
        pk = ET.SubElement(lc, "packing")
        P(pk, "left-attach", "0"); P(pk, "top-attach", "2"); P(pk, "width", str(max(cols, 1)))
        pk = ET.SubElement(child, "packing"); P(pk, "expand", "False"); P(pk, "fill", "True"); P(pk, "position", "0")
        return child

    def existing_group(self, gid, label):
        gc = self.groups.get(gid)
        if gc is None:
            self.missing.append("grupo " + gid); return None
        if label:
            p = gridlabel(gc.find("object"))
            if p is not None:
                settext(p, label)
        return gc

    def make_page(self, base_pid, label):
        if base_pid not in self.pages:
            base_pid = next(p for p in self.pages if p not in ("File Tab", "phbFile", "File"))
        c, t = self.pages[base_pid]
        c2, t2 = copy.deepcopy(c), copy.deepcopy(t)
        pid = self.uid("Page")
        c2.find("object").set("id", pid)
        # tira o botao de menu e esvazia os grupos
        box = c2.find("object")
        for ch in list(box.findall("child")):
            o = ch.find("object")
            if o is None or o.get("class") != "sfxlo-PriorityMergedHBox":
                box.remove(ch)
            else:
                o.set("id", self.uid("Pmhb"))
        lab = t2.find("object")
        lab.set("id", self.uid("Tab"))
        st = lab.find("style")
        if st is not None:
            lab.remove(st)
        self.pages[pid] = (c2, t2)
        return pid

    def build(self, spec, contextual):
        if not self.ok:
            return
        order = []
        for tab in spec:
            pid = tab.get("page")
            if pid is not None and pid not in self.pages:
                self.missing.append("aba " + pid); continue
            if pid is None:
                pid = self.make_page(tab["base"], tab["label"])
            c, t = self.pages[pid]
            settext(t.find("object").find("property[@name='label']"), tab["label"])
            if "groups" in tab:
                pm = [x for x in c.iter("object") if x.get("class") == "sfxlo-PriorityMergedHBox"][0]
                for ch in list(pm.findall("child")):
                    pm.remove(ch)
                for i, gs in enumerate(tab["groups"]):
                    if gs[0] == "keep":
                        gc = self.existing_group(gs[1], gs[2] if len(gs) > 2 else None)
                    else:
                        gc = self.new_group(gs[1], gs[2])
                    if gc is None:
                        continue
                    pos = gc.find("packing/property[@name='position']")
                    if pos is not None:
                        pos.text = str(i)
                    pm.append(gc)
            order.append(pid)
        for pid, label in contextual:
            if pid in self.pages:
                settext(self.pages[pid][1].find("object").find("property[@name='label']"), label)
                order.append(pid)
        for ch in list(self.nb.findall("child")):
            self.nb.remove(ch)
        for i, pid in enumerate(order):
            c, t = self.pages[pid]
            for e in (c, t):
                pos = e.find("packing/property[@name='position']")
                if pos is not None:
                    pos.text = str(i)
            self.nb.append(c); self.nb.append(t)
        for ch in self.tail:
            self.nb.append(ch)
        dst = os.path.join(OUT, self.module)
        os.makedirs(dst, exist_ok=True)
        ET.indent(self.tree, "  ")
        self.tree.write(os.path.join(dst, "notebookbar.ui"), encoding="UTF-8", xml_declaration=True)
        print(f"{self.module}: {len(order)} abas; itens desta versao ignorados: {sorted(set(self.missing)) or 'nenhum'}")

K = "keep"; N = "new"
DRAW_TOOLS = [(B, "Freeline_Unfilled"), (S, "Line"), (S, "Bezier_Unfilled"), (S, "Polygon_Unfilled"), (S, "LineToolbox")]
HELP = [(N, "Ajuda", [(B, "HelpIndex"), (S, "TipOfTheDay"), (S, "WhatsNew"), (S, "SendFeedback"), (S, "About")])]
WINDOW_MACROS = [(N, "Janela", [(B, "NewWindow")]), (N, "Macros", [(B, "MacroDialog")])]
CONTROLS = (N, "Controles", [(B, "SwitchControlDesignMode"), (S, "FormProperties"), (S, "ControlProperties")])

# ======================= WORD =======================
w = Builder("swriter")
w.build([
    {"page": "File Tab", "label": "~Arquivo", "groups": [(K, "gdFileNew", "Novo"), (K, "gdFileFile", "Abrir e Salvar"),
                                                         (K, "gdFilePrint", "Imprimir"), (K, "gdFileProperties", "Informações")]},
    {"page": "Home Tab", "label": "Página ~Inicial", "groups": [
        (K, "gdHomeClipboard", "Área de Transferência"), (K, "gdHomeFont", "Fonte"), (K, "gdHomeParagraph", "Parágrafo"),
        (K, "gdHomeStyle", "Estilos"), (N, "Edição", [(S, "SearchDialog"), (S, "SelectAll")])]},
    {"page": "Insert Tab", "label": "In~serir", "groups": [
        (N, "Páginas", [(B, "TitlePageDialog"), (S, "InsertPagebreak"), (S, "InsertSection")]),
        (N, "Tabelas", [(B, "InsertTable")]),
        (N, "Ilustrações", [(B, "InsertGraphic"), (S, "BasicShapes"), (S, "InsertObjectChart"), (S, "Gallery"), (S, "InsertQrCode")]),
        (N, "Mídia", [(B, "InsertAVMedia")]),
        (N, "Links", [(S, "HyperlinkDialog"), (S, "InsertBookmark"), (S, "InsertReferenceField")]),
        (N, "Comentários", [(B, "InsertAnnotation")]),
        (N, "Cabeçalho e Rodapé", [(S, "InsertPageHeader"), (S, "InsertPageFooter"), (B, "PageNumberWizard")]),
        (N, "Texto", [(B, "DrawText"), (S, "FontworkGalleryFloater"), (S, "InsertDateField"), (S, "InsertObject"), (S, "InsertSignatureLine"), (S, "InsertFieldCtrl")]),
        (N, "Símbolos", [(S, "InsertObjectStarMath"), (S, "CharmapControl")])]},
    {"base": "Review Tab", "label": "~Desenhar", "groups": [
        (N, "Ferramentas de Desenho", DRAW_TOOLS),
        (N, "Formas", [(S, "BasicShapes"), (S, "SymbolShapes"), (S, "ArrowShapes")])]},
    {"base": "Review Tab", "label": "Desi~gn", "groups": [
        (N, "Formatação do Documento", [(B, "ThemeDialog")]),
        (N, "Plano de Fundo da Página", [(B, "Watermark"), (B, "PageDialog")])]},
    {"page": "Layout Tab", "label": "~Layout", "groups": [
        (K, "gdLayoutPageLayout", "Configurar Página"), (K, "gdLayoutBreaks", "Quebras"),
        (N, "Linhas e Hifenização", [(S, "LineNumberingDialog"), (S, "Hyphenate")]),
        (K, "gdLayoutParagraphLayout", "Parágrafo"), (K, "gdLayoutObjects", "Organizar")]},
    {"page": "References Tab", "label": "~Referências", "groups": [
        (N, "Sumário", [(B, "InsertMultiIndex"), (S, "UpdateCurIndex"), (S, "UpdateAllIndexes")]),
        (N, "Notas de Rodapé", [(B, "InsertFootnote"), (S, "InsertEndnote"), (S, "FootnoteDialog")]),
        (N, "Citações e Bibliografia", [(B, "InsertAuthoritiesEntry")]),
        (N, "Legendas", [(B, "InsertCaptionDialog"), (S, "InsertReferenceField")]),
        (N, "Índice", [(B, "InsertIndexesEntry")]),
        (K, "gdReferencesFields", "Campos")]},
    {"base": "Review Tab", "label": "Correspondê~ncias", "groups": [
        (N, "Criar", [(B, "InsertEnvelope"), (B, "InsertLabels")]),
        (N, "Iniciar Mala Direta", [(B, "MailMergeWizard"), (S, "AddressBookSource")]),
        (N, "Visualizar Resultados", [(S, "MailMergeFirstEntry"), (S, "MailMergePrevEntry"), (S, "MailMergeNextEntry"), (S, "MailMergeLastEntry")]),
        (N, "Concluir", [(B, "MailMergeCreateDocuments"), (S, "MailMergePrintDocuments"), (S, "MailMergeEmailDocuments"), (S, "MailMergeSaveDocuments")])]},
    {"page": "Review Tab", "label": "Re~visão", "groups": [
        (N, "Revisão de Texto", [(B, "SpellingAndGrammarDialog"), (S, "ThesaurusDialog"), (S, "WordCountDialog"), (S, "SpellOnline")]),
        (K, "gdReviewComments", "Comentários"), (K, "gdReviewTrackChanges", "Controle"),
        (K, "gdReviewResolveChanges", "Alterações"),
        (N, "Comparar", [(B, "CompareDocuments"), (S, "MergeDocuments")]),
        (N, "Proteger", [(B, "ProtectTraceChangeMode")])]},
    {"page": "View Tab", "label": "E~xibir", "groups": [
        (N, "Modos de Exibição", [(B, "PrintLayout"), (S, "BrowseView"), (S, "PrintPreview")]),
        (K, "gdViewWidgets", "Mostrar"), (K, "gdViewZoom", "Zoom")] + WINDOW_MACROS},
    {"page": "Tools Tab", "label": "Desenvolvedo~r", "groups": [(K, "gdToolsMacro", "Código"), CONTROLS]},
    {"page": "Extension Tab", "label": "Su~plementos"},
    {"base": "Review Tab", "label": "Aj~uda", "groups": HELP},
], [("Table Tab", "Layout da ~Tabela"), ("Image Tab", "Formato da I~magem"), ("Draw Tab", "Formato da F~orma"),
    ("Object Tab", "F~ormato"), ("Media Tab", "Re~produção"), ("Print Tab", "Visualizar ~Impressão"), ("Form Tab", "Formulári~o")])

# ======================= EXCEL =======================
c = Builder("scalc")
c.build([
    {"page": "phbFile", "label": "~Arquivo", "groups": [(K, "gdFileNew", "Novo"), (K, "gdFileFile", "Abrir e Salvar"),
                                                       (K, "gdFilePrint", "Imprimir"), (K, "gdFileProperties", "Informações")]},
    {"page": "phbHome", "label": "Página ~Inicial", "groups": [
        (K, "gdHomeClipboard", "Área de Transferência"), (K, "gdHomeFont", "Fonte"), (K, "gdHomeAlignment", "Alinhamento"),
        (K, "gdHomeNumber", "Número"),
        (N, "Estilos", [(B, "ConditionalFormatMenu"), (S, "AutoFormat"), (S, "ChooseDesign")]),
        (K, "gdHomeCells", "Células"),
        (N, "Edição", [(B, "AutoSum"), (S, "FillDown"), (S, "Delete"), (S, "DataSort"), (S, "DataFilterAutoFilter"), (S, "SearchDialog")])]},
    {"page": "phbInsert", "label": "In~serir", "groups": [
        (N, "Tabelas", [(B, "DataDataPilotRun"), (S, "RecalcPivotTable"), (S, "DeletePivotTable")]),
        (N, "Ilustrações", [(B, "InsertGraphic"), (S, "Gallery"), (S, "InsertQrCode")]),
        (K, "gdInsertShapes", "Formas"),
        (N, "Gráficos", [(B, "InsertObjectChart"), (S, "InsertSparkline")]),
        (N, "Links", [(B, "HyperlinkDialog")]),
        (N, "Comentários", [(B, "InsertAnnotation")]),
        (N, "Texto", [(B, "DrawText"), (S, "EditHeaderAndFooter"), (S, "FontworkGalleryFloater"), (S, "InsertSignatureLine"), (S, "InsertObject")]),
        (N, "Símbolos", [(S, "InsertObjectStarMath"), (S, "CharmapControl")])]},
    {"base": "phbReview", "label": "~Desenhar", "groups": [(N, "Ferramentas de Desenho", DRAW_TOOLS)]},
    {"page": "phbLayout", "label": "La~yout da Página", "groups": [
        (K, "gdLayoutPage", "Configurar Página"), (K, "gdLayoutPrintArea", "Área de Impressão"),
        (N, "Quebras", [(S, "InsertRowBreak"), (S, "InsertColumnBreak")]),
        (K, "gdLayoutSheet", "Opções de Planilha"), (K, "gdLayoutObjects", "Organizar")]},
    {"page": "phbFunctions", "label": "Fór~mulas", "groups": [
        (N, "Biblioteca de Funções", [(B, "FunctionDialog"), (B, "AutoSum")]),
        (N, "Nomes Definidos", [(B, "DefineName"), (S, "AddName"), (S, "InsertName"), (S, "DefineLabelRange")]),
        (K, "gdFunctionsDetective", "Auditoria de Fórmulas"),
        (N, "Cálculo", [(B, "Calculate"), (S, "CalculateHard")])]},
    {"page": "phbData", "label": "~Dados", "groups": [
        (K, "gdDataSources", "Obter e Transformar Dados"), (K, "gdDataSort", "Classificar"), (K, "gdDataFilter", "Filtrar"),
        (K, "gdDataExamination", "Ferramentas de Dados"), (K, "gdFunctionsGoalSeeker", "Previsão"),
        (K, "gdDataSubtotal", "Estrutura de Tópicos"), (K, "gdFunctionsStatistics", "Análise")]},
    {"page": "phbReview", "label": "Re~visão", "groups": [
        (K, "gdReviewSpelling", "Revisão de Texto"), (K, "gdReviewComments", "Comentários"),
        (K, "gdReviewDocument", "Proteger"), (K, "gdReviewTrackChanges", "Alterações")]},
    {"page": "phbView", "label": "E~xibir", "groups": [
        (N, "Modos de Exibição", [(B, "NormalViewMode"), (S, "PagebreakMode")]),
        (K, "gdViewOptions", "Mostrar"), (K, "gdViewZoom", "Zoom"), (K, "gdViewFreeze", "Congelar")] + WINDOW_MACROS},
    {"page": "phbTools", "label": "Desenvolvedo~r", "groups": [(K, "gdToolsMacro", "Código"), CONTROLS]},
    {"page": "phbExtension", "label": "Su~plementos"},
    {"base": "phbReview", "label": "Aj~uda", "groups": HELP},
], [("phbImage", "Formato da I~magem"), ("phbDraw", "Formato da F~orma"), ("phbObject", "F~ormato"),
    ("phbMedia", "Re~produção"), ("phbPrint", "Visualizar ~Impressão"), ("phbForm", "Formulári~o")])

# ======================= POWERPOINT =======================
p = Builder("simpress")
p.build([
    {"page": "File", "label": "~Arquivo", "groups": [(K, "gdFileNew", "Novo"), (K, "gdFileFile", "Abrir e Salvar"),
                                                    (K, "gdFilePrint", "Imprimir"), (K, "gdFileProperties", "Informações")]},
    {"page": "Home Tab", "label": "Página ~Inicial", "groups": [
        (K, "gdHomeClipboard", "Área de Transferência"), (K, "gdHomeSlide", "Slides"), (K, "gdHomeFont", "Fonte"),
        (K, "gdHomeParagraph", "Parágrafo"),
        (N, "Desenho", [(B, "BasicShapes"), (S, "ArrowShapes"), (S, "ObjectPosition"), (S, "FillColor"), (S, "XLineColor")]),
        (N, "Edição", [(S, "SearchDialog"), (S, "SelectAll")])]},
    {"page": "Insert", "label": "In~serir", "groups": [
        (N, "Slides", [(B, "InsertSlide"), (S, "DuplicateSlide"), (S, "ImportSlideFromFile")]),
        (N, "Tabelas", [(B, "InsertTable")]),
        (N, "Imagens", [(B, "InsertGraphic"), (S, "Gallery")]),
        (N, "Ilustrações", [(S, "BasicShapes"), (S, "SymbolShapes"), (S, "InsertObjectChart")]),
        (N, "Links", [(B, "HyperlinkDialog")]),
        (N, "Comentários", [(B, "InsertAnnotation")]),
        (N, "Texto", [(B, "Text"), (S, "HeaderAndFooter"), (S, "FontworkGalleryFloater"), (S, "InsertDateFieldFix"), (S, "InsertObject")]),
        (N, "Símbolos", [(S, "InsertMath"), (S, "CharmapControl")]),
        (N, "Mídia", [(B, "InsertAVMedia")])]},
    {"page": "Layout", "label": "~Desenhar", "groups": [(K, "gdInsertDrawingObjects", "Ferramentas de Desenho")]},
    {"page": "Design", "label": "Desi~gn", "groups": [
        (K, "gdDesignTheme", "Temas"),
        (N, "Personalizar", [(B, "SlideSetup"), (S, "SelectBackground"), (S, "PresentationLayout")])]},
    {"base": "Review", "label": "~Transições", "groups": [(N, "Transição para este Slide", [(B, "SlideChangeWindow")])]},
    {"base": "Review", "label": "Anim~ações", "groups": [
        (N, "Animação", [(B, "CustomAnimation")]), (N, "Animação Avançada", [(B, "AnimationEffects")])]},
    {"page": "SlideShow", "label": "Apresentação de Slid~es", "groups": [
        (K, "gdShowSlide", "Iniciar Apresentação de Slides"), (K, "gdShowSettings", "Configurar"),
        (K, "gdLayoutSlide", "Slides"), (K, "gdShowOptions", "Monitores")]},
    {"page": "Review", "label": "Re~visão", "groups": [
        (K, "gdReviewSpelling", "Revisão de Texto"), (K, "gdReviewComments", "Comentários"), (K, "gdReviewRedact", "Proteger")]},
    {"page": "View", "label": "E~xibir", "groups": [
        (K, "gdViewMode", "Modos de Exibição de Apresentação"), (K, "gdViewMaster", "Modos de Exibição Mestres"),
        (K, "gdViewOptions", "Mostrar"), (K, "gdViewGrid", "Grade e Guias"), (K, "gdViewZoom", "Zoom")] + WINDOW_MACROS},
    {"page": "Tools", "label": "Desenvolvedo~r", "groups": [(K, "gdToolsMacro", "Código")]},
    {"page": "Extension", "label": "Su~plementos"},
    {"base": "Review", "label": "Aj~uda", "groups": HELP},
], [("Table", "Layout da ~Tabela"), ("Image", "Formato da I~magem"), ("Draw", "Formato da F~orma"), ("Object", "F~ormato"),
    ("Media", "Re~produção"), ("Form", "Formulári~o"), ("Master", "Slide ~Mestre"), ("Outline", "Estrutura de Tópi~cos"),
    ("3D", "~3D")])
