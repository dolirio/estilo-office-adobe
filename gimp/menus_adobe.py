# Menus do GIMP 3 na estrutura, ordem e nomes do Photoshop (ingles).
# Uso: python menus_adobe.py ORIGINAL.ui DADOS(share/gimp/3.0) LOCALE(share/locale) PERFIL(GIMP/3.2)
import sys, os, re, struct, xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
orig, dados, loc, perfil = sys.argv[1:5]
sys.stdout.reconfigure(encoding='utf-8')
# Notacao: "Nome > ..." abre submenu, recuo define o nivel, "-" separador, "[X]" secao nomeada (onde os plug-ins entram),
# "acao" ou "acao = Nome novo" (nome da Adobe).
MENUS = '''
_File
  image-new = New...
  file-open = Open...
  file-open-as-link-layers = Open as Smart Object...
  Open _Recent
    [Files]
    dialogs-document-history = Document History
  -
  view-close = Close
  file-close-all = Close All
  file-save = Save
  file-save-as = Save As...
  file-save-a-copy = Save a Copy...
  file-revert = Revert
  -
  Export
    file-export-as = Export As...
    file-export = Quick Export...
    file-overwrite
    -
    file-create-template = Save as Template...
    plug-in-imagemap = Image Map (Web)...
  -
  file-open-as-layers = Place Embedded...
  -
  Automate
    plug-in-guillotine = Slice Using Guides
    plug-in-film = Contact Sheet (Filmstrip)...
  Scripts
    python-fu-console = Python Console
    plug-in-script-fu-console = Script-Fu Console
    plug-in-script-fu-server = Start Script-Fu Server...
    Examples
  Import
    wia-acquire = From Scanner or Camera (WIA)...
    plug-in-screenshot = Screenshot...
    edit-paste-as-new-image = From Clipboard
    file-open-location = From Web Address...
  -
  File Info
    plug-in-metadata-editor = Edit File Info...
    plug-in-metadata-viewer = View File Info
    image-properties = Image Properties
    file-copy-location = Copy File Path
    file-show-in-file-manager = Reveal in Explorer
  -
  file-print-gtk-page-setup = Page Setup...
  file-print-gtk = Print...
  [Send]
  -
  file-quit = Exit
_Edit
  edit-undo
  edit-redo
  -
  edit-cut = Cut
  edit-copy = Copy
  edit-copy-visible = Copy Merged
  edit-paste = Paste
  Paste Special
    edit-paste-in-place = Paste in Place
    edit-paste-into = Paste Into
    edit-paste-into-in-place = Paste Into in Place
    -
    edit-paste-merged = Paste as Single Layer
    edit-paste-merged-in-place = Paste as Single Layer in Place
    edit-paste-float = Paste as Floating Selection
    edit-paste-float-in-place = Paste as Floating Selection in Place
    -
    [Novo]
  Named Clipboards
    edit-named-cut = Cut Named...
    edit-named-copy = Copy Named...
    edit-named-copy-visible = Copy Merged Named...
    edit-named-paste = Paste Named...
  edit-clear = Clear
  -
  dialogs-action-search = Search...
  Fill
    edit-fill-fg = Foreground Color
    edit-fill-bg = Background Color
    edit-fill-pattern = Pattern
    -
    select-fill = Fill Selection Outline...
    paths-fill = Fill Path...
  Stroke
    select-stroke = Stroke Selection...
    paths-stroke = Stroke Path...
  -
  tools-unified-transform = Free Transform
  Transform
    tools-scale = Scale
    tools-rotate = Rotate
    tools-shear = Skew
    tools-handle-transform = Distort
    tools-perspective = Perspective
    tools-cage = Warp
    tools-transform-3d = 3D Transform
    -
    drawable-rotate-180 = Rotate 180\u00b0
    drawable-rotate-90 = Rotate 90\u00b0 Clockwise
    drawable-rotate-270 = Rotate 90\u00b0 Counter Clockwise
    tools-rotate-arbitrary = Rotate Arbitrary...
    -
    drawable-flip-horizontal = Flip Horizontal
    drawable-flip-vertical = Flip Vertical
  plug-in-align-layers = Auto-Align Layers...
  plug-in-depth-merge = Auto-Blend Layers (Depth Merge)...
  -
  Define Preset
    [Preset]
  Purge
    plug-in-reset-all = Reset All Filters
    dialogs-undo-history = History
  -
  Color Settings
    view-color-management-enable = Color-Manage This View
    view-display-black-point-compensation = Black Point Compensation
    -
    Rendering Intent
      view-display-intent-perceptual = Perceptual
      view-display-intent-relative-colorimetric = Relative Colorimetric
      view-display-intent-saturation = Saturation
      view-display-intent-absolute-colorimetric = Absolute Colorimetric
    -
    view-color-management-reset = Use Default Settings
  image-color-profile-assign = Assign Profile...
  image-color-profile-convert = Convert to Profile...
  Color Profile
    image-color-profile-use-srgb = Use sRGB Profile
    image-color-profile-discard = Discard Profile
    image-color-profile-save = Save Profile to File...
  -
  dialogs-keyboard-shortcuts = Keyboard Shortcuts...
  Input & Units
    dialogs-input-devices = Input Devices...
    dialogs-module-dialog = Modules...
    plug-in-unit-editor = Units...
  dialogs-preferences = Preferences...
_Image
  Mode
    image-convert-grayscale = Grayscale
    image-convert-indexed = Indexed Color...
    image-convert-rgb = RGB Color
    -
    image-convert-u8 = 8 Bits/Channel
    image-convert-u16 = 16 Bits/Channel
    image-convert-u32 = 32 Bits/Channel
    image-convert-half = 16 Bits/Channel (Float)
    image-convert-float = 32 Bits/Channel (Float)
    image-convert-double = 64 Bits/Channel (Float)
    -
    image-convert-linear = Linear Light
    image-convert-non-linear = Non-Linear
    image-convert-perceptual = Perceptual
    -
    plug-in-colormap-remap = Color Table...
    [Colormap]
  -
  Adjustments
    filters-brightness-contrast = Brightness/Contrast...
    filters-levels = Levels...
    filters-curves = Curves...
    filters-exposure = Exposure...
    -
    filters-saturation = Vibrance...
    filters-hue-saturation = Hue/Saturation...
    filters-hue-chroma = Hue/Chroma...
    filters-color-balance = Color Balance...
    filters-mono-mixer = Black & White...
    filters-color-temperature = Photo Filter (Temperature)...
    filters-channel-mixer = Channel Mixer...
    python-fu-color-lookup = Color Lookup...
    plug-in-palettemap = Palette Map
    -
    filters-invert-perceptual = Invert
    filters-invert-linear = Invert (Linear)
    filters-invert-value = Invert Value
    filters-posterize = Posterize...
    filters-threshold = Threshold...
    plug-in-gradmap = Gradient Map
    filters-color-exchange = Selective Color (Exchange)...
    -
    filters-shadows-highlights = Shadows/Highlights...
    HDR Toning
      filters-fattal-2002 = Fattal 2002...
      filters-mantiuk-2006 = Mantiuk 2006...
      filters-reinhard-2005 = Reinhard 2005...
      filters-stress = Stress...
      plug-in-retinex = Retinex...
    -
    filters-desaturate = Desaturate...
    filters-c2g = Color to Gray...
    filters-sepia = Sepia...
    filters-colorize = Colorize...
    plug-in-sample-colorize = Match Color (Sample Colorize)...
    filters-color-rotate = Replace Color (Rotate)...
    filters-alien-map = Alien Map...
    drawable-equalize = Equalize
    -
    filters-rgb-clip = Clip RGB...
    plug-in-hot = Broadcast-Safe Colors...
    filters-dither = Dither...
  -
  filters-stretch-contrast = Auto Tone...
  filters-stretch-contrast-hsv = Auto Contrast
  drawable-levels-stretch = Auto Color
  filters-color-enhance = Auto Vibrance
  -
  image-scale = Image Size...
  image-resize = Canvas Size...
  Image Rotation
    image-rotate-180 = 180\u00b0
    image-rotate-90 = 90\u00b0 Clockwise
    image-rotate-270 = 90\u00b0 Counter Clockwise
    tools-rotate-image-arbitrary = Arbitrary...
    -
    image-flip-horizontal = Flip Canvas Horizontal
    image-flip-vertical = Flip Canvas Vertical
  image-crop-to-selection = Crop
  image-crop-to-content = Trim
  plug-in-zealouscrop = Trim (Zealous)
  image-resize-to-layers = Reveal All
  image-resize-to-selection = Fit Canvas to Selection
  image-print-size = Print Size...
  -
  image-duplicate = Duplicate
  Calculations
    filters-component-extract = Extract Component...
    plug-in-decompose = Split Channels...
    plug-in-compose = Merge Channels...
    plug-in-recompose = Recompose Channels
  -
  Analysis
    dialogs-histogram = Histogram
    python-fu-histogram-export = Export Histogram...
    plug-in-borderaverage = Border Average...
    plug-in-smooth-palette = Smooth Palette...
    tools-measure = Ruler Tool
_Layer
  New
    layers-new = Layer...
    layers-new-group = Group
    layers-new-from-visible = Layer from Visible (Stamp)
  layers-duplicate = Duplicate Layer...
  layers-delete = Delete Layer
  -
  Layer Style
    filters-dropshadow = Drop Shadow...
    filters-long-shadow = Long Shadow...
    filters-bloom = Outer Glow (Bloom)...
    filters-bump-map = Bevel & Emboss (Bump Map)...
    [Style]
  Smart Objects
    layers-revert-rasterize = Revert Rasterize
  -
  Layer Mask
    layers-mask-add = Add Layer Mask...
    layers-mask-apply = Apply
    layers-mask-delete = Delete
    -
    layers-mask-edit = Edit Mask
    layers-mask-show = Show Mask
    layers-mask-disable = Disable
    -
    layers-mask-selection-replace = Load Mask as Selection
    layers-mask-selection-add = Add Mask to Selection
    layers-mask-selection-subtract = Subtract Mask from Selection
    layers-mask-selection-intersect = Intersect Mask with Selection
  Transparency
    layers-alpha-add = Add Alpha Channel
    layers-alpha-remove = Remove Alpha Channel
    filters-color-to-alpha = Color to Alpha...
    filters-semi-flatten = Semi-Flatten...
    filters-threshold-alpha = Threshold Alpha...
    -
    layers-alpha-selection-replace = Load Transparency as Selection
    layers-alpha-selection-add = Add Transparency to Selection
    layers-alpha-selection-subtract = Subtract Transparency from Selection
    layers-alpha-selection-intersect = Intersect Transparency with Selection
  -
  layers-rasterize = Rasterize
  -
  Layer Size
    layers-scale = Scale Layer...
    layers-resize = Layer Boundary Size...
    layers-resize-to-image = Layer to Image Size
    layers-crop-to-selection = Layer via Crop to Selection
    layers-crop-to-content = Trim Layer to Content
  -
  Arrange
    layers-raise-to-top = Bring to Front
    layers-raise = Bring Forward
    layers-lower = Send Backward
    layers-lower-to-bottom = Send to Back
    -
    layers-select-top = Select Top Layer
    layers-select-previous = Select Layer Above
    layers-select-next = Select Layer Below
    layers-select-bottom = Select Bottom Layer
    -
    [Ordem]
  tools-align = Align & Distribute
  -
  layers-anchor = Anchor Floating Layer
  layers-merge-down = Merge Down
  layers-merge-group = Merge Group
  image-merge-layers = Merge Visible...
  image-flatten = Flatten Image
T_ype
  tools-text = Type Tool
  -
  layers-text-to-path = Create Work Path
  layers-text-along-path = Type on a Path
  -
  dialogs-fonts = Character Panel
_Select
  select-all = All
  select-none = Deselect
  select-invert = Inverse
  -
  tools-by-color-select-short = Color Range
  tools-foreground-select = Subject (Foreground Select)
  dialogs-selection-editor = Select and Mask...
  Modify
    select-border = Border...
    select-sharpen = Sharpen
    select-flood = Fill Holes
    select-grow = Expand...
    select-shrink = Contract...
    select-feather = Feather...
    [Modify]
  -
  Float
    select-cut-float = Cut and Float
    select-copy-float = Copy and Float
  -
  quick-mask-toggle = Edit in Quick Mask Mode
  paths-selection-from-paths = Load Selection from Path
  paths-selection-to-path = Make Work Path
  select-save = Save Selection
Filte_r
  filters-repeat
  filters-reshow
  Recently Used
    [Filters]
  -
  Filter Gallery
    filters-apply-canvas = Canvas Texture...
    filters-photocopy = Photocopy...
    filters-softglow = Diffuse Glow (Softglow)...
    filters-tile-glass = Glass Tile...
    filters-newsprint = Halftone Pattern...
    plug-in-gimpressionist = GIMPressionist...
    plug-in-lic = Van Gogh...
    python-fu-foggify = Fog...
    -
    [Galeria]
  filters-lens-distortion = Lens Correction...
  tools-warp = Liquify
  filters-panorama-projection = Adaptive Wide Angle (Panorama)...
  tools-perspective-clone = Vanishing Point (Perspective Clone)
  -
  Blur
    filters-pixelize = Average (Pixelize)...
    filters-gaussian-blur = Gaussian Blur...
    filters-lens-blur = Lens Blur...
    filters-motion-blur-linear = Motion Blur...
    filters-motion-blur-circular = Radial Blur (Spin)...
    filters-motion-blur-zoom = Radial Blur (Zoom)...
    filters-gaussian-blur-selective = Smart Blur (Selective)...
    filters-mean-curvature-blur = Surface Blur (Mean Curvature)...
    [Desfoques]
  Blur Gallery
    filters-focus-blur = Iris Blur...
    filters-variable-blur = Field Blur...
  Distort
    filters-displace = Displace...
    filters-whirl-pinch = Twirl & Pinch...
    filters-polar-coordinates = Polar Coordinates...
    filters-ripple = Ripple...
    filters-shift = Shear (Shift)...
    filters-spherize = Spherize...
    filters-waves = Wave / ZigZag...
    filters-little-planet = Little Planet...
    filters-apply-lens = Apply Lens...
    filters-kaleidoscope = Kaleidoscope...
    filters-recursive-transform = Recursive Transform...
    plug-in-curve-bend = Curve Bend...
    plug-in-pagecurl = Page Curl...
    plug-in-blinds = Blinds...
    plug-in-warp = Warp...
    plug-in-map-object = Map to Object...
  Noise
    filters-noise-rgb = Add Noise...
    plug-in-despeckle = Despeckle...
    plug-in-destripe = Dust & Stripes (Destripe)...
    filters-median-blur = Median...
    filters-noise-reduction = Reduce Noise...
    -
    filters-noise-hsv = HSV Noise...
    filters-noise-cie-lch = CIE LCh Noise...
    filters-noise-hurl = Hurl...
    filters-noise-pick = Pick...
    filters-noise-slur = Slur...
  Pixelate
    filters-cubism = Crystallize (Cubism)...
    filters-waterpixels = Facet (Waterpixels)...
    filters-slic = Facet (Superpixels)...
    filters-mosaic = Mosaic...
    filters-noise-spread = Fragment (Spread)...
  Render
    _Fractals
    N_oise
    plug-in-flame = Flame...
    [Nuvens]
    filters-noise-solid = Clouds (Solid Noise)...
    filters-plasma = Plasma...
    filters-noise-perlin = Perlin Noise...
    filters-noise-simplex = Simplex Noise...
    filters-noise-cell = Cell Noise...
    -
    filters-lens-flare = Lens Flare...
    plug-in-gflare = Gradient Flare...
    plug-in-lighting = Lighting Effects...
    filters-supernova = Supernova...
    plug-in-sparkle = Sparkle...
    -
    Pattern
      filters-checkerboard = Checkerboard...
      filters-grid = Grid...
      filters-bayer-matrix = Bayer Matrix...
      filters-diffraction-patterns = Diffraction Patterns...
      filters-linear-sinusoid = Linear Sinusoid...
      filters-sinus = Sinus...
      filters-spiral = Spiral...
      filters-maze = Maze...
      plug-in-jigsaw = Jigsaw...
      plug-in-qbist = Qbist...
      plug-in-cml-explorer = CML Explorer...
    Fractals
      plug-in-fractalexplorer = Fractal Explorer...
      plug-in-ifscompose = IFS Fractal...
      filters-fractal-trace = Fractal Trace...
    Shapes
      plug-in-gfig = Gfig...
      plug-in-spheredesigner = Sphere Designer...
      plug-in-spyrogimp = Spirograph...
  Sharpen
    filters-unsharp-mask = Unsharp Mask...
    plug-in-wavelet-decompose = Frequency Separation (Wavelet)...
    filters-snn-mean = Nearest Neighbor Smoothing...
    filters-antialias = Anti-Alias
    plug-in-nl-filter = Non-Linear Filter...
  Stylize
    filters-emboss = Emboss...
    filters-engrave = Engrave...
    filters-edge = Find Edges...
    filters-edge-sobel = Find Edges (Sobel)...
    filters-edge-laplace = Find Edges (Laplace)...
    filters-difference-of-gaussians = Trace Contour (DoG)...
    filters-edge-neon = Glowing Edges (Neon)...
    filters-image-gradient = Image Gradient...
    filters-oilify = Oil Paint...
    filters-cartoon = Cartoon...
    filters-tile-paper = Tiles...
    filters-wind = Wind...
    filters-value-propagate = Value Propagate...
    filters-illusion = Illusion...
    filters-vignette = Vignette...
  Video
    filters-deinterlace = De-Interlace...
    filters-video-degradation = Video Degradation...
    -
    plug-in-animationplay = Play Animation...
    plug-in-animationoptimize = Optimize Animation (GIF)
    plug-in-animationoptimize-diff = Optimize Animation (Difference)
    plug-in-animationunoptimize = Unoptimize Animation
    -
    [Animacoes]
  Other
    filters-convolution-matrix = Custom (Convolution Matrix)...
    filters-high-pass = High Pass...
    filters-dilate = Maximum (Dilate)
    filters-erode = Minimum (Erode)
    filters-offset = Offset...
    -
    filters-distance-map = Distance Map...
    filters-normal-map = Generate Normal Map...
    filters-tile-seamless = Seamless Tile...
    plug-in-tile = Tile...
    plug-in-small-tiles = Small Tiles...
    filters-red-eye-removal = Red Eye Removal...
    filters-gegl-graph = GEGL Graph...
    tools-gegl = GEGL Operation...
_View
  Proof Setup
    image-softproof-profile = Custom...
    -
    image-softproof-intent-perceptual = Perceptual
    image-softproof-intent-relative-colorimetric = Relative Colorimetric
    image-softproof-intent-saturation = Saturation
    image-softproof-intent-absolute-colorimetric = Absolute Colorimetric
    -
    image-softproof-black-point-compensation = Black Point Compensation
    view-display-filters = Display Filters...
  view-color-management-softproof = Proof Colors
  view-softproof-gamut-check = Gamut Warning
  -
  view-zoom-in = Zoom In
  view-zoom-out = Zoom Out
  view-zoom-fit-in = Fit on Screen
  view-zoom-fill = Fill Screen
  view-zoom-selection = Zoom to Selection
  view-zoom-1-1 = 100%
  view-zoom-2-1 = 200%
  Zoom Level
    view-zoom-16-1 = 1600%
    view-zoom-8-1 = 800%
    view-zoom-4-1 = 400%
    view-zoom-1-2 = 50%
    view-zoom-1-4 = 25%
    view-zoom-1-8 = 12.5%
    view-zoom-1-16 = 6.25%
    -
    view-zoom-other
    view-zoom-revert
  view-dot-for-dot = Actual Pixels (Dot for Dot)
  Rotate View
    view-reset = Reset View
    -
    view-flip-horizontally = Flip Horizontal
    view-flip-vertically = Flip Vertical
    -
    view-rotate-15
    view-rotate-345
    view-rotate-90
    view-rotate-270
    view-rotate-180
    view-rotate-other
  -
  Screen Mode
    view-fullscreen = Full Screen Mode
    view-show-menubar = Show Menu Bar
    view-show-scrollbars = Show Scroll Bars
    view-show-statusbar = Show Status Bar
    view-shrink-wrap = Shrink Wrap Window
    view-open-display = Open Display...
    Canvas Color
      view-padding-color-theme = Default
      view-padding-color-light-check = Light Check
      view-padding-color-dark-check = Dark Check
      view-padding-color-custom = Custom Color...
      -
      view-padding-color-in-show-all = Keep Padding in Show All
      view-padding-color-prefs = As in Preferences
  -
  view-show-all = Show Beyond Canvas
  Show
    view-show-layer-boundary = Layer Edges
    view-show-selection = Selection Edges
    view-show-canvas-boundary = Canvas Edges
    view-show-grid = Grid
    view-show-guides = Guides
    view-show-sample-points = Color Samplers
  -
  view-show-rulers = Rulers
  -
  Snap To
    view-snap-to-guides = Guides
    view-snap-to-grid = Grid
    view-snap-to-bbox = Layers
    view-snap-to-canvas = Document Bounds
    view-snap-to-path = Active Path
    view-snap-to-equidistance = Equal Spacing
  -
  Guides
    image-configure-grid = Grid Settings...
  view-scroll-center = Center Image in Window
_Window
  Arrange
    view-new = New Window for This Image
    windows-use-single-window-mode = Consolidate All to Tabs
    windows-show-tabs = Show Tabs
    Tabs Position
      windows-tabs-position-top = Top
      windows-tabs-position-bottom = Bottom
      windows-tabs-position-left = Left
      windows-tabs-position-right = Right
  Workspace
    windows-hide-docks = Hide Panels
    _Recently Closed Docks
  -
  dialogs-brushes = Brushes
  dialogs-dynamics = Brush Settings (Dynamics)
  dialogs-mypaint-brushes = Mixer Brushes (MyPaint)
  dialogs-channels = Channels
  dialogs-fonts
  dialogs-buffers = Clipboard
  dialogs-colors = Color
  dialogs-gradients = Gradients
  dialogs-histogram = Histogram
  dialogs-undo-history = History
  dialogs-cursor = Info
  dialogs-layers = Layers
  dialogs-navigation = Navigator
  dialogs-tool-options = Options
  dialogs-paths = Paths
  dialogs-patterns = Patterns
  dialogs-palettes = Swatches
  dialogs-symmetry = Symmetry
  dialogs-tool-presets = Tool Presets
  dialogs-toolbox = Tools
  More Panels
    dialogs-sample-points = Color Samplers
    dialogs-indexed-palette = Color Table
    dialogs-images = Documents
    dialogs-document-history = Document History
    dialogs-templates = Templates
    dialogs-device-status = Device Status
    dialogs-error-console = Error Console
    dialogs-dashboard = Performance Dashboard
  -
  [Images]
  [Docks]
_Help
  help-help = GIMP Help...
  help-context-help = Context Help
  dialogs-tips = Tips
  -
  _User Manual
    [Table of Contents]
  _GIMP Online
  [Programming]
  Developer
    debug-gtk-inspector = GTK Inspector
    debug-mem-profile = Memory Profile
    debug-benchmark-projection = Benchmark Projection
    debug-show-image-graph = Show Image Graph
    debug-dump-keyboard-shortcuts = Dump Keyboard Shortcuts
    debug-dump-attached-data = Dump Attached Data
  -
  dialogs-welcome = Welcome Screen
  dialogs-about = About GIMP...
'''
# Rede de seguranca: caminhos que os plug-ins de fabrica procuram. Vazios, somem da tela; se faltarem, o GIMP trava.
RESERVA = {'_File':['Crea_te'], '_Edit':['Paste _as'], '_Image':['_Guides','Meta_data'], '_Layer':['Stac_k'],
 '_Colors':['_Auto','C_omponents','D_esaturate','_Map','_Tone Mapping','I_nfo'],
 'Filte_rs':['En_hance','_Distorts','_Light and Shadow','_Noise','Edge-De_tect','_Generic','C_ombine','_Artistic','_Decor','_Map',
   '_Web','An_imation','De_velopment/Plug-In _Examples','De_velopment/_Python-Fu','De_velopment/_Script-Fu'],
 '_Tools':[]}
