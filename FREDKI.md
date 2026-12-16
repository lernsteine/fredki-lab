# FredKI® Lab – Abweichungen von FredKI® / MaxKB

Dieses Repo (`lernsteine/fredki-lab`) ist eine Arbeitskopie von `lernsteine/FredKI`
(selbst ein Fork von `1Panel-dev/MaxKB`). Hier wird jede Änderung gegenüber
`lernsteine/FredKI` festgehalten, damit Updates aus dem Original sauber
übernommen werden können.

**Regeln**

- Hinzufügen statt umbauen: neue Dateien und Module bevorzugen, Kerndateien nur minimal ändern.
- Eine Funktion pro Branch und Pull Request, Basis ist `v2` bzw. `v3`.
- Jede Änderung an bestehenden Dateien wird unten mit Datei und Grund eingetragen.
- Abgleich mit dem Original: `git fetch upstream v2 && git merge upstream/v2`
  (Remote `upstream` = `https://github.com/lernsteine/FredKI`).

## Branch `v3` (Basis: MaxKB v3)

Der Branch `v3` wurde **neu aus `1Panel-dev/MaxKB` v3** erstellt (nicht aus FredKI v2
gemergt, da MaxKB v3 eine eigene, stark umgebaute Linie ist). Alle FredKI- und Lab-Anpassungen
wurden einzeln übertragen. Abgleich mit MaxKB: `git fetch maxkb v3 && git merge maxkb/v3`
(Remote `maxkb` = `https://github.com/1Panel-dev/MaxKB`).

Image: `ghcr.io/lernsteine/fredki-lab:v3` (und `:v3-<commit>`). `:latest` bleibt bei `v2`.

**Geänderte MaxKB-Dateien in v3**

| Datei | Änderung | Herkunft |
|---|---|---|
| `installer/Dockerfile` | PyMuPDF im Sandbox-Python; `MAXKB_TIME_ZONE=Europe/Berlin`; `MAXKB_EXTERNAL_LOCALE_PATH=/opt/maxkb-app/fredki-locales` | FredKI + Lab |
| `apps/maxkb/urls/web.py` | eine Zeile: Route `<chat>/fredki-datei/` | Lab |
| `apps/models_provider/impl/openai_model_provider/model/stt.py` | Whisper: Sprache nicht fest `zh`, Probe-Transkription statt `/models` | Lab |
| `ui/env/.env`, `ui/env/.env.chat` | Titel „FredKI“ | FredKI |
| `ui/src/components/mk-logo/LogoFull.vue`, `LogoIcon.vue` | FredKI-Logo, Alt-Text | FredKI |
| `ui/src/assets/mk-logo/logo.svg`, neu `fredki_logo.png`, `ui/public/favicon.ico`, `ui/public/MaxKB.gif` | FredKI-Grafiken | FredKI |
| `ui/src/constants/theme.ts` | Titel „FredKI“, Links Handbuch und Projekt | FredKI |
| `ui/src/layout/LayoutHeader.vue` | Upgrade-Button verweist auf lernsteine.com | FredKI |
| `ui/src/views/system/settings/theme/components/LoginPreview.vue` | Standardtitel „FredKI“ | FredKI |
| `ui/src/workflow-canvas/component/PromptGenerate.vue` | Prompt-Vorlage auf Deutsch (früher `GeneratePromptDialog.vue`) | FredKI |
| `ui/src/locales/config.ts` | Deutsch und Schwedisch eingebaut, Standardsprache Deutsch | FredKI + Lab |
| `ui/src/App.vue` | Element-Plus- und dayjs-Sprachen für Deutsch und Schwedisch | FredKI + Lab |
| `apps/chat/template/agent_simple.py` | Einfache Agenten: System-Prompt auch im KI-Schritt ohne Wissensdatenbank-Treffer (sonst ignorieren alle Agenten ohne Wissensdatenbank ihre Rolle); leere `problem_optimization_prompt`/`no_references_prompt` aus v2-Daten führen nicht mehr zum Absturz („'NoneType' object has no attribute 'replace'“) | Lab (Fehlerbehebung) |
| `apps/chat/template/agent_simple.py` | Schritte des internen Workflows einfacher Agenten auf Deutsch benannt („Start“, „Wissensabfrage“, „KI-Antwort“ …) statt Chinesisch – sichtbar z. B. als „KI-Antwort wird ausgeführt …“; Verweise `{{Start.question}}`/`{{Wissensabfrage.data}}` passen dazu, auch in eigenen Prompts | Lab + FredKI |
| `apps/users/serializers/login.py` | Anmeldeeinstellungen ohne Lizenz aus `apps/fredki_auth` lesen; Sperre und Sperrdauer auch ohne Lizenz einstellbar | Lab |
| `apps/maxkb/urls/web.py` | eine Zeile: Route `<admin>/api/auth/setting` (`fredki_auth.urls`) | Lab |
| `ui/src/permission/modules/system/loginAuth.ts` | Seite „Anmeldeeinstellungen“ auch in der Community-Version sichtbar | Lab |
| `ui/src/views/system/settings/authentication/index.vue` | Community-Version: nur Reiter „Anmeldeeinstellungen“ mit eigener Komponente | Lab |

