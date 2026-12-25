#!/usr/bin/env python3
# Color Lookup: aplica LUTs .cube, como o ajuste de mesmo nome do Photoshop.
import sys, os, ctypes, array, gi
gi.require_version('Gimp', '3.0'); gi.require_version('Gegl', '0.4')
from gi.repository import Gimp, Gegl, GObject, GLib
AQUI = os.path.dirname(os.path.abspath(__file__)); PROC = 'python-fu-color-lookup'
lib = ctypes.CDLL(os.path.join(AQUI, 'lut3d.dll' if os.name == 'nt' else 'lut3d.so'))
lib.aplicar.argtypes = [ctypes.c_void_p, ctypes.c_longlong, ctypes.c_void_p, ctypes.c_int]; lib.aplicar.restype = None

def pasta():
    try:
        with open(os.path.join(AQUI, 'pasta.txt'), encoding='utf-8') as f: p = f.read().strip()
        if os.path.isdir(p): return p
    except OSError: pass
    return os.path.join(os.path.expanduser('~'), 'LUTs')

def ler_cube(p):
    n = 0; v = array.array('f'); lo, hi = [0.]*3, [1.]*3
    with open(p, encoding='utf-8', errors='ignore') as f:
        for l in f:
            s = l.split()
            if not s or s[0][0] == '#': continue
            k = s[0].upper()
            if k == 'LUT_3D_SIZE': n = int(s[1])
            elif k == 'DOMAIN_MIN': lo = [float(x) for x in s[1:4]]
            elif k == 'DOMAIN_MAX': hi = [float(x) for x in s[1:4]]
            elif s[0][0] in '-.0123456789' and len(s) >= 3: v.extend((float(s[0]), float(s[1]), float(s[2])))
    if n < 2 or len(v) != n**3*3: raise ValueError('Not a valid 3D LUT: '+os.path.basename(p))
    if lo != [0.]*3 or hi != [1.]*3: raise ValueError('LUT with a custom input range is not supported')
    return n, v