SECOES = {'_Image':['Crop','Arrange'],'_Select':[], '_Edit':['Preferences'],'_Colors':['Modify'],'Filte_rs/_Light and Shadow':['Light','Shadow'],'_Colors/_Map':['Colormap']}
# Scripts .scm: caminho antigo -> novo
SCM = {'Colors/Map/[Colormap]':'Image/Mode','Filters/Decor':'Filters/Filter Gallery/[Galeria]','Filters/Artistic':'Filters/Filter Gallery/[Galeria]','Filters/Animation/':'Filters/Video/[Animacoes]',
 'Filters/Render/Noise':'Filters/Render/[Nuvens]','Filters/Render':'Filters/Render/Pattern','Select/[Modify]':'Select/Modify/[Modify]',
 'Filters/Light and Shadow/[Shadow]':'Layer/Layer Style/[Style]','Image/Guides':'View/Guides','Edit/Paste as':'Edit/Define Preset/[Preset]',
 'Layer/Stack':'Layer/Arrange/[Ordem]','Filters/Blur':'Filters/Blur/[Desfoques]','Filters/Development/Plug-In Examples':'File/Scripts/Examples'}

# ---- arvore a partir do texto
raiz = []; pilha = [(-1, raiz)]
linhas = [l for l in MENUS.replace('\\u00b0', '\u00b0').split('\n') if l.strip()]
EH_ACAO = re.compile(r'^[a-z][a-z0-9-]+( = .+)?$')
for i, l in enumerate(linhas):
    n = (len(l)-len(l.lstrip()))//2; t = l.strip()
    while pilha[-1][0] >= n: pilha.pop()
    pai = pilha[-1][1]
    if t == '-': pai.append(('sep',))
    elif t[0] == '[': pai.append(('sec', t[1:-1]))
    elif EH_ACAO.match(t): a, _, nome = t.partition(' = '); pai.append(('ac', a, nome))
    else: f = []; pai.append(('sub', t, f)); pilha.append((n, f))
