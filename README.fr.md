# Xbox Status pour Home Assistant

[English](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.de.md) · **Français** · [Español](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.it.md)

Est-ce votre console, ou le réseau Xbox est-il en panne ? Home Assistant affiche ce que Microsoft signale pour
chaque service, de la connexion au cloud gaming, et vous prévient quand il tombe en panne et quand il remarche.

<!-- ha-marketplace:exclude-start -->
[![Ouvrez votre instance Home Assistant et ce dépôt dans le Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-xbox-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Ouvrez votre instance Home Assistant et configurez Xbox Status.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status)
[![Ouvrez votre instance Home Assistant et importez le blueprint de notification.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-xbox-status%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fxbox_status%2Fxbox_status_reports.yaml)

![Le tableau de bord pendant une panne d'exemple : ce qui est touché, depuis quand et sur quels appareils, puis les onze services avec leur état](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/dashboard.jpg)

> [!TIP]
> **Gratuit et open source.** Si l'intégration vous est utile, vous pouvez soutenir son développement, sur GitHub ou, sans compte, sur Ko-fi :
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Sans compte, sans clé d'API, en un clic.** L'intégration lit les mêmes données que la [page d'état de Microsoft](https://support.xbox.com/xbox-live-status).
- **Un capteur par service.** Compte, boutique, amis, multijoueur, cloud gaming et plus : onze services, avec les fonctions touchées en attribut. Choisissez ceux qui vous intéressent.
- **Savoir quand c'est fini.** Un blueprint signale les pannes et le retour du service, avec la durée. Les maintenances aussi, si vous le souhaitez.
- **Des notifications partout.** Téléphones, entités de notification, téléviseurs, Alexa, synthèse vocale, notification persistante ou vos propres actions.
- **Pas de fausse alerte.** Si le service d'état de Microsoft ne répond pas, ce n'est ni une panne ni la fin d'une panne. Un redémarrage de Home Assistant ne répète rien.
- **Tableau de bord inclus.** Il est dans la barre latérale dès la configuration.
- **En cinq langues.** Français, anglais, allemand, espagnol et italien. Les corrections sont bienvenues dans une [issue](https://github.com/DarthSonic/ha-xbox-status/issues).

Nécessite Home Assistant 2026.11 ou plus récent.

**Le PlayStation Network est en panne ?** [PSN Status pour Home Assistant](https://github.com/DarthSonic/ha-psn-status) affiche l'état de tous les services PSN et signale les pannes.

**Quels jeux sont nouveaux ?** [Xbox Game Pass pour Home Assistant](https://github.com/DarthSonic/ha-game-pass) et [PlayStation Plus pour Home Assistant](https://github.com/DarthSonic/ha-playstation-plus) affichent les jeux nouveaux, annoncés et retirés.

## Installation

**Marketplace :** utilisez le premier bouton ci-dessus, ou ouvrez *Paramètres → Marketplace* et
ajoutez `https://github.com/DarthSonic/ha-xbox-status` comme dépôt personnalisé de type *Intégration*. Le Marketplace demande
d'abord de connecter un compte GitHub. Installez ensuite *Xbox Status* et redémarrez
Home Assistant.

**À la main :** copiez `custom_components/xbox_status` dans le dossier `custom_components` de votre
configuration et redémarrez Home Assistant.

## Configuration

*Paramètres → Appareils et services → Ajouter une intégration → Xbox Status*, ou le deuxième bouton ci-dessus. Il n'y a
rien à remplir. *Configurer* sur la page de l'intégration change ces valeurs :

| Option | Par défaut | Effet |
| --- | --- | --- |
| Services | tous | Ils ont un capteur et comptent pour l'état général, le capteur de panne et les signalements. |
| Tableau de bord dans la barre latérale | activé | Affiche le tableau de bord prêt à l'emploi. |

## Entités

| Entité | Affiche |
| --- | --- |
| *État général* | Le pire état de vos services ; `affected_services` nomme ceux qui sont touchés |
| *Panne* (capteur binaire) | Activé tant que Microsoft signale une panne d'un de vos services, mais pas pour une maintenance |
| *Compte et profil*, *Multijoueur* et neuf autres | L'état du service, avec `affected_features`, `incidents` et `features` |
| *Signalements (événement)* | Émet `outage`, `maintenance` ou `restored`, avec les services dans `names` et `services` |

L'état est l'un de ceux-ci :

| État | Signification |
| --- | --- |
| `operational` | Opérationnel |
| `limited` | Une panne que Microsoft juge faible ou moyenne |
| `disrupted` | Une panne sans cette évaluation |
| `major_outage` | Une panne que Microsoft juge grave |
| `maintenance` | Maintenance planifiée |

`incidents` et `features` ne sont pas enregistrés dans la base de données du recorder.

## Bon à savoir

- **L'intégration montre ce que Microsoft signale.** Une panne apparaît quand Microsoft la publie sur sa page d'état, parfois après que vous l'avez remarquée. Les problèmes de votre propre connexion n'y figurent pas.
- **Vérification toutes les cinq minutes,** aussi souvent que la page d'état elle-même.
- **Ce qui est déjà en panne n'est pas signalé.** Une panne présente lors de la configuration apparaît dans les capteurs et le tableau de bord, mais seule sa fin envoie un message.
- **Les noms viennent de Microsoft.** Les fonctions touchées et les messages sont dans la langue de Home Assistant si Microsoft la propose, sinon en anglais.
- **L'interface n'est pas documentée.** Microsoft peut la changer à tout moment. Les entités sont alors indisponibles et le journal indique l'erreur, jusqu'à une mise à jour de l'intégration.
- **Ce qui quitte votre réseau :** une requête vers `xnotify.xboxlive.com` avec le pays et la langue de Home Assistant, rien d'autre sur vous.

## Notifications

Importez le blueprint avec le troisième bouton ci-dessus, ou sous *Paramètres → Automatisations et scènes →
Blueprints* avec cette adresse :

```
https://github.com/DarthSonic/ha-xbox-status/blob/main/blueprints/automation/xbox_status/xbox_status_reports.yaml
```

Créez-en une automatisation, choisissez les services, ce qui est signalé et les destinataires, ainsi que la langue
des messages. *Exécuter* dans l'éditeur d'automatisations envoie un message de test.

Sans le blueprint, déclenchez vous-même sur l'entité événement. Son identifiant suit la langue qu'avait Home
Assistant lors de la configuration, donc `event.xbox_status_signalements` en français :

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

## Tableau de bord

*Xbox Status* apparaît dans la barre latérale dès que l'intégration est configurée. En haut, ce que Microsoft signale
en ce moment : les fonctions touchées, depuis quand, jusqu'à quand cela peut durer, et les appareils. En dessous, vos
services ; un clic ouvre la liste de leurs fonctions.

Si *Timeout waiting for strategy element* s'affiche à la place, la page était déjà ouverte lors de la configuration,
ou elle a été chargée pendant le démarrage de Home Assistant. Rechargez-la une fois ; fermez et rouvrez l'application.

![Sur un téléphone : tout est opérationnel, et une panne d'exemple avec les fonctions d'un service](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/phone.jpg)

Le pied de page contient deux petits liens pour soutenir le projet. Son *x* le masque pendant 30 jours.

Ce tableau de bord n'est pas modifiable. Pour en avoir un à vous, désactivez *Tableau de bord dans la barre
latérale* dans les options, puis choisissez *Paramètres → Tableaux de bord → Ajouter un tableau de bord →
Xbox Status* (sous *Tableaux de bord communautaires*). Il s'ajuste dans sa configuration brute : `title` change le
titre et `sponsor: false` retire le pied de page :

```yaml
strategy:
  type: custom:xbox-status
  sponsor: false
```

L'aperçu et les services (`custom:xbox-status-services`) existent aussi comme cartes pour n'importe quel tableau de bord :

```yaml
type: custom:xbox-status-overview
```

## Aide

Un bug ou une idée ? [Ouvrez une issue](https://github.com/DarthSonic/ha-xbox-status/issues) et, pour un bug, joignez les
diagnostics (*Paramètres → Appareils et services → Xbox Status → ⋮ → Télécharger les
diagnostics*).

Si l'intégration vous est utile, vous pouvez soutenir son développement via
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) ou, sans compte GitHub,
sur [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Développement

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

Sous Linux, lancez `pytest`. `sideload.ps1` copie l'intégration par SSH sur un Home Assistant pour
un test avant une version. Ce README existe en plusieurs langues ; une modification va dans toutes,
et `tests/test_repo_consistency.py` échoue tant qu'il manque à l'une une section, un lien, une
image, un tableau ou un bloc de code des autres.

## Licence

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->