def processar(dados, lut):
    """bytes RGBA float -> bytes RGBA float"""
    b = bytearray(dados); n, v = lut; m = (ctypes.c_char*len(b)).from_buffer(b); e, _ = v.buffer_info()
    lib.aplicar(ctypes.addressof(m), len(b)//16, e, n); del m
    return bytes(b)

FMT = "R'G'B'A float"
def nova_camada(image, d, lut, nome, opac):
    """copia a camada, aplica a LUT na copia e a deixa por cima (o original nao muda)"""
    c = Gimp.Layer.copy(d) if isinstance(d, Gimp.Layer) else None
    if c is None: raise ValueError('Select a layer first')
    image.insert_layer(c, d.get_parent(), image.get_item_position(d)); c.set_name(nome); c.set_opacity(opac)
    w, h = c.get_width(), c.get_height(); buf = c.get_buffer(); som = c.get_shadow_buffer(); passo = max(1, 4_000_000//w)
    for y in range(0, h, passo):
        r = Gegl.Rectangle.new(0, y, w, min(passo, h-y)); som.set(r, FMT, processar(buf.get(r, 1.0, FMT, Gegl.AbyssPolicy.NONE), lut))
        Gimp.progress_update((y+passo)/h)
    som.flush(); c.merge_shadow(False); c.update(0, 0, w, h); return c

def dialogo(image, d, config):
    gi.require_version('GimpUi', '3.0'); gi.require_version('Gtk', '3.0')
    from gi.repository import GimpUi, Gtk, GdkPixbuf
    GimpUi.init(PROC); raiz = pasta(); T = 380; cache = {}
    w, h = d.get_width(), d.get_height(); e = min(T/w, T/h, 1.0); pw, ph = max(1, int(w*e)), max(1, int(h*e))
    buf = d.get_buffer(); orig = buf.get(Gegl.Rectangle.new(0, 0, pw, ph), e, FMT, Gegl.AbyssPolicy.NONE)
    dlg = GimpUi.Dialog(title='Color Lookup', role=PROC); dlg.add_button('_Cancel', Gtk.ResponseType.CANCEL); dlg.add_button('_OK', Gtk.ResponseType.OK); dlg.set_default_response(Gtk.ResponseType.OK)
    cx = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14, border_width=14); dlg.get_content_area().pack_start(cx, True, True, 0)
    esq = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8); cx.pack_start(esq, False, False, 0)
    busca = Gtk.SearchEntry(placeholder_text='Search films and LUTs'); esq.pack_start(busca, False, False, 0)
    st = Gtk.TreeStore(str, str); nos = {}
    def no(partes):
        if not partes: return None
        k = '/'.join(partes)
        if k not in nos: nos[k] = st.append(no(partes[:-1]), [partes[-1], ''])
        return nos[k]
    for dp, ds, fs in os.walk(raiz):
        ds.sort(key=str.lower); rel = os.path.relpath(dp, raiz); partes = [] if rel == '.' else rel.split(os.sep)
        for f in sorted(fs, key=str.lower):
            if f.lower().endswith('.cube'): st.append(no(partes), [f[:-5], os.path.join(dp, f)])
    fil = st.filter_new()
    def ve(m, i, _):
        q = busca.get_text().lower()
        if not q: return True
        if m[i][1]: return q in m[i][1][len(raiz):].lower()
        return any(ve(m, m.iter_nth_child(i, k), None) for k in range(m.iter_n_children(i)))
    fil.set_visible_func(ve); tv = Gtk.TreeView(model=fil, headers_visible=False); tv.append_column(Gtk.TreeViewColumn('', Gtk.CellRendererText(), text=0))
    sw = Gtk.ScrolledWindow(); sw.set_size_request(270, 380); sw.add(tv); esq.pack_start(sw, True, True, 0)
    dir_ = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); cx.pack_start(dir_, True, True, 0)
    img = Gtk.Image(); img.set_size_request(T, T); dir_.pack_start(img, True, True, 0)
    linha = Gtk.Box(spacing=8); linha.pack_start(Gtk.Label(label='Opacity'), False, False, 0); esc = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1); esc.set_value(config.get_property('opacity')); esc.set_value_pos(Gtk.PositionType.RIGHT)
    linha.pack_start(esc, True, True, 0); dir_.pack_start(linha, False, False, 0); ck = Gtk.CheckButton(label='Preview', active=True); dir_.pack_start(ck, False, False, 0)
    escolha = {'p': ''}; b8 = lambda f: bytes(min(255, max(0, int(x*255+.5))) for x in f); fo = array.array('f'); fo.frombytes(orig)
    def pinta(*_):
        f = fo
        if escolha['p'] and ck.get_active():
            k = escolha['p']
            if k not in cache:
                try: g = array.array('f'); g.frombytes(processar(orig, ler_cube(k))); cache[k] = g
                except Exception as x: Gimp.message(str(x)); return
            g = cache[k]; o = esc.get_value()/100; f = g if o >= .999 else [u+(z-u)*o for u, z in zip(fo, g)]
        px = GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(b8(f)), GdkPixbuf.Colorspace.RGB, True, 8, pw, ph, pw*4); img.set_from_pixbuf(px)
    def muda(s):
        m, i = s.get_selected()
        if i: escolha['p'] = m[i][1] or escolha['p']; pinta()
        dlg.set_response_sensitive(Gtk.ResponseType.OK, bool(escolha['p']))
    tv.get_selection().connect('changed', muda); tv.connect('row-activated', lambda t, p, c: dlg.response(Gtk.ResponseType.OK) if fil[p][1] else (t.collapse_row(p) if t.row_expanded(p) else t.expand_row(p, False)))
    busca.connect('search-changed', lambda b: (fil.refilter(), tv.expand_all() if b.get_text() else tv.collapse_all())); esc.connect('value-changed', pinta); ck.connect('toggled', pinta)
    ult = config.get_property('lut'); dlg.set_response_sensitive(Gtk.ResponseType.OK, False)
    def acha(m, p, i, _):
        if m[i][1] and m[i][1] == ult: tv.expand_to_path(p); tv.get_selection().select_path(p); tv.scroll_to_cell(p, None, True, .4, 0); return True
    fil.foreach(acha, None); pinta(); dlg.show_all(); r = dlg.run(); ok = r == Gtk.ResponseType.OK and escolha['p']
    if ok: config.set_property('lut', escolha['p']); config.set_property('opacity', esc.get_value())
    dlg.destroy(); return bool(ok)

def rodar(proc, modo, image, drawables, config, data):
    try:
        if modo == Gimp.RunMode.INTERACTIVE and not dialogo(image, drawables[0], config): return proc.new_return_values(Gimp.PDBStatusType.CANCEL, GLib.Error())
        p = config.get_property('lut'); lut = ler_cube(p); image.undo_group_start(); Gimp.progress_init('Color Lookup')
        try: [nova_camada(image, d, lut, 'Color Lookup - '+os.path.basename(p)[:-5], config.get_property('opacity')) for d in drawables]
        finally: image.undo_group_end()
        Gimp.displays_flush(); return proc.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())
    except Exception as x:
        return proc.new_return_values(Gimp.PDBStatusType.EXECUTION_ERROR, GLib.Error(str(x)))

class ColorLookup(Gimp.PlugIn):
    def do_set_i18n(self, n): return False
    def do_query_procedures(self): return [PROC]
    def do_create_procedure(self, n):
        p = Gimp.ImageProcedure.new(self, n, Gimp.PDBProcType.PLUGIN, rodar, None); p.set_image_types('RGB*')
        p.set_sensitivity_mask(Gimp.ProcedureSensitivityMask.DRAWABLE | Gimp.ProcedureSensitivityMask.DRAWABLES)
        p.set_documentation('Apply a 3D LUT (film look)', 'Applies a .cube LUT to a copy of the layer', n); p.set_menu_label('Color Lookup...'); p.set_attribution('Pellicula', 'Pellicula', '2026')
        p.add_string_argument('lut', 'LUT', 'LUT file', '', GObject.ParamFlags.READWRITE); p.add_double_argument('opacity', 'Opacity', 'Opacity', 0, 100, 100, GObject.ParamFlags.READWRITE)
        return p
Gimp.main(ColorLookup.__gtype__, sys.argv)