acoes_validas = set(re.findall(r'app\.([a-z0-9-]+)', open(orig, encoding='utf-8').read()))
rcp = os.path.join(perfil, 'pluginrc'); rc = open(rcp, 'rb').read()
plugs = {m.decode() for m in re.findall(rb'\(proc-def "([^"]+)"', rc)}
usadas = {'plug-in-dbbrowser':'Procedure Browser', 'plug-in-plug-in-details':'Plug-In Browser', 'plug-in-gegl-filter-browser':'GEGL Filter Browser'}
def xml(f, d):
    p = '  '*d; o = []; grupo = []
    def fecha(nome=None):
        if grupo or nome:
            o.append(p+'<section>\n'+(f'{p}  <attribute name="section-name" translatable="no">{nome}</attribute>\n' if nome else '')+''.join(grupo)+p+'</section>\n'); grupo.clear()
    for x in f:
        if x[0] == 'sep': fecha()
        elif x[0] == 'sec': fecha(); fecha(escape(x[1]))
        elif x[0] == 'ac':
            if x[1] not in acoes_validas and x[1] not in plugs and x[1] != 'python-fu-color-lookup': print('  sem suporte nesta instalacao:', x[1]); continue
            if x[2]: usadas.setdefault(x[1], x[2])
            grupo.append(f'{p}  <item><attribute name="action">app.{x[1]}</attribute></item>\n')
        else: grupo.append(f'{p}  <submenu>\n{p}    <attribute name="label" translatable="no">{escape(x[1])}</attribute>\n{xml(x[2], d+2)}{p}  </submenu>\n')
    fecha(); return ''.join(o)
