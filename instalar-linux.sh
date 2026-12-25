#!/usr/bin/env bash
# Kit Office 365 + Photoshop  -  Linux
# Deixa o LibreOffice parecido com o Microsoft 365, o GIMP 3 com o Photoshop e o darktable com o Lightroom Classic.
#
#   bash instalar-linux.sh                 instala tudo
#   bash instalar-linux.sh --restaurar     desfaz tudo (perfis, abas, menus e atalhos voltam ao original)
#   bash instalar-linux.sh --simular       so mostra o que encontrou e o que faria
# Outras opcoes:
#   --so-libreoffice | --so-gimp | --so-darktable   so um dos programas
#   --sem-abas                     nao mexe nas abas/menus da instalacao (dispensa sudo)
#   --sem-atalhos                  nao cria os atalhos "Word (LibreOffice)" etc.
#   --area-de-trabalho             tambem poe os atalhos na Area de Trabalho
#   --idioma en-US                 atalhos e pagina do Office em ingles (padrao pt-BR)
#   --sem-menu-classico            esconde a barra de menus classica do Writer
#   --sem-formatos-office          continua salvando em .odt/.ods/.odp
#   --sem-dependencias             nao oferece instalar fontes Carlito/Caladea e python3-uno
#   --forcar                       fecha LibreOffice/GIMP abertos sem perguntar
set -u
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NUCLEO="$KIT/nucleo"
DADOS="${XDG_DATA_HOME:-$HOME/.local/share}/kit365"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
TS="$(date +%Y%m%d-%H%M%S)"

RESTAURAR=0; SIMULAR=0; FAZ_LO=1; FAZ_GIMP=1; FAZ_DT=1; SEM_ABAS=0; SEM_ATALHOS=0; DESK=0; IDIOMA="pt-BR"
SEM_MENU=0; SEM_FMT=0; SEM_DEPS=0; FORCAR=0
while [ $# -gt 0 ]; do
  case "$1" in
    --restaurar) RESTAURAR=1 ;; --simular) SIMULAR=1 ;;
    --so-libreoffice) FAZ_GIMP=0; FAZ_DT=0 ;; --so-gimp) FAZ_LO=0; FAZ_DT=0 ;; --so-darktable) FAZ_LO=0; FAZ_GIMP=0 ;;
    --sem-abas) SEM_ABAS=1 ;; --sem-atalhos) SEM_ATALHOS=1 ;; --area-de-trabalho) DESK=1 ;;
    --idioma) IDIOMA="$2"; shift ;; --idioma=*) IDIOMA="${1#*=}" ;;
    --sem-menu-classico) SEM_MENU=1 ;; --sem-formatos-office) SEM_FMT=1 ;;
    --sem-dependencias) SEM_DEPS=1 ;; --forcar) FORCAR=1 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "opcao desconhecida: $1"; exit 1 ;;
  esac; shift
done

mkdir -p "$DADOS/logs" "$DADOS/backups"
LOG="$DADOS/logs/kit-$TS.log"
exec > >(tee -a "$LOG") 2>&1

C='\033[36m'; G='\033[32m'; Y='\033[33m'; R='\033[31m'; N='\033[0m'
titulo() { printf "\n${C}=== %s ===${N}\n" "$1"; }
info()   { printf "  %s\n" "$1"; }
bom()    { printf "  ${G}OK:${N} %s\n" "$1"; }
aviso()  { printf "  ${Y}AVISO:${N} %s\n" "$1"; }
erro()   { printf "  ${R}ERRO:${N} %s\n" "$1"; }

PY3="$(command -v python3 || true)"
[ -z "$PY3" ] && { erro "python3 nao encontrado. Instale o Python 3 e rode de novo."; exit 1; }

# ----------------------------------------------------------------- gerenciador de pacotes
PM=""
for p in apt-get dnf zypper pacman; do command -v "$p" >/dev/null && { PM="$p"; break; }; done
instalar_pacotes() {   # instalar_pacotes "debian..." "fedora..." "suse..." "arch..."
  local pk=""
  case "$PM" in apt-get) pk="$1";; dnf) pk="$2";; zypper) pk="$3";; pacman) pk="$4";; esac
  [ -z "$pk" ] && return 1
  info "instalando: $pk"
  case "$PM" in
    apt-get) sudo apt-get install -y $pk ;;
    dnf)     sudo dnf install -y $pk ;;
    zypper)  sudo zypper --non-interactive install $pk ;;
    pacman)  sudo pacman -S --needed --noconfirm $pk ;;
  esac
}
pergunta() { [ "$FORCAR" = 1 ] && return 0; read -r -p "  $1 [S/n] " r; [[ ! "$r" =~ ^[nN] ]]; }