**Neue Dateien in v3:** `fredki-locales/` (Sprachpakete), `apps/fredki_files/`, `apps/fredki_auth/`,
`ui/src/views/system/settings/authentication/components/FredkiLoginSetting.vue`, `fredki-tools/`,
`deploy/`, `INSTALLATION.md`, `FREDKI.md`, `.github/workflows/fredki-image.yml`.

**Sprachen:** MaxKB v3 hat ein neues Sprachsystem (JSON statt TypeScript). Deutsch (`de-DE`, Standard- und
Rückfallsprache wie in v2) und Schwedisch (`sv-SE`) sind fest eingebaut: `ui/src/locales/de-DE/`,
`ui/src/locales/sv-SE/` (gleiche Dateistruktur wie `en-US`, rund 2 100 Texte, davon gut 200 aus der
v2-Übersetzung übernommen und auf den v3-Zusammenhang geprüft). Damit der Server die Sprachen kennt,
liegt zusätzlich je ein Sprachpaket in `fredki-locales/<sprache>/` (`django.po` für Servermeldungen,
vorerst Englisch). Geändert: `ui/src/locales/config.ts` (Sprachen, Standard `de-DE`), `ui/src/App.vue`.

**Anmeldeseite:** Fred-Foto statt MaxKB-Animation (`ui/src/assets/login-theme/fredki-default.jpg`,
`ui/src/constants/theme.ts`, `ui/src/views/login/components/LoginLayout.vue`).

**Nicht mehr nötig in v3:** Änderung an `apps/chat/template/embed.js` (der chinesische
Hinweis-Dialog existiert in v3 nicht mehr) und das Auskommentieren der Sprachprüfung in
`apps/users/serializers/user.py` (v3 erkennt Sprachpakete selbst).

**Noch zu testen:** Ersteinrichtung `deploy/fredki-komplett/setup/setup.py` gegen die v3-API,
Daten-Übernahme aus einer v2-Installation (vorher Sicherung!).

## Änderungen

### Anmeldeeinstellungen: Captcha und Kontosperre (auch ohne Lizenz)

MaxKB verlangt ohne Lizenz fest **nach 1 Fehlversuch ein Captcha** (10 Minuten lang) und sperrt
nach 5 Fehlversuchen für 10 Minuten; einstellbar ist das nur mit Lizenz. Programme wie die
FredKI-Moodle-Plugins (FredKI® Kursdaten, Chatbot-Designs, Commander) können kein Captcha lösen –
schon ein einziger Tippfehler, auch im Browser, sperrte ihre Anmeldung für diesen Benutzernamen.

- Neu `apps/fredki_auth/`: speichert die Werte in der vorhandenen Tabelle `system_setting`
  (eigener Typ 100, **keine Migration**) und stellt `GET/PUT <admin>/api/auth/setting` bereit –
  gleiche Adresse und gleiches Format wie MaxKB mit Lizenz.
- **Grundwerte (gelten sofort, auch ohne Speichern):** Captcha nach 5 Fehlversuchen, Sperre nach
  5 Fehlversuchen für 10 Minuten. `-1` schaltet Captcha bzw. Sperre ab (nicht empfohlen).
- Oberfläche: System → Systemeinstellungen → Benutzerauthentifizierung → „Anmeldeeinstellungen“
  (nur Captcha und Kontosperre; Anmeldemethoden und Fremdsysteme gibt es weiterhin nur mit Lizenz).
- Mit gültiger MaxKB-Lizenz gelten unverändert deren Einstellungen.
- Tests: `cd apps && python manage.py test fredki_auth`.

### Spracherkennung mit eigenem Whisper-Server (whisper.cpp)

- `apps/models_provider/impl/openai_model_provider/model/stt.py`:
  - Sprache nicht mehr fest `zh`. Ohne Angabe erkennt Whisper die Sprache selbst; optional
    über Modellparameter `language` oder Umgebungsvariable `FREDKI_STT_LANGUAGE` (z. B. `de`).
  - Verbindungstest: Hat der Server kein `/models` (whisper.cpp), wird stattdessen eine kurze
    Probe-Transkription gemacht.
- Einbindung: Modell „OpenAI“ → Typ Spracherkennung, API-Adresse `https://whisper.edugo-server.de/v1`,
  API-Key beliebig (z. B. `none`), Modellname `whisper-large-v3-turbo`.

### Deutsche Zeitzone und direkterer Assistent