VISIVEL = {'_Light and Shadow':'Layer Effects', '_Generic':'Text Effects', '_Colors':'Plugins'}   # grupos fixos do motor GEGL, com nome apresentavel
def sub(nome, corpo):
    c = 'image-action' if nome == '_Colors' else 'filters-action'
    return (f'<submenu><attribute name="label" translatable="yes" context="{c}">{nome}</attribute>' if nome in VISIVEL else f'<submenu><attribute name="label" translatable="no">{nome}</attribute>')+corpo+'</submenu>\n'
def secs(k): return ''.join(f'<section><attribute name="section-name" translatable="no">{s}</attribute></section>' for s in SECOES.get(k, []))
def reserva(k):
    arv = {}
    for c in RESERVA[k]:
        d = arv
        for q in c.split('/'): d = d.setdefault(q, {})
    def mont(d, cam): return ''.join(sub(q, secs(cam+'/'+q)+mont(s, cam+'/'+q)) for q, s in d.items())
    return secs(k)+mont(arv, k)
corpo = ''
# menus que o GIMP procura pelo nome original: ficam com ele e so aparecem traduzidos para o nome da Adobe
CTX = {'_Window':('_Windows','windows-action'), 'Filte_r':('Filte_rs','filters-action')}
def rot(nome):
    o, c = CTX.get(nome, (nome, None))
    return f'<attribute name="label" translatable="yes" context="{c}">{o}</attribute>' if c else f'<attribute name="label" translatable="no">{o}</attribute>'
