# CeroRastro

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · **Français** · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md)

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**Désinstallez sans laisser de trace.**

![CeroRastro](assets/screenshot-fr.png)

CeroRastro est un désinstalleur profond pour Windows. Le désinstalleur officiel
d'un programme part souvent sans tout récupérer : il reste des dossiers, des
clés de registre, des services, des tâches planifiées, des règles de pare-feu et
des raccourcis. CeroRastro exécute ce désinstalleur, cherche ce qu'il a laissé et
vous montre la liste complète avant de supprimer quoi que ce soit. Ce que vous
confirmez disparaît définitivement.

Sans quarantaine. Sans sauvegarde. Sans restauration. Sans processus en
arrière-plan.

## L'idée

Supprimer vraiment, mais jamais à l'aveugle.

Avant chaque suppression, vous voyez exactement ce qui va disparaître, avec des
cases à cocher pour conserver ce que vous voulez. La confirmation finale est un
simple oui ou non. Pas d'« éléments optimisés » que vous n'avez pas demandés,
pas de nettoyages silencieux.

## Ce qu'il fait

### Programmes

- Liste tous les programmes de bureau enregistrés dans Windows : 64 bits,
  32 bits et utilisateur actuel.
- La liste se met à jour toute seule toutes les quelques secondes, sans
  redémarrer l'app.
- Recherche par nom ou éditeur.
- Désinstalle complètement :
  1. Exécute le désinstalleur officiel.
  2. Cherche les dossiers, clés de registre, services, tâches, règles de pare-feu
     et raccourcis restants.
  3. Affiche un aperçu avec des cases à cocher.
  4. Demande une confirmation simple.
  5. Supprime définitivement ce que vous avez sélectionné.
- Inclut **Restes d'un programme…** pour nettoyer ce qu'a laissé un programme
  que vous avez déjà désinstallé, et qui n'apparaît donc plus dans la liste.
- Nettoie les entrées mortes du PATH de l'utilisateur et du système : si une
  entrée pointe vers un dossier qui n'existe plus, seul ce segment est retiré et
  le reste est laissé intact.

### Nettoyage

14 catégories, toutes facultatives et avec l'espace qu'elles occupent visible
avant de supprimer :

- Fichiers temporaires de l'utilisateur et de Windows.
- Caches des navigateurs (sans mots de passe, historique ni favoris).
- Caches de Discord, Slack, Teams et Spotify (sans messages ni comptes).
- Caches de shaders DirectX, NVIDIA et AMD.
- Miniatures et icônes de l'Explorateur.
- Cache Internet.
- Vidages de plantage et rapports d'erreur.
- Caches de l'Optimisation de la livraison et de Windows Update.
- Journaux Windows (CBS et DISM).
- Corbeille.
- Cache DNS.

Ne touche jamais aux documents, aux téléchargements ni aux profils utilisateur.

### Sécurité

- Liste de blocage des chemins et clés critiques, vérifiée avant chaque
  suppression.
- La suppression n'a lieu que dans des racines autorisées. Dans les dossiers
  d'éditeur contenant plusieurs versions, seule la version correspondante est
  analysée et supprimée ; le reste est conservé.
- La seule exception dans `Documents` est
  `Sports Interactive\Football Manager *`, et elle apparaît toujours dans
  l'aperçu.
- Dans le PATH, seul le segment exact pointant vers un dossier absent est
  supprimé.
- Les fichiers verrouillés sont programmés pour être supprimés au prochain
  redémarrage.
- Les actions sont consignées dans `%LOCALAPPDATA%\CeroRastro\logs\app.log`,
  sans copie de ce qui a été supprimé.

### Confidentialité

- Aucune télémétrie, aucun compte, aucun cloud. Tout se passe sur votre machine.
- L'app ne laisse ni service, ni tâche, ni processus à la fermeture.
- Elle ne garde aucune copie de ce qu'elle supprime.

## Ce qu'il ne fait pas

- Il ne nettoie pas le registre à l'aveugle : il ne supprime que les clés de
  restes identifiées.