# ----------------------------------------------------------------- 1. encontrar os programas
titulo "Procurando os programas"
LO_TIPO=""; LO_RAIZ=""; LO_SOFFICE=""; LO_PERFIL=""; LO_EXEC=""
for c in soffice libreoffice; do
  b="$(command -v $c 2>/dev/null || true)"
  if [ -n "$b" ]; then
    r="$(readlink -f "$b")"
    if [ "$(basename "$r")" = "soffice" ] || [ "$(basename "$r")" = "soffice.bin" ]; then LO_RAIZ="$(dirname "$(dirname "$r")")"; fi
    case "$r" in /snap/*) LO_TIPO="snap";; *) LO_TIPO="nativo";; esac
    LO_EXEC="$c"; break
  fi
done
if [ "$LO_TIPO" = "nativo" ] && [ -z "$LO_RAIZ" ]; then
  for d in /usr/lib/libreoffice /usr/lib64/libreoffice /usr/local/lib/libreoffice /opt/libreoffice*; do
    [ -x "$d/program/soffice" ] && { LO_RAIZ="$d"; }
  done
fi
if [ -z "$LO_TIPO" ] && command -v flatpak >/dev/null && flatpak info org.libreoffice.LibreOffice >/dev/null 2>&1; then
  LO_TIPO="flatpak"; LO_EXEC="flatpak run org.libreoffice.LibreOffice"
fi
case "$LO_TIPO" in
  nativo)  LO_SOFFICE="$LO_RAIZ/program/soffice"; LO_PERFIL="$CONF/libreoffice/4/user"; bom "LibreOffice (pacote do sistema) em $LO_RAIZ" ;;
  flatpak) LO_SOFFICE="/app/libreoffice/program/soffice"; LO_PERFIL="$HOME/.var/app/org.libreoffice.LibreOffice/config/libreoffice/4/user"
           bom "LibreOffice (Flatpak)"; aviso "no Flatpak a pasta do programa e somente leitura: as abas ficam no padrao (o resto funciona)" ;;
  snap)    LO_PERFIL="$HOME/snap/libreoffice/current/.config/libreoffice/4/user"
           aviso "LibreOffice instalado via Snap: o kit so cria os atalhos. Para o resto, use o pacote da distribuicao ou o Flatpak." ;;
  *)       [ "$FAZ_LO" = 1 ] && aviso "LibreOffice nao encontrado - essa parte sera pulada"; FAZ_LO=0 ;;
esac

GIMP_TIPO=""; GIMP_MENUS=""; GIMP_PERFIL=""; GIMP_EXEC=""
for c in gimp-3 gimp-3.0 gimp-3.2 gimp; do
  b="$(command -v $c 2>/dev/null || true)"
  if [ -n "$b" ]; then
    r="$(readlink -f "$b")"
    case "$r" in /snap/*) GIMP_TIPO="snap";; *) GIMP_TIPO="nativo";; esac
    GIMP_EXEC="$c"
    pre="$(dirname "$(dirname "$r")")"
    for m in "$pre/share/gimp/3.0/menus" /usr/share/gimp/3.0/menus /usr/local/share/gimp/3.0/menus; do
      [ -f "$m/image-menu.ui" ] && { GIMP_MENUS="$m"; break; }
    done
    [ "$GIMP_TIPO" = "nativo" ] && [ -z "$GIMP_MENUS" ] && { GIMP_TIPO=""; GIMP_EXEC=""; continue; }  # e o GIMP 2
    break
  fi
done
if [ -z "$GIMP_TIPO" ] && command -v flatpak >/dev/null && flatpak info org.gimp.GIMP >/dev/null 2>&1; then
  GIMP_TIPO="flatpak"; GIMP_EXEC="flatpak run org.gimp.GIMP"
fi
GIMP_BASE=""
case "$GIMP_TIPO" in
  nativo)  GIMP_BASE="$CONF/GIMP"; bom "GIMP (pacote do sistema), menus em $GIMP_MENUS" ;;
  flatpak) GIMP_BASE="$HOME/.var/app/org.gimp.GIMP/config/GIMP"; bom "GIMP (Flatpak)"
           aviso "no Flatpak a pasta do programa e somente leitura: o estilo do GIMP nao sera aplicado" ;;
  snap)    GIMP_BASE="$HOME/snap/gimp/current/.config/GIMP"; bom "GIMP (Snap)"; aviso "no Snap o estilo do GIMP nao sera aplicado" ;;
  *)       [ "$FAZ_GIMP" = 1 ] && aviso "GIMP 3 nao encontrado - essa parte sera pulada"; FAZ_GIMP=0 ;;
esac
if [ -n "$GIMP_BASE" ] && [ -d "$GIMP_BASE" ]; then
  GIMP_PERFIL="$(ls -d "$GIMP_BASE"/3.* 2>/dev/null | sort -V | tail -n1)"
fi
if [ "$FAZ_GIMP" = 1 ]; then
  if [ -n "$GIMP_PERFIL" ]; then info "perfil do GIMP: $GIMP_PERFIL"
  else aviso "o GIMP ainda nao foi aberto nenhuma vez: abra e feche o GIMP e rode o kit de novo para aplicar atalhos e paineis"; fi
fi

GIMP_RAIZ=""; [ -n "$GIMP_MENUS" ] && GIMP_RAIZ="$(cd "$GIMP_MENUS/../../../.." && pwd)"
DT_RAIZ=""; DT_PERFIL="$CONF/darktable"; b="$(command -v darktable 2>/dev/null || true)"
if [ -n "$b" ]; then r="$(readlink -f "$b")"; DT_RAIZ="$(dirname "$(dirname "$r")")"; fi
if [ "$FAZ_DT" = 1 ]; then
  if [ -z "$DT_RAIZ" ]; then aviso "darktable (pacote do sistema) nao encontrado - essa parte sera pulada"; FAZ_DT=0
  else bom "darktable em $DT_RAIZ"; [ -f "$DT_PERFIL/data.db" ] || { aviso "abra o darktable uma vez, feche e rode o kit de novo"; FAZ_DT=0; }; fi
fi

# Python com o modulo uno (para configurar o LibreOffice)
LO_PY=""
if [ "$FAZ_LO" = 1 ]; then
  if [ "$LO_TIPO" = "nativo" ]; then
    if [ -x "$LO_RAIZ/program/python" ]; then LO_PY="$LO_RAIZ/program/python"
    elif "$PY3" -c "import uno" 2>/dev/null; then LO_PY="$PY3"; fi
  elif [ "$LO_TIPO" = "flatpak" ]; then
    LO_PY="flatpak run --command=python3 org.libreoffice.LibreOffice"
  fi
fi

if [ "$SIMULAR" = 1 ]; then
  titulo "Simulacao (nada foi alterado)"
  info "LibreOffice: tipo=${LO_TIPO:-nenhum} raiz=${LO_RAIZ:--} perfil=${LO_PERFIL:--}"
  info "Python com uno: ${LO_PY:-nao encontrado (sera oferecido instalar)}"
  info "GIMP: tipo=${GIMP_TIPO:-nenhum} menus=${GIMP_MENUS:--} perfil=${GIMP_PERFIL:--}"
  info "Gerenciador de pacotes: ${PM:-nenhum}"
  info "Dados, backups e logs do kit: $DADOS"
  exit 0
fi

# ----------------------------------------------------------------- 2. fechar os programas
abertos=""
[ "$FAZ_LO" = 1 ] && pgrep -f "soffice" >/dev/null && abertos="LibreOffice"
[ "$FAZ_GIMP" = 1 ] && pgrep -f "gimp-[23]|/gimp( |$)" >/dev/null && abertos="$abertos GIMP"
if [ -n "$abertos" ]; then
  titulo "Programas abertos: $abertos"
  if [ "$FORCAR" = 1 ]; then r="f"; else read -r -p "  Feche-os (salve seus arquivos) e tecle ENTER, ou digite F para fecha-los agora: " r; fi
  if [[ "$r" =~ ^[fF] ]]; then pkill -f soffice.bin 2>/dev/null; pkill -f "gimp-[23]" 2>/dev/null; sleep 2; fi
fi

# copia que pode precisar de sudo
# passo em Python que grava na pasta do programa: usa sudo so quando precisa e devolve o perfil ao usuario
no_programa() {  # no_programa RAIZ PERFIL script args...
  local raiz="$1" perfil="$2"; shift 2
  if [ -w "$raiz/share" ]; then "$PY3" "$@"; else sudo "$PY3" "$@"; sudo chown -R "$(id -u):$(id -g)" "$perfil" "$DADOS"; fi
}
copiar() {  # copiar ORIGEM DESTINO
  if cp -f "$1" "$2" 2>/dev/null; then bom "trocado: $2"
  elif sudo cp -f "$1" "$2"; then bom "trocado (sudo): $2"
  else aviso "nao consegui trocar $2"; fi
}

APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
DESKDIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
LISTA="$DADOS/atalhos-criados.txt"

# =================================================================== RESTAURAR
if [ "$RESTAURAR" = 1 ]; then
  if [ "$FAZ_LO" = 1 ]; then
    titulo "Restaurando o LibreOffice"
    z="$DADOS/backups/libreoffice-perfil-original.zip"
    [ -f "$z" ] && "$PY3" "$NUCLEO/backup.py" restaurar "$z" "$LO_PERFIL" || aviso "backup original do perfil nao encontrado"
    for m in swriter scalc simpress; do
      o="$DADOS/originais/libreoffice/$m/notebookbar.ui"
      d="$LO_RAIZ/share/config/soffice.cfg/modules/$m/ui/notebookbar.ui"
      [ -f "$o" ] && [ -n "$LO_RAIZ" ] && grep -q msGrid "$d" 2>/dev/null && copiar "$o" "$d"
    done
    # depois de uma atualizacao os arquivos do programa ja sao os originais, e mais novos: so troca os nossos
    ABERTURA_NOSSA=0; [ -n "$LO_RAIZ" ] && grep -q "ProgressPosition=0,436" "$LO_RAIZ/program/sofficerc" 2>/dev/null && ABERTURA_NOSSA=1
    for f in intro.png intro-highres.png sofficerc; do
      o="$DADOS/originais/libreoffice/$f"; [ -f "$o" ] && [ -n "$LO_RAIZ" ] && [ "$ABERTURA_NOSSA" = 1 ] && copiar "$o" "$LO_RAIZ/program/$f"
    done
  fi
  if [ "$FAZ_GIMP" = 1 ]; then
    titulo "Restaurando o GIMP"
    if [ -n "$GIMP_RAIZ" ] && [ -n "$GIMP_PERFIL" ]; then
      no_programa "$GIMP_RAIZ" "$GIMP_PERFIL" "$KIT/gimp/instalar.py" --programa "$GIMP_RAIZ" --perfil "$GIMP_PERFIL" --backup "$DADOS/backups/gimp" --restaurar
    fi
  fi
  if [ "$FAZ_DT" = 1 ]; then
    titulo "Restaurando o darktable (o catalogo de fotos nao e tocado)"
    no_programa "$DT_RAIZ" "$DT_PERFIL" "$KIT/darktable/aplicar.py" --config "$DT_PERFIL" --programa "$DT_RAIZ" --backup "$DADOS/backups/darktable" --restaurar
  fi
  if [ -f "$LISTA" ]; then
    titulo "Removendo atalhos"
    while IFS= read -r f; do [ -f "$f" ] && rm -f "$f" && bom "removido: $f"; done < "$LISTA"
    rm -f "$LISTA"
    command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" 2>/dev/null
  fi
  titulo "Pronto - tudo voltou ao original"
  exit 0
fi

# =================================================================== DEPENDENCIAS
if [ "$SEM_DEPS" = 0 ] && [ -n "$PM" ]; then
  if [ "$FAZ_LO" = 1 ] && ! fc-list 2>/dev/null | grep -qiE "carlito|calibri"; then
    titulo "Fontes compativeis com o Office"
    info "Carlito e Caladea tem exatamente as medidas da Calibri e da Cambria: os documentos do Word ficam com a mesma paginacao."
    pergunta "Instalar as fontes Carlito e Caladea?" && instalar_pacotes \
      "fonts-crosextra-carlito fonts-crosextra-caladea" "google-carlito-fonts google-crosextra-caladea-fonts" \
      "google-carlito-fonts google-caladea-fonts" "ttf-carlito ttf-caladea"
  fi
  if [ "$FAZ_LO" = 1 ] && [ "$LO_TIPO" = "nativo" ] && [ -z "$LO_PY" ]; then
    titulo "Suporte a Python do LibreOffice"
    info "Para aplicar configuracoes, modelos e atalhos o kit precisa do modulo Python do LibreOffice."
    if pergunta "Instalar o pacote python3-uno (libreoffice-pyuno)?"; then
      instalar_pacotes "python3-uno" "libreoffice-pyuno" "libreoffice-pyuno" "libreoffice-fresh"
      "$PY3" -c "import uno" 2>/dev/null && LO_PY="$PY3"
    fi
  fi
fi

# =================================================================== INSTALAR: LIBREOFFICE
if [ "$FAZ_LO" = 1 ] && [ "$LO_TIPO" != "snap" ]; then
  titulo "LibreOffice: copia de seguranca do perfil"
  [ -f "$DADOS/backups/libreoffice-perfil-original.zip" ] || "$PY3" "$NUCLEO/backup.py" salvar "$LO_PERFIL" "$DADOS/backups/libreoffice-perfil-original.zip"
  "$PY3" "$NUCLEO/backup.py" salvar "$LO_PERFIL" "$DADOS/backups/libreoffice-perfil-$TS.zip"

  titulo "LibreOffice: configuracoes, modelos e atalhos do Office"
  if [ -n "$LO_PY" ]; then
    extra=()
    [ "$SEM_MENU" = 1 ] && extra+=(--sem-menu-classico)
    [ "$SEM_FMT" = 1 ] && extra+=(--sem-formatos-office)
    $LO_PY "$NUCLEO/lo_config.py" --soffice "$LO_SOFFICE" --idioma "$IDIOMA" ${extra[@]+"${extra[@]}"} || aviso "a configuracao terminou com erro (veja acima)"
  else
    aviso "sem Python com o modulo uno: pulei configuracoes, modelos e atalhos (instale python3-uno e rode de novo)"
  fi

  titulo "LibreOffice: visual do Microsoft 365"
  for q in $(seq 40); do pgrep -f soffice.bin >/dev/null || break; sleep 0.5; done
  if [ "$LO_TIPO" = "nativo" ] && [ -n "$LO_RAIZ" ] && [ "$SEM_ABAS" = 0 ]; then
    "$PY3" "$NUCLEO/lo_visual.py" --perfil "$LO_PERFIL" --programa "$LO_RAIZ/program" --originais "$DADOS/originais/libreoffice" --saida "$DADOS/gerado/libreoffice"
    for f in intro.png intro-highres.png sofficerc; do
      [ -f "$DADOS/gerado/libreoffice/$f" ] && copiar "$DADOS/gerado/libreoffice/$f" "$LO_RAIZ/program/$f"
    done
  else "$PY3" "$NUCLEO/lo_visual.py" --perfil "$LO_PERFIL"; fi

  if [ "$SEM_ABAS" = 0 ] && [ "$LO_TIPO" = "nativo" ] && [ -n "$LO_RAIZ" ]; then
    titulo "LibreOffice: abas iguais as do Word, Excel e PowerPoint"
    ger="$DADOS/gerado/libreoffice"
    "$PY3" "$NUCLEO/lo_abas.py" --lo-raiz "$LO_RAIZ" --originais "$DADOS/originais/libreoffice" --saida "$ger"
    for m in swriter scalc simpress; do
      dst="$LO_RAIZ/share/config/soffice.cfg/modules/$m/ui/notebookbar.ui"
      [ -f "$ger/$m/notebookbar.ui" ] && [ -f "$dst" ] && copiar "$ger/$m/notebookbar.ui" "$dst"
    done
  fi
fi

# =================================================================== INSTALAR: GIMP
if [ "$FAZ_GIMP" = 1 ] && [ -n "$GIMP_PERFIL" ]; then
  if [ -n "$GIMP_RAIZ" ]; then
    titulo "GIMP: menus, nomes, icones, paineis, atalhos e abertura no estilo do Photoshop"
    no_programa "$GIMP_RAIZ" "$GIMP_PERFIL" "$KIT/gimp/instalar.py" --programa "$GIMP_RAIZ" --perfil "$GIMP_PERFIL" --backup "$DADOS/backups/gimp"
  else
    aviso "nesta instalacao do GIMP (Flatpak/Snap) a pasta do programa e somente leitura; o estilo do GIMP nao foi aplicado"
  fi
fi
if [ "$FAZ_DT" = 1 ]; then
  titulo "darktable: layout, nomes, atalhos e abertura no estilo do Lightroom Classic"
  no_programa "$DT_RAIZ" "$DT_PERFIL" "$KIT/darktable/aplicar.py" --config "$DT_PERFIL" --programa "$DT_RAIZ" --backup "$DADOS/backups/darktable"
fi

# =================================================================== ATALHOS (.desktop)
if [ "$SEM_ATALHOS" = 0 ]; then
  titulo "Atalhos com nome do Office e do Photoshop"
  mkdir -p "$APPS"
  touch "$LISTA"
  mkdir -p "$DADOS/icones"; cp -f "$KIT"/icones/*.svg "$DADOS/icones/"
  icone() {  # icone NOME_NO_KIT ICONE_PADRAO -> usa icones/NOME.png|svg se existir
    for e in svg png; do [ -f "$DADOS/icones/$1.$e" ] && { echo "$DADOS/icones/$1.$e"; return; }; done
    echo "$2"
  }
  atalho() {  # atalho ARQ NOME DESCRICAO EXEC ICONE CATEGORIAS WMCLASS
    local f="$APPS/$1.desktop"
    cat > "$f" <<EOF
[Desktop Entry]
Type=Application
Name=$2
Comment=$3
Exec=$4
Icon=$5
Terminal=false
Categories=$6
StartupWMClass=$7
StartupNotify=true
EOF
    chmod +x "$f"; echo "$f" >> "$LISTA"; bom "$2"
    if [ "$DESK" = 1 ] && [ -d "$DESKDIR" ]; then
      cp -f "$f" "$DESKDIR/$1.desktop"; chmod +x "$DESKDIR/$1.desktop"
      command -v gio >/dev/null && gio set "$DESKDIR/$1.desktop" metadata::trusted true 2>/dev/null
      echo "$DESKDIR/$1.desktop" >> "$LISTA"
    fi
  }
  if [ -n "$LO_EXEC" ]; then
    atalho kit365-word       "Word (LibreOffice)"       "Editor de textos (LibreOffice Writer)" "$LO_EXEC --writer %U"  "$(icone writer libreoffice-writer)"       "Office;WordProcessor;"  libreoffice-writer
    atalho kit365-excel      "Excel (LibreOffice)"      "Planilhas (LibreOffice Calc)"          "$LO_EXEC --calc %U"    "$(icone calc libreoffice-calc)"        "Office;Spreadsheet;"    libreoffice-calc
    atalho kit365-powerpoint "PowerPoint (LibreOffice)" "Apresentacoes (LibreOffice Impress)"   "$LO_EXEC --impress %U" "$(icone impress libreoffice-impress)" "Office;Presentation;"   libreoffice-impress
    atalho kit365-access     "Access (LibreOffice)"     "Banco de dados (LibreOffice Base)"     "$LO_EXEC --base %U"    "$(icone base libreoffice-base)"       "Office;Database;"       libreoffice-base
  fi
  if [ -n "$GIMP_EXEC" ]; then
    atalho kit365-photoshop  "Photoshop (GIMP)"         "Editor de imagens (GIMP)"              "$GIMP_EXEC %U"         "$(icone gimp gimp)"                "Graphics;RasterGraphics;" gimp
  fi
  if [ -n "$DT_RAIZ" ] && [ "$FAZ_DT" = 1 ]; then
    atalho kit365-lightroom  "Lightroom (darktable)"    "Revelacao de fotos RAW (darktable)"    "darktable %U"          "$(icone darktable darktable)"           "Graphics;Photography;" darktable
  fi
  sort -u "$LISTA" -o "$LISTA"
  command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" 2>/dev/null
fi

titulo "Pronto!"
info "Abra o 'Word (LibreOffice)' pelo menu de aplicativos para ver o resultado."
info "Backups e registro em: $DADOS"
info "Para desfazer: bash instalar-linux.sh --restaurar"
info "Depois de atualizar o LibreOffice ou o GIMP, rode o kit de novo (as abas e menus voltam ao padrao na atualizacao)."