PLUGINS = '<section>'+''.join(f'<item><attribute name="action">app.{a}</attribute></item>' for a in ('plug-in-dbbrowser', 'plug-in-plug-in-details', 'plug-in-gegl-filter-browser'))+'</section>'
for _, nome, f in raiz:
    if nome == '_Window': corpo += sub('_Colors', PLUGINS)      # menu Plugins, entre View e Window, como no Photoshop
    corpo += f'    <submenu>\n      {rot(nome)}\n{xml(f, 3)}{"" if CTX.get(nome, (nome,))[0] not in RESERVA else "<section>"+reserva(CTX.get(nome, (nome,))[0])+"</section>"}    </submenu>\n'
for k in ('_Tools',): corpo += sub(k, '')      # vazios: ficam ocultos
ui = '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE interface SYSTEM "gtkuimanager.dtd">\n<!-- menus-adobe -->\n<interface>\n  <menu id="/image-menubar">\n'+corpo+'  </menu>\n</interface>\n'
ET.fromstring(ui.encode()); open(os.path.join(dados, 'menus', 'image-menu.ui'), 'w', encoding='utf-8', newline='\n').write(ui)
faltam = sorted(a for a in acoes_validas if 'app.'+a+'<' not in ui); print('Comandos fora dos menus:', faltam)