- Il ne désinstalle pas les apps du Microsoft Store (v1).
- Il ne laisse rien tourner en arrière-plan.
- Il n'a ni quarantaine, ni sauvegarde, ni restauration. Quand il supprime, il
  supprime.

## Langues

Espagnol, anglais, portugais (Brésil), français, allemand, italien, russe, chinois
simplifié et japonais. L'installateur demande la langue et l'app permet de la
changer ensuite depuis la barre latérale.

## Configuration requise

- Windows 10 ou 11.
- Droits d'administrateur pour désinstaller depuis `Program Files` et `HKLM`.

## Installation

- **Installateur :** téléchargez `CeroRastro-Setup-x.y.z.exe` depuis la page
  Releases.
- **Portable :** `CeroRastro.exe`, sans installation.
- L'installateur n'est pas encore signé, SmartScreen peut donc afficher un
  avertissement. Vérifiez le SHA-256 publié avec chaque release si vous voulez
  contrôler le téléchargement.

## Compiler

### Version portable avec PyInstaller

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

Résultat : `dist\CeroRastro.exe`, un seul fichier avec UAC et sans console.

### Version native avec Nuitka

Nuitka compile le code en C et le lie dans un binaire natif. La première
compilation télécharge MinGW64 et prend un certain temps.

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

Résultat : `dist_nuitka\main.dist\CeroRastro.exe`.

> Nuitka 4.x ne prend pas en charge `--mingw64` avec Python 3.13 ou supérieur.
> C'est pourquoi cette compilation utilise Python 3.11 64 bits.

### Installateur

Installez Inno Setup 6 et exécutez :

```powershell
ISCC.exe installer\CeroRastro.iss
```

Résultat : `dist_installer\CeroRastro-Setup-1.0.0.exe`.

L'installateur inclut l'app, le désinstalleur, le raccourci bureau facultatif,
l'entrée du menu Démarrer et la langue choisie. Si `dist_nuitka\main.dist`
existe, il empaquette la version native ; sinon, l'`.exe` PyInstaller. La
désinstallation supprime aussi les paramètres et les journaux de l'app.

## Tests

```powershell
py -3.13 -m pytest
```

Plus de 100 tests automatisés couvrent la détection des programmes, les restes,
la suppression, le nettoyage, la sécurité, les boîtes de dialogue et les
9 langues.

## Si une suppression ne fonctionne pas

1. Fermez toute instance précédente de CeroRastro avant d'ouvrir le nouvel
   `.exe`.
2. Vérifiez l'aperçu et décochez ce que vous voulez conserver.
3. Confirmez avec **Supprimer définitivement**.
4. Si le programme n'est plus dans la liste, utilisez **Restes d'un programme…**
   et saisissez son nom.
5. Dans l'onglet **Nettoyer**, cochez les catégories et cliquez sur **Nettoyer la
   sélection**, puis confirmez avec **Oui, nettoyer**.
6. Consultez `%LOCALAPPDATA%\CeroRastro\logs\app.log` pour voir si l'action a été
   exécutée.

## Structure

```text
core/       logique : registre, restes, suppression, nettoyage, sécurité et langues
ui/         interface PySide6
tests/      tests avec pytest
tools/      génération de l'icône
installer/  script Inno Setup et traductions
```

## Contribuer

Si CeroRastro ne détecte pas les restes d'un programme, ouvrez une issue avec le
nom du programme et les chemins ou clés restants. Ajoutez un test si vous
pouvez. Les suggestions et les pull requests sont les bienvenues, en espagnol ou
en anglais.

## Mettez une étoile

Si CeroRastro vous a évité de nettoyer des restes à la main, une étoile sur GitHub aide plus de gens à le trouver. Merci.

## Licence

GPL-3.0. Vous pouvez utiliser, étudier, modifier et redistribuer CeroRastro tant
que les versions modifiées restent libres et que leur code reste disponible. Le
texte complet est dans [LICENSE](LICENSE).

## Auteur

Pablo Levr · Instagram : [@pablo.levr](https://instagram.com/pablo.levr)
