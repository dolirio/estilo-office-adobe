# Guia para o Claude: instalar este repositório no computador do usuário

Este repositório altera o visual e as configurações do LibreOffice (como Microsoft 365), do GIMP 3 (como Photoshop) e do darktable (como Lightroom Classic). O instalador faz tudo; não reescreva os passos à mão. Fale com o usuário no idioma dele.

## Antes de instalar
1. Clone ou baixe o repositório numa pasta comum do usuário (ex.: `~/estilo-office-adobe`), não em AppData nem em pasta temporária.
2. Rode a simulação, que não altera nada:
   - Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar-windows.ps1 -Simular`
   - Linux: `bash instalar-linux.sh --simular`
3. Diga ao usuário quais programas foram encontrados. Se faltar algum que ele queira, pergunte antes de instalar.
4. Cada programa precisa ter sido aberto **uma vez** (para criar o perfil) e estar **fechado** agora. Peça ao usuário que salve e feche. Não use `-Forcar` sem ele concordar: isso fecha programas com trabalho não salvo.
5. Avise que no Windows vai aparecer um pedido de permissão (UAC) para o LibreOffice, e que só o usuário pode aceitar. O pedido expira em cerca de 2 minutos. No Linux será pedida a senha do `sudo`: o usuário deve rodar o comando no terminal dele.
6. Avise que, no Windows, a instalação cria um atalho na pasta Inicializar. Ele verifica, ao entrar no Windows, se uma atualização desfez o estilo. Se o usuário não quiser, use `-SemAviso`.

## Instalar
- Windows: `INSTALAR-WINDOWS.cmd` (espera uma tecla no fim) ou `powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar-windows.ps1`
- Linux: `bash instalar-linux.sh`
- Um programa só: `-SoLibreOffice`, `-SoGimp`, `-SoDarktable` (Linux: `--so-...`). Demais opções no README.

**Atenção no aplicativo do Claude para Windows (versão da Microsoft Store):** comandos rodados pelo agente podem gravar em uma cópia virtual do AppData, e os programas não veem a mudança. Rode o instalador no painel Terminal do aplicativo, ou peça ao usuário que dê dois cliques em `INSTALAR-WINDOWS.cmd`.

## Conferir
- Leia o registro mais recente em `%LOCALAPPDATA%\Kit365\logs` (Linux: `~/.local/share/kit365/logs`) e procure linhas `AVISO`.
- Peça ao usuário que abra **Word (LibreOffice)**, **Photoshop (GIMP)** e **Lightroom (darktable)** no menu Iniciar. Sinais de sucesso: abas "Página Inicial", "Inserir", "Desenhar"...; barra de menus File, Edit, Image, Layer, Type...; módulos "Library" e "Develop".
- A primeira abertura do GIMP depois da instalação demora mais.

## Problemas comuns
| Sintoma | O que fazer |
|---|---|
| "permissao negada" ou abas antigas no Word | O UAC foi recusado ou expirou. Rode de novo com `-SoLibreOffice`. |
| Abas, menus ou nomes voltaram ao padrão | O programa foi atualizado. No Windows, use `REAPLICAR-WINDOWS.cmd`: refaz só o necessário e preserva as preferências. No GIMP, abra e feche uma vez antes. No Linux, rode o instalador de novo. |
| "Abra o ... uma vez" | O perfil ainda não existe. Abra e feche o programa. |
| Quer voltar atrás | `RESTAURAR-WINDOWS.cmd` ou `--restaurar`. Avise que mudanças de configuração feitas depois da instalação também se perdem; documentos e fotos não. |

## Estrutura
- `nucleo/`: LibreOffice. `lo_config.py` (configurações, modelos e atalhos, via UNO), `lo_visual.py` (cores e abertura), `lo_abas.py` (abas)
- `gimp/`: `instalar.py`, `menus_adobe.py` (menus e nomes), `icones/`, `color-lookup/` (filtro de LUT; código C em `lut3d.c`)
- `darktable/`: `aplicar.py` (nomes, painéis, atalhos), `user.css` (visual)
- `verificar.ps1`: aviso de atualização do Windows (`-SoMostrar` escreve o resultado sem abrir janela)
- `icones/`: ícones dos atalhos; `desenhar.py` recria os SVG
- Cópias de segurança: `%LOCALAPPDATA%\Kit365` ou `~/.local/share/kit365`. Nunca apague.

A parte de Linux ainda não foi testada em um computador real. Se algo falhar lá, leia o erro, corrija o script local e conte ao usuário o que mudou.