# ---- nomes: traducao "ingles da Adobe" para os comandos do programa
exe = None
for c in ('gimp-3.2.exe', 'gimp-3.0.exe', 'gimp-3.exe'):
    q = os.path.join(os.environ.get('GIMP_PREFIXO', os.path.join(dados, '..', '..', '..')), 'bin', c)
    if os.path.exists(q): exe = q; break
json_rot = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rotulos.json')
import json
CURTOS = json.load(open(json_rot.replace('rotulos.', 'rotulos_curtos.'), encoding='utf-8'))
import json; ROT = json.load(open(json_rot, encoding='utf-8'))      # acao -> "contexto|rotulo original"
e = {b'': b'Content-Type: text/plain; charset=UTF-8\nLanguage: en_US\n'}; semrot = []
for a, novo in usadas.items():
    if a in plugs: continue
    if a in ROT: e[(ROT[a][1:] if ROT[a][0] == '|' else ROT[a].replace('|', '\x04', 1)).encode()] = novo.encode()
    else: semrot.append(a)
    for k in CURTOS.get(a, []): e[(k[1:] if k[0] == '|' else k.replace('|', '\x04', 1)).encode()] = novo.encode()   # rotulo curto usado nos menus
e.update({k.encode(): v.encode() for k, v in json.load(open(json_rot.replace('rotulos', 'textos'), encoding='utf-8')).items()} if os.path.exists(json_rot.replace('rotulos', 'textos')) else {})
for o, novo in VISIVEL.items(): e[(('image-action' if o == '_Colors' else 'filters-action')+'\x04'+o).encode()] = novo.encode()
for novo, (o, c) in CTX.items(): e[(c+'\x04'+o).encode()] = novo.encode()
# nomes das abas dos paineis
PAINEIS = {'Toolbox':'Tools','Tool_box':'Tools','Undo _History':'History','FG/BG':'Color','FG/BG Color':'Color','Palettes':'Swatches','Tool Options':'Properties','Fonts':'Character','Undo History':'History','Undo':'History'}
for o, n in PAINEIS.items(): e[o.encode()] = n.encode()
print('Sem rotulo conhecido:', semrot)
def gravar(p, e):
    ks = sorted(e); n = len(ks); o = 28; t = o+8*n; pos = t+8*n; A = b''; T = b''
    for k in ks: T += struct.pack('<2I', len(k), pos+len(A)); A += k+b'\0'
    for k in ks: T += struct.pack('<2I', len(e[k]), pos+len(A)); A += e[k]+b'\0'
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(struct.pack('<7I', 0x950412de, 0, n, o, t, 0, 0)+T+A)
gravar(os.path.join(loc, 'en_US', 'LC_MESSAGES', 'gimp30.mo'), e); print('Nomes da Adobe:', len(e)-1)

