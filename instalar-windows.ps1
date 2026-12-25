<#
  Kit Office 365 + Photoshop  -  Windows
  Deixa o LibreOffice parecido com o Microsoft 365, o GIMP 3 com o Photoshop e o darktable com o Lightroom Classic.

  Jeito mais facil: clique duas vezes em INSTALAR-WINDOWS.cmd (ou RESTAURAR-WINDOWS.cmd).

  Opcoes (PowerShell):
    .\instalar-windows.ps1                       instala tudo
    .\instalar-windows.ps1 -Restaurar            desfaz tudo (volta perfis, abas e menus originais)
    .\instalar-windows.ps1 -Simular              so mostra o que encontrou e o que faria
    -SoLibreOffice / -SoGimp / -SoDarktable      so um dos programas
    -SemAbas                                     nao mexe nas abas/menus da instalacao (dispensa administrador)
    -Reaplicar                                   depois de uma atualizacao: refaz so o que fica na pasta dos programas,
                                                 sem mexer nas suas preferencias
    -SoAviso                                     so liga o aviso de atualizacao, sem instalar nada de novo
    -SemAviso                                    nao cria o aviso que aparece quando uma atualizacao desfaz o estilo
    -SemAtalhos                                  nao cria os atalhos "Word (LibreOffice)" etc.
    -AreaDeTrabalho                              tambem poe os atalhos na Area de Trabalho
    -Idioma en-US                                atalhos e pagina do Office em ingles (padrao pt-BR)
    -SemMenuClassico                             esconde a barra de menus classica do Writer
    -SemFormatosOffice                           continua salvando em .odt/.ods/.odp
    -PastaLibreOffice C:\...                     LibreOffice instalado em outra pasta
    -Forcar                                      fecha LibreOffice/GIMP abertos sem perguntar
#>
[CmdletBinding()]
param(
  [switch]$Restaurar, [switch]$Simular, [switch]$SoLibreOffice, [switch]$SoGimp, [switch]$SoDarktable,
  [switch]$SemAbas, [switch]$SemAtalhos, [switch]$AreaDeTrabalho, [string]$Idioma = "pt-BR",
  [switch]$SemMenuClassico, [switch]$SemFormatosOffice, [switch]$Forcar,
  [switch]$Reaplicar, [switch]$SemAviso, [switch]$SoAviso, [string]$PastaLibreOffice
)
$ErrorActionPreference = "Stop"
$KIT    = $PSScriptRoot
$NUCLEO = Join-Path $KIT "nucleo"
$DADOS  = Join-Path $env:LOCALAPPDATA "Kit365"
$TS     = Get-Date -Format "yyyyMMdd-HHmmss"
$so = $SoLibreOffice -or $SoGimp -or $SoDarktable
$fazLO   = $SoLibreOffice -or -not $so
$fazGIMP = $SoGimp -or -not $so
$fazDT   = $SoDarktable -or -not $so
New-Item -ItemType Directory -Force (Join-Path $DADOS "logs") | Out-Null
try { Start-Transcript -Path (Join-Path $DADOS "logs\kit-$TS.log") | Out-Null } catch {}
$env:PYTHONIOENCODING = "utf-8"
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}

function Titulo($t) { Write-Host ""; Write-Host "=== $t ===" -ForegroundColor Cyan }
function Info($t)   { Write-Host "  $t" }
function Aviso($t)  { Write-Host "  AVISO: $t" -ForegroundColor Yellow }
function Bom($t)    { Write-Host "  OK: $t" -ForegroundColor Green }

# ----------------------------------------------------------------- 1. encontrar os programas
Titulo "Procurando os programas"
$loProg = $null
if ($PastaLibreOffice -and (Test-Path "$PastaLibreOffice\program\soffice.exe")) { $loProg = "$PastaLibreOffice\program" }
foreach ($k in "HKLM:\SOFTWARE\LibreOffice\UNO\InstallPath", "HKLM:\SOFTWARE\WOW6432Node\LibreOffice\UNO\InstallPath",
               "HKCU:\SOFTWARE\LibreOffice\UNO\InstallPath") {
  if ($loProg) { break }
  try { $v = (Get-ItemProperty $k -ErrorAction Stop)."(default)"; if ($v -and (Test-Path "$v\soffice.exe")) { $loProg = $v; break } } catch {}
}
if (-not $loProg) {
  foreach ($c in "$env:ProgramFiles\LibreOffice\program", "${env:ProgramFiles(x86)}\LibreOffice\program") {
    if (Test-Path "$c\soffice.exe") { $loProg = $c; break }
  }
}
$loRaiz = if ($loProg) { Split-Path $loProg } else { $null }
if ($loProg) { Bom "LibreOffice em $loRaiz" } elseif ($fazLO) { Aviso "LibreOffice nao encontrado - essa parte sera pulada"; $fazLO = $false }