- `installer/Dockerfile`: `MAXKB_TIME_ZONE=Europe/Berlin` als Vorgabe im Image. MaxKB nimmt
  sonst `Asia/Shanghai` (`apps/maxkb/conf.py`), dadurch lag `{{global.time}}` 7 Stunden falsch.
  Per Umgebungsvariable weiterhin überschreibbar.
- `deploy/fredki-komplett/setup/setup.py`: Anweisung des „FredKI Assistent“ geschärft – aktuelle
  Daten immer zuerst per Websuche, keine erfundenen Zahlen, kurze Antworten ohne Optionsmenüs,
  höchstens eine Rückfrage, nur tatsächliche Fähigkeiten nennen.

### FredKI-Dateiausgabe + Werkzeug „Dokument erstellen“ (PDF, Word, Excel)

Neue Dateien (konfliktfrei):

- `apps/fredki_files/` – liefert von Werkzeugen erzeugte Dateien unter
  `<chat-pfad>/fredki-datei/<token>/<datei>` aus; Ablage `/tmp/fredki-dateien`,
  automatische Löschung nach 24 h (`FREDKI_FILES_DIR`, `FREDKI_FILES_TTL_HOURS`).
  Liefert nur echte Dateien mit erlaubter Endung (keine Symlinks/Hardlinks/HTML).
- `fredki-tools/dokument-erstellen/` – Werkzeug-Code und Anleitung

Geänderte Dateien (bei Upstream-Merges prüfen):

| Datei | Änderung |
|---|---|
| `apps/maxkb/urls/web.py` | eine Zeile: Route `fredki-datei/` unter dem Chat-Pfad eingebunden |

### Hinweis „Experimentelle Version“ (nur Lab – nicht ins Original übernehmen)

- `README.md`: Warnhinweis ganz oben (experimentell, nicht für Produktivbetrieb, Verweis auf `lernsteine/FredKI`)
- `.github/workflows/fredki-image.yml`: Paketbeschreibung je nach Repo – im Lab als experimentell gekennzeichnet

### Komplettpaket „FredKI Komplett“ (Bilder + Websuche, fertig eingerichtet)

Neue Dateien (konfliktfrei), alles in `deploy/fredki-komplett/`:

- `docker-compose.yml` – FredKI, SearXNG (eigene Suchmaschine), Caddy (HTTPS) und ein
  einmaliger Einrichtungs-Container
- `setup/setup.py` – richtet über die Admin-API ein: Admin-Passwort, Ministral als
  Sprach- und Bildmodell, Werkzeuge „Websuche“, „Seite lesen“ und „Dokument erstellen“,
  Agent „FredKI Assistent“ (Bilder, Websuche, Dokumente, aktuelles Datum) inkl. Veröffentlichung
- `setup/tools/` – Quellcode der Werkzeuge; `dokument_erstellen.py` ist eine Kopie aus
  `fredki-tools/dokument-erstellen/` (bei Änderungen beide anpassen)
- `install.sh`, `.env.example`, `Caddyfile`, `searxng/settings.yml`, `ANLEITUNG.md`

Am FredKI-Code selbst wird nichts geändert – alles nutzt Bordmittel.

### Fertiges Docker-Image und einfache Installation

Neue Dateien (konfliktfrei):

- `.github/workflows/fredki-image.yml` – baut bei jeder Änderung auf `v2` das Image
  `ghcr.io/lernsteine/fredki-lab:latest` (plus feste Version `<commit>`)
- `deploy/` – `docker-compose.yml`, `.env.example`, `install.sh` für Hoster
- `INSTALLATION.md` – Installationsanleitung für Hoster

Hinweis: Die von MaxKB übernommenen Workflows `sync2gitee.yml` (bei jedem Push) und
`llm-code-review.yml` (bei Pull Requests) laufen mangels Zugangsdaten ins Leere und
können unter *Actions* deaktiviert werden.

### Schwedisch (sv-SE) als Oberflächensprache

Neue Dateien (konfliktfrei):

- `ui/src/locales/lang/sv-SE/` – vollständige schwedische Übersetzung aller
  Oberflächentexte (1.862 Schlüssel, Basis: `en-US`)

Geänderte Dateien (bei Upstream-Merges prüfen):

| Datei | Änderung |
|---|---|
| `ui/src/main.ts` | Element-Plus-Sprachpaket `sv` importiert und als `'sv-SE'` registriert |
| `ui/src/chat.ts` | dito für die Chat-Oberfläche |
| `ui/src/locales/index.ts` | Browsersprache `sv*` wird automatisch als `sv-SE` erkannt |

Hinweise:

- Wie bei Deutsch sind nur die Oberflächentexte übersetzt. Meldungen aus dem
  Backend (Django, `apps/locales/`) erscheinen weiterhin in der Fallback-Sprache.
- Kommen in `en-US` neue Schlüssel hinzu, fehlen sie in `sv-SE`, bis sie
  nachgetragen werden; die Oberfläche zeigt dann den Fallback-Text.
