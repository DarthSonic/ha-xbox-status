# Xbox Status per Home Assistant

[English](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.es.md) · **Italiano**

È la tua console o la rete Xbox non funziona? Home Assistant mostra ciò che Microsoft segnala per ogni servizio,
dall'accesso al cloud gaming, e ti avvisa quando qualcosa si interrompe e quando torna a funzionare.

<!-- ha-marketplace:exclude-start -->
[![Apri la tua istanza di Home Assistant e questo repository nel Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-xbox-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Apri la tua istanza di Home Assistant e configura Xbox Status.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status)
[![Apri la tua istanza di Home Assistant e importa il blueprint per le notifiche.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-xbox-status%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fxbox_status%2Fxbox_status_reports.yaml)

![La dashboard durante un'interruzione di esempio: che cosa è interessato, da quando e su quali dispositivi, e sotto gli undici servizi con il loro stato](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/dashboard.jpg)

> [!TIP]
> **Gratuita e open source.** Se l'integrazione ti è utile, puoi sostenerne lo sviluppo, su GitHub o, senza account, su Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Senza account, senza chiave API, con un clic.** L'integrazione legge gli stessi dati della [pagina di stato di Microsoft](https://support.xbox.com/xbox-live-status).
- **Un sensore per ogni servizio.** Account, store, amici, multigiocatore, cloud gaming e altro: undici servizi, con le funzioni interessate come attributo. Scegli quelli che ti interessano.
- **Sapere quando è finita.** Un blueprint segnala le interruzioni e quando il servizio torna a funzionare, con la durata. Anche la manutenzione, se vuoi.
- **Notifiche ovunque.** Telefoni, entità di notifica, TV, Alexa, sintesi vocale, una notifica persistente o le tue azioni.
- **Nessun falso allarme.** Se il servizio di stato di Microsoft non risponde, non è un'interruzione né la fine di una. Un riavvio di Home Assistant non ripete nulla.
- **Dashboard inclusa.** È nella barra laterale subito dopo la configurazione.
- **In cinque lingue.** Italiano, inglese, tedesco, francese e spagnolo. Le correzioni sono benvenute in una [issue](https://github.com/DarthSonic/ha-xbox-status/issues).

Richiede Home Assistant 2026.11 o successivo.

**La PlayStation Network non funziona?** [PSN Status per Home Assistant](https://github.com/DarthSonic/ha-psn-status) mostra lo stato di tutti i servizi PSN e segnala le interruzioni.

**Quali giochi sono nuovi?** [Xbox Game Pass per Home Assistant](https://github.com/DarthSonic/ha-game-pass) e [PlayStation Plus per Home Assistant](https://github.com/DarthSonic/ha-playstation-plus) mostrano i giochi nuovi, annunciati e rimossi.

## Installazione

**Marketplace:** usa il primo pulsante qui sopra, oppure apri *Impostazioni → Marketplace* e
aggiungi `https://github.com/DarthSonic/ha-xbox-status` come repository personalizzato di tipo *Integrazione*. Il Marketplace
chiede prima di collegare un account GitHub. Poi installa *Xbox Status* e riavvia Home
Assistant.

**A mano:** copia `custom_components/xbox_status` nella cartella `custom_components` della tua
configurazione e riavvia Home Assistant.

## Configurazione

*Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Xbox Status*, oppure il secondo pulsante qui sopra. Non
c'è nulla da compilare. *Configura* nella pagina dell'integrazione cambia questi valori:

| Opzione | Predefinito | Che cosa fa |
| --- | --- | --- |
| Servizi | tutti | Hanno un sensore e contano per lo stato generale, il sensore di interruzione e le segnalazioni. |
| Dashboard nella barra laterale | attiva | Mostra la dashboard già pronta. |

## Entità

| Entità | Mostra |
| --- | --- |
| *Stato generale* | Lo stato peggiore dei tuoi servizi; `affected_services` nomina quelli interessati |
| *Interruzione* (sensore binario) | Attivo finché Microsoft segnala un'interruzione di uno dei tuoi servizi, ma non per la manutenzione |
| *Account e profilo*, *Multigiocatore* e altri nove | Lo stato del servizio, con `affected_features`, `incidents` e `features` |
| *Segnalazioni (evento)* | Emette `outage`, `maintenance` o `restored`, con i servizi in `names` e `services` |

Lo stato è uno di questi:

| Stato | Significato |
| --- | --- |
| `operational` | Operativo |
| `limited` | Un'interruzione che Microsoft valuta lieve o media |
| `disrupted` | Un'interruzione senza questa valutazione |
| `major_outage` | Un'interruzione che Microsoft valuta grave |
| `maintenance` | Manutenzione programmata |

`incidents` e `features` non vengono scritti nel database del recorder.

## Buono a sapersi

- **Mostra ciò che segnala Microsoft.** Un'interruzione appare quando Microsoft la pubblica sulla sua pagina di stato, e può essere più tardi di quando la noti tu. I problemi della tua connessione non ci sono.
- **Controllo ogni cinque minuti,** spesso quanto la pagina di stato stessa.
- **Ciò che è già interrotto non viene segnalato.** Un'interruzione già in corso durante la configurazione appare nei sensori e nella dashboard, ma solo la sua fine invia un messaggio.
- **I nomi vengono da Microsoft.** Le funzioni interessate e i messaggi sono nella lingua di Home Assistant se Microsoft la offre, altrimenti in inglese.
- **L'interfaccia non è documentata.** Microsoft può cambiarla in qualsiasi momento. Le entità diventano allora non disponibili e il registro indica l'errore, fino a un aggiornamento dell'integrazione.
- **Che cosa lascia la tua rete:** una richiesta a `xnotify.xboxlive.com` con il paese e la lingua di Home Assistant, nient'altro su di te.

## Notifiche

Importa il blueprint con il terzo pulsante qui sopra, oppure in *Impostazioni → Automazioni e scene → Blueprint*
con questo indirizzo:

```
https://github.com/DarthSonic/ha-xbox-status/blob/main/blueprints/automation/xbox_status/xbox_status_reports.yaml
```

Crea un'automazione da esso, scegli i servizi, che cosa segnalare e le destinazioni che vuoi, e la lingua dei messaggi.
*Esegui* nell'editor delle automazioni invia un messaggio di prova.

Senza il blueprint, usa tu stesso l'entità evento come attivatore. Il suo identificativo segue la lingua che Home
Assistant aveva durante la configurazione, quindi in italiano è `event.xbox_status_segnalazioni`:

```yaml
triggers:
  - trigger: event.received
    target:
      entity_id: event.xbox_status_reports
    options:
      event_type: [outage, restored]
actions:
  - action: notify.notify
    data:
      title: "Xbox: {{ trigger.to_state.attributes.event_type }}"
      message: "{{ trigger.to_state.attributes.names | join(', ') }}"
```

## Dashboard

*Xbox Status* appare nella barra laterale appena configuri l'integrazione. In alto c'è ciò che Microsoft segnala in
questo momento: le funzioni interessate, da quando, fino a quando può durare e i dispositivi. Sotto ci sono i tuoi
servizi; un clic apre l'elenco delle loro funzioni.

Se invece compare *Timeout waiting for strategy element*, la pagina era già aperta durante la configurazione, oppure
è stata caricata mentre Home Assistant si avviava. Ricaricala una volta; chiudi e riapri l'app.

![Su un telefono: tutto operativo, e un'interruzione di esempio con le funzioni di un servizio](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/phone.jpg)

Il piè di pagina ha due piccoli link per sostenere il progetto. La sua *x* lo nasconde per 30 giorni.

Questa dashboard non si può modificare. Per averne una tua, disattiva *Dashboard nella barra laterale* nelle opzioni,
poi scegli *Impostazioni → Dashboard → Aggiungi dashboard → Xbox Status* (in *Dashboard della community*). Quella
si adatta nella sua configurazione grezza: `title` cambia il titolo e `sponsor: false` toglie il piè di pagina:

```yaml
strategy:
  type: custom:xbox-status
  sponsor: false
```

La panoramica e i servizi (`custom:xbox-status-services`) esistono anche come schede per qualsiasi dashboard:

```yaml
type: custom:xbox-status-overview
```

## Assistenza

Hai trovato un errore o hai un'idea? [Apri una issue](https://github.com/DarthSonic/ha-xbox-status/issues) e, per un errore,
allega la diagnostica (*Impostazioni → Dispositivi e servizi → Xbox Status → ⋮ → Scarica
diagnostica*).

Se l'integrazione ti è utile, puoi sostenerne lo sviluppo tramite
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) o, senza account GitHub,
su [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Sviluppo

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

Su Linux esegui `pytest`. `sideload.ps1` copia l'integrazione via SSH su un Home Assistant per una
prova prima di una release. Questo README esiste in più lingue; una modifica va in tutte, e
`tests/test_repo_consistency.py` fallisce finché a una manca una sezione, un link, un'immagine, una
tabella o un blocco di codice delle altre.

## Licenza

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->