orig_pl = {}
for b in re.split(rb'(?=\(proc-def ")', rc):
    m = re.match(rb'\(proc-def "([^"]+)"', b); a = m and m.group(1).decode()
    if a in usadas: orig_pl[[q for q in re.findall(rb'"((?:[^"\\]|\\.)*)"', b)][6]] = usadas[a].encode()
gravar(os.path.join(loc, 'en_US', 'LC_MESSAGES', 'gimp30-std-plug-ins.mo'), {b'': e[b''], **orig_pl})
# ---- plug-ins: tira o caminho antigo de quem ja esta posicionado e troca o rotulo
blocos = re.split(rb'(?=\(proc-def ")', rc); n = 0
for i, b in enumerate(blocos):
    m = re.match(rb'\(proc-def "([^"]+)"', b); a = m and m.group(1).decode()
    if a and a in ui and f'app.{a}<' in ui:
        b = re.sub(rb'(\s)\d+((?:\s*\(menu-path "[^"]*"\))+)', lambda m: m.group(1)+b'0', b, count=1)   # contador + caminhos
        if a in usadas:   # o rotulo e a 6a string depois do nome
            s = [q for q in re.finditer(rb'"(?:[^"\\]|\\.)*"', b)][6]
            b = b[:s.start()]+b'"'+usadas[a].encode()+b'"'+b[s.end():]
        blocos[i] = b; n += 1
    elif a and b'"<Image>/Filters/Development/Plug-In Examples"' in b: blocos[i] = b.replace(b'<Image>/Filters/Development/Plug-In Examples', b'<Image>/File/Scripts/Examples')
open(rcp, 'wb').write(b''.join(blocos)); print('Plug-ins reposicionados:', n)
resto = set(re.findall(rb'\(menu-path "(<Image>[^"]*)"', b''.join(blocos))); print('Restantes:', resto)

# ---- scripts
n = 0
for r, _, fs in os.walk(os.path.join(dados, 'scripts')):
    for f in fs:
        if f.endswith('.scm'):
            p = os.path.join(r, f); t = open(p, encoding='utf-8', newline='').read(); u = t
            for k, v in SCM.items(): u = u.replace(f'"<Image>/{k}"', f'"<Image>/{v}"')
            if u != t: open(p, 'w', encoding='utf-8', newline='').write(u); n += 1
print('Scripts reposicionados:', n)
