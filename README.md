# Estilo Office + Adobe para programas livres

Deixa três programas gratuitos com o visual, os menus e os atalhos dos equivalentes pagos:

| Programa | Fica parecido com | Idioma |
|---|---|---|
| **LibreOffice** | Microsoft 365 (Word, Excel, PowerPoint) | português do Brasil |
| **GIMP 3** | Photoshop | inglês |
| **darktable 5** | Lightroom Classic | inglês |

![Ícones](fotos/icones.png)

![Writer, Calc e Impress](fotos/libreoffice.jpg)

## Instalar com a ajuda do Claude

Abra o Claude Code (no aplicativo ou no terminal) e peça:

> Instale neste computador o que está em https://github.com/dolirio/estilo-office-adobe

O arquivo [CLAUDE.md](CLAUDE.md) explica ao Claude o que verificar e como instalar.

## Instalar sem o Claude

1. Instale os programas que quiser usar: [LibreOffice](https://pt-br.libreoffice.org/), [GIMP](https://www.gimp.org/), [darktable](https://www.darktable.org/).
2. Abra cada um **uma vez** e feche.
3. Baixe este repositório (**Code › Download ZIP**) e extraia.
4. **Windows:** dois cliques em `INSTALAR-WINDOWS.cmd`. Aceite o pedido de permissão do Windows.
   **Linux:** `bash instalar-linux.sh`

Não é preciso instalar o Python no Windows: o instalador usa o que já vem no LibreOffice ou no GIMP.

## Desfazer

`RESTAURAR-WINDOWS.cmd` ou `bash instalar-linux.sh --restaurar`. As configurações voltam ao que eram antes da primeira instalação, inclusive mudanças que você tenha feito depois. O perfil atual do LibreOffice fica guardado ao lado, na pasta `user.antes-de-restaurar`. Seus documentos e o catálogo de fotos do darktable não são tocados.

## Depois de atualizar um programa

Os programas podem ser atualizados normalmente. A atualização desfaz o que fica na pasta do programa: as abas e a abertura do LibreOffice, os menus do GIMP e os nomes do darktable.

- **Windows:** um aviso aparece ao entrar no Windows quando isso acontece. Clique em **Sim** para refazer. Suas preferências não mudam. Também dá para usar `REAPLICAR-WINDOWS.cmd` a qualquer momento.
- **Linux:** rode o instalador de novo. Ele volta a aplicar também as preferências do kit.

O aviso é um atalho na pasta Inicializar do Windows: lê três arquivos do computador e termina. Não usa a internet. Para não ter o aviso, instale com `-SemAviso`.

## O que muda

- **LibreOffice:** abas na ordem e com os nomes do Office, visual claro do Microsoft 365, modelos padrão iguais aos do Word, Excel e PowerPoint, arquivos salvos em .docx/.xlsx/.pptx, atalhos do Office em português, abertura sem esperar a impressora de rede.
- **GIMP:** menus reorganizados e com os nomes do Photoshop, 86 ícones de ferramentas redesenhados, painéis, atalhos e tela de abertura. Traz o filtro **Image › Adjustments › Color Lookup**, que aplica LUTs `.cube` com prévia. Ponha as suas em uma pasta `LUTs` dentro da sua pasta de usuário.
- **darktable:** painéis na ordem e com os nomes do Lightroom Classic (Library, Develop, Basic, Color Grading...), atalhos e tela de abertura.
- **Atalhos no menu Iniciar** com ícones próprios: Word (LibreOffice), Excel (LibreOffice), PowerPoint (LibreOffice), Access (LibreOffice), Draw, Math, Photoshop (GIMP) e Lightroom (darktable).

## Opções

| Windows (`instalar-windows.ps1`) | Linux (`instalar-linux.sh`) | O que faz |
|---|---|---|
| `-Simular` | `--simular` | só mostra o que encontrou |
| `-Restaurar` | `--restaurar` | desfaz tudo |
| `-SoLibreOffice`, `-SoGimp`, `-SoDarktable` | `--so-libreoffice`, `--so-gimp`, `--so-darktable` | só um dos programas |
| `-SemAbas` | `--sem-abas` | não mexe na pasta do LibreOffice (sem administrador) |
| `-Reaplicar` | | refaz só o que uma atualização desfez, sem mexer nas preferências |
| `-SemAviso` | | não cria o aviso de atualização |
| `-SoAviso` | | só liga o aviso, sem instalar nada de novo |
| `-PastaLibreOffice C:\...` | | LibreOffice instalado em outra pasta |
| `-SemAtalhos` | `--sem-atalhos` | não cria os atalhos |
| `-AreaDeTrabalho` | `--area-de-trabalho` | também põe os atalhos na Área de Trabalho |
| `-SemFormatosOffice` | `--sem-formatos-office` | continua salvando em .odt, .ods e .odp |
| `-SemMenuClassico` | `--sem-menu-classico` | esconde a barra de menus clássica do Writer |
| `-Idioma en-US` | `--idioma en-US` | atalhos do Office em inglês e página Carta |

## O que foi testado

Windows 11 com LibreOffice 26.8, GIMP 3.2.8 e darktable 5.8. **A versão para Linux ainda não foi testada em um computador real.** Em Flatpak e Snap a pasta do programa é somente leitura: o estilo do GIMP e do darktable não é aplicado.

## Avisos

Projeto independente, sem ligação com Microsoft, Adobe, The Document Foundation, GIMP ou darktable. Os nomes citados pertencem aos seus donos e servem só para indicar a semelhança. Os ícones e as imagens de abertura foram desenhados para este projeto. Nenhum arquivo da Microsoft ou da Adobe está incluído.