$gimpExe = $null
$cands = @()
foreach ($base in "$env:LOCALAPPDATA\Programs", $env:ProgramFiles, ${env:ProgramFiles(x86)}) {
  if ($base -and (Test-Path $base)) { $cands += Get-ChildItem -Path $base -Directory -Filter "GIMP*" -ErrorAction SilentlyContinue }
}
foreach ($d in $cands) {
  $exe = Get-ChildItem (Join-Path $d.FullName "bin") -Filter "gimp-3*.exe" -ErrorAction SilentlyContinue |
         Where-Object { $_.Name -match '^gimp-3(\.\d+)?\.exe$' } | Sort-Object Name | Select-Object -First 1
  if ($exe) { $gimpExe = $exe.FullName; break }
}
$gimpRaiz = if ($gimpExe) { Split-Path (Split-Path $gimpExe) } else { $null }
$gimpMenus = if ($gimpRaiz) { Join-Path $gimpRaiz "share\gimp\3.0\menus" } else { $null }
$gimpPerfil = $null
if (Test-Path "$env:APPDATA\GIMP") {
  $gimpPerfil = Get-ChildItem "$env:APPDATA\GIMP" -Directory | Where-Object { $_.Name -match '^3\.\d+$' } |
                Sort-Object { [version]$_.Name } | Select-Object -Last 1 | ForEach-Object FullName
}
if ($gimpExe) { Bom "GIMP em $gimpRaiz" } elseif ($fazGIMP) { Aviso "GIMP 3 nao encontrado - essa parte sera pulada"; $fazGIMP = $false }
if ($fazGIMP -and -not $gimpPerfil) { Aviso "o GIMP ainda nao foi aberto nenhuma vez: abra e feche o GIMP e rode o kit de novo para aplicar atalhos e paineis" }
elseif ($gimpPerfil) { Info "perfil do GIMP: $gimpPerfil" }

$dtRaiz = $null
foreach ($base in "$env:LOCALAPPDATA\Programs", $env:ProgramFiles) { if (-not $dtRaiz -and (Test-Path "$base\darktable\bin\darktable.exe")) { $dtRaiz = "$base\darktable" } }
$dtPerfil = Join-Path $env:LOCALAPPDATA "darktable"
if ($dtRaiz) { Bom "darktable em $dtRaiz" } elseif ($fazDT) { Aviso "darktable nao encontrado - essa parte sera pulada"; $fazDT = $false }
if ($fazDT -and -not (Test-Path "$dtPerfil\data.db")) { Aviso "o darktable ainda nao foi aberto nenhuma vez: abra, feche e rode o kit de novo"; $fazDT = $false }

$py = $null
if ($loProg -and (Test-Path "$loProg\python.exe")) { $py = "$loProg\python.exe" }
elseif ($gimpRaiz -and (Test-Path "$gimpRaiz\bin\python.exe")) { $py = "$gimpRaiz\bin\python.exe" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $py = "py" }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = "python" }
if (-not $py) { Write-Host "Nao achei Python (nem o do LibreOffice). Instale o LibreOffice ou o Python 3." -ForegroundColor Red; exit 1 }
$loPerfil = Join-Path $env:APPDATA "LibreOffice\4\user"

if ($Simular) {
  Titulo "Simulacao (nada foi alterado)"
  Info "Python usado: $py"
  Info "Perfil do LibreOffice: $loPerfil  (existe: $(Test-Path $loPerfil))"
  Info "Abas a trocar: $loRaiz\share\config\soffice.cfg\modules\{swriter,scalc,simpress}\ui\notebookbar.ui"
  Info "Menus do GIMP: $gimpMenus\image-menu.ui"
  Info "Dados, backups e logs do kit: $DADOS"
  try { Stop-Transcript | Out-Null } catch {}
  exit 0
}

