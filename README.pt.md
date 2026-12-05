# CeroRastro

[English](README.md) · [Español](README.es.md) · **Português** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md)

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**Desinstale sem deixar rastros.**

![CeroRastro](assets/screenshot-pt.png)

CeroRastro é um desinstalador profundo para Windows. O desinstalador oficial de
um programa costuma ir embora sem recolher tudo: ficam pastas, chaves do
registro, serviços, tarefas agendadas, regras de firewall e atalhos. O
CeroRastro executa esse desinstalador, encontra o que ele deixou e mostra a
lista completa antes de apagar qualquer coisa. O que você confirma desaparece
para sempre.

Sem quarentena. Sem backup. Sem restauração. Sem processos em segundo plano.

## A ideia

Apagar de verdade, mas nunca às cegas.

Antes de cada exclusão você vê exatamente o que vai desaparecer, com caixas de
seleção para manter o que quiser. A confirmação final é um simples sim ou não.
Nada de «itens otimizados» que você não pediu nem de limpezas silenciosas.

## O que ele faz

### Programas

- Lista todos os programas de desktop registrados no Windows: 64 bits, 32 bits
  e usuário atual.
- A lista é atualizada sozinha a cada poucos segundos, sem reiniciar o app.
- Busca por nome ou editor.
- Desinstala por completo:
  1. Executa o desinstalador oficial.
  2. Procura pastas, chaves do registro, serviços, tarefas, regras de firewall e
     atalhos que tenham ficado.
  3. Mostra uma prévia com caixas de seleção.
  4. Pede uma confirmação simples.
  5. Apaga definitivamente o que você selecionou.
- Inclui **Restos de um programa…** para limpar o que deixou um programa que
  você já desinstalou e que por isso não aparece mais na lista.
- Limpa entradas mortas do PATH do usuário e do sistema: se uma entrada aponta
  para uma pasta que não existe mais, remove apenas esse segmento e deixa o
  resto intacto.

### Limpeza

14 categorias, todas opcionais e com o espaço que ocupam visível antes de
apagar:

- Temporários do usuário e do Windows.
- Cache de navegadores (sem senhas, histórico nem favoritos).
- Caches do Discord, Slack, Teams e Spotify (sem mensagens nem contas).
- Cache de gráficos do DirectX, NVIDIA e AMD.
- Miniaturas e ícones do Explorador.
- Cache da Internet.
- Despejos de falhas e relatórios de erros.
- Cache da Otimização de Entrega e do Windows Update.
- Logs do Windows (CBS e DISM).
- Lixeira.
- Cache DNS.

Nunca toca em documentos, downloads nem perfis de usuário.

### Segurança

- Lista de bloqueio de caminhos e chaves críticas, verificada antes de cada
  exclusão.
- A exclusão só acontece dentro de raízes permitidas. Em pastas de fabricante
  com várias versões, apenas a versão correspondente é verificada e excluída; o
  resto permanece.
- A única exceção dentro de `Documents` é
  `Sports Interactive\Football Manager *`, e ela sempre aparece na prévia.
- Do PATH, apenas o segmento exato que aponta para uma pasta inexistente é
  removido.
- Arquivos bloqueados são agendados para exclusão na próxima reinicialização.
- As ações são registradas em `%LOCALAPPDATA%\CeroRastro\logs\app.log`, sem
  cópias do que foi excluído.

### Privacidade

- Sem telemetria, sem contas e sem nuvem. Tudo acontece no seu computador.
- O app não deixa serviços, tarefas nem processos ao fechar.
- Não guarda cópia de nada do que exclui.

## O que ele não faz

- Não limpa o registro de forma indiscriminada: só exclui chaves de restos
  identificadas.
- Não desinstala apps da Microsoft Store (v1).
- Não deixa nada rodando em segundo plano.
- Não tem quarentena, backup nem restauração. Quando exclui, exclui.

## Idiomas

Espanhol, inglês, português (Brasil), francês, alemão, italiano, russo, chinês
simplificado e japonês. O instalador pergunta o idioma e o app permite alterá-lo
depois pela barra lateral.

## Requisitos

- Windows 10 ou 11.
- Permissões de administrador para desinstalar de `Program Files` e `HKLM`.

## Instalação

- **Instalador:** baixe `CeroRastro-Setup-x.y.z.exe` na página de Releases.
- **Portátil:** `CeroRastro.exe`, sem instalação.
- O instalador ainda não é assinado, então o SmartScreen pode avisar. Confira o
  SHA-256 publicado em cada release se quiser verificar o download.

## Compilar

### Versão portátil com PyInstaller

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

Resultado: `dist\CeroRastro.exe`, um único arquivo com UAC e sem console.

### Versão nativa com Nuitka

O Nuitka compila o código para C e o vincula a um binário nativo. Na primeira
vez, baixa o MinGW64 e demora bastante.

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

Resultado: `dist_nuitka\main.dist\CeroRastro.exe`.

> O Nuitka 4.x não aceita `--mingw64` com Python 3.13 ou superior. Por isso esta
> compilação usa Python 3.11 de 64 bits.

### Instalador

Instale o Inno Setup 6 e execute:

```powershell
ISCC.exe installer\CeroRastro.iss
```

Resultado: `dist_installer\CeroRastro-Setup-1.0.0.exe`.

O instalador inclui o app, o desinstalador, o atalho opcional da área de
trabalho, a entrada no menu Iniciar e o idioma escolhido. Se
`dist_nuitka\main.dist` existir, ele empacota a versão nativa; caso contrário, o
`.exe` do PyInstaller. A desinstalação também remove as configurações e os logs
do app.

## Testes

```powershell
py -3.13 -m pytest
```

Mais de 100 testes automatizados cobrem a detecção de programas, os restos, a
exclusão, a limpeza, a segurança, os diálogos e os 9 idiomas.

## Se uma exclusão não funcionar

1. Feche qualquer instância anterior do CeroRastro antes de abrir o novo `.exe`.
2. Revise a prévia e desmarque o que quiser manter.
3. Confirme com **Apagar definitivamente**.
4. Se o programa não estiver mais na lista, use **Restos de um programa…** e
   digite o nome.
5. Na aba **Limpar**, marque as categorias e clique em **Limpar selecionados**;
   depois confirme com **Sim, limpar**.
6. Verifique `%LOCALAPPDATA%\CeroRastro\logs\app.log` para ver se a ação foi
   executada.

## Estrutura

```text
core/       lógica: registro, restos, exclusão, limpeza, segurança e idiomas
ui/         interface PySide6
tests/      testes com pytest
tools/      geração do ícone
installer/  script do Inno Setup e traduções
```

## Contribuir

Se o CeroRastro não detectar os restos de um programa, abra uma issue com o nome
do programa e os caminhos ou chaves que ficaram. Se puder, adicione um teste.
Sugestões e pull requests são bem-vindos, em espanhol ou inglês.

## Deixe uma estrela

Se o CeroRastro te poupou de limpar restos manualmente, uma estrela no GitHub ajuda mais pessoas a encontrá-lo. Obrigado.

## Licença

GPL-3.0. Você pode usar, estudar, modificar e redistribuir o CeroRastro, desde
que as versões modificadas continuem livres e com o código disponível. O texto
completo está em [LICENSE](LICENSE).

## Autor

Pablo Levr · Instagram: [@pablo.levr](https://instagram.com/pablo.levr)
