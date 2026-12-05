# CeroRastro

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Italiano** · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md)

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**Disinstalla senza lasciare tracce.**

![CeroRastro](assets/screenshot-it.png)

CeroRastro è un disinstallatore profondo per Windows. Il disinstallatore
ufficiale di un programma spesso se ne va senza raccogliere tutto: restano
cartelle, chiavi del registro, servizi, attività pianificate, regole del firewall
e collegamenti. CeroRastro esegue quel disinstallatore, trova ciò che ha lasciato
e ti mostra l'elenco completo prima di eliminare qualsiasi cosa. Ciò che
confermi sparisce per sempre.

Nessuna quarantena. Nessun backup. Nessun ripristino. Nessun processo in
background.

## L'idea

Eliminare davvero, ma mai alla cieca.

Prima di ogni eliminazione vedi esattamente cosa sparirà, con caselle per
conservare ciò che vuoi. La conferma finale è un semplice sì o no. Niente
«elementi ottimizzati» che non hai chiesto, niente pulizie silenziose.

## Cosa fa

### Programmi

- Elenca tutti i programmi desktop registrati in Windows: 64 bit, 32 bit e
  utente corrente.
- L'elenco si aggiorna da solo ogni pochi secondi, senza riavviare l'app.
- Cerca per nome o editore.
- Disinstalla completamente:
  1. Esegue il disinstallatore ufficiale.
  2. Cerca cartelle, chiavi del registro, servizi, attività, regole del firewall
     e collegamenti rimasti.
  3. Mostra un'anteprima con caselle.
  4. Chiede una conferma semplice.
  5. Elimina definitivamente ciò che hai selezionato.
- Include **Residui di un programma…** per pulire ciò che ha lasciato un
  programma già disinstallato, che per questo non compare più nell'elenco.
- Pulisce le voci morte dal PATH dell'utente e di sistema: se una voce punta a
  una cartella che non esiste più, viene rimosso solo quel segmento e il resto
  resta intatto.

### Pulizia

14 categorie, tutte opzionali e con lo spazio occupato visibile prima di
eliminare:

- File temporanei dell'utente e di Windows.
- Cache dei browser (senza password, cronologia o preferiti).
- Cache di Discord, Slack, Teams e Spotify (senza messaggi o account).
- Cache shader di DirectX, NVIDIA e AMD.
- Miniature e icone di Esplora file.
- Cache di Internet.
- Dump di arresto anomalo e report degli errori.
- Cache di Ottimizzazione recapito e Windows Update.
- Log di Windows (CBS e DISM).
- Cestino.
- Cache DNS.

Non tocca mai documenti, download o profili utente.

### Sicurezza

- Lista di blocco di percorsi e chiavi critiche, controllata prima di ogni
  eliminazione.
- L'eliminazione avviene solo all'interno di radici consentite. Nelle cartelle
  del produttore con più versioni viene analizzata ed eliminata solo la versione
  corrispondente; il resto resta.
- L'unica eccezione dentro `Documents` è
  `Sports Interactive\Football Manager *`, e compare sempre nell'anteprima.
- Dal PATH viene rimosso solo il segmento esatto che punta a una cartella
  mancante.
- I file bloccati vengono programmati per l'eliminazione al prossimo riavvio.
- Le azioni vengono registrate in `%LOCALAPPDATA%\CeroRastro\logs\app.log`,
  senza copie di ciò che è stato eliminato.

### Privacy

- Niente telemetria, niente account, niente cloud. Tutto avviene sul tuo
  computer.
- L'app non lascia servizi, attività o processi alla chiusura.
- Non conserva copie di nulla di ciò che elimina.

## Cosa non fa

- Non pulisce il registro alla cieca: elimina solo chiavi di residui
  identificate.
- Non disinstalla app di Microsoft Store (v1).
- Non lascia nulla in esecuzione in background.
- Non ha quarantena, backup o ripristino. Quando elimina, elimina.

## Lingue

Spagnolo, inglese, portoghese (Brasile), francese, tedesco, italiano, russo,
cinese semplificato e giapponese. L'installer chiede la lingua e l'app permette
di cambiarla in seguito dalla barra laterale.

## Requisiti

- Windows 10 o 11.
- Permessi di amministratore per disinstallare da `Program Files` e `HKLM`.

## Installazione

- **Installer:** scarica `CeroRastro-Setup-x.y.z.exe` dalla pagina Releases.
- **Portatile:** `CeroRastro.exe`, senza installazione.
- L'installer non è ancora firmato, quindi SmartScreen potrebbe avvisare.
  Controlla lo SHA-256 pubblicato con ogni release se vuoi verificare il
  download.

## Compilare

### Versione portatile con PyInstaller

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

Risultato: `dist\CeroRastro.exe`, un singolo file con UAC e senza console.

### Versione nativa con Nuitka

Nuitka compila il codice in C e lo collega in un binario nativo. La prima
compilazione scarica MinGW64 e richiede un po' di tempo.

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

Risultato: `dist_nuitka\main.dist\CeroRastro.exe`.

> Nuitka 4.x non supporta `--mingw64` con Python 3.13 o superiore. Per questo
> questa compilazione usa Python 3.11 a 64 bit.

### Installer

Installa Inno Setup 6 ed esegui:

```powershell
ISCC.exe installer\CeroRastro.iss
```

Risultato: `dist_installer\CeroRastro-Setup-1.0.0.exe`.

L'installer include l'app, il disinstallatore, il collegamento desktop
opzionale, la voce nel menu Start e la lingua scelta. Se esiste
`dist_nuitka\main.dist`, include la versione nativa; altrimenti l'`.exe` di
PyInstaller. La disinstallazione rimuove anche impostazioni e log dell'app.

## Test

```powershell
py -3.13 -m pytest
```

Più di 100 test automatizzati coprono il rilevamento dei programmi, i residui,
l'eliminazione, la pulizia, la sicurezza, le finestre di dialogo e le 9 lingue.

## Se un'eliminazione non funziona

1. Chiudi qualsiasi istanza precedente di CeroRastro prima di aprire il nuovo
   `.exe`.
2. Controlla l'anteprima e deseleziona ciò che vuoi conservare.
3. Conferma con **Elimina definitivamente**.
4. Se il programma non è più nell'elenco, usa **Residui di un programma…** e
   digita il nome.
5. Nella scheda **Pulisci**, seleziona le categorie e clicca **Pulisci
   selezionati**, poi conferma con **Sì, pulisci**.
6. Controlla `%LOCALAPPDATA%\CeroRastro\logs\app.log` per vedere se l'azione è
   stata eseguita.

## Struttura

```text
core/       logica: registro, residui, eliminazione, pulizia, sicurezza e lingue
ui/         interfaccia PySide6
tests/      test con pytest
tools/      generazione dell'icona
installer/  script Inno Setup e traduzioni
```

## Contribuire

Se CeroRastro non rileva i residui di un programma, apri una issue con il nome
del programma e i percorsi o le chiavi rimaste. Se puoi, aggiungi un test.
Suggerimenti e pull request sono benvenuti, in spagnolo o in inglese.

## Metti una stella

Se CeroRastro ti ha risparmiato la pulizia manuale dei residui, una stella su GitHub aiuta più persone a trovarlo. Grazie.

## Licenza

GPL-3.0. Puoi usare, studiare, modificare e ridistribuire CeroRastro, purché le
versioni modificate restino libere e con il codice disponibile. Il testo
completo è in [LICENSE](LICENSE).

## Autore

Pablo Levr · Instagram: [@pablo.levr](https://instagram.com/pablo.levr)