# ----------------------------------------------------------------- 2. fechar os programas
$abertos = @()
if ($fazLO)   { $abertos += Get-Process -Name soffice, soffice.bin -ErrorAction SilentlyContinue }
if ($fazGIMP) { $abertos += Get-Process | Where-Object { $_.Name -match '^gimp' } }
if ($fazDT)   { $abertos += Get-Process -Name darktable -ErrorAction SilentlyContinue }
if ($abertos -and -not $SoAviso) {
  Titulo "Programas abertos"
  $abertos | Select-Object -Unique Name | ForEach-Object { Info $_.Name }
  if (-not $Forcar) {
    $r = Read-Host "  Feche-os (salve seus arquivos) e tecle ENTER, ou digite F para fecha-los agora"
    if ($r -match '^[fF]') { $abertos | Stop-Process -Force -ErrorAction SilentlyContinue }
  } else { $abertos | Stop-Process -Force -ErrorAction SilentlyContinue }
  Start-Sleep 2
  $aindaAbertos = @($abertos | Where-Object { Get-Process -Id $_.Id -ErrorAction SilentlyContinue })
  if ($aindaAbertos) {
    Write-Host "  Ainda ha programas abertos ($(($aindaAbertos | Select-Object -Unique -ExpandProperty Name) -join ', ')). Nada foi alterado; feche-os e rode de novo." -ForegroundColor Red
    try { Stop-Transcript | Out-Null } catch {}
    exit 1
  }
}

# roda um passo que grava dentro da pasta do programa; pede administrador so quando a pasta exige
function PyPrograma($raiz, $lista) {
  $teste = Join-Path $raiz "share\kit365-teste.tmp"; $pode = $true
  try { Set-Content $teste "x" -ErrorAction Stop; Remove-Item $teste } catch { $pode = $false }
  if ($pode) { Py @lista; return }
  Info "A pasta $raiz pede permissao de administrador (UAC)."
  $saida = Join-Path $DADOS "logs\admin-$TS.log"
  $linha = "`$env:PYTHONIOENCODING='utf-8'; & '$py' " + (($lista | ForEach-Object { "'" + $_ + "'" }) -join " ") + " *> '$saida'; exit `$LASTEXITCODE"
  $b64 = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($linha))
  try { $p = Start-Process powershell -Verb RunAs -Wait -PassThru -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -EncodedCommand $b64"; if (Test-Path $saida) { Get-Content $saida | Write-Host }; if ($p.ExitCode) { Aviso "o passo terminou com codigo $($p.ExitCode)" } }
  catch { Aviso "permissao negada. Rode de novo e aceite o UAC." }
}
function EsperaLO { foreach ($q in 1..40) { if (Get-Process -Name soffice.bin -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 500 } else { break } } }

function Py { & $py @args; if ($LASTEXITCODE) { Aviso "o passo terminou com codigo $LASTEXITCODE" } }

