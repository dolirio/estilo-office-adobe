<#
  Aviso de atualizacao do kit. Roda ao entrar no Windows: so le tres arquivos e termina.
  Se uma atualizacao desfez o estilo de um programa, pergunta se deve refazer.
    -Espera N     espera N segundos antes (para nao atrasar a entrada no Windows)
    -SoMostrar    so escreve o resultado, sem abrir janela
#>
param([int]$Espera = 0, [switch]$SoMostrar)
$DADOS = Join-Path $env:LOCALAPPDATA "Kit365"
$estado = Join-Path $DADOS "instalado.json"; $recusas = Join-Path $DADOS "aviso-recusado.txt"
if (-not (Test-Path $estado)) { exit 0 }
if ($Espera) { Start-Sleep $Espera }
$e = Get-Content $estado -Raw -Encoding UTF8 | ConvertFrom-Json
# programa, pasta, arquivo que a atualizacao substitui, marca do kit, opcao do instalador
$itens = @(
  @("LibreOffice", $e.libreoffice, "share\config\soffice.cfg\modules\swriter\ui\notebookbar.ui", "msGrid", "-SoLibreOffice"),
  @("GIMP", $e.gimp, "share\gimp\3.0\menus\image-menu.ui", "python-fu-color-lookup", "-SoGimp"),
  @("darktable", $e.darktable, "share\locale\en_GB\LC_MESSAGES\darktable.mo", "Lightroom-layout", "-SoDarktable")
)
$ja = @(); if (Test-Path $recusas) { $ja = @(Get-Content $recusas -Encoding UTF8) }
$perdidos = @()
foreach ($i in $itens) {
  if (-not $i[1] -or -not (Test-Path -LiteralPath (Join-Path $i[1] "share"))) { continue }     # nao instalado, ou programa removido
  $f = Join-Path $i[1] $i[2]; $ass = "$($i[0])|sem-arquivo"
  if (Test-Path -LiteralPath $f) {
    try { if ([IO.File]::ReadAllText($f).Contains($i[3])) { continue } } catch { continue }     # em uso: ve na proxima vez
    $ass = "$($i[0])|" + [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes($f)))
  }
  if ($ja -contains $ass) { continue }         # a pessoa ja disse "Nao" para esta versao
  $perdidos += ,@($i[0], $i[4], $ass)
}
if ($SoMostrar) { if ($perdidos) { $perdidos | ForEach-Object { "desfeito: $($_[0])" } } else { "tudo certo" }; exit 0 }
if (-not $perdidos) { exit 0 }
$lista = @($perdidos | ForEach-Object { $_[0] }); $nomes = $lista -join ", "
if ($lista.Count -gt 1) { $nomes = ($lista[0..($lista.Count-2)] -join ", ") + " e " + $lista[-1] }
Add-Type -AssemblyName System.Windows.Forms
$txt = "Uma atualização desfez parte do estilo de: $nomes.`n`nReaplicar agora? Suas preferências não serão alteradas."
if ($nomes -match "GIMP") { $txt += "`n`nGIMP: abra e feche o programa uma vez antes de clicar em Sim." }
if ($nomes -match "LibreOffice") { $txt += "`n`nLibreOffice: o Windows vai pedir permissão." }
$dono = New-Object System.Windows.Forms.Form -Property @{ TopMost = $true }
$r = [System.Windows.Forms.MessageBox]::Show($dono, $txt, "Estilo Office + Adobe", "YesNo", "Question")
if ($r -eq "Yes") {
  Start-Process "$PSScriptRoot\REAPLICAR-WINDOWS.cmd" -ArgumentList (($perdidos | ForEach-Object { $_[1] }) -join " ")
} else { $ja + ($perdidos | ForEach-Object { $_[2] }) | Set-Content -Encoding UTF8 $recusas }