# copias que precisam de administrador ficam numa lista e rodam todas de uma vez (um unico aviso do UAC)
$copiasAdmin = New-Object System.Collections.ArrayList
function Copiar($de, $para) {
  try {
    Copy-Item -LiteralPath $de -Destination $para -Force -ErrorAction Stop; Bom "trocado: $para"
  } catch [System.UnauthorizedAccessException] { [void]$copiasAdmin.Add(@($de, $para)) }
    catch { if ("$_" -match "negado|denied") { [void]$copiasAdmin.Add(@($de, $para)) } else { Aviso "$_" } }
}
function CopiarComoAdmin {
  if ($copiasAdmin.Count -eq 0) { return }
  Titulo "Permissao de administrador"
  Info "Os arquivos da instalacao ficam em Arquivos de Programas. O Windows vai pedir permissao (UAC)."
  $s = Join-Path $DADOS "copiar-admin.ps1"
  ($copiasAdmin | ForEach-Object { "Copy-Item -LiteralPath '$($_[0])' -Destination '$($_[1])' -Force" }) | Set-Content -Encoding UTF8 $s
  try {
    $p = Start-Process powershell -Verb RunAs -Wait -PassThru -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$s`""
    if ($p.ExitCode -eq 0) { $copiasAdmin | ForEach-Object { Bom "trocado: $($_[1])" } } else { Aviso "a copia como administrador falhou" }
  } catch { Aviso "permissao negada; abas/menus nao foram trocados. Rode de novo e aceite o UAC." }
  $copiasAdmin.Clear()
}

# aviso de atualizacao: um resumo do que foi instalado, uma copia do kit e um atalho na inicializacao do Windows
$estado     = Join-Path $DADOS "instalado.json"
$avisoLnk   = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Startup\Kit365 - verificar atualizacoes.lnk"
function LerEstado { $h = @{}; if (Test-Path $estado) { try { (Get-Content $estado -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $h[$_.Name] = $_.Value } } catch {} }; return $h }
function GravarEstado($h) { if ($h.Count) { $h | ConvertTo-Json | Set-Content -Encoding UTF8 $estado } elseif (Test-Path $estado) { Remove-Item $estado } }
function TemMarca($arq, $marca) { (Test-Path -LiteralPath $arq) -and [IO.File]::ReadAllText($arq).Contains($marca) }

$atalhosLista = Join-Path $DADOS "atalhos-criados.txt"
$menuIniciar  = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
$desk         = [Environment]::GetFolderPath("Desktop")

# =================================================================== RESTAURAR
if ($Restaurar) {
  if ($fazLO) {
    Titulo "Restaurando o LibreOffice"
    EsperaLO
    # depois de uma atualizacao os arquivos do programa ja sao os originais, e mais novos: so troca os que ainda sao do kit
    $z = Join-Path $DADOS "backups\libreoffice-perfil-original.zip"
    if (Test-Path $z) { Py "$NUCLEO\backup.py" 'restaurar' $z $loPerfil } else { Aviso "backup original do perfil nao encontrado" }
    foreach ($m in "swriter", "scalc", "simpress") {
      $o = Join-Path $DADOS "originais\libreoffice\$m\notebookbar.ui"
      $d = Join-Path $loRaiz "share\config\soffice.cfg\modules\$m\ui\notebookbar.ui"
      if ((Test-Path $o) -and (TemMarca $d "msGrid")) { Copiar $o (Join-Path $loRaiz "share\config\soffice.cfg\modules\$m\ui\notebookbar.ui") }
    }
    $abertura = TemMarca (Join-Path $loProg "soffice.ini") "ProgressPosition=0,436"
    foreach ($f in "intro.png", "intro-highres.png", "soffice.ini") {
      $o = Join-Path $DADOS "originais\libreoffice\$f"
      if ($abertura -and (Test-Path $o)) { Copiar $o (Join-Path $loProg $f) }
    }
  }
  if ($fazGIMP) {
    Titulo "Restaurando o GIMP"
    if ($gimpPerfil) { PyPrograma $gimpRaiz @("$KIT\gimp\instalar.py", "--programa", $gimpRaiz, "--perfil", $gimpPerfil, "--backup", "$DADOS\backups\gimp", "--restaurar") }
  }
  if ($fazDT) {
    Titulo "Restaurando o darktable (o catalogo de fotos nao e tocado)"
    PyPrograma $dtRaiz @("$KIT\darktable\aplicar.py", "--config", $dtPerfil, "--programa", $dtRaiz, "--backup", "$DADOS\backups\darktable", "--restaurar")
  }
  CopiarComoAdmin
  if (Test-Path $atalhosLista) {
    Titulo "Removendo atalhos"
    # com -SoLibreOffice etc. so saem os atalhos daquele programa
    $sai = @(); if ($fazLO) { $sai += "(LibreOffice)" }; if ($fazGIMP) { $sai += "(GIMP)" }; if ($fazDT) { $sai += "(darktable)" }
    $fica = @(Get-Content $atalhosLista | Where-Object { $_ } | ForEach-Object {
      $c = $_; if ($sai | Where-Object { $c.Contains($_) }) { if (Test-Path -LiteralPath $c) { Remove-Item -LiteralPath $c -Force; Write-Host "  OK: removido: $c" -ForegroundColor Green } } else { $c }
    })
    if ($fica) { $fica | Set-Content -Encoding UTF8 $atalhosLista } else { Remove-Item $atalhosLista }
  }
  $h = LerEstado; if ($fazLO) { $h.Remove("libreoffice") }; if ($fazGIMP) { $h.Remove("gimp") }; if ($fazDT) { $h.Remove("darktable") }
  GravarEstado $h
  if ($h.Count -eq 0 -and (Test-Path $avisoLnk)) { Remove-Item $avisoLnk -Force; Bom "aviso de atualizacao removido" }
  Titulo "Pronto - o estilo foi desfeito"
  try { Stop-Transcript | Out-Null } catch {}
  exit 0
}

# =================================================================== INSTALAR
New-Item -ItemType Directory -Force (Join-Path $DADOS "backups") | Out-Null
if ($SoAviso) {      # anota so os programas que ja estao com o estilo
  $SemAtalhos = $true; $Reaplicar = $false; $SemAviso = $false
  $temLO = $fazLO -and (TemMarca "$loRaiz\share\config\soffice.cfg\modules\swriter\ui\notebookbar.ui" "msGrid")
  $temGIMP = $fazGIMP -and (TemMarca "$gimpMenus\image-menu.ui" "python-fu-color-lookup")
  $temDT = $fazDT -and (TemMarca "$dtRaiz\share\locale\en_GB\LC_MESSAGES\darktable.mo" "Lightroom-layout")
  $fazLO = $fazGIMP = $fazDT = $false
}
$soProg = @(); if ($Reaplicar) { $soProg = @("--so-programa"); $SemAtalhos = $true; Info "Modo reaplicar: suas preferencias nao sao alteradas." }

if ($fazLO -and -not $Reaplicar) {
  Titulo "LibreOffice: copia de seguranca do perfil"
  $orig = Join-Path $DADOS "backups\libreoffice-perfil-original.zip"
  if (-not (Test-Path $orig)) { Py "$NUCLEO\backup.py" 'salvar' $loPerfil $orig }
  Py "$NUCLEO\backup.py" 'salvar' $loPerfil (Join-Path $DADOS "backups\libreoffice-perfil-$TS.zip")
  # guarda a original e as 2 mais recentes
  Get-ChildItem (Join-Path $DADOS "backups") -Filter "libreoffice-perfil-2*.zip" | Sort-Object Name -Descending | Select-Object -Skip 2 | Remove-Item -Force

  Titulo "LibreOffice: configuracoes, modelos e atalhos do Office"
  $a = @("$NUCLEO\lo_config.py", "--soffice", "$loProg\soffice.exe", "--idioma", $Idioma)
  if ($SemMenuClassico)   { $a += "--sem-menu-classico" }
  if ($SemFormatosOffice) { $a += "--sem-formatos-office" }
  if (-not (Test-Path "$loProg\python.exe")) {
    Aviso "este LibreOffice nao tem python.exe (componente 'Python-UNO'); pulei configuracoes e modelos"
  } else { Py @a }

}
if ($fazLO) {
  Titulo "LibreOffice: visual do Microsoft 365"
  EsperaLO
  $lv = Join-Path $DADOS "gerado\libreoffice"
  Py "$NUCLEO\lo_visual.py" "--perfil" $loPerfil "--programa" $loProg "--originais" (Join-Path $DADOS "originais\libreoffice") "--saida" $lv @soProg
  if (-not $SemAbas) { foreach ($f in "intro.png", "intro-highres.png", "soffice.ini") { if (Test-Path "$lv\$f") { Copiar "$lv\$f" (Join-Path $loProg $f) } } }

  if (-not $SemAbas) {
    Titulo "LibreOffice: abas iguais as do Word, Excel e PowerPoint"
    $ger = Join-Path $DADOS "gerado\libreoffice"
    Py "$NUCLEO\lo_abas.py" "--lo-raiz" $loRaiz "--originais" (Join-Path $DADOS "originais\libreoffice") "--saida" $ger
    foreach ($m in "swriter", "scalc", "simpress") {
      $n = Join-Path $ger "$m\notebookbar.ui"
      if (Test-Path $n) { Copiar $n (Join-Path $loRaiz "share\config\soffice.cfg\modules\$m\ui\notebookbar.ui") }
    }
  }
}

if ($fazGIMP -and $gimpPerfil) {
  Titulo "GIMP: menus, nomes, icones, paineis, atalhos e abertura no estilo do Photoshop"
  PyPrograma $gimpRaiz (@("$KIT\gimp\instalar.py", "--programa", $gimpRaiz, "--perfil", $gimpPerfil, "--backup", "$DADOS\backups\gimp") + $soProg)
}
if ($fazDT) {
  Titulo "darktable: layout, nomes, atalhos e abertura no estilo do Lightroom Classic"
  PyPrograma $dtRaiz (@("$KIT\darktable\aplicar.py", "--config", $dtPerfil, "--programa", $dtRaiz, "--backup", "$DADOS\backups\darktable") + $soProg)
}
CopiarComoAdmin

# ----------------------------------------------------------------- atalhos
if (-not $SemAtalhos) {
  Titulo "Atalhos e icones"
  # os icones sao copiados para uma pasta fixa: a pasta do kit pode ser apagada depois
  $icones = Join-Path $DADOS "icones"; New-Item -ItemType Directory -Force $icones | Out-Null; Copy-Item (Join-Path $KIT "icones\*.ico") $icones -Force
  $itens = @()
  if ($loProg -and $fazLO) {
    $itens += ,@("Word (LibreOffice)",       "$loProg\swriter.exe",  "writer",  "Editor de textos (LibreOffice Writer)")
    $itens += ,@("Excel (LibreOffice)",      "$loProg\scalc.exe",    "calc",    "Planilhas (LibreOffice Calc)")
    $itens += ,@("PowerPoint (LibreOffice)", "$loProg\simpress.exe", "impress", "Apresentacoes (LibreOffice Impress)")
    if (Test-Path "$loProg\sbase.exe") { $itens += ,@("Access (LibreOffice)", "$loProg\sbase.exe", "base", "Banco de dados (LibreOffice Base)") }
    if (Test-Path "$loProg\sdraw.exe") { $itens += ,@("Draw (LibreOffice)",   "$loProg\sdraw.exe", "draw", "Desenhos e diagramas (LibreOffice Draw)") }
    if (Test-Path "$loProg\smath.exe") { $itens += ,@("Math (LibreOffice)",   "$loProg\smath.exe", "math", "Formulas (LibreOffice Math)") }
  }
  if ($gimpExe -and $fazGIMP) { $itens += ,@("Photoshop (GIMP)", $gimpExe, "gimp", "Editor de imagens (GIMP)") }
  if ($dtRaiz -and $fazDT) { $itens += ,@("Lightroom (darktable)", "$dtRaiz\bin\darktable.exe", "darktable", "Revelacao de fotos RAW (darktable)") }
  $ws = New-Object -ComObject WScript.Shell
  $criados = @(); if (Test-Path $atalhosLista) { $criados = @(Get-Content $atalhosLista) }
  foreach ($i in $itens) {
    $icone = Join-Path $icones "$($i[2]).ico"; if (Test-Path $icone) { $icone += ",0" } else { $icone = "$($i[1]),0" }
    $destinos = @($menuIniciar); if ($AreaDeTrabalho -or (Test-Path (Join-Path $desk "$($i[0]).lnk"))) { $destinos += $desk }
    foreach ($d in $destinos) {
      $lnk = Join-Path $d "$($i[0]).lnk"
      $l = $ws.CreateShortcut($lnk)
      $l.TargetPath = $i[1]; $l.IconLocation = $icone; $l.Description = $i[3]; $l.WorkingDirectory = Split-Path $i[1]
      $l.Save(); $criados += $lnk
      Bom "$($i[0])  ->  $d"
    }
  }
  $criados | Select-Object -Unique | Set-Content -Encoding UTF8 $atalhosLista
}

# ----------------------------------------------------------------- aviso de atualizacao
if ($SoAviso) { $fazLO = $temLO; $fazGIMP = $temGIMP; $fazDT = $temDT }
$h = LerEstado
if ($fazLO -and -not $SemAbas) { $h["libreoffice"] = $loRaiz }
if ($fazGIMP -and $gimpPerfil) { $h["gimp"] = $gimpRaiz }
if ($fazDT) { $h["darktable"] = $dtRaiz }
GravarEstado $h
if (-not $Reaplicar) {
  if ($SemAviso) { if (Test-Path $avisoLnk) { Remove-Item $avisoLnk -Force } }
  elseif ($h.Count) {
    Titulo "Aviso de atualizacao"
    $fixo = Join-Path $DADOS "kit"      # copia fixa: a pasta baixada pode ser apagada depois
    if ($KIT -ne $fixo) { & robocopy $KIT $fixo /MIR /XD .git fotos __pycache__ /NFL /NDL /NJH /NJS /NP | Out-Null; $global:LASTEXITCODE = 0 }
    New-Item -ItemType Directory -Force (Split-Path $avisoLnk) | Out-Null
    $l = (New-Object -ComObject WScript.Shell).CreateShortcut($avisoLnk)
    $l.TargetPath = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
    $l.Arguments = "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$fixo\verificar.ps1`" -Espera 60"
    $l.WindowStyle = 7; $l.Description = "Avisa quando uma atualizacao desfaz o estilo do LibreOffice, GIMP ou darktable"; $l.WorkingDirectory = $fixo
    $l.Save(); Bom "verificacao ao entrar no Windows (para nao usar: -SemAviso)"
  }
}

Titulo "Pronto!"
Info "Abra o 'Word (LibreOffice)' pelo menu Iniciar para ver o resultado."
Info "Backups e registro em: $DADOS"
Info "Para desfazer: RESTAURAR-WINDOWS.cmd"
Info "Se uma atualizacao desfizer o estilo, use REAPLICAR-WINDOWS.cmd (com o aviso ligado, basta clicar em Sim)."
try { Stop-Transcript | Out-Null } catch {}
