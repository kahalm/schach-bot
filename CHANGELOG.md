# Changelog

Alle nennenswerten Änderungen am Schach-Bot. Format angelehnt an
[Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionierung nach
[SemVer](https://semver.org/lang/de/) (`major.minor.bugfix`).

## [2.84.8] - 2026-12-26
### Fixed
- **Puzzles aus den lokalen Büchern:** Die Lösung bricht nicht mehr mitten in der Partie ab, wenn das Buch eine
  Nebenvariante enthält, die sich nicht lesen lässt. Das betraf etwa die Hälfte der Aufgaben, in einigen standen
  dadurch auch unmögliche Züge; rund 50 beginnen jetzt an der richtigen Trainingsstellung.
- **Lange Lösungen:** Lösung, ganze Partie und Kapitelzüge werden auf die Längengrenze von Discord gekürzt; vorher
  lehnte Discord sie ab und es kam nichts an.
### Changed
- Der Bot läuft auf Python 3.15 (bisher 3.13).
- Pakete angehoben, darunter chess 2.1 (löst python-chess 1.x ab), anthropic 2.25 (API-Version 2026-10-21),
  svglib 2.6 (mehrere Sicherheitslücken geschlossen), reportlab 5.2 und lxml 6.2; dazu die GitHub Actions.

## [2.84.7] - 2026-12-25
### Fixed
- **Termine:** Bereiche über den Jahreswechsel („27.12.-02.01.2027“) beginnen im richtigen Jahr; schon gespeicherte
  berichtigt der nächste Import.
- **Termine:** Scheitert die Ankündigung eines freigegebenen Turniers, erfährt es der Prüfer und kann erneut freigeben,
  ohne dass doppelt gepostet wird.

## [2.84.6] - 2026-12-25
### Fixed
- **Termine:** Abgelehnte Turniere bleiben als abgelehnt vermerkt und kommen beim nächsten Import nicht wieder als neu.
  Listen, Erinnerungen und Freigaben lassen sie weg, das Aufräumen alter Termine entfernt sie nach 90 Tagen.
### Changed
- **Webhook-Server:** Der Rumpf einer Meldung muss nach 15 Sekunden da sein, stille Verbindungen enden nach 75 Sekunden.
- Pakete angehoben (aiohttp 3.14.5, certifi 2026.11.20, Pillow 13).

## [2.84.5] - 2026-12-24
### Fixed
- **Wochenpost:** Der Fortschritt wird jetzt auch in archivierten Threads aktualisiert (bisher „400 Bad Request
  (error code: 50083): Thread is archived“). Der Bot sammelt die Meldungen 60 Sekunden, öffnet den Thread kurz,
  schreibt den neuesten Stand und archiviert ihn wieder; ein Neustart dazwischen wird nachgeholt. Ist der Thread
  gesperrt oder fehlen Rechte, entfällt das Update mit einer einzigen Warnung je Wochenpost.
- **Wochenpost:** Kann der Bot den Thread wegen einer Störung bei Discord gerade nicht abrufen, gehen Fortschritt
  und Glückwunsch-DM nicht mehr verloren: Der Fortschritt wird nachgeholt, die DM geht sofort raus.

## [2.84.4] - 2026-11-10
### Fixed
- **Termine:** Datumsbereiche in Kurzform „T.-T.MM.JJJJ“ über ein Monatsende wurden falsch gelesen (der Starttag
  wurde auf den Endmonat bezogen: „28.-1.02.2027“ → 28.02.2027, „29.-2.02.2027“ → kein Datum). Ist der Starttag
  größer als der Endtag, liegt der Start jetzt im Vormonat bzw. im Januar im Dezember des Vorjahres.

## [2.84.3] - 2026-11-10
### Fixed
- **Tests:** Der Termin-Import-Test legte den Datumsbereich „T.-T.MM.JJJJ“ je nach Tagesdatum über eine
  Monatsgrenze (z. B. „29.-2.02.2027“) und wurde dann rot; der Bereich liegt jetzt immer innerhalb eines Monats.

## [2.84.2] - 2026-11-09
### Security
- **KI-Chat:** Der Bot antwortet per DM nur noch Mitgliedern des Heim-Servers (`GUILD_ID`) oder Nutzern auf der
  Chat-Whitelist — wie die Begrüßungs-DM; ohne `GUILD_ID` unverändert alle (Review G4-001).
### Fixed
- **Bibliothek:** Ergeben zwei Autor-Ordner über das Beiblatt dieselbe Katalog-Id, werden ihre Dateien beim Reindex
  zusammengeführt statt dass eine Gruppe still aus dem Katalog fällt; die Kollision steht im Log (G4-005).

## [2.84.1] - 2026-11-09
### Fixed
- **Tagespuzzle:** Nach einem Neustart und für spät gelöste frühere Dailys gibt es keine „Du hast das heutige Tagespuzzle
  gelöst“-DMs mehr — die alten Posts werden nur noch in der Löser-Liste aktualisiert (Review S2-004).
- **Konfiguration:** Leere Werte für `GUILD_ID`, `CHANNEL_ID`, `WOCHENPOST_CHANNEL_ID` und `WEBHOOK_PORT` gelten als Vorgabe
  statt den Start abzubrechen; die Compose reicht `CHANNEL_ID` mit Vorgabe `0` durch (S2-005).
- **Turnier-Abos:** `/turnier_sub` nimmt nur noch Tags an, die der Termin-Import vergibt, und lehnt Tippfehler mit der
  Tag-Liste ab; die Turnier-Befehle lesen und schreiben `turnier.json` außerhalb des Event-Loops (S2-013).
### Added
- **Logging:** Jede Zeile nach Elasticsearch trägt `labels.MessageTemplate` (unformatiertes Template bzw. Text mit
  Zahlen als `{n}`) — der log-watcher erkennt Bot-Fehler damit als eigene Fehlerarten (S2-012).
- **Vorlage:** `.env.example` nennt `ES_URL`, `ES_INDEX_PREFIX` und `CHAT_DAILY_TOKEN_CAP`; das Chat-Tageslimit ist per
  Stack einstellbar (Vorgabe 60 000), der Compose-Test prüft beide Richtungen (S2-009).

## [2.84.0] - 2026-10-29
### Fixed
- **Tagespuzzle:** Wer ein früheres Daily erst nach dem nächsten Post löst, erscheint jetzt trotzdem in dessen Löser-Liste.
  `daily_post.json` merkt sich die letzten 7 Dailys unter `history`; der `puzzle-attempt`-Webhook aktualisiert auch diese
  Posts (vorher „not current daily“ verworfen), und nach dem Start holt `refresh_history()` verpasste Stände nach.

## [2.83.37] - 2026-10-26
### Security
- **Freitext-Echos:** `/resourcen`, `/youtube` und `/wanted` können niemanden mehr per @everyone, @here oder Rolle anpingen
  (`AllowedMentions` global am Bot, Codereview S4-004).
- **Rechte nur im Heim-Server:** Mit gesetzter `GUILD_ID` zählen Admin- und Moderator-Rechte nur noch am Mitglied des
  Heim-Servers; die Moderator-Rolle lässt sich per `MODERATOR_ROLE_ID` festlegen (0/leer = Name „moderator“), Codereview S4-006.
- **KI-Chat:** Bei großen Büchern verweist das Chat-Werkzeug auf `/bibliothek`, statt Link und Share-Passwort als bleibende DM zu
  senden; das Passwort steht nicht mehr im DM-Log (Codereview N10-003).

## [2.83.36] - 2026-10-26
### Fixed
- **Turnier-Import:** Antwortet die Terminquelle dreimal mit einem HTTP-Fehler, wird keine Fehlerseite mehr als leere
  Terminliste eingelesen; die Ausnahme geht an den Aufrufer (`/turnier_parse` und der Auto-Parse fangen sie ab).
- **Admin-Listen:** Der Hinweis „_(gekuerzt)_“ wird in die 4 096-Zeichen-Grenze eingerechnet; es fallen ganze Zeilen weg
  statt das Discord-Limit zu reißen.
- **Bibliothek:** Die Formatwahl ruft ohne übergebene Größen kein `getsize` mehr im Event-Loop auf (Rest von S4-025).

## [2.83.35] - 2026-10-25
### Fixed
- **Bot startete nicht mehr (Absturzschleife seit 2.83.34):** Seit der Bibliothek-Zerlegung ist `library` ein Paket unter
  `/app/library/` — der Bibliotheksordner war aber genau dorthin eingehängt und verdeckte das Paket
  (`module 'library' has no attribute 'setup'`). Einhängepunkt jetzt `/data/library`, `LIBRARY_INDEX=/data/library/index.txt`
  (docker-compose.yml, README; die Stacks auf dem Server sind bereits umgestellt).

## [2.83.34] - 2026-10-25
### Changed
- **Technischer Umbau ohne Funktionsänderung (Codereview 2026-09-29, Zerlegung Z40–Z42):** Schachrallye/Turniere
  (`commands/schachrallye.py` → `rallye`, `turnier`, `termine`, `turnier_store`, `turnier_loops`), Bibliothek
  (`library.py` → Paket `library/` mit `config`, `tags`, `catalog`, `search`, `sharing`, `views`, `commands`) und
  Bot-Einstieg (`bot.py` → `commands/admin`, `commands/welcome`, `puzzle/daily_task`, `core/command_sync`) in kleinere
  Module zerlegt. Befehle, Optionen, Hilfe, Loops und Texte sind unverändert (Befehls-Diff leer, Tabellentests vorher).
### Fixed
- **Bibliothek:** Die Prüfung, ob ein SFTPGo-Link für große Bücher erlaubt ist, lädt bei aktiver
  Gemeinfreiheits-Sperre den Katalog nicht mehr im Event-Loop (Buchauswahl, Versand, KI-Chat) — Rest von S4-025.

## [2.83.33] - 2026-10-11
### Fixed
- **Tagespuzzle zeigt Löser, die schon vor dem Post gelöst haben.** Das Puzzle ist auf RookHub
  ab Mitternacht lösbar, der Discord-Post kommt später. Bisher stand im frischen Post
  „Noch niemand“, bis der nächste Versuch den Webhook auslöste. Außerdem holte der Catch-up
  nach einem Bot-Neustart die Ergebnisse nur ab dem Post-Zeitpunkt (`since`) und strich so die
  frühen Löser wieder. Jetzt wird der Löser-Stand direkt nach dem Posten geholt (Tages-Loop,
  Nachholen, `/daily`, Regenerate-Webhook), und zwar ohne `since`, wie es auch der Webhook liefert.

## [2.83.32] - 2026-10-01
### Fixed
- **`/reminder`: gesperrte DMs zählen jetzt auch beim regulären Termin.** Seit 2.83.25 lief der
  Zähler für unzustellbare Nutzer nur bei gelöschtem Konto oder im Nachhol-Zweig. Beim regulären
  Termin fing `post_puzzle` das `Forbidden` je Puzzle selbst ab und meldete nur „0 gepostet“; der
  Reminder wertete das als zugestellt und schickte bei dauerhaft gesperrten DMs weiter einen
  Versuch je Intervall – ohne Ende, samt Fehler-Traceback im Log. Jetzt reicht `post_puzzle` für
  den Reminder (`raise_unreachable=True`) ein `Forbidden` in einer DM weiter, solange noch kein
  Puzzle gepostet ist; der Zähler steigt je Termin, und nach so vielen Fehlschlägen in Folge wie
  fünf tägliche (4-Stunden-Reminder: 25) wird der Reminder beendet – wie bei `/motivation`. Alle
  anderen Aufrufer von `post_puzzle` (Puzzle-Buttons, Chat-Tool) verhalten sich unverändert.
- Liefert `post_puzzle` ohne Fehler 0 Puzzles (z. B. keine Linien gefunden), rückt der Termin
  regulär vor, ein laufender Unzustellbar-Zähler wird dabei aber nicht zurückgesetzt.

## [2.83.31] - 2026-10-01
### Fixed
- **Bibliothek: schnelle Klicks auf Vor/Zurück überholen sich nicht mehr.** Seit 2.83.18 baut
  `_library_page` die Seite in einem Thread; zwei schnelle Klicks liefen dadurch gleichzeitig, und
  der erste las beim Neuaufbau der Buch-Auswahl schon die Seite des zweiten. Das Embed zeigte dann
  Seite 2, die Auswahl die Bücher von Seite 3 mit den Dateigrößen von Seite 2. Jetzt arbeitet eine
  Sperre je Ansicht die Klicks nacheinander ab (zweimal Weiter = zwei Seiten weiter, wie vor
  2.83.18), und die aktuelle Seite gilt erst, wenn Embed und Größen fertig sind.
- Auch der SFTPGo-Link (`Path.resolve` auf dem Bibliotheks-Mount) und das Chat-Tool „Buch
  schicken“ (Suche, Formatprüfung, Link) lesen die Bibliothek jetzt in einem Thread statt im
  Event-Loop. Anzeige unverändert.

## [2.83.30] - 2026-09-30
### Changed
- **Doku: vollständige Modulliste und die Deploy-Kopplung mit RookHub.** Die Architektur-Tabelle
  in `CLAUDE.md` ließ Module aus, darunter die sicherheitsrelevanten `core/webhook_server.py`,
  `core/discord_link.py` und `core/es_client.py`, und nannte ein nicht existierendes
  `commands/wochenpost.py` (die Datei heißt `weeklypost.py`). Jetzt steht jede Datei mit ihrer
  Rolle in der Tabelle, ohne Zählwerte; `tests/test_ci_gate.py` prüft, dass die Liste zur
  Dateiliste passt (neue Datei ohne Eintrag oder Eintrag ohne Datei → rot).
- Der Kommentar in `puzzle/rookhub.py`, RookHub akzeptiere für `/api/bot/player-progress` weiter
  die alte Signatur ohne Zeitstempel, war falsch: RookHub lehnt sie seit v0.355.0 mit 401 ab.
  Korrigiert; `CLAUDE.md` beschreibt die HMAC-Regeln zwischen Bot und RookHub jetzt an einer Stelle.
- Neu im README: Abschnitt „Deploy-Kopplung mit RookHub“ – welche Bot- und RookHub-Stände
  zusammen laufen müssen (Bot ≥ 2.73.0 für `/motivation` gegen RookHub ≥ v0.355.0, RookHub
  ≥ v0.184.33 für die Webhooks gegen Bot ≥ 2.83.12, `build-info` ab Bot 2.81.0/RookHub v0.355.0)
  und was bei einem Rollback bricht.

## [2.83.29] - 2026-09-30
### Changed
- **KI-Chat-Befehle nur noch mit `CLAUDE_API_KEY`.** Ohne Key (in beiden Stacks seit dem
  25.09. abgeschaltet) standen `/chat_whitelist` und `/chat_clear` weiter in der Befehlsliste und
  in `/help`, eine DM an den Bot blieb aber stumm. Jetzt registriert `commands/chat.py` die Befehle
  und den DM-Listener nur mit Claude-Client; ohne Key fehlen sie auch in `/help`, und beim Start
  steht eine Info-Zeile im Log. Eine schon gespeicherte Chat-Historie bleibt in
  `config/chat.json` liegen und ist mit Key wieder per `/chat_clear` löschbar.
### Removed
- **`upload_many_to_lichess`** (107 Zeilen, Multi-Kapitel-Upload in eine Lichess-Studie) samt
  Re-Export in `puzzle/__init__.py`: außer dem Re-Export gab es keinen Aufrufer und keinen Test.

## [2.83.28] - 2026-09-30
### Fixed
- **`/test` zeigt die Rallye-Erinnerung als Dry-Run statt einer eigenen Kopie.** Nach jedem
  `/test` schickte der Bot eine „Turnier-Erinnerung“ per DM über alle abonnierten Tags und alle
  künftigen Termine – auch nicht freigegebene, schon erinnerte oder Wochen entfernte, und auch
  ohne Turnier-Channel. Der echte Reminder erinnert aber nur an freigegebene, noch nicht
  erinnerte Schachrallye-Termine in den nächsten 7 Tagen, als Post im Turnier-Channel; für andere
  Tags gibt es nur den Ping bei neuen Turnieren. `/test` meldete also Erfolg, wo der echte Pfad
  schwieg. Jetzt wählt eine gemeinsame Funktion (`schachrallye.due_reminders`) die fälligen Termine
  für den Loop und für `/test`; Rallye-Abonnenten unter den Admins sehen nach `/test` ephemer, was
  der nächste Lauf posten würde (dasselbe Embed), ob ein Turnier-Channel gesetzt ist und wie viele
  Abonnenten erwähnt würden. Gepostet oder als erinnert markiert wird dabei nichts.

## [2.83.27] - 2026-09-30
### Fixed
- **Spieler-Tagging bei der Turnier-Freigabe nur noch aus dem Heim-Server.** Seit dem
  Daily-Spiegel ist der Bot in einer zweiten Guild. Der Namensindex für das Feld „Spieler taggen“
  lief über alle Guilds in der Reihenfolge, die Discord liefert; hieß dort jemand ebenfalls „Max“,
  wurde still der fremde Nutzer im Turnier-Channel erwähnt, und Namen, die es nur in der fremden
  Guild gab, landeten nie unter „Nicht gefunden“. Jetzt zählen nur Mitglieder des Heim-Servers
  (`GUILD_ID`); ohne `GUILD_ID` bleibt es bei allen Guilds.
### Changed
- **Eine Guild-Reihenfolge für die Mitglieder-Auflösung.** `core/permissions.py`
  `iter_guilds_home_first(bot)` (Heim-Server zuerst, dann die übrigen, jede Guild einmal) ersetzt
  die zwei Kopien in `display_name_cached` und `motivation._get_member`.

## [2.83.26] - 2026-09-30
### Fixed
- **Sauberer Stopp statt SIGKILL nach 10 Sekunden.** `python bot.py` lief im Container als PID 1
  ohne Signal-Handler; ein SIGTERM von `docker stop` oder dem nächtlichen Watchtower-Neustart kam
  nie an, Docker beendete den Bot erst nach 10 s hart. Die Gateway-Sitzung blieb offen (der Bot
  wirkte bis zum Heartbeat-Timeout online), und wartende Log-Dokumente für Elasticsearch gingen
  verloren. Jetzt ist `tini` im Image der Init-Prozess und reicht das Signal weiter, `bot.py`
  schließt die Verbindung per `bot.close()` und sendet danach die ES-Warteschlange höchstens
  2 Sekunden lang nach. Die Stack-Compose braucht dafür kein `init: true`.
- **Verlorene Elasticsearch-Dokumente werden gemeldet.** Der ES-Sender ignorierte die Antwort und
  verwarf bei voller Warteschlange still; lehnte ES Dokumente ab (fehlende Pipeline,
  Mapping-Konflikt) oder hing es, sah der log-watcher nur Stille. Jetzt zählt der Sender
  Ablehnungen (HTTP ≥ 300), Fehler/Timeouts und verworfene Dokumente und schreibt sie höchstens
  einmal je Stunde als Warnung ins Log (`bot.log`), beim Beenden einmal zusammengefasst.

## [2.83.25] - 2026-09-30
### Fixed
- **`/reminder` versucht einen unzustellbaren Nutzer nicht mehr jede Minute.** Scheiterte die DM
  (DMs geschlossen, Konto weg oder ein anderer Fehler), rückte der Reminder-Loop den Termin nicht
  vor und versuchte es in jeder Minute erneut – ohne Ende, samt Warnzeile. Im Nachhol-Zweig nach
  einer Bot-Pause bekam der Nutzer außerdem die Nachricht „Ich war leider offline …“ jede Minute
  wieder, wenn danach etwas schiefging. Jetzt gilt dieselbe Zustellregel wie bei `/motivation`
  (neu `core/dm_delivery.py`): Bei gelöschtem Konto, oder wenn schon die Nachhol-Nachricht an
  gesperrten DMs scheitert, rückt der Termin regulär vor und ein Zähler läuft mit; liegen die
  Fehlschläge in Folge so weit auseinander wie fünf tägliche (4-Stunden-Reminder: 25 Versuche),
  wird der Reminder beendet. Beim regulären Termin zählten gesperrte DMs in dieser Version noch
  nicht mit – dort blieb es bei einem Versuch je Intervall (behoben in 2.83.32). Andere Fehler
  bekommen höchstens drei Versuche im Minutentakt, dann folgt der nächste reguläre Termin.
  Sobald die erste DM des Nachhol-Zweigs raus ist, rückt der Termin auf jeden Fall vor. Ein
  zwischenzeitlich neu gesetzter `/reminder` wird dabei weder überschrieben noch gelöscht.

## [2.83.24] - 2026-09-30
### Fixed
- **Wochenpost-Ankündigung legt bei einem Fehler keinen weiteren Thread mehr an.** Der Bot legte
  den öffentlichen Thread an, bevor er die Ankündigung hineinschrieb, und merkte sich den Post
  erst danach. Scheiterte der Versand, blieb ein leerer Thread stehen, und der nächste Lauf
  30 Minuten später legte den nächsten an – bei einem Dauerfehler bis zu 336 leere Threads in
  einer Woche. Jetzt merkt sich der Bot den Thread direkt nach dem Anlegen
  (`config/weekly_posts.json`, neues Feld `pending`, alte Dateien werden weiter gelesen) und
  schreibt beim nächsten Versuch in denselben Thread; nur wenn der inzwischen gelöscht ist,
  entsteht ein neuer. Nach 10 Fehlversuchen je Post gibt er auf und warnt einmal im Log.
- **Discord-Grenzen im Wochenpost und in der Tagespuzzle-Löserzeile.** RookHub erlaubt
  Wochenpost-Titel bis 300 Zeichen, Discord im Embed-Titel nur 256 – ein längerer Titel ließ
  Discord jede Ankündigung ablehnen. Der Titel wird jetzt an einer Wortgrenze auf 256 Zeichen
  gekürzt (`…`). Das Fortschrittsfeld im Wochenpost und die Löserzeile des Tagespuzzles bleiben
  unter 1024 Zeichen: Bei vielen langen Namen fallen hinten Einträge weg und zählen bei
  „+N weitere“ mit, die Fußzeile bleibt. Gemeinsamer Helfer: `core/discord_text.py`
  (`clip`, `fit_list`).

## [2.83.23] - 2026-09-30
### Changed
- **`bot.py`: Env-Parsing als Funktion, Start nur noch über `main()`.** Der Einstieg brach beim
  Import ohne `DISCORD_TOKEN` mit `SystemExit` ab und rief am Modulende `bot.run(...)` auf; er
  ließ sich in Tests nur mit Fake-Token und gestubbtem Bot laden, andere Tests wichen auf
  Quelltext-Vergleiche aus.
- Jetzt liest und prüft `core/config.py` (`load()` → `BotConfig`) alle Start-Werte; ungültige
  Zahlen brechen wie bisher mit derselben Meldung ab. Token-Prüfung, `dm_log.install()`,
  `set_guild_id()` und `bot.run()` stehen in `main()` hinter `if __name__ == '__main__'`
  (`python bot.py` startet unverändert). `import bot` registriert nur noch Befehle und Events.
- Erster Schritt der Zerlegung (`/help` liegt seit 2.83.20 in `commands/help.py`); die
  Admin-Befehle (`commands/admin.py`) und der Daily-Loop (`puzzle/daily_task.py`) folgen
  getrennt. Neues Netz dafür: `tests/test_bot_import.py` lädt `bot.py` mit dem echten
  discord.py ohne Token und prüft die Befehlsliste (48) samt generierter Hilfe;
  `tests/test_config.py` prüft das Env-Parsing.

## [2.83.22] - 2026-09-30
### Fixed
- **Keine Begrüßungs-DM mehr an Mitglieder fremder Guilds.** `on_member_join` begrüßte jeden
  Neuzugang jeder Guild, in der der Bot ist – auch in der Zusatz-Guild mit dem gespiegelten
  Tagespuzzle. Dort bekam jedes neue Mitglied unaufgefordert die deutsche DM über „Turniere in
  Tirol“, `/bibliothek`, `/reminder` usw., obwohl dort nur `/puzzle` registriert ist (Risiko
  von Spam-Meldungen gegen den Bot). Jetzt begrüßt der Bot bei gesetzter `GUILD_ID` nur
  Beitritte zur Heim-Guild und bei der ersten DM nur deren Mitglieder; wer (noch) nicht dazu
  gehört, wird auch nicht als begrüßt vermerkt und bekommt die Begrüßung beim späteren Beitritt.
  Ohne `GUILD_ID` bleibt alles wie bisher.
- **`/puzzle` antwortet in der Sprache der Guild.** `/puzzle` ist als einziger Befehl auch in
  Zusatz-Guilds registriert, antwortete dort aber immer deutsch („✅ 1 Puzzle(s) wurde(n) dir per
  DM gesendet“), obwohl deren Daily-Channel auf `en` stehen kann. Jetzt nehmen die Antworten
  (und der Link-Text der Puzzle-DM) die Sprache des Daily-Channels dieser Guild
  (`DAILY_EXTRA_CHANNEL_IDS=…:en`, sonst `DAILY_DEFAULT_LANG`), ohne eigenen Daily-Channel die
  Discord-Sprache des Aufrufers. In der Heim-Guild und per DM bleibt `/puzzle` deutsch.

## [2.83.21] - 2026-09-30
### Fixed
- **`/help` zeigt nur noch Befehle, die der Aufrufer ausführen kann.** Moderatoren (Rolle
  „moderator“ ohne Administrator-Recht) sahen in `/help` den ganzen Admin-Bereich (`/daily`,
  `/log`, `/dm-log`, `/test` …), fanden die Befehle aber nicht im Menü: alle 17 Admin-Befehle
  tragen `default_permissions(administrator=True)`, Discord blendet sie für Nicht-Admins aus.
  Jetzt prüft die Hilfe je Befehl beides – Discord-Sperre und Laufzeit-Prüfung
  (`core.permissions.can_run`). **Keine Rechteänderung:** wer einen Befehl bisher ausführen
  konnte, kann es weiter; der Moderator-Zweig wirkt wie bisher bei `user:`-Parametern von
  `/puzzle`, `/schachrallye_sub`, `/turnier_sub` und `/motivation`.
- **Eine Ablehnung für alle Admin-Befehle.** Statt vier Schreibweisen („Nur für Admins.“, „Nur
  fuer Admins/Moderatoren.“ …) an 13 Stellen antworten alle über `require_privileged()` mit
  „⚠️ Nur für Admins/Moderatoren.“; nach einem `defer` kommt die Ablehnung als Folgenachricht.

## [2.83.20] - 2026-09-30
### Changed
- **`/help` wird aus den registrierten Befehlen erzeugt.** Hilfe, Übersicht und Begrüßung waren
  an vier Stellen händisch gepflegt und liefen dem Befehlsbestand davon: `/help` erklärte noch
  `/train 0`, `/next 5` und `/blind moves:5 anzahl:2 buch:3`, obwohl diese Befehle nur noch einen
  Hinweis ausgeben; `/randompuzzle`, `/blindpuzzle`, `/bestenliste` und `/reindex` fehlten.
- Jetzt baut `commands/help.py` jeden Eintrag aus Name, `description` und den `@describe`-Texten
  der Registrierung – dieselben Texte, die Discord im Befehlsmenü zeigt. Den Bereich trägt jeder
  Befehl selbst (`extras={'help': 'puzzle'}` usw., `None` = ausgeblendet). Ein Spiegeltest
  (`tests/test_cmd_info.py`) prüft, dass jeder Befehl einen gültigen Bereich hat und die Hilfe
  genau die registrierten Befehle zeigt. Das Chat-Werkzeug `get_help` liest ebenfalls von dort
  statt über `import bot` (das hätte das Startskript ein zweites Mal ausgeführt).
- **Abgelöste Befehle `/blind`, `/train`, `/next`:** aus Begrüßung und `/help` gestrichen, für
  eine Version noch als parameterlose Hinweis-Stubs da (vorher sechs wirkungslose Parameter).
  Wer sie tippt, bekommt weiter den Verweis auf RookHub, `/puzzle` bzw. `/blindpuzzle`; danach
  fallen sie weg.
- Begrüßungs-DM: `/stats` („Deine Statistiken“) gestrichen – der Befehl ist nur für Admins;
  statt `/blind` steht dort jetzt `/blindpuzzle`.

## [2.83.19] - 2026-09-30
### Security
- **Lieferkette: Abhängigkeiten gepinnt, Laufzeit-Image ohne Compiler.** Alle zehn Pakete waren
  nur nach unten begrenzt (`>=`), ohne Lock und ohne Hashes; jeder Image-Build löste neu auf. Ein
  Breaking Release (z. B. discord.py 3.0) oder eine kompromittierte Version wäre ungeprüft ins
  `:dev`-Image gerutscht und von Watchtower nachts ausgerollt worden (vgl. 2.62.1: ungepinntes
  reportlab → Tagespuzzle ohne Brett).
- Jetzt: `requirements.lock` (pip-compile `--generate-hashes`, Python 3.13) pinnt alle 43 Pakete
  mit Hashes; Dockerfile und CI installieren nur noch daraus mit `--require-hashes`.
  `requirements.txt` bleibt die Eingabe mit den direkten Abhängigkeiten. Updates sind damit ein
  bewusster Lock-Commit (Befehl in `CLAUDE.md`).
- Dockerfile mehrstufig: Build-Stage mit `build-essential`/`libcairo2-dev`/`pkg-config`/`libffi-dev`
  baut ein venv, die Laufzeit-Stage übernimmt es und bringt nur `libcairo2` mit – kein Compiler,
  keine `-dev`-Pakete mehr im Image. Der Build-Smoke (`tests/test_rendering.py`) läuft in der
  Laufzeit-Stage und prüft damit auch die cairo-Laufzeitbibliothek.
- `release.yml`: neuer Job `audit` mit `pip-audit` gegen den Lock (nur Warnung, blockiert kein
  Image); alle Actions (auch in `changelog-discord.yml`) auf Commit-SHA gepinnt (gleiche Stände
  wie die bisherigen Major-Tags). `tests/test_ci_gate.py` wacht über Lock, SHAs und Dockerfile.

## [2.83.18] - 2026-09-30
### Fixed
- **Bibliothek: Seitenaufbau ohne Datei-Zugriffe im Event-Loop.** Die Buch-Auswahl von
  `/bibliothek`, `/tag` und `/autor` las je Eintrag `isfile`/`getsize` im Konstruktor, und das
  Embed prüfte über `_collect_formats` bis zu vier Dateien je Buch – beides im Event-Loop, nach
  der Suche und bei jedem Vor/Zurück. Hängt der Bibliotheks-Mount (mergerfs/Syncthing), standen
  alle Befehle, der Webhook-Empfänger und der Heartbeat, bis er wieder antwortete.
- Jetzt baut `_library_page` Embed und Dateigrößen einer Seite in einem Thread; `_BookSelect`
  bekommt die Größen fertig übergeben und macht selbst keine Datei-I/O mehr. Auch der
  SFTPGo-Link nimmt die schon bekannte Dateigröße, statt sie im Loop erneut zu lesen. Anzeige
  unverändert.

## [2.83.17] - 2026-09-30
### Fixed
- **`docker-compose.yml` reicht `DAILY_EXTRA_CHANNEL_IDS` und `DAILY_DEFAULT_LANG` durch.** Die
  Repo-Compose zählt die Variablen einzeln auf (kein `env_file`), die `.env` liegt nicht im Image.
  Wer den Bot nach `.env.example` aus dem Repo aufsetzte, bekam still nur den Haupt-Channel und
  Deutsch – die Spiegel-Channels und die Channel-Sprache kamen nie im Container an. Der
  Prod-Stack reichte beide schon durch; das Repo bildet ihn jetzt wieder ab.
- `WEBHOOK_BIND_HOST` bleibt bewusst draußen: Im Container muss der Bot auf `0.0.0.0` binden,
  sonst erreicht das Port-Mapping den Webhook nicht (Hinweis in `.env.example` und Compose).
- Neuer Guard `tests/test_compose_env.py`: Jeder Schlüssel aus `.env.example` muss in
  `docker-compose.yml` stehen oder mit Begründung auf der Ausnahmeliste; `env_file` ist dort
  verboten.

## [2.83.16] - 2026-09-30
### Security
- **Gemeinfreiheits-Sperre: kein SFTPGo-Link mehr am Schloss vorbei.** Der SFTPGo-Share deckt die
  ganze Bibliothek ab. Wer bei aktiver Sperre (`LIBRARY_ENFORCE_PD`) ein freies Buch über 8 MB
  anforderte, bekam den Browse-Link samt Share-Passwort und konnte im SFTPGo-Web-Client zu jedem
  gesperrten Buch navigieren und es laden.
- Jetzt: Solange die Sperre aktiv ist und ein Buch im Katalog gesperrt ist (auch ein per
  `ignore.json` ausgeblendetes), gibt der Bot keinen Share-Link aus – weder in `/bibliothek`
  (`_send_book`, Format-Buttons) noch über das Chat-Werkzeug `send_library_book`. Die Meldung
  „Datei zu groß“ nennt dann den Grund. Ohne Sperre oder ohne gesperrtes Buch bleibt alles wie
  bisher.
- `docker-compose.yml` reicht `LIBRARY_ENFORCE_PD` jetzt durch; vorher kam der Schalter nie im
  Container an (kein `env_file`, `.env` nicht im Image).
- Betrieb: In `/opt/stacks/SchachDiscordBot{,Dev}/compose.yaml` fehlt `LIBRARY_ENFORCE_PD` unter
  `environment:` ebenfalls – dort nachtragen, sonst bleibt die Sperre auch mit gesetzter `.env` aus.
  Große freie Bücher gibt es bei aktiver Sperre erst wieder über einen eigenen Share, der nur freie
  Bücher enthält.

## [2.83.15] - 2026-09-30
### Security
- **Bot-Heartbeat signiert.** Das Lebenszeichen ging anonym an `POST /api/client-log`
  (`kind=heartbeat_bot`). Dieselbe Zeile konnte jeder ohne Anmeldung erzeugen – ein toter Bot wäre
  für den log-watcher gesund geblieben, solange jemand alle paar Minuten diesen Aufruf schickt.
- Jetzt: Mit `ROOKHUB_STATS_SECRET` meldet sich der Bot an `POST /api/bot/heartbeat`, signiert wie
  die übrigen `/api/bot/*`-Aufrufe (`X-Bot-Timestamp` + `X-Bot-Signature` über den Pfad). RookHub
  schreibt daraus die Zeile mit `labels.HeartbeatService = schach-bot`. Antwortet RookHub mit 404
  (Stand vor dem Endpunkt) oder fehlt das Secret, nimmt der Bot wie bisher `/api/client-log`. Bei
  401/403 (Secret passt nicht) gibt es keinen anonymen Rückfall, sondern einmal eine WARNING.
- Veralteten Kommentar „der Bot selbst loggt nicht nach ES“ korrigiert (der Bot loggt über
  `core/log_setup.py` nach `schach-bot-logs-*`; der Heartbeat-Check des Wächters liest aber
  `rookhub-logs-*`).
- Betrieb: Sobald RookHub mit `/api/bot/heartbeat` und dieser Bot laufen, schreibt der Bot keine
  Zeile `ClientLog heartbeat_bot` mehr. Die Heartbeat-Prüfung des log-watchers dann gleichzeitig
  auf `labels.HeartbeatService = schach-bot` umstellen, sonst meldet er den Bot als tot.
  Reihenfolge: RookHub → Bot → log-watcher-Image → Wächter-Konfig.

## [2.83.14] - 2026-09-30
### Security
- **Slacker-DM: der DM-Text geht nicht mehr nach Elasticsearch.** Der Activity-Watch von
  `/motivation` schrieb bei jeder Slacker-DM den kompletten DM-Text (`dm_text`) ins ES-Log, neben
  Username, Spielname und Minuten – für Admins in Kibana lesbar, ohne dass die
  Datenschutzerklärung das nannte.
- Jetzt: ES bekommt vom Text nur noch die Länge (`dm_text_length`). Der Spielname bleibt und stammt
  wie bisher nur aus der Präsenz von `/motivation`-Abonnenten. Das DM-Log (`config/dm_log.json`,
  ein- und ausgehend, 300 Zeichen, 30 Tage, `/dm-log`) bleibt unverändert; der Modul-Kommentar
  in `core/dm_log.py` beschreibt diesen Umfang jetzt vollständig (Grundlage für den Bot-Abschnitt
  der RookHub-Datenschutzerklärung).
- Betrieb: Vor diesem Stand geschriebene `labels.dm_text` bleiben bis zum Ablauf der ES-Aufbewahrung
  im Index.

## [2.83.13] - 2026-09-30
### Security
- **Privilegierte Intents nur noch, soweit der Bot sie nutzt.** Der Bot forderte `message_content`,
  `members` und `presences` an. Nachrichteninhalt liest er aber nur in DMs und in eigenen Posts
  (beides nimmt Discord vom Intent aus), Präsenzen nur für den Activity-Watch von `/motivation`,
  und Prefix-Befehle gibt es keine. Ein geleakter `DISCORD_TOKEN` hätte mit diesen Intents alle
  Nachrichten und Präsenzen aller Mitglieder in allen Guilds des Bots mitlesen können; zusätzlich
  hielt discord.py Präsenzdaten aller Mitglieder im Speicher.
- Jetzt: `message_content` ist aus. `presences` ist nur an, wenn der Activity-Watch arbeiten kann
  (`ROOKHUB_API_URL` und `ROOKHUB_STATS_SECRET` gesetzt, `commands/motivation.py`,
  `activity_watch_needs_presences`), sonst fordert der Bot den Intent gar nicht an. `members` bleibt
  (Begrüßung, Mitglieder-Cache). Das wirkungslose `bot.process_commands(message)` in `on_message` ist
  entfernt.
- Betrieb: Im Discord Developer Portal „Message Content Intent“ abschalten (und „Presence Intent“,
  wo `/motivation` nicht genutzt wird) – erst das begrenzt einen geleakten Token. Auf Dev prüfen,
  dass DM-Begrüßung und DM-Chat weiter den Text sehen.

## [2.83.12] - 2026-09-30
### Security
- **Webhook-Empfänger verlangt den Zeitstempel.** `/webhook/puzzle-attempt`, `/webhook/weekly-progress`
  und `/webhook/daily-regenerate` akzeptierten ohne `X-Webhook-Timestamp` weiter eine HMAC nur über
  den Body – ohne Zeitfenster, also beliebig oft wieder einspielbar (Port host-veröffentlicht,
  Klartext-HTTP). RookHub schickt den Zeitstempel inzwischen in allen drei Webhooks mit, die
  Gegenrichtung (`BotStatsController`) hat denselben Altzweig schon entfernt.
- Jetzt: Fehlt `X-Webhook-Timestamp` oder ist er leer, antwortet der Bot mit 401 (WARNING im Log);
  signiert wird nur noch `HMAC("<ts>.<body>")` im ±300-s-Fenster (`core/webhook_server.py`,
  `_verify_signature`).
- Betrieb: Ein Rollback von RookHub auf einen Stand ohne `X-Webhook-Timestamp` braucht ab dieser
  Version auch den Bot-Rollback, sonst laufen die Webhooks ins 401 (der Bot holt Löser beim Start
  per `refresh()` nach).

## [2.83.11] - 2026-09-30
### Security
- **`:latest` entsteht nur noch aus einer Release-Marke `vX.Y.Z`, deren Commit auf `main` liegt.**
  `release.yml` reagierte auf jeden Tag `v*` und hängte bei jedem Tag `:latest` um – auch ein
  Sicherungs-Tag wie `vorher-umbau` oder `v-test` auf einem ungemergten Branch wäre nach dem
  Testlauf als `:latest` gebaut und nachts von Watchtower auf Prod ausgerollt worden.
- Jetzt: Der Tag-Trigger lautet `v[0-9]+.[0-9]+.[0-9]+`; der neue Job `release-guard` prüft den
  Tag-Namen noch einmal (`^v[0-9]+\.[0-9]+\.[0-9]+$`) und per `git merge-base --is-ancestor`, dass
  der markierte Commit auf `origin/main` liegt, sonst bricht er ab und es entsteht kein Image.
  `build-and-push` wartet auf `release-guard` und `test`, `:latest` gibt nur `release-guard` frei.
  main-Pushes bauen unverändert `:dev`. `tests/test_ci_gate.py` hält Trigger, Abhängigkeit und
  Freigabe fest und führt das Prüfskript gegen ein Wegwerf-Repo aus.

## [2.83.10] - 2026-09-30
### Security
- **Platzhalter aus `.env.example` gelten nicht mehr als echte Geheimnisse.** `.env.example` trug für
  `ROOKHUB_LINK_SECRET` und `ROOKHUB_STATS_SECRET` denselben Platzhalter
  (`change_me_shared_with_rookhub`), und der Bot übernahm ihn ungeprüft: Blieb er beim Aufsetzen
  stehen, signierte der Bot `?dl=`-Verknüpfungslinks und Bot-Aufrufe mit einem öffentlich bekannten
  Schlüssel und prüfte `/webhook/build-info` damit (die Repos sind öffentlich).
- Jetzt: Beginnt `ROOKHUB_LINK_SECRET`, `ROOKHUB_STATS_SECRET` oder `WEBHOOK_SECRET` mit
  `change_me` bzw. `your_`, gilt der Wert wie leer – das Feature ist aus (keine `?dl=`-Tokens,
  `/motivation` inaktiv und Ergebnis-Abrufe unsigniert, `/webhook/build-info` bzw. der
  Webhook-Empfänger aus) und beim Start steht ein ERROR im Log, der Variable und Feature nennt
  (nie den Wert). Gemeinsamer Helfer `core/secret_env.py`. `.env.example` hat für beide
  RookHub-Geheimnisse eigene Platzhalter.
- Betrieb: Ein Stack, der heute tatsächlich mit einem Platzhalter läuft, verliert nach dem Update
  das jeweilige Feature – dann den echten, mit RookHub geteilten Wert setzen.

## [2.83.9] - 2026-09-30
### Fixed
- **Motivations-DM: „Registrier dich“ nur noch, wenn RookHub wirklich „nicht verknüpft“ meldet.**
  Bisher galt jede 404 von `/api/bot/player-progress` als „nicht verknüpft“ – auch „das Feature ist
  in RookHub nicht konfiguriert“. Fehlte dort `SchachBot__StatsSecret`, bekam jeder verknüpfte
  Abonnent statt seiner persönlichen Motivation die Registrier-DM und beim Spielen den Slacker-Nudge
  mit Registrier-Hinweis; über den Abmelde-Zähler (Tag x/5) konnten Abos sogar automatisch enden.
  Dasselbe passierte, wenn dem Bot selbst `ROOKHUB_STATS_SECRET` fehlte.
- Jetzt: nur 404 mit `{"reason": "not-linked"}` bzw. 404 ohne `reason` (RookHub-Versionen vor
  diesem Stand) zählt als „nicht verknüpft“. 503 `{"reason": "not-configured"}`, 404 mit anderem
  `reason` und ein Bot ohne `ROOKHUB_API_URL`/`ROOKHUB_STATS_SECRET` gelten als „Fortschritt nicht
  verfügbar“: keine DM, kein Abmelde-Zähler, später neuer Versuch – `/motivation` ist damit ohne
  Secret wirklich inaktiv, wie dokumentiert. Für 503 not-configured gibt es eine Warnung im Log
  (einmal, nicht je Abonnent). Mit älterem RookHub verhält sich der Bot wie bisher.

## [2.83.8] - 2026-09-29
### Fixed
- **Das Test-Gate aus 2.83.4 haette jeden CI-Lauf rot gemacht und damit gar kein Image mehr gebaut.**
  `tests/test_trim.py` liest die Snapshot-PGNs `books/*_firstkey.pgn`, aber `books/*.pgn` ist
  gitignored: Im CI-Checkout fehlen sie, `run_all.py` endete mit `FileNotFoundError` (20/21), und
  `build-and-push` (`needs: test`) waere bei jedem main-Push und Tag ausgefallen. Die "21/21 gruen"
  stammten aus dem lokalen Arbeitsbaum mit den Buechern.
- Jetzt: `run_all.py` fuehrt `test_trim.py` als einzige Buecher-Ausnahme (`NEEDS_BOOKS`). Fehlen
  ALLE Snapshot-PGNs (sauberer Checkout, CI), meldet der Lauf sichtbar
  `SKIP test_trim.py (... gitignored ...)` und nennt die Datei in der Zusammenfassung; fehlen nur
  einzelne, laeuft sie und wird rot (mit Liste der fehlenden PGNs statt Traceback). Das CI-Gate
  prueft also alle Offline-Tests ausser der Trim-Snapshot-Regression, die nur lokal mit den
  Buechern laeuft. CLAUDE.md, README und der Kommentar in `release.yml` sagen das;
  `tests/test_ci_gate.py` haelt die Ausnahme und die Skip-Bedingung fest.

## [2.83.7] - 2026-09-29
### Changed
- **Intern, kein sichtbarer Unterschied: Golden-Test fuer die Bibliothek als Netz fuer die spaetere
  Aufteilung von `library.py`.** `test_library_catalog_golden` baut aus einer festen `index.txt`
  (Formate einer Gruppe, Disc-Teile, Jahr in Klammern, gleicher Dateiname in zwei Autor-Ordnern,
  Sidecar-JSON, ungueltige Zeilen, Duplikat) samt altem Katalog den Katalog neu und vergleicht
  `library.json` byte-genau; dazu Ausblenden per `ignore.json`, Tag-/Autorenliste und Suche
  (Rangfolge, alle Woerter, Autor). Die Aufteilung in ein Paket `library/` (Review W1 S4-017) ist
  bewusst verschoben: > 300 geaenderte Zeilen, gehoert in eine eigene Welle.

## [2.83.6] - 2026-09-29
### Changed
- **Intern, kein sichtbarer Unterschied: Testnetz fuer die spaetere Aufteilung von
  `commands/schachrallye.py`.** Der Rallye-Reminder-Loop (7-Tage-Fenster, `reminded`-Flag,
  Nachholen nach einem Sendefehler, kein Post ohne Subscriber/Channel) war in keinem Test
  erreichbar; `test_rallye_loops` holt ihn und den Auto-Parse-Loop ueber `bot._task_loops` und
  haelt das heutige Verhalten fest. `test_fetch_termine_golden` prueft `_fetch_termine` gegen
  eine feste Termin-Seite (Event-Liste exakt, URL, Timeout, User-Agent). Die Aufteilung selbst
  (Review W1 S4-016) ist bewusst verschoben: > 300 geaenderte Zeilen, gehoert in eine eigene Welle.

## [2.83.5] - 2026-09-29
### Fixed
- **`buch` bei `/endless`, `/reminder` und `/ignore_kapitel` verweist nicht mehr auf `/kurs`.** Diese
  drei Befehle arbeiten weiter auf den lokalen PGN-Büchern; `buch` ist dort deren Nummer
  (alphabetisch, 1–N) — `/kurs` zeigt aber die RookHub-Buch-IDs (die `/puzzle buch:` nimmt).
  Beschreibung, `/help` und Fehlertexte sagten trotzdem „Nummer aus /kurs“: `/endless buch:17`
  scheiterte mit „`/kurs` zeigt die verfügbaren Bücher“, `/reminder buch:17` speicherte die ID
  ungeprüft und schickte danach in jedem Intervall eine Fehler-DM.
- Jetzt: `buch` hat bei den drei Befehlen eine **Vorschlagsliste mit den lokalen Buchnamen**
  („2 · The Checkmate Patterns Manual“), Beschreibung und `/help` sagen „lokales Buch, nicht die
  /kurs-ID“, Fehlertexte nennen den gültigen Bereich. `/reminder` lehnt eine ungültige Nummer
  gleich beim Einrichten ab und zeigt in Bestätigung und Status den Buchnamen statt „Buch 7“.
  Das Chat-Werkzeug `send_puzzle` beschreibt `buch` als Nummer aus `list_books`.
- Bestehende Reminder bleiben unverändert (gleiche Nummerierung wie bisher).

## [2.83.4] - 2026-09-29
### Changed
- **Kein Image mehr ohne Testlauf.** `.github/workflows/release.yml` hat einen Job `test`, von dem
  `build-and-push` abhaengt (`needs: test`): schlaegt ein Test fehl, entsteht weder `:dev` (main-Push)
  noch `:latest` (Tag) — vorher lief ausser dem Render-Smoke-Test im Dockerfile gar nichts, und
  Watchtower zog das Image nachts trotzdem auf Dev bzw. Prod.
- **Ein Testbefehl fuer alles: `python tests/run_all.py`.** Startet jede `tests/test_*.py` mit eigenem
  `__main__` in einem eigenen Prozess (21 Dateien, u. a. `test_rookhub`, `test_discord_link`,
  `test_webhook_build_info`, `test_json_store`, `test_state`, `test_selection`, die bisher ueber keinen
  dokumentierten Runner liefen); ausgenommen nur die Lichess-Netz-Tests. CLAUDE.md und README nennen
  ihn als einzigen Testbefehl; `tests/test_ci_gate.py` prueft Workflow-Gate und dass jede Testdatei
  einen Runner hat.

## [2.83.3] - 2026-09-29
### Security
- **Die vier Ergebnis-Abrufe bei RookHub sind jetzt signiert.** Tagespuzzle-Loeser
  (`/api/book-puzzles/{id}/results`), Wochenpost-Fortschritt (`/api/weekly-posts/{id}/results`),
  Monatswertung (`/api/book-puzzles/daily/leaderboard`) und Hall of Fame
  (`/api/book-puzzles/daily/hall-of-fame`) waren anonym und lieferten Discord-ID/-Name aller
  Loeser an jeden. RookHub gibt diese Felder kuenftig nur noch an den Bot heraus; der Bot
  schickt dafuer `X-Bot-Timestamp` + `X-Bot-Signature` = `sha256=HMAC(ROOKHUB_STATS_SECRET,
  "<ts>.<pfad>")` mit — dasselbe Secret und Schema wie beim Fortschritts-Abruf fuer `/motivation`.
- Uebergang ohne Ausfall: Aeltere RookHub-Versionen ignorieren die Header. Lehnt RookHub die
  Signatur ab (401/403, z. B. Secret passt nicht), holt der Bot die Ergebnisse einmal unsigniert
  nach und warnt einmal im Log — die Embeds zeigen dann RookHub-Namen statt @-Erwaehnungen,
  bleiben aber aktuell. Ohne `ROOKHUB_STATS_SECRET` bleibt alles unsigniert wie bisher.
- Reihenfolge beim Ausrollen: zuerst RookHub (signiert = mit, anonym = ohne Discord-Felder),
  dann diesen Bot; `ROOKHUB_STATS_SECRET` muss in beiden Bot-Stacks zu RookHubs
  `SchachBot__StatsSecret` passen.

## [2.83.2] - 2026-09-29
### Security
- **Persoenliche RookHub-Verknuepfungstokens (`?dl=`) landen nicht mehr im Klartext im DM-Log
  und in Elasticsearch.** Das DM-Log (`config/dm_log.json`, per `/dm-log` fuer Admins und
  Moderatoren lesbar, 30 Tage aufbewahrt) speicherte die ersten 300 Zeichen jeder DM — bei
  Raetsel-DMs, `/link` und dem Registrier-Hinweis also das komplette, 30 Tage gueltige Token.
  Die Slacker-DM an nicht verknuepfte Abonnenten ging zusaetzlich vollstaendig als
  `labels.dm_text` nach ES. Wer den Link eingeloggt oeffnete, haette die fremde Discord-ID an
  sein eigenes RookHub-Konto gebunden. Neuer Helfer `discord_link.mask_dl_tokens` ersetzt das
  Token durch `dl=***`; das DM-Log maskiert beim Schreiben (ein- und ausgehend) und heilt
  dabei auch Alt-Eintraege, `dm_text` wird vor dem Loggen maskiert. Die DM selbst bleibt
  unveraendert.

## [2.83.1] - 2026-09-29
### Security
- **RookHub-Anzeigenamen koennen in Bot-Embeds kein Markdown mehr einschleusen.** Anzeigenamen
  sind auf RookHub frei waehlbar (nur 50 Zeichen, kein Zeichensatz) und standen ungefiltert in
  oeffentlichen Embeds: im Tagespuzzle-Solver-Feld, in `/bestenliste` und im Monats-Endstand
  sowie im Wochenpost-Thread. Ein Name wie `[Gratis Nitro](https://…)` erschien dort als
  klickbarer Fremdlink im Namen des Bots. Neuer Helfer `core/discord_text.py`
  (`escape_display_name`): Markdown-Zeichen, Masked-Link-Klammern, `<` (Erwaehnungen) und `:`
  (Autolinks) werden mit Backslash escapet, Zeilenumbrueche/Steuerzeichen zu Leerzeichen, die
  Laenge nach dem Escapen auf 50 Zeichen gedeckelt. Normale Namen bleiben byte-gleich;
  verknuepfte Spieler erscheinen wie bisher als @mention.

## [2.83.0] - 2026-09-23
### Added
- **Befehls-Protokoll: jeder Slash-Befehl eines Nutzers landet in Elasticsearch.** Bisher
  loggte der Bot nur, was er selbst tat (Tagespuzzle, DMs), nicht was Nutzer aufriefen — eine
  Wochenauswertung konnte deshalb keine Befehle zeigen. Neues Modul `core/command_log.py`:
  ein Info-Log mit Tag `command` je Aufruf (`schach-bot-logs-*`), Felder unter `labels.*`:
  `command` (voller Name, z.B. `turnier sub`), `user_id`/`user_name`, `location` (`guild`/`dm`),
  `guild_*`/`channel_*`, `options` (ein String `name=wert …`, Werte auf 100 Zeichen gekuerzt,
  Discord-Objekte als `name (id)`), `outcome` (`ok`/`cooldown`/`denied`/`error`), `error`
  (Exception-Typ) und `duration_ms`. IDs als String (Snowflakes > 2^53).
- Erfolgreiche Befehle kommen ueber den Listener `on_app_command_completion`, fehlgeschlagene
  ueber den bestehenden Tree-Error-Handler. Das Protokoll wirft nie — ein kaputtes Logging darf
  keinen Befehl stoeren.

## [2.82.0] - 2026-09-10
### Changed
- **Motivations-Abo: wer dauerhaft kein RookHub-Konto verknuepft hat, wird abgemeldet.**
  Nach `_MAX_UNLINKED_DAYS` = 5 Tagen in Folge ohne Verknuepfung endet das Abo automatisch —
  dieselbe Karenz wie bei dauerhaft unzustellbaren DMs. Anlass: auf Prod fragte der Bot alle
  zehn Minuten den Fortschritt eines Discord-Kontos ab, das nie verknuepft war, und bekam
  jedes Mal korrekt 404 — gemessen 1012 vergebliche Abrufe in sieben Tagen (145 am Tag), und
  taeglich ging ein Registrier-Hinweis raus, der offensichtlich nicht ankommt.
- Der Zehn-Minuten-Lauf (Tagesziele erfuellt?) ueberspringt Abonnenten, die als nicht
  verknuepft gelten. Sie koennen keine Tagesziele erfuellen; der Abruf war reine Last. Der
  Zaehler faellt auf 0, sobald der taegliche Lauf sie wieder als verknuepft sieht.

### Security
- Zwei Bremsen gegen eine Massen-Abmeldung, weil `/api/bot/player-progress` mit **404** zwei
  voellig verschiedene Dinge sagt: „dieser Account hat kein RookHub-Konto" (Aussage ueber den
  User) und „das Feature ist serverseitig aus" (Aussage ueber den Server). Der Bot kann sie am
  Statuscode nicht unterscheiden, deshalb wird ein Fehlschlag nur gezaehlt, wenn (1) der Bot
  ueberhaupt RookHub-Zugangsdaten hat und (2) mindestens ein ANDERER Abonnent gerade als
  verknuepft gilt. Faellt das Feature aus, laufen alle Zaehler gleichzeitig hoch — und genau
  dann zaehlt keiner. Preis: bei genau einem Abonnenten wird nie abgemeldet, bewusst so.

## [2.81.0] - 2026-08-09
### Security
- `GET /webhook/build-info` verlangt jetzt `X-Bot-Timestamp` + `X-Bot-Signature`
  (`sha256=` + HMAC_SHA256(`ROOKHUB_STATS_SECRET`, `<ts>`), Toleranz ±300 s,
  constant-time-Vergleich). Der Webhook-Port ist host-published — die laufende
  Commit-SHA war bisher unauthentifiziert abrufbar. Die rookhub-Abrufseite
  sendet die Header ab v0.355.0; bis deren Deploy zeigt der Admin-CI-Tab fuer
  den Bot keine laufende Version (bewusst: fail-closed).
- Abgewiesene build-info-Zugriffe werden geloggt (Konfig-Drift vs. Port-Abklopfen).

## [2.80.1] - 2026-08-08
### Fixed
- Daily-Catch-up: das ~2-Minuten-Karenzloch um die Post-Zeit ist zu. Bisher entschied eine
  feste Wartezeit nach der Post-Zeit, ob nachgeholt wird — startete der Bot innerhalb dieses
  Fensters, postete weder der Loop noch das Catch-up, und an dem Tag gab es kein Tagespuzzle.
  Jetzt wird geprüft, ob der gestartete `tasks.loop(time=…)` heute selbst noch feuert; nur wenn
  nicht, wird nachgeholt. Der Grenzfall „exakt zur Post-Zeit gestartet" gilt bewusst als
  „Loop postet" — lieber in dieser einen Sekunde kein Catch-up als ein Doppel-Post.

### Changed
- Doku-Kommentare zum Monats-Endstand in `commands/leaderboard.py` und `bot.py` beschreiben
  wieder, was der Code tut: sie sprachen noch von „nur am 1.", seit dem v0.340.0-Durchgang gilt
  ein Catch-up-Fenster.

## [2.80.0] - 2026-08-08
### Added
- Wochenpost-Bestenliste weist den Spielmodus aus: RookHub zählt je Spieler `trainingCount`
  (Brett eingefroren, Standard) und `easyCount` (Figuren ziehbar) und schickt beides im
  Weekly-Webhook mit. Im Embed hängt hinter der Zeile eines Spielers `· N× einfach`, sobald
  er mindestens ein Puzzle im einfachen Modus gespielt hat; reines Training bleibt
  unmarkiert. Ältere RookHub-Instanzen ohne die Felder ergeben unverändert die alte Zeile.

## [2.79.2] - 2026-08-07
### Fixed
- Motivations-DM: ein RookHub-Ausfall (Timeout/5xx/Neustart) wurde als „nicht verknüpft"
  gewertet — verknüpfte Abonnenten bekamen dann die allgemeine Motivation samt
  „Registrier dich auf RookHub"-CTA, und weil der Versand als erfolgreich zählte, griff
  auch der Retry nie. `get_player_progress` unterscheidet jetzt 404 (nicht verknüpft,
  `None`) von transienten Fehlern (`PROGRESS_UNAVAILABLE`): der tägliche Versand
  verschiebt sich um 60 min, der Activity-Watcher überspringt den User in dem Durchlauf.
- Tagespuzzle wird beim Bot-Start nachgeholt, wenn es an dem Tag ausgefallen ist (Bot war
  zur Post-Zeit offline/im Deploy) — bisher gab es dann gar kein Daily und nur `/daily`
  half. Damit ist auch der Vormonats-Endstand nicht mehr verlierbar, der am
  Tagespuzzle-Post hängt.
- Monats-Endstand: Nachhol-Fenster von 7 Tagen statt nur am 1. eines Monats (Dedupe über
  `last_posted` bleibt, also weiterhin genau ein Post pro Monat) — fiel der 1. aus, war
  der Endstand des Vormonats bisher dauerhaft weg.

## [2.79.1] - 2026-07-14
### Fixed
- CI: der Changelog→Discord-Announce macht den Push-Workflow nicht mehr rot, wenn der
  Discord-Webhook tot/gelöscht ist (HTTP 404 u. Ä.) — stattdessen GitHub-Warnung mit
  Hinweis, das Secret `DISCORD_CHANGELOG_WEBHOOK` zu erneuern. Der Announce ist Kür,
  kein Release-Gate (die Docker-Builds von v2.79.0 waren grün, nur der Announce rot).

## [2.79.0] - 2026-07-14
### Added
- Tagespuzzle-Embed: rotes ❌ je Fehlversuch vor dem ersten Solve hinter der Zeit
  (`@kahalm (1:46 ❌❌)`, auf 10 gedeckelt) — Feld `wrongAttempts` im rookhub-Webhook
  (ab rookhub v0.309.0). Löser-Liste enthält serverseitig jetzt auch Spätlöser
  (irgendwann gelöst statt nur Erstversuch); Zeit = Summe aller Versuche bis zum Solve.

## [2.78.20] - 2026-07-13
### Fixed
- Changelog→Discord-Workflow: der Webhook-POST wurde von Discords Cloudflare mit
  403 (error code 1010) geblockt, weil Pythons urllib-Default-User-Agent gesperrt
  ist — jetzt expliziter User-Agent-Header im Post.

## [2.78.19] - 2026-07-13
### Added
- CI: neuer Workflow `changelog-discord.yml` — postet neue CHANGELOG-Abschnitte nach
  jedem Push auf main als „silent messages" (keine Push-Benachrichtigungen) in den
  Discord-Changelog-Channel (Webhook-Secret `DISCORD_CHANGELOG_WEBHOOK`; ohne Secret
  No-op). `workflow_dispatch` postet den neuesten Abschnitt manuell nach.
  Tests in `tests/test_changelog_discord.py`.

## [2.78.18] - 2026-07-12
### Changed
- Duplikate konsolidiert (CLAUDE.md „Keine duplizierte Logik"):
  - Der m:ss-Zeit-Formatter existierte 4× mit Drift (daily_results, daily_leaderboard,
    reinforcement, weeklypost) → gemeinsame Basis `core.datetime_utils.fmt_mmss()`;
    die Aufrufer setzen nur noch ihre Sonderfälle ('—', ' min', '0:00') obendrauf.
    Wochenpost-Zeiten < 60 s zeigen jetzt 'Xs' statt '0:ss'.
  - `_via_claude` war fast wortgleich in motivation_text.py und reinforcement.py →
    gemeinsamer One-Shot-Helfer `commands.chat.claude_oneshot()` (Timeout, Text-Extraktion).
  - `/test` nutzt jetzt die Produktions-Helfer statt eigener Kopien:
    `_solution_pgn` (2 Inline-Kopien), `find_line_by_id` (statt eigenem PGN-Scan in
    `_find_game`) und `_clean_book_name` (statt 3× `replace('_firstkey.pgn','')`).
  - Tote Imports entfernt (leaderboard `tasks`, turnier_buttons `asyncio`,
    schachrallye `timezone`, blind `is_privileged`).

## [2.78.17] - 2026-07-12
### Changed
- DM-Log: das 30-Tage-Pruning greift jetzt bei jedem Schreiben für ALLE User (leere
  Keys werden entfernt) — vorher lingerten Einträge inaktiver User für immer und jede
  DM schrieb eine monoton wachsende Datei komplett neu.
- /kurs: der RookHub-Bücherkatalog wird 5 Minuten gecached (nur erfolgreiche
  Antworten) — vorher zahlte jeder Aufruf einen HTTP-Roundtrip mit bis zu 15 s
  Timeout für einen Katalog, der sich nur bei Importen ändert.
### Removed
- `selection.pick_random_blind_lines` (toter Code): der lokale Blind-Modus wurde
  durch RookHub-Blind-Puzzles abgelöst; die Funktion hatte keine Aufrufer mehr.

## [2.78.16] - 2026-07-12
### Fixed
- Button-Klicks: der fire-and-forget Side-Effect-Task wird jetzt referenziert
  (`_bg_tasks` + done-callback) — `asyncio.create_task` hält nur eine schwache
  Referenz, der GC konnte Counter-Update/Logging/Endless-Next lautlos verschlucken
  (gleiches Muster wie `reinforcement._pending_tasks`). Test `test_click_task_reference`.
- /resourcen & /youtube: große Sammlungen mit langen Feldern sprengten Discords
  kombiniertes 6000-Zeichen-Embed-Limit pro Nachricht → HTTPException 400, Liste
  unbenutzbar. Embeds werden jetzt nach Zeichen-Budget gechunkt und einzeln gesendet.
  Test `test_collection_embed_size_limit`.
- /bibliothek Format-Auswahl: `os.path.getsize` lief ungeschützt und synchron im
  View-Konstruktor auf dem Event-Loop — eine zwischenzeitlich verschobene Datei warf
  eine unbehandelte OSError („interaction failed"), langsame Syncthing-/Netzpfade
  froren den Bot ein. Größen werden jetzt vorab im Thread ermittelt (OSError → 0).
  Test `test_format_view_missing_file`.
- /puzzle Blind-per-ID an andere User: die „schickt dir ein Blind-Puzzle"-DM ging
  VOR der Vorlauf-Validierung raus — bei zu wenig Vorlauf-Zügen blieb beim Empfänger
  eine Ankündigung ohne Puzzle zurück. Test `test_puzzle_blind_announce_after_validation`.
- /endless: Fehler aus `post_next_endless` werden jetzt geloggt (`log.exception`)
  statt lautlos verschluckt — vorher war der Abbruch nicht diagnostizierbar.
- KI-Chat-Puzzle-Kontext: die Cap-Eviction (200 Einträge) war Insertion-Order statt
  LRU — aktive User flogen zuerst raus, während Monate alte One-Shot-User überlebten
  (In-Memory UND Disk). Überschreiben rückt den Eintrag jetzt ans Ende.
  Test `test_puzzle_context_lru`.

## [2.78.15] - 2026-07-12
### Fixed
- KI-Chat: eine Claude-Response ohne Text-Blöcke führte zu `channel.send('')` →
  HTTPException 400, der User bekam gar keine Antwort (Tipp-Indikator verschwand
  einfach). `_chat_response` liefert jetzt garantiert nicht-leeren Text (Fallback-
  Nachricht). Außerdem respektiert der BadRequest-Retry-Pfad jetzt `persist=False`:
  er leerte bisher die echte Chat-History des Users und schrieb die Einmal-Antwort
  hinein. Tests `test_chat_empty_response` + `test_chat_persist_false_badrequest`.

## [2.78.14] - 2026-07-12
### Fixed
- Trainings-Fortschritt (Chat-Tool `send_next`/`get_training_status`): der Footer
  „Training: x/y" zählte y über ALLE Buch-Linien, während der Positions-Index in die
  ignore-gefilterte Liste zeigt — bei ignorierten Linien/Kapiteln passten Anzeige und
  Position nicht zusammen. Neue gemeinsame Basis `selection.book_training_lines()`
  für Auswahl und Zählung. Test in `test_pick_sequential_lines`.

## [2.78.13] - 2026-07-12
### Fixed
- Tagespuzzle-Tracking: ein UTC-Datumswechsel zwischen Haupt-Post und Spiegel-Post
  desselben Puzzles (23:59 → 00:00) setzte in `remember()` die `posts`-Liste und das
  `since`-Poll-Fenster zurück — das erste Channel-Embed bekam danach nie wieder
  Solver-Updates. „Dasselbe Puzzle" hängt jetzt nur an der `puzzle_id`; `date` bleibt
  der Tag des ersten Posts (Daily-Regenerate-Vergleich unverändert). Regressionstest
  `test_remember_midnight_rollover`.

## [2.78.12] - 2026-07-12
### Fixed
- Event-Loop-Freeze beim ersten `/puzzle id:` nach einem Neustart: `find_line_by_id`
  lief synchron im Command-Handler und parste dabei alle PGN-Bücher (~5 MB) auf dem
  Event-Loop — Heartbeat und alle Interaktionen standen so lange still. Jetzt via
  `asyncio.to_thread` (auch im /test-Puzzle-Dropdown und den Chat-Tools
  `list_books`/`get_training_status`).
### Added
- Pickle-Disk-Cache für die Puzzle-Linien (`config/lines_cache.pkl`): der in CLAUDE.md
  dokumentierte Cache existierte im Code gar nicht — jeder Neustart parste alle Bücher
  neu. Der Cache wird über den Datei-Fingerprint (+Bot-VERSION) invalidiert, `/reindex`
  (`clear_lines_cache`) löscht ihn mit. Zusätzlich wärmt `on_ready` den Cache im
  Hintergrund vor. Tests in `test_selection.test_disk_cache`.

## [2.78.11] - 2026-07-12
### Fixed
- Reminder- und Motivations-Loop: ein einzelner korrupter `next`-Zeitstempel in
  `reminder.json`/`motivation_sub.json` brach den kompletten Durchlauf ab — alle danach
  iterierten User bekamen nie wieder DMs, und im Reminder-Fall wurden die `next`-Updates
  bereits bedienter User nicht geschrieben (→ Duplikat-Reminder jede Minute). Korrupte
  Einträge werden jetzt pro User geloggt und übersprungen. Regressionstest in
  `test_reminder` (korruptes next).

## [2.78.10] - 2026-07-12
### Fixed
- KI-Chat-Tool `send_library_book`: umging die Gemeinfreiheits-Sperre der Bibliothek —
  mit `LIBRARY_ENFORCE_PD=1` verweigerte `/bibliothek` ein noch geschütztes Buch, aber
  „schick mir Buch X" im Chat lieferte Datei/SFTPGo-Link trotzdem aus. Jetzt greift
  dieselbe `_is_locked`-Sperre wie in `_send_book`. Außerdem laufen `os.path.getsize`/
  `discord.File`/`stats.inc` wie in `library.py` via `asyncio.to_thread` (hakende
  Syncthing-/Netzpfade froren sonst den Event-Loop ein) und eine zwischenzeitlich
  verschwundene Datei liefert einen sauberen Fehler statt eines Crashs.
  Regressionstests in `test_tool_send_library_book` (Fälle 8+9).

## [2.78.9] - 2026-07-12
### Fixed
- Reinforcement-DMs (Daily-Löser / Wochenpost-Fertigsteller): Check-then-act-Race behoben,
  das Duplikat-DMs auslösen konnte. Bisher wurde ein Löser erst am **Ende** des DM-Tasks als
  benachrichtigt markiert (nach fetch_user + bis zu 30s Claude-Call); ein überlappender
  Webhook mit derselben Löser-Liste erkannte ihn in diesem Fenster erneut als „neu".
  `new_puzzle_solvers`/`new_weekly_completions` claimen die Rückgabe jetzt **atomar**
  (Ermitteln + Markieren in einem `atomic_update`). Regressionstests in
  `test_reinforcement` (zweiter Aufruf liefert niemanden doppelt).

## [2.78.8] - 2026-07-12
### Fixed
- Endless-Modus: der Auto-Next feuerte bei **jedem** ✅/❌-Klick eines Users mit aktiver
  Endless-Session — auch auf fremden Puzzles (z.B. dem Tagespuzzle im Channel). Dadurch
  gab es unerwartete Endless-DMs und der Session-Zähler wurde aufgebläht. Endless-DMs
  werden jetzt mit `mode='endless'` registriert und der Auto-Next prüft die Herkunft der
  geklickten Nachricht. Regressionstest in `test_buttons.test_endless_origin`.

## [2.78.7] - 2026-07-11
### Fixed
- Daily-Regenerate-Webhook: das Regenerieren eines **vergangenen** Tagespuzzles löste
  fälschlich einen sofortigen Discord-Post des **heutigen** Rätsels aus (vor dem geplanten
  Tages-Post) und bog die Solver-Verfolgung aufs falsche Puzzle um — deshalb wurde ein
  Lösungsversuch am regenerierten Alt-Tag nicht in Discord notiert. Ursache: der Handler
  postete, sobald `current().date == payload.date`; `current().date` hinkt aber bis zum
  Tages-Post dem gestrigen Daily hinterher, und `post_rookhub_puzzle('daily')` holt immer das
  HEUTIGE Puzzle. Jetzt wird nur noch das **aktive heutige** Daily live ersetzt
  (`date == heute`); ein Regenerate für einen Alt-Tag macht auf Discord nichts mehr.
  Regressionstest in `test_daily_regenerate_webhook`.

## [2.78.6] - 2026-07-08
### Changed
- **Schritt 5 (Modul-Splits), Teil 1: `commands/motivation.py` entzerrt** (886 → 579 Z.). Der reine, discord-freie Text-/Analyse-Teil (`_analyze_progress`, `_facts_summary`, `_tournament_facts`, `_fmt_points`, `_days_phrase`, `_via_claude`, `_fallback_*`, `_build_motivation_text`/`_build_unlinked_text`/`_build_slacker_*` + die `*_SYSTEM`-Prompts) liegt jetzt im neuen, unabhängig testbaren Modul `commands/motivation_text.py` (335 Z.); `motivation.py` behält Abo-/Loop-/Discord-Logik und re-importiert die Funktionen (Aufrufer + Tests `mot._X` unverändert). Verhaltensneutral; Tests: 1005 command + 171 trim grün.

## [2.78.5] - 2026-07-08
### Changed
- **KI-Chat: doppelten Claude-Aufruf in `_call_claude(...)` gebündelt** — der API-Aufruf (`api_kwargs` bauen + `messages.create` + Token-Buchung) stand identisch in der Hauptschleife UND im BadRequest-Retry. Jetzt ein Helfer.
### Fixed
- **Token-Verbrauch des BadRequest-Retrys wird jetzt gebucht** — der Retry-Pfad (nach geleerter History) rief `messages.create` direkt und verbuchte den Verbrauch NICHT auf den Tages-Token-Cap. Da er jetzt über `_call_claude` läuft, zählt auch der Retry. Test `test_chat_retry_books_tokens` (1× BadRequest → Retry bucht 800 Token).

## [2.78.4] - 2026-07-08
### Changed
- **`puzzle/posting.py` entschlackt (Wartbarkeit, keine Verhaltensänderung):**
  - Neuer Helfer `_resolve_target(channel, thread_name) → (target, is_dm)` ersetzt den 3× duplizierten „DM/Thread → channel, sonst neuen Thread"-Block (`post_puzzle`, `post_rookhub_puzzle`, `post_blind_puzzle`); mit Fallback auf `channel`, falls `create_thread` scheitert (der Post geht nie ganz verloren).
### Removed
- **Toter Blind-Post-Pfad entfernt** — `post_blind_puzzle` hatte keinen Aufrufer mehr (`/blind` ist abgelöst → verweist auf `/puzzle`/RookHub); die vom Code-Review gemeldete Blind-Build-Duplizierung war Duplizierung *mit toter Funktion*. Funktion (~120 Z.) + `__init__`-Re-Export + die dadurch verwaisten Imports (`_split_for_blind`, `_format_blind_moves`, `pick_random_blind_lines`, `_render_board`) gelöscht. Der live genutzte Blind-Pfad (`/puzzle id:…:blind:N` in `puzzle/commands.py`) bleibt unverändert.

## [2.78.3] - 2026-07-08
### Fixed
- **`lookup_puzzle_id` crasht nicht mehr bei HTTP-200-Fehlerseiten** — liefert der RookHub-Proxy mit Status 200 eine HTML-Seite (`r.json()` wirft `ValueError`) oder Nicht-dict-JSON (`.get` → `AttributeError`), wurde die Ausnahme bisher NICHT gefangen (`except requests.RequestException`) und propagierte bis in den aufrufenden Follow-up. Jetzt `isinstance(dict)`-Guard + `except (RequestException, ValueError)` → als transient behandelt (None, nicht gecacht). Test `test_lookup_200_html_or_nondict_not_crash`.

## [2.78.2] - 2026-07-08
### Changed
- **Wartbarkeit: duplizierte Logik in kleine geteilte Helfer extrahiert** (keine Verhaltensänderung):
  - `core.datetime_utils.noon_utc_ts(date)` ersetzt die 4× duplizierte Inline-Konstruktion des 12:00-UTC-Discord-Timestamps (`schachrallye.py` 3×, `test.py`). +Test `test_noon_utc_ts`.
  - `puzzle.processing._final_turn(game)` ersetzt die 3× duplizierte „Seite am Zug durch Nachspielen der Hauptlinie"-Schleife (`posting.py` 2×, `puzzle/commands.py`); via `puzzle`-Paket re-exportiert.
  - `core.webhook_server._read_verified_json(secret, request, label)` bündelt den in allen 3 Webhook-Handlern identischen Body-Read + HMAC-/Timestamp-Prüfung + JSON-Parse-Block.

## [2.78.1] - 2026-07-08
### Fixed
- **Bibliothek: blockierendes Disk-/Netz-I/O aus dem Event-Loop verbannt** — die Download-Callbacks (`_send_book`, `_FormatView`-Button, `_BookSelect.callback`) riefen `os.path.getsize`/`os.path.isfile` (`_collect_formats`), das Öffnen der Buchdatei und `stats.inc` (JSON read-modify-write) synchron im Event-Loop auf. Da die Bücher auf Syncthing-/Netzpfaden liegen, fror ein hakendes Laufwerk den ganzen Bot ein. Diese Aufrufe laufen jetzt über `asyncio.to_thread` (wie die Autocomplete-Pfade bereits). Reines Nebenläufigkeits-Fix, kein Verhaltenswechsel.
- **Bibliothek-Cache thread-sicher** — `_ensure_library`/`_reload_library` mutierten den globalen `_library_cache` ohne Lock, obwohl aus mehreren `asyncio.to_thread`-Workern gelesen und per `/reindex` invalidiert wird; ein Race konnte einen teilgefüllten Cache liefern. Jetzt double-checked Locking mit `threading.Lock`. Test `test_library_cache_threadsafe` (8 nebenläufige Aufrufe → genau 1 Ladevorgang).

## [2.78.0] - 2026-07-06
### Added
- **Wochenpost-Ankündigung zeigt jetzt die optionale Beschreibung** — RookHub-Admins können einem Wochenpost eine kurze Beschreibung mitgeben (neues Feld); der Announcer stellt sie im Embed der Standardzeile voran (`_post_announcement` nutzt `post.get('description')`). Ohne Beschreibung unverändert nur die Standardzeile. Bezogen über den bestehenden Poll `GET /api/weekly-posts` (kein Webhook nötig). Test `test_weekly_announcement_includes_description`.

## [2.77.0] - 2026-07-01
### Changed
- **Monats-Endstand wird jetzt AM 1. zusammen mit dem Tagespuzzle in DESSEN Thread gepostet** — statt eines eigenständigen 08:00-Posts in einen separaten Channel. `bot._post_daily_to_all` prüft am Monatsanfang `leaderboard.monthly_due()`, baut `build_endstand_embed(vormonat)` und legt ihn in jeden Tagespuzzle-Thread (`post_rookhub_puzzle(..., return_target=True)` liefert dafür den Thread); erst nach erfolgreichem Post `mark_monthly_posted()` (Dedupe je Monat). Der alte eigenständige Loop ist abgeschaltet (`run_monthly_post` bleibt für Tests/Ad-hoc). Test `test_leaderboard_daily_thread_endstand`.

## [2.76.0] - 2026-07-01
### Added
- **Build-Info-Endpoint `GET /webhook/build-info`**: liefert `{sha, ref}` des laufenden Bot-Images (aus den ENV `GIT_SHA`/`GIT_REF`, die der CI-Build als Build-Args setzt). RookHubs Admin-CI-Seite ruft das ab, um den GitHub-Actions-Run des laufenden Bot-Images zu markieren (Branch bei `:dev`, Tag bei `:prod`). Kein Auth (wie `/webhook/health`). `core/version.py` bekam `GIT_REF`; Dockerfile + Release-Workflow reichen `GIT_REF=${{ github.ref_name }}` durch. Test `tests/test_webhook_build_info.py`.

## [2.75.0] - 2026-06-28
### Changed
- **Gemeinfreiheits-Sperre ist jetzt opt-in (Default AUS)**: Das `publicDomainFrom`-Datum wird weiterhin im Sidecar/Katalog gespeichert (reine Metadaten), sperrt aber standardmäßig **nichts** — kein 🔒, keine Download-Blockade. Erst mit `LIBRARY_ENFORCE_PD=1` (`true`/`yes`/`on`) werden noch nicht gemeinfreie Bücher markiert und vom Teilen ausgeschlossen. So lassen sich die Freigabedaten in Ruhe pflegen, ohne dass sofort etwas gesperrt ist. (`_is_locked` prüft den Schalter; Test deckt beide Zustände ab.)

## [2.74.0] - 2026-06-28
### Added
- **Gemeinfreiheits-Sperre für die Bibliothek**: Pro Buch lässt sich im Sidecar-`.json` ein Feld `publicDomainFrom` (ISO-Datum `YYYY-MM-DD`) hinterlegen — das Datum, ab dem das Werk gemeinfrei (Public Domain) wird. Solange dieses Datum in der Zukunft liegt, wird das Buch in `/bibliothek`/`/tag`/`/autor` weiterhin angezeigt (mit 🔒 + „frei ab <Datum>"), aber **nicht zum Download/SFTPGo-Link freigegeben** (`_send_book` + Format-Button-Callback blocken mit Hinweis). Ohne Feld bleibt alles teilbar wie bisher (Opt-in-Sperre). Das Feld wird vom Katalog-Builder (`build_library_catalog`) durchgereicht. Helfer `_pd_release`/`_is_locked`/`_lock_note`; Test `test_public_domain_from`.

## [2.73.0] - 2026-06-25
### Changed
- **BotStats-Pull mit Replay-Schutz**: `get_player_progress` (Motivations-DM, `GET /api/bot/player-progress`) signiert die HMAC jetzt über `"<ts>.<discordId>"` und schickt den Zeitstempel als `X-Bot-Timestamp`-Header mit. RookHub prüft ihn in einem ±300-s-Fenster → eine abgefangene Signatur lässt sich nicht mehr unbegrenzt wiederholen (vorher: statische, ewig gültige Signatur nur über die Discord-ID). Gegenstück zur rookhub-Seite (`BotStatsController`, v0.184.35), die weiterhin auch die alte body-only-Signatur akzeptiert — daher **rookhub ≥ v0.184.35 vor/mit diesem Bot deployen** (sonst Signatur-Mismatch). Test `test_player_progress_signature`.

## [2.72.1] - 2026-06-24
### Changed
- **SFTPGo-Share-Passwort separat**: Das Passwort für zu große Bücher steht nicht mehr im selben (kopier-/weiterleitbaren) Block wie der Download-Link — der Link-Text verweist nur noch darauf, dass das Passwort gleich kommt; das Passwort selbst geht als eigene (Spoiler-)Nachricht (`_sftpgo_password_message`). Betrifft `/bibliothek`-Download, Format-Button und den `send_library_book`-Chat-Tool-Pfad.
- **`_id_cache` (puzzle/rookhub.py) beschränkt**: Der line_id→id-Lookup-Cache wächst nicht mehr unbegrenzt — FIFO-Eviction bei `_ID_CACHE_MAXSIZE` (10000) Einträgen.

## [2.72.0] - 2026-06-24
### Added
- **KI-Chat Tages-Token-Cap**: Nicht-whitelisted DM-User dürfen pro UTC-Tag nur `CHAT_DAILY_TOKEN_CAP` Tokens (Default 60000, `0` = aus) für den Claude-Chat verbrauchen — schützt vor Claude-Kosten durch Fremd-DMs. Verbrauch (input+output) wird pro Antwort in `chat.json` (`usage`) gebucht, rollt täglich und wird auf Alt-Tage bereinigt; bei Überschreitung kommt ein freundlicher Hinweis statt einer Antwort. Whitelisted User bleiben unbegrenzt.
### Changed
- **`analyze_move` `fen`-Override eingeschränkt**: Ein übergebener FEN-Override muss jetzt eine plausible **Folgestellung** des aktiven Puzzles sein (Material je Figurentyp+Farbe ≤ Puzzle-Start, Zugzahl ≥ Puzzle-Start) — verhindert, dass der Bot als allgemeiner Engine-Analyse-Dienst für beliebige Stellungen missbraucht wird (`_is_followup_position`).
- **Rate-Limit-Dict beschränkt**: `_rate_hits` wird beim Erreichen von `_RATE_LIMIT_MAXSIZE` (5000) um abgelaufene/leere Einträge geprunt (FIFO als Fallback) — wächst nicht mehr unbegrenzt mit jeder je angeschriebenen DM-User-ID.
- **Motivations-/Reinforcement-Loop mit Claude-Timeout**: Die one-shot-`_via_claude`-Aufrufe in `commands/motivation.py` und `core/reinforcement.py` sind mit `asyncio.wait_for(..., 30s)` abgesichert → ein hängender API-Call blockiert den 10-min-Loop nicht mehr (Fallback auf den vorformulierten Text).

## [2.71.0] - 2026-06-24
### Changed
- **Reinforcement-DMs gedrosselt + GC-sicher**: Daily-Solve- und Weekly-Webhooks konnten bei einer Löser-Welle pro Löser sofort ein `asyncio.create_task()` erzeugen (Discord-429-Risiko, parallele Claude-Aufrufe, und der GC konnte einen unreferenzierten Task mittendrin einsammeln). Neuer Helfer `core.reinforcement.spawn_dm()` hält jeden Task in einem Set (Referenz bis Abschluss) und drosselt die gleichzeitig laufenden DMs über ein `asyncio.Semaphore` (`_MAX_CONCURRENT_DMS` = 3). `puzzle/daily_results.py` und `commands/weeklypost.py` nutzen ihn statt direktem `create_task`.

## [2.70.0] - 2026-06-24
### Added
- **Webhook Replay-/Timestamp-Schutz**: Schickt RookHub einen `X-Webhook-Timestamp`-Header (Unix-Sekunden) mit, fließt er in die HMAC ein (`HMAC("<ts>.<body>")`) und muss innerhalb ±300 s liegen — ein abgefangener Request kann so nach Ablauf des Fensters nicht erneut eingespielt werden. **Rückwärtskompatibel**: Fehlt der Header (RookHub-Gegenstelle `SchachBotWebhookService` noch nicht nachgezogen), greift weiterhin der alte Pfad (HMAC nur über den Body) — nichts bricht. ⚠️ **Die RookHub-Seite muss separat nachgezogen werden** (Timestamp signieren + Header senden), erst dann ist der Replay-Schutz scharf.
- **Webhook `daily-regenerate` idempotent**: Zeigt das aktuell gemerkte Tagespuzzle bereits die regenerierte `puzzleId`, ist der Webhook ein no-op (`200 already current`) — wiederholtes Feuern (Retry/Doppel-Klick) postet kein zweites Daily mehr und löst keine Doppel-Reinforcement-DMs aus. `puzzleId` wird jetzt validiert statt nur geloggt.
### Changed
- Webhook-Server kappt Request-Bodies serverseitig (`client_max_size` = 256 KiB → 413 statt unbegrenztem `.read()`); `puzzleId`/`weeklyPostId`-Prüfung akzeptiert nur noch echte `int` (kein `bool` mehr, das als int-Subklasse durchrutschte).

## [2.69.0] - 2026-06-24
### Changed
- **Slash-Commands gezielt pro Guild**: In zusätzlichen Guilds (2. Server für gespiegelte Daily-Posts) bietet der Bot jetzt nur noch das Tagespuzzle (Auto-Post) **und `/puzzle`** an — alle übrigen Commands gibt es nur in der Haupt-Guild (`GUILD_ID`). Umsetzung: Haupt-Guild wird guild-scoped mit allen Commands synchronisiert (sofort sichtbar), global bleiben nur die `PUBLIC_COMMANDS` (`/puzzle`); `/puzzle` wird aus der Guild-Kopie entfernt, damit es in der Haupt-Guild nicht doppelt erscheint. Ohne gesetztes `GUILD_ID` bleibt es beim globalen Sync aller Commands (Alt-Verhalten).

## [2.68.0] - 2026-06-24
### Added
- **Sprache pro Daily-Channel (de/en)**: Jeder gespiegelte Channel kann seine eigene Sprache haben. In `DAILY_EXTRA_CHANNEL_IDS` je Eintrag `ID` **oder** `ID:sprache` (z. B. `123456:en`); `DAILY_DEFAULT_LANG` (Default `de`) gilt für `CHANNEL_ID` und Einträge ohne Sprache. Lokalisiert werden Tagespuzzle-Embed (Am Zug / Solver-Feld / Lösung), die Solver-Zeile (gelöst/anonym/Versuche/weitere), der „Auf RookHub lösen"-Link, der Thread-Name und der Ersetzt-Hinweis des Regenerate-Webhooks. Die Sprache wird pro Post gespeichert, sodass spätere Solver-Updates das richtige (lokalisierte) Feld treffen — auch bei gemischten de/en-Channels. Neues Mini-i18n-Modul `core/i18n.py` (nur Daily-Strings; Default bleibt Deutsch).

## [2.67.0] - 2026-06-24
### Added
- **Tagespuzzle in mehrere Channels/Guilds spiegeln**: Über `DAILY_EXTRA_CHANNEL_IDS` (komma-separierte Channel-IDs, dürfen in einer anderen Discord-Guild liegen) postet der Bot dasselbe Tagespuzzle zusätzlich in jeden weiteren Channel. RookHubs `daily`-Pool ist pro Tag deterministisch → identisches Puzzle überall, ein gemeinsames Solver-Tracking. Voraussetzung: der Bot ist Mitglied der 2. Guild mit Send-Messages-/Embed-Links-/Attach-Files-/Create-Public-Threads-Rechten.
### Changed
- `daily_results.remember()` ist jetzt mehrkanalfähig: Posts mehrerer Channels sammeln sich unter EINEM Puzzle (`posts`-Liste), idempotent pro Channel; ein neues Puzzle / ein neuer Tag setzt zurück. Der erste Post wird top-level gespiegelt (rückwärtskompatibel; Alt-Format wird beim Lesen migriert).
- `apply_solver_update()` editiert das Solver-Embed in ALLEN gemerkten Posts (Fehler pro Channel isoliert), ermittelt neue Solver aber nur EINMAL → Reinforcement-DMs feuern genau einmal pro Löser, unabhängig von der Channel-Anzahl.
- Daily-Regenerate-Webhook und `/daily` posten/aktualisieren ebenfalls in alle konfigurierten Channels; `/daily` meldet Erfolg/Fehlschlag pro Channel.

## [2.66.0] - 2026-06-24
### Added
- ECS-Logs können jetzt das native `tags`-Keyword-Array tragen (gemäß zentralem `logging-schema.md`). `es_client.send_log` zieht einen `tags`-Schlüssel aus `extra` (Liste oder Einzel-String), normalisiert ihn (dedupliziert, leere Einträge raus) und setzt `doc['tags']` — getrennt von `labels.*`. Ohne `tags`-Schlüssel bleibt das Verhalten unverändert (rückwärtskompatibel). Der Pfad funktioniert end-to-end über `log.info(..., extra={'es_fields': {'tags': [...]}})` (`_ESHandler.emit` → `extra` → `send_log`).
- Domänen-Tags an den wertvollen Log-Stellen gesetzt: Tagespuzzle-Posting → `['daily','puzzle']` (Erfolg + Render-/Task-Fehler + Solver-Update-Fehler), Wochenpost-Ankündigung → `['weekly']` (Erfolg + Fehler), Motivations-DM → `['motivation']` (täglicher Versand + Slacker-DM). Heartbeats werden bewusst NICHT selbst getaggt (setzt die zentrale Ingest-Pipeline anhand „Heartbeat:" / „heartbeat_bot").

## [2.65.0] - 2026-06-23
### Changed
- Motivations-DM an das neue RookHub-Trainingsziel-Modell angepasst: statt getrennter Puzzle-/Buch-Tagesziele gibt es jetzt **ein gemeinsames Tageszeit-Ziel** (`today.daily` / `goal.dailyMinutes`). Der DM nennt es als Kategorie „Training"; das wöchentliche Spielen-Ziel bleibt unverändert. (Erfordert RookHub ≥ 0.178.0.)

## [2.64.0] - 2026-06-22
### Added
- Wochenpost-Bestenliste zeigt jetzt ein 💡 hinter Spielern, die bei mindestens einem Puzzle der Woche einen Tipp genutzt haben. Quelle: neues Feld `hintsUsed` je Spieler im `weekly-progress`-Webhook-Payload (Maximum über alle Puzzles des Posts). `format_weekly_results` hängt `(💡)` an, wenn `hintsUsed > 0`.

## [2.63.0] - 2026-06-22
### Added
- Tagespuzzle-Löserliste zeigt jetzt ein 💡 (in Klammern) hinter Spielern, die mit Tipps gelöst haben. Quelle: neues Feld `hintsUsed` je Löser in `GET /api/book-puzzles/{id}/results` (höchste Tipp-Stufe im wertungsrelevanten Erstversuch). `format_solver_line` hängt `(💡)` an, wenn `hintsUsed > 0`.

## [2.62.1] - 2026-06-22
### Fixed
- Tagespuzzle (und alle gerenderten Bretter) kam ohne Brettbild in Discord an. Ursache: `requirements.txt` pinnte das renderPM-Backend nicht; ein frischer Image-Build zog eine reportlab-Variante ohne gebündelten C-Rasterizer, sodass `renderPM.drawToFile` mit `cannot import desired renderPM backend rlPyCairo` scheiterte. `safe_render_board` verschluckte den Fehler still → Embed wurde ohne Brett gepostet.
  - `rlPyCairo>=0.3.0` zu `requirements.txt` hinzugefügt (baut gegen das bereits im Dockerfile installierte `libcairo2-dev`).
  - `safe_render_board` loggt den Render-Fehler jetzt via `log.exception`, statt ihn spurlos zu verschlucken.
  - Regressionstest `tests/test_rendering.py` rendert echte Stellungen (kein Mock) und schlägt fehl, wenn das renderPM-Backend fehlt.

## [2.62.0] - 2026-06-22
### Added
- Der Motivations-DM bezieht jetzt die Turniere des Spielers ein (aus RookHub via `GET /api/bot/player-progress`, neuer `tournaments`-Block). Vor einem anstehenden Turnier drückt der Bot die Daumen (mit Termin/Ort/„in X Tagen"), bei einem gerade beendeten greift er das Ergebnis auf (erreichte Punkte aus X Partien) und feiert bzw. baut auf.
  - Neue Helfer `_tournament_facts`/`_fmt_points`/`_days_phrase` speisen Claude-Prompt und Fallback-Text; ohne Claude wird die zeitnächste Turnier-Info als kurze Zeile angehängt (`_fallback_tournament_note`), geht also nicht verloren.
  - RookHub-Gegenstück: v0.170.0 (abonnierte Turniere werden rund um den Termin automatisch nachge-crawlt, damit Paarungen/Ergebnisse überhaupt vorliegen).

## [2.61.2] - 2026-06-21
### Fixed
- Motivations-DM hört auf, unzustellbare Empfänger endlos zu bombardieren. Bisher führte JEDER Fehler beim DM-Versand (auch dauerhaft gesperrte DMs) zu einem Retry alle 60 Minuten — für immer, jeden Tag, was die Logs flutete (in Prod stündlich „… fehlgeschlagen — Retry in 60 min." für denselben User). Jetzt:
  - `discord.Forbidden`/`NotFound` (User hat DMs gesperrt / Account weg) gilt als dauerhaft → kein Stunden-Retry, erst am nächsten Tag erneut; nach `_MAX_UNREACHABLE_DAYS` (5) Tagen in Folge wird das Abo automatisch beendet.
  - Vorübergehende Fehler (Netzwerk/5xx) werden weiter alle 60 min probiert, aber nur bis `_MAX_TRANSIENT_RETRIES` (3), danach erst am Folgetag.
  - Erfolgreicher Versand setzt beide Zähler (`retries`/`unreachable`) zurück.

## [2.61.1] - 2026-06-19
### Fixed
- Wochenpost-Ankündigung befüllt das Fortschritts-Feld jetzt sofort beim Posten aus den RookHub-Ergebnissen (`GET /api/weekly-posts/{id}/results`). Vorher blieb das Embed dauerhaft ohne Löser, wenn ein Post schon VOR der Ankündigung durchgespielt wurde (z.B. Admin-Vorschau vor dem Termin oder Bot-Downtime): RookHub feuert den Fortschritts-Webhook nur beim ERSTEN Versuch je Puzzle, und der ging ins Leere, solange noch kein Ankündigungs-Thread existierte — erneutes Durchspielen ist idempotent und löst keinen neuen Webhook aus. Der Pull beim Ankündigen schließt die Lücke (selbstheilend).
- `rookhub.get_weekly_results(weekly_id)` ergänzt.

## [2.61.0] - 2026-06-13
### Added
- `/bestenliste [monat]` — Tagespuzzle-Bestenliste auf Discord: Monats-Wertung (Punkte je im Erstversuch gelöstem Tagespuzzle + Tages-Rang-Bonus 🥇+5/🥈+3/🥉+1) + all-time Hall of Fame (meiste Dailies gelöst, meiste Gold-Tage, schnellste Lösung). Daten von RookHub (`/api/book-puzzles/daily/leaderboard` + `/hall-of-fame`).
- Monatlicher Auto-Post: Am 1. jedes Monats wird die Endabrechnung des Vormonats automatisch in den Puzzle-Channel gepostet (einmalig, dedupliziert via `config/leaderboard_state.json`; leere Monate werden übersprungen).
- `puzzle/daily_leaderboard.py` (reine, eigenständig testbare Formatier-/Termin-Logik) + `rookhub.get_daily_leaderboard`/`get_daily_hall_of_fame`.

## [2.60.1] - 2026-06-08
### Changed
- Slacker-DM-Log enthält jetzt strukturierte ES-Felder: `username`, `dm_text`, `game`, `elapsed_minutes`, `linked`
- `_ESHandler` unterstützt `es_fields`-Extra-Dict für strukturierte Felder in beliebigen Log-Aufrufen

## [2.60.0] - 2026-06-07
### Added
- Elasticsearch-Logging: Alle `INFO`/`WARNING`/`ERROR`-Log-Records werden zusätzlich zur Datei fire-and-forget nach ES gesendet (`ES_URL`-Env-Var, optional; leer = deaktiviert). Index-Format: `{ES_INDEX_PREFIX}-{YYYY.MM}`, Default-Prefix `schach-bot-logs`.
- Elasticsearch-Events: Puzzle-Reaktionen (`event_log.py`) und Stat-Inkremente (`stats.py`) werden als strukturierte Dokumente in einen separaten Events-Index gespiegelt (`schach-bot-events-{YYYY.MM}`). JSONL-Datei bleibt als lokaler Fallback erhalten.
- Neues Modul `core/es_client.py`: non-blocking Background-Queue + Worker-Thread; ES-Ausfälle beeinflussen den Bot nicht.

## [2.59.1] - 2026-06-07
### Fixed
- Motivations-DM: `next` wird bei fehlgeschlagenem Send (z. B. DMs deaktiviert) nicht mehr auf morgen vorgerückt, sondern auf `now + 60 min` — damit erfolgt ein Retry statt stilles Überspringen.

## [2.59.0] - 2026-06-07
### Added
- Positives Reinforcement: sofortige Glückwunsch-DM wenn ein Spieler das Tagespuzzle löst (via Webhook), einen Wochenpost fertigstellt (via Webhook) oder alle Tagesziele erfüllt (10-min-Poll für Motivation-Abonnenten). Neues Modul `core/reinforcement.py` mit State-Tracking (kein Doppel-DM) und Claude-generiertem Text mit Fallback.

## [2.58.0] - 2026-06-07
### Added
- Neuer Webhook `POST /webhook/daily-regenerate`: wenn ein Admin das Tagespuzzle neu generiert, postet der Bot das neue Puzzle in den Channel und hinterlässt einen Hinweis im alten Thread.

## [2.57.0] - 2026-06-06
### Added
- Tagespuzzle-Embed: Lösungszeit je Solver hinter dem Namen (z. B. `<@123> (1:23)`); kein Zeitstempel wenn timeSeconds = 0.

## [2.56.5] - 2026-06-06
### Changed
- `/dm-log` Übersicht: User nach letzter Nachricht sortiert (neueste zuerst).

## [2.56.4] - 2026-06-06
### Changed
- Slacker-DM kann nach 3h erneut gesendet werden (statt einmalig pro Session).
  `dm_sent` speichert jetzt den Timestamp der letzten DM statt einem Boolean.

## [2.56.3] - 2026-06-06
### Changed
- Motivations-Loop läuft jetzt alle 10 Minuten statt 30 (feinmaschigerer Activity-Watch).

## [2.56.2] - 2026-06-06
### Fixed
- Activity-Watch: `_get_current_game` gibt jetzt `(name, start)` zurück; `_check_activities`
  nutzt `act.start` aus dem Discord Rich Presence als `since`-Zeitstempel wenn verfügbar.
  Damit ist die 60-Minuten-Schwelle exakt statt maximal +30 min zu spät.

## [2.56.1] - 2026-06-06
### Changed
- Activity-Watch: Nicht-verknüpfte User bekommen jetzt ebenfalls eine sarkastische DM
  (+ Registrierungs-CTA) wenn sie >60 min ein anderes Spiel spielen — bisher wurden
  sie stillschweigend übersprungen.

## [2.56.0] - 2026-06-06
### Added
- **Activity-Watch: sarkastischer Slacker-Nudge.** Der Motivations-Loop prüft alle 30 min die
  Discord-Rich-Presence (Presences Intent, muss im Developer Portal aktiviert sein) aller
  Motivation-Abonnenten. Wer seit >60 min ein Nicht-Schach-Spiel spielt und noch offene
  Tagesziele hat, bekommt genau einmal pro Spiel-Session eine sarkastisch-freundliche DM
  (Claude-formuliert, Fallback-Template). Watch-State wird in `config/activity_watch.json`
  persistent gespeichert; bei Spielwechsel oder Ende wird der State zurückgesetzt.
  Funktioniert nur für Spieler mit verknüpftem RookHub-Konto (Tagesziele müssen vorhanden sein).
### Changed
- `intents.presences = True` in `bot.py` (privilegierter Gateway-Intent für Rich Presence).

## [2.55.3] - 2026-06-06
### Fixed
- Wochenpost: Link erschien doppelt (einmal im Embed, einmal als Plaintext-Nachricht).
  URL wird jetzt als `content` der Embed-Nachricht gesendet — Discord unfurlt sie dort,
  und ein zweites `thread.send(url)` entfällt.
### Changed
- Wochenpost: Thread-Name beginnt jetzt immer mit dem Datum des Posts (`dd.mm.yyyy · Titel`).

## [2.55.2] - 2026-06-06
### Fixed
- Tagespuzzle: `🧩 X dran versucht` wird nicht mehr angezeigt, wenn alle Teilnehmer das
  Puzzle gelöst haben (`attempts == total`). Vorher sah „Gelöst (1): @X · 🧩 1 dran versucht"
  aus, als hätte eine zweite Person es versucht und nicht geschafft.

## [2.55.1] - 2026-06-06
### Changed
- Tagespuzzle: Der Bot setzt **keine ✅-Reaction** mehr auf den Daily-Post, wenn jemand löst —
  die Löser stehen ohnehin im Embed-Feld „✅ Gelöst (…)" (redundant). `apply_solver_update`
  editiert nur noch das Embed.

## [2.55.0] - 2026-06-05
### Added
- **Wochenpost-Fortschritt live im Thread.** RookHub feuert nach jedem neuen Lösungsversuch einen
  HMAC-signierten Webhook an `POST /webhook/weekly-progress`; der Bot aktualisiert daraufhin das
  Embed-Feld „🏆 Fortschritt" im Ankündigungs-Thread: je Person `{✅ }{@Mention|Name} — gelöst/total ·
  Gesamtzeit` (m:ss bzw. h:mm:ss), „+N weitere" ab 15 Einträgen, Header „N erledigt". Beim Ankündigen
  merkt sich `commands/weeklypost.py` Thread+Message (`config/weekly_posts.json` → `threads{}`);
  `apply_weekly_update` editiert genau diese Message. Reiner Formatter `format_weekly_results` ist
  testbar. Neuer aiohttp-Handler in `core/webhook_server.py` (gleiches `WEBHOOK_SECRET`).

## [2.54.0] - 2026-06-05
### Added
- `/motivation_send` hat einen optionalen `zeit`-Parameter: ohne → nur Sofort-DM (wie bisher); mit
  gültiger Uhrzeit (MEZ/MESZ) → Sofort-DM **plus** taegliches Abo des Users zu dieser Zeit (nutzt
  denselben `_subscribe`-Helfer wie `/motivation an`). Ungültige Zeit → Fehlermeldung, kein Versand/Abo.

## [2.53.0] - 2026-06-05
### Added
- **Motivation: Admin-Funktionen.** `/motivation status` listet Admins **alle** Abonnenten (mit Uhrzeit);
  `/motivation an|aus user:@X` (Admin) verwaltet das Abo eines **anderen** Users; `/motivation status user:@X`
  zeigt dessen Status. Neuer Admin-Command **`/motivation_send <user>`** schickt sofort eine Motivations-DM.
- **Motivation für NICHT-Verknüpfte.** Wer (noch) kein verknüpftes RookHub-Konto hat, wird nicht mehr
  übersprungen, sondern bekommt eine **allgemeine** Motivations-DM + einen **Registrier-/Verknüpfungs-Hinweis**
  mit Link (`{ROOKHUB_WEB_URL}/register` inkl. signiertem dl-Token; Fallback `/link`). Abonnieren ist damit
  auch ohne Verknüpfung möglich (vorher blockiert).
### Changed
- Sende-Logik in `_send_motivation_to()` gebündelt (Loop, `/motivation_send`, `/test` nutzen denselben Pfad):
  verknüpft → persönlich (Stats + Wochenpost), sonst allgemein + CTA.

## [2.52.0] - 2026-06-05
### Changed
- **Wochenpost wandert nach RookHub.** Der Bot legt keine Wochenposts mehr selbst an/postet sie nicht
  mehr aus Eigenregie — RookHub ist jetzt die Quelle. Neues `commands/weeklypost.py` **pollt**
  `GET /api/weekly-posts` (alle 30 min) und kündigt jeden fälligen, noch nicht geposteten Wochenpost als
  Discord-Thread mit Link auf `…/weekly/{id}` an. Gepostete IDs liegen in `config/weekly_posts.json`
  (kein Doppelposten, Catch-up bei Downtime, 7-Tage-Fenster). **First-Run-Seed:** beim ersten Lauf werden
  alle bestehenden Posts als „gepostet" markiert (Hochwassermarke) → kein nachträglicher Backlog-Spam.
- `commands/wochenpost.py` + `commands/wochenpost_buttons.py` **entfernt** (Autoren-Commands `/wochenpost`,
  `/wochenpost_add`, `/wochenpost_del`, der 18:00-Post-Loop, Threads/PDF/Buttons). Geteilte Helfer nach
  `core/` verschoben: `random_spruch` → `core/sprueche.py`, `parse_zeit` → `core/datetime_utils.py`
  (von `commands/motivation.py` weiter genutzt).
### Added
- `puzzle/rookhub.get_weekly_posts()` + `weekly_web_url(id)`.
- Motivations-DM bezieht jetzt den **Wochenpost-Stand** mit ein: `get_player_progress` liefert über
  RookHubs erweitertes `/api/bot/player-progress` einen `weeklyPost`-Block (aktueller Post + gespielt/gelöst/
  erledigt), der in den Claude-Prompt einfließt — der Bot kann auf „noch nicht angefangen / X/Y gespielt /
  erledigt" reagieren.

## [2.51.0] - 2026-06-05
### Added
- **Motivations-DM (`/motivation`)** — taeglicher, stats-gestuetzter Motivations-DM, der den
  frueheren Wochenpost-Reminder ersetzt. Abonnenten bekommen einmal taeglich zur Wunschzeit eine
  von Claude (one-shot, kein Chat-Verlauf) personalisierte Nachricht auf Basis ihrer RookHub-
  Trainingsziele: alle Tagesziele erreicht → whimsisches Lob (ohne „mach mehr"), sonst ein
  ermutigender Nudge zum konkreten Rueckstand (Puzzlen/Trainieren/Spielen). Voraussetzung ist eine
  RookHub-Verknuepfung (`/link`) — sonst schickt der Bot den Verknuepfungs-Hinweis.
  Befehle: `/motivation an [zeit]` · `/motivation aus` · `/motivation status` (Opt-in,
  Default 18:00 MEZ/MESZ). Fallback auf Template + Spruch, wenn kein `CLAUDE_API_KEY` gesetzt ist.
- `puzzle/rookhub.get_player_progress(discord_id)` — liest den Fortschritt eines verknuepften
  Spielers von RookHubs neuem `GET /api/bot/player-progress` (HMAC-signiert via neuem
  `ROOKHUB_STATS_SECRET`, identisch zu RookHubs `SchachBot__StatsSecret`).
### Changed
- `commands/wochenpost.py`: Reminder-DM-Mechanik entfernt (`/wochenpost_sub`, `/wochenpost_unsub`,
  `/wochenpost_remind` + der 30-Min-Reminder-Loop). Die **Wochenpost-Channel-Posts** (`/wochenpost`,
  `/wochenpost_add`, `/wochenpost_del`, Buttons, Catch-up) bleiben unveraendert. `/test` loest jetzt
  den Motivations-DM aus statt des Wochenpost-Reminders.

## [2.50.0] - 2026-06-03
### Changed
- Tagespuzzle-Posts verlinken jetzt auf den stabilen, **datumsbasierten** RookHub-Link
  `…/puzzles/daily/{yyyyMMdd}` statt auf die wechselnde Puzzle-ID `…/puzzles/book/{id}`.
  Derselbe Link zeigt dauerhaft auf das Tagespuzzle dieses Tages. Neuer Helper
  `rookhub.daily_web_url()`; `post_rookhub_puzzle(pool='daily')` nutzt ihn. (Setzt die
  RookHub-Route `/puzzles/daily/:date` voraus — RookHub ≥ 0.80.0.)

## [2.49.2] - 2026-06-03
### Changed
- `docker-compose.yml`: Webhook-Port-Mapping vereinfacht — Host-Port `${WEBHOOK_PORT}`
  (= Port in der RookHub-URL) → fester Container-Port `9000`; `WEBHOOK_PORT` wird nicht
  mehr ins Container-Env gereicht (Bot lauscht intern fix auf 9000). Klarer als das
  vorherige `${WEBHOOK_PORT}:${WEBHOOK_PORT}`. Reiner Compose-Fix.

## [2.49.1] - 2026-06-03
### Changed
- `docker-compose.yml`: Webhook-Empfänger verdrahtet — `WEBHOOK_SECRET` + `WEBHOOK_PORT`
  werden durchgereicht und der Webhook-Port auf den Host gepublisht
  (`${WEBHOOK_PORT:-9000}`), damit RookHub die Solver-Updates intern über die Host-IP
  (z.B. `http://10.24.13.6:9000/webhook/puzzle-attempt`) erreichen kann. Reiner
  Compose-/Deploy-Fix, keine Code-Änderung.

## [2.49.0] - 2026-06-03
### Changed
- **Tagespuzzle-Solver-Updates per Webhook statt 5-Min-Polling.** Bot startet einen
  aiohttp-Server (Default `0.0.0.0:9000`, Endpoint `POST /webhook/puzzle-attempt`),
  RookHub feuert nach jedem aufgezeichneten Buch-/Tagespuzzle-Versuch dorthin. Embed
  wird unmittelbar aktualisiert statt ≤5 Minuten Lag. HMAC-SHA256-signiert
  (`X-Webhook-Signature: sha256=…`, Shared-Secret via `WEBHOOK_SECRET`).
- **24h-Lücke geschlossen**: `daily_results.current()` hat keinen strikten Datums-Check
  mehr. Der jeweils zuletzt gemerkte Daily-Post wird aktualisiert (überschrieben beim
  nächsten `/daily`) — bis dahin werden auch User sichtbar, die zwischen UTC-Mitternacht
  und 16:05 lösen.
- **5-Min-`daily_results_task`-Loop entfernt.** `refresh()` bleibt als Funktion (wird
  beim Bot-Start einmal aufgerufen, falls Webhook-Events während Offline-Zeit verpasst
  wurden). Neue Env-Vars: `WEBHOOK_BIND_HOST`, `WEBHOOK_PORT`, `WEBHOOK_SECRET` (leer
  = Webhook deaktiviert).
- **Refactor**: `daily_results.apply_solver_update(bot, cur, results)` als gemeinsamer
  Embed-Edit-Pfad — von refresh() (Polling) und webhook_server (Push) genutzt.

## [2.48.0] - 2026-06-03
### Fixed
- **Tagespuzzle: 2. Brettbild beim refresh wirklich weg.** Die Geometrie war das eigentliche
  Problem — Brett im Embed (`set_image`) PLUS File-Anhang fuehrt nach einem `msg.edit` dazu,
  dass Discord beide separat rendert (attachment://-Dedup geht beim Edit verloren, CDN-URL-Reset
  oder attachments=[]-Drop reichen nicht). Loesung: das Brett liegt jetzt NUR noch als File-Anhang
  vor (kein `embed.set_image` im daily-Pfad), der Embed ist text-only (Am Zug, Solver-Slot,
  Lösung). `refresh()` editiert nur die Embed-Felder, der Anhang bleibt unangetastet — Duplikat
  unmöglich. Sicherheitshalber wird `embed.image` beim Edit explizit geleert (alte Posts).
### Changed
- **User-Links nutzen strikt `ROOKHUB_WEB_URL`** — kein Fallback mehr auf `ROOKHUB_API_URL`,
  sonst landen interne Docker-Adressen (z. B. `http://10.24.13.6:8087`) in User-Posts auf
  Discord (`/puzzle`-Link, `/train`-Link, `/buecher`-Link). `puzzle_web_url()` + die drei
  Stellen in `commands.py` liefern jetzt `None` bzw. den Hinweis-Text, wenn `ROOKHUB_WEB_URL`
  nicht konfiguriert ist.

## [2.47.2] - 2026-06-03
### Fixed
- **Tagespuzzle: zweites Brettbild beim 5-Min-Refresh weg.** Der vorherige Fix (2.46.1) hat das
  Brett im Embed per `attachment://filename` referenziert — das funktioniert aber nur beim
  Erst-Upload, nicht bei einem `msg.edit` auf einen schon hochgeladenen Anhang. Discord ließ den
  Embed-Bild-Verweis unaufgelöst und renderte den losen Anhang zusätzlich unter dem Embed.
  Jetzt wird die echte CDN-URL des Anhangs ins Embed geschrieben und der lose Anhang beim Edit
  explizit gedroppt (`attachments=[]`). Außerdem: `refresh()` ist robuster (funktioniert mit
  EmbedProxy in Produktion und dem dict-basierten FakeEmbed im Testlauf). Neuer Test deckt das
  ab — vorher hat refresh() im Test mangels `set_field_at`/Proxy-API still im except-Zweig
  geendet, weshalb die Regression nicht aufgefallen ist.

## [2.47.1] - 2026-06-03
### Changed
- **RookHub-Link beim Tagespuzzle als Plaintext-Nachricht** statt im Embed — bekommt damit
  keinen grünen Embed-Strich an der linken Seite. Wird direkt nach dem Embed gesendet und mit
  `suppress_embeds=True` davor geschützt, dass Discord die URL als Preview-Embed expandiert.

## [2.47.0] - 2026-06-03
### Changed
- **Tagespuzzle-Embed entschlackt.** Nur noch Brett (oben), `Am Zug`, `🏆 Tagespuzzle` (Solver-Zeile,
  vom `daily_results.refresh`-Update gefüllt) und ein Spoiler `💡 Lösung` mit der SAN-Lösung. Entfernt
  wurden: Titel (Buchname), `📖 Kapitel`, `📝 Linie`, `📊 Schwierigkeit`, das separate `🧩 Auf RookHub
  lösen`-Feld und der `ID:`-Footer. Neue Funktion `puzzle.embed.build_daily_embed`; `post_rookhub_puzzle`
  nutzt sie für `pool='daily'`. (15 + 8 neue Tests.)

## [2.46.1] - 2026-06-03
### Fixed
- **Tagespuzzle: kein doppeltes Brettbild mehr.** Beim 5-Min-Solver-Update (`daily_results.refresh`)
  zeigte das gefetchte Embed das Brett per CDN-URL, wodurch der lose Datei-Anhang zusätzlich als
  zweites Bild gerendert wurde. Der Anhang wird jetzt wieder im Embed referenziert (`attachment://…`)
  und beim `edit` explizit behalten.

## [2.46.0] - 2026-06-03
### Changed
- **Tagespuzzle-Solver-Anzeige zählt jetzt auch anonyme Löser**: Die Solver-Zeile zeigt
  eingeloggte Löser namentlich und anonyme als Anzahl („… +N anonym"); die Gesamtzahl in
  „✅ Gelöst (X)" enthält beide. Speist sich aus dem neuen `anonymousSolvedCount` von RookHubs
  `/results` (abwärtskompatibel: fehlt das Feld, zählt 0 anonym).

## [2.45.0] - 2026-06-03
### Changed
- **Tagespuzzle postet wieder die Stellung im Channel** (Brettbild-Embed) — gerendert aus der
  RookHub-DTO (`fen`+`moves`+`startPly` via `game_from_puzzle`, kein lokales Buch nötig), plus
  den RookHub-Link zum Lösen. `post_rookhub_puzzle(..., with_board=True)` (vom `/daily`-Task +
  `/daily`-Befehl genutzt); `/puzzle` bleibt bewusst Link-only.

## [2.44.0] - 2026-06-03
### Changed
- **Bot postet bei `/puzzle` + Tagespuzzle nur noch den RookHub-Link** (Phase 3 „schlank"):
  `post_rookhub_puzzle` rendert kein Brett/Embed/Lösung mehr — gelöst wird auf RookHub. Der
  `showBoard`-Schalter ist damit für den RookHub-Pfad gegenstandslos.
- **`/train` und `/next` verweisen jetzt auf die RookHub-Kurse** (Training + Fortschritt laufen
  dort, mit verknüpftem Konto via `/link`) — kein bot-seitiger Trainings-Cursor mehr.
- **`/blind` ist abgelöst**: Der Discord-Blind-Modus entfällt (kein Web-Pendant); der Befehl
  verweist auf `/puzzle` bzw. RookHub.
### Hinweis
- Bewusst „schlank": Endless-Modus, Chat-getriggerte Puzzles, `/reminder` und die In-Discord-
  Lösen-Buttons sowie die lokalen Bücher bleiben vorerst unverändert (nutzen weiter lokale Logik).

## [2.43.0] - 2026-06-03
### Added
- **Buchwahl bei `/puzzle` via RookHub** (Phase 2 der „RookHub liefert die Puzzles"-Umstellung):
  `/puzzle buch:<ID>` holt jetzt ein Zufallspuzzle aus genau diesem Buch von RookHub
  (`GET /book-puzzles/random?bookId=…`, überschreibt den Pool). Die `ID` ist die RookHub-Buch-ID.
### Changed
- **`/kurs` listet jetzt die RookHub-Bücher** (`GET /book-puzzles/books`) mit stabiler **Buch-ID**,
  Anzahl Puzzles und Schwierigkeit + Link zum Durcharbeiten auf RookHub — statt der lokalen
  PGN-/Kapitel-Ansicht. `/kurs <ID>` zeigt die Buch-Details. (Buch-ID = Eingabe für `/puzzle buch:`.)
- `rookhub`-Client: neue `get_books()`; `get_puzzle()`/`post_rookhub_puzzle()` akzeptieren `book_id`.

## [2.42.0] - 2026-06-03
### Added
- **Heartbeat-Lebenszeichen an RookHub**: Der Bot sendet im bestehenden 60-s-Health-Loop ein
  Lebenszeichen an RookHubs `POST /api/client-log` (`kind=heartbeat_bot`). Da der Bot nicht direkt
  nach Elasticsearch loggt, wird er so im `rookhub-logs-*`-Index sichtbar und der log-watcher kann
  einen toten/hängenden Bot an AUSBLEIBENDEN Heartbeats erkennen (statt nur an Stille). Fire-and-forget
  (blockiert den Loop nicht), nutzt `ROOKHUB_API_URL` bzw. als Fallback `ROOKHUB_WEB_URL`.

## [2.41.0] - 2026-06-02
### Changed
- **`/puzzle` holt jetzt von RookHub statt aus lokalen PGN-Dateien** (Phase 1 der „RookHub
  liefert die Puzzles"-Umstellung). Die Auswahl trifft RookHub (Pool `random`), der Link wird
  direkt aus der Puzzle-ID gebaut und ist dadurch **immer auflösbar** — der bisherige
  `lineId`-Reverse-Lookup (`/by-line-id`) entfällt, der Fehler „kein RookHub-Link verfügbar"
  kann hier nicht mehr auftreten. `anzahl` postet mehrere (ohne Wiederholung via `exclude`).
- `post_rookhub_puzzle()` gibt die Puzzle-ID zurück und kennt einen `show_board=False`-Modus
  (nur klickbarer Link, kein Brett/Embed/Lösung) — ehemals `_send_puzzle_link_only` + lokaler Lookup.
### Hinweis
- `buch` (Buchwahl) wird vorübergehend ignoriert (zufällig aus allen Büchern) — folgt in Phase 2.
  `/blind`, `/train`/`/next` sowie das Entfernen der lokalen Bücher/Brett-Logik folgen in Phase 2/3.

## [2.40.0] - 2026-06-02
### Added
- **Tagespuzzle-Visualisierung:** Der Bot merkt sich seinen Tagespuzzle-Post und pollt
  RookHub (`GET /api/book-puzzles/{id}/results`). Der Post bekommt eine ✅-Reaction und
  ein Embed-Feld „🏆 Tagespuzzle" mit der Solver-Zeile: gelöste User namentlich
  (verknüpfte als @mention, sonst RookHub-Name), Fehlversuche nur als Zahl
  („✅ Gelöst (3): @anna, @ben, Carl · 🧩 8 dran versucht"). Aktualisierung alle 5 Min.
- `puzzle/daily_results.py` (Merken/Formatieren/Refresh) + `rookhub.get_daily_results`.

## [2.39.0] - 2026-06-02
### Added
- **RookHub-Verknüpfung**: Neuer `/link`-Befehl schickt per DM einen persönlichen Link
  (`{ROOKHUB_WEB_URL}/profile?dl=<token>`), über den das RookHub-Konto automatisch mit
  dem Discord-Account verknüpft wird. Der Token ist HMAC-signiert (`ROOKHUB_LINK_SECRET`).
- **Begrüßungs-DM** enthält jetzt einen RookHub-Registrierungs-CTA mit personalisiertem
  `…/register?dl=<token>`-Link: Wer darüber kommt und sich registriert, wird sofort
  automatisch verknüpft (Discord-ID an der anonymen Session hinterlegt).
- Private Puzzle-DM-Links (hideBoard) hängen das `?dl=`-Token an — öffentliche Channel-Posts
  bleiben bewusst ohne Token (Spoofing-Schutz).
- `core/discord_link.py`: HMAC-SHA256-Token-Helfer (Format identisch zu RookHubs
  `DiscordLinkService`), neue Env `ROOKHUB_LINK_SECRET` (leer → Feature inaktiv).

## [2.38.15] - 2026-06-01
### Fixed
- Endless-Modus: Der Puzzle-Zähler (`session['count']`) wird erst nach erfolgreichem DM-Versand hochgezählt — schlug Render/Send dazwischen fehl, driftete der Zähler vorher (erhöht ohne geliefertes Puzzle).
- Board-Rendering: Figuren-Downloads von Lichess nutzen jetzt einen Negative-Cache (5 min) nach Fehlschlag und einen kürzeren Timeout (6s statt 15s) — ein dauerhaft fehlschlagender Download blockiert nicht mehr bei jedem Render bis zum Timeout und flutet den Thread-Pool nicht. (Code-Audit Findings.)

## [2.38.14] - 2026-06-01
### Fixed
- Schachrallye-Reminder: Ein Event wird erst nach **erfolgreichem** Versand als `reminded` markiert — schlug `channel.send` fehl, ging die 7-Tage-Erinnerung vorher verloren (markiert ohne gesendet); jetzt retryt der nächste Lauf.
- Wochenpost-Spark: Die automatische Spark-Antwort wird mit `persist=False` erzeugt und liest/beschreibt die echte Chat-History nicht mehr (kein Verdrängen der Konversation). Die Eskalationsstufe kommt aus einem separaten `spark_counts`-Zähler statt aus der Anzahl der assistant-Messages in der History.
- `_fetch_termine`: GET mit Retry/Backoff (3 Versuche, 1s/2s) statt einmaligem Fehlschlag.

## [2.38.13] - 2026-06-01
### Fixed
- Library: Download-Pfade (`_send_book`, `_FormatView`) fangen jetzt `OSError`/`FileNotFoundError` ab, wenn die beim View-Bau erfasste Datei beim Button-Klick zwischenzeitlich verschwunden ist (Sync/Reindex) — statt einer unbehandelten Exception kommt eine klare Meldung.
### Changed
- Library: Die Katalog-Reads der Slash-Commands/Autocompletes (`/bibliothek`, `/tag`, `/autor`) laufen über `asyncio.to_thread`, statt den Event-Loop mit blockierender File-IO zu belegen (`/reindex` lagerte die schwere Arbeit bereits aus). (Code-Audit Findings.)

## [2.38.12] - 2026-06-01
### Fixed
- `upload_to_lichess`: Bei einem 429 nach dem Anlegen einer neuen (noch leeren) Studie wird diese jetzt gemerkt und beim nächsten Upload wiederverwendet, statt sie als Waisen-Studie zu hinterlassen (Lichess bietet kein API-Delete für ganze Studien) — recycelt Studie + Kontingent. Neuer Offline-Test `test_lichess_orphan.py`. (Code-Audit Finding.)

## [2.38.11] - 2026-06-01
### Changed
- `turnier_buttons._resolve_player_names` baut einen Member-Index (display_name→id) einmal auf, statt pro Name linear über alle Guilds/Mitglieder zu iterieren (O(Namen·Mitglieder) im Approve-Hotpath). First-Match-Semantik bleibt erhalten.
- `wochenpost_buttons` greift im Produktiv-Pfad über die öffentliche `ClickTracker.get_emoji_users()`-API zu statt über das interne `_clicks`-Dict (der Alias bleibt nur für White-Box-Tests). (Code-Audit Findings.)

## [2.38.10] - 2026-06-01
### Fixed
- Thread-Safety/Cache: `puzzle/rookhub.py` `_id_cache` wird jetzt unter einem Lock mutiert (nur die Dict-Ops, nicht der Netz-Call). `core/event_log.py` User-Done-Cache nutzt einen Generationszähler — ein Cache-Aufbau, während dessen eine neue Reaktion eintrifft, überschreibt den Cache nicht mehr mit veralteten Daten. (Code-Audit Findings.)

## [2.38.9] - 2026-06-01
### Security
- KI-Chat `analyze_move`: Ein `fen_override` wird jetzt nur noch innerhalb eines aktiven Puzzle-Kontexts akzeptiert (vorher konnte über das Tool für eine beliebige, frei übergebene Stellung eine Cloud-Eval ausgelöst werden). FEN wird zudem sauber validiert (ungültige FEN → Fehlermeldung statt Exception). (Code-Audit Finding, Test 7/7b in `test_tool_analyze_move`.)

## [2.38.8] - 2026-06-01
### Fixed
- Puzzle-Auswahl: `pick_random_lines` lud den posted-State und schrieb ihn getrennt zurück (nicht-atomares Read-Modify-Write). Parallele Aufrufe (Daily-Post + `/puzzle`) konnten dieselbe Linie doppelt wählen oder sich gegenseitig überschreiben (Lost Update). Laden + Auswahl + Markieren laufen jetzt in einem `atomic_update` unter EINEM Datei-Lock. (Code-Audit Finding, Test `test_pick_random_lines_atomic_mark`.)

## [2.38.7] - 2026-06-01
### Fixed
- Turnier-Freigabe: Ein erneutes Approve eines bereits freigegebenen Events (Doppelklick / zwei Reviewer) postete das Event ein zweites Mal in den Channel. `_approve` prüft jetzt atomar (unter dem JSON-Store-Lock), ob das Event schon freigegeben ist, und behandelt den Fall als „bereits bearbeitet" ohne erneuten Post. (Code-Audit Finding, Test 6 in `test_turnier_approve_modal`.)

## [2.38.6] - 2026-06-01
### Security
- `/reindex` prüft jetzt zur Laufzeit `is_privileged(interaction)` und lehnt Nicht-Admins ab. Vorher gab es nur `default_permissions(administrator=True)` — ein reiner Discord-UI-Default ohne serverseitige Autorisierung. (Code-Audit Finding, Test `test_reindex_requires_admin`.)

## [2.38.5] - 2026-06-01
### Security
- KI-Chat: Die vollständige Puzzle-Lösung wurde in den System-Prompt injiziert und war damit per Prompt-Injection extrahierbar. Die Lösung steht jetzt nicht mehr im Prompt; die Korrektheitsprüfung läuft weiterhin server-seitig über das `analyze_move`-Tool (lädt die Lösung aus dem Puzzle-Kontext). (Code-Audit Finding #6, Test `test_puzzle_context`.)

## [2.38.4] - 2026-06-01
### Fixed
- Reminder-Loop: Ein Reminder-Eintrag ohne `hours`-Key (alt/korrupt) löste `entry['hours']` → `KeyError` aus und **brach die gesamte Runde ab** — alle danach folgenden User bekamen keine Reminder mehr (und scheiterten jede Minute erneut). Nutzt jetzt `entry.get('hours')`; der vorhandene Guard überspringt den kaputten Eintrag pro-User. (Code-Audit Finding, Test in `test_reminder`.)

## [2.38.3] - 2026-06-01
### Fixed
- `/puzzle id:<id>:blind:<n>`: Der Blind-per-ID-Pfad referenzierte beim Aufbau des Puzzle-Kontexts die undefinierte Variable `diff` (`NameError`) — der Command brach in diesem Zweig ab. Nutzt jetzt `meta.get('difficulty', '')` wie der Embed-Aufbau. (Code-Audit Finding, Test `test_puzzle_blind_by_id`.)

## [2.38.2] - 2026-06-01
### Security
- DM-KI-Chat: Whitelist-Check reaktiviert — `_is_whitelisted` las vorher hart `True`, wodurch **jeder** DM-Nutzer ungebremsten LLM-/Tool-Zugriff hatte. Nicht-whitelisted Nutzer dürfen weiterhin chatten, bekommen aber ein Rate-Limit (max. `5` Nachrichten pro `60 s` pro Nutzer, In-Memory-Sliding-Window); whitelisted Nutzer (`/chat_whitelist`) sind unbegrenzt. (Code-Audit Finding #1, Test `test_chat_routing`.)

## [2.38.1] - 2026-05-31
### Changed
- `hideBoard`-Modus postet jetzt **ausschließlich den klickbaren RookHub-Link** — kein Metadaten-Embed (Kapitel/Linie/Schwierigkeit/Am-Zug/ID), kein Brettbild, keine Buttons. Gilt für beide `/puzzle`-Wege (Zufall via `post_puzzle` und den ID-Pfad). Neuer gemeinsamer Helper `_send_puzzle_link_only` (kein dupliziertes Posting). Ist kein RookHub-Link auflösbar, gibt es eine knappe Fallback-Zeile statt einer leeren DM. (Test `test_puzzle_link_only`.)

## [2.38.0] - 2026-05-31
### Added
- `/puzzle option:showBoard|hideBoard` — pro-User-Präferenz für die Board-Anzeige, persistiert in `user_studies.json`, gilt für alle `/puzzle`-Pfade (random, by-ID, multi). Standard ist **hideBoard**: nur Embed mit Metadaten + RookHub-Link, kein Brettbild und keine Lösung. `showBoard` zeigt wie bisher Brettbild + Lösung.

### Fixed
- Versionierung nachgezogen: Das show_board-Feature war als Patch `v2.37.4` getaggt worden, ohne `core/version.py` zu erhöhen (blieb auf 2.37.3). Als Feature korrekt auf Minor **2.38.0** gehoben.
- `test_commands.py` lief unter dem discord-Stub nicht mehr durch: die neue `option: discord.app_commands.Choice[str]`-Annotation in `_cmd_puzzle` brach schon beim Import (Stub-`Choice` war nicht subskriptierbar), und der `fake_post_puzzle`-Mock kannte den neuen `show_board`-kwarg nicht. Stub (`tests/test_helpers.py`) + Mock (`tests/test_cmd_puzzle.py`) nachgezogen, plus neuer Check für die Standard-„ohne Brett"-Anzeige.

## [2.37.3] - 2026-05-31
### Fixed
- RookHub-Puzzles (Daily, `/randompuzzle`, `/blindpuzzle`) starten an der richtigen Stellung: `game_from_puzzle` berücksichtigt jetzt das Feld `startPly`. Bisher wurde immer `moves[0]` als Setup-Zug gespielt — bei Büchern, deren FEN bereits die Puzzle-Stellung ist (z. B. „1001 Chess Exercises"), wurde dadurch der erste Lösungszug verraten; bei Ganze-Partie-Puzzles die Eröffnungsstellung gezeigt. Jetzt: `startPly=-1` → lösen ab `moves[0]` (kein Vorspiel); `startPly=k` → bis `moves[k]` vorspulen, lösen ab `moves[k+1]`. (2 neue Tests in `test_rookhub.py`.)

## [2.37.2] - 2026-05-31
### Fixed
- RookHub-Link-Lookup: ein `200 OK` ohne `id` (z. B. waehrend eines Imports / Proxy-Fehlerseite) wird nicht mehr faelschlich dauerhaft als „nicht vorhanden" gecached — nur echte 404 + echte IDs werden gecached (Code-Review)

## [2.37.1] - 2026-05-31
### Fixed
- `game_from_puzzle` validiert Setup- und Loesungszuege per `parse_uci` statt ungeprueftem `push` — ein illegales/kaputtes RookHub-DTO fuehrt jetzt zum Ueberspringen statt zu einem still korrumpierten Brett (Code-Review #3)
- RookHub-Link-Lookup mit In-Memory-Cache (line_id→id) + kuerzerem Timeout (4s) — `_send_puzzle_followups` blockiert nicht mehr pro Puzzle bis zu 15s bei langsamem/nicht erreichbarem RookHub (Code-Review #2)

## [2.37.0] - 2026-05-31
### Added
- RookHub-Integration: Tages-/Zufalls-/Blindpuzzle kommen jetzt von RookHub (`puzzle/rookhub.py`)
- Neue Commands `/randompuzzle` und `/blindpuzzle` — RookHub waehlt ein Puzzle aus den entsprechend markierten Buechern, der Bot rendert Brett + Embed und postet den RookHub-Link
- Tagespuzzle (`puzzle_task` / `/daily`) holt das deterministische Tagespuzzle aus RookHub (`pool=daily`)
- Env-Variablen `ROOKHUB_API_URL` (interne API, kein Token) und `ROOKHUB_WEB_URL` (oeffentlicher Link)
### Changed
- Alle Puzzle-Posts (`/puzzle`, `/kurs`, `/train`, `/next`, `/endless`) verlinken jetzt auf RookHub (`…/puzzles/book/{id}`) statt auf Lichess; der Link wird per `by-line-id`-Lookup aufgeloest
### Removed
- Lichess-Studien-Upload als Puzzle-Posting-Mechanismus inkl. Studien-Tracking pro User (`_get_user_study_id`/`_set_user_study_id`). Lichess Cloud-Eval (KI-Chat-Zuganalyse) und der `/test`-Diagnosemodus bleiben erhalten.

## [2.36.1] - 2026-05-27
### Changed
- "100 Tactical Patterns You Must Know" aus dem Daily-Puzzle-Pool entfernt (`random: false`)

## [2.36.0] - 2026-05-21
### Added
- KI-Chat Tool `send_library_book` — der Chatbot kann jetzt Buecher aus der Bibliothek direkt per DM senden (kleine Dateien als Discord-Upload, grosse per SFTPGo-Link)
- System-Prompt ergaenzt: Claude nutzt `send_library_book` wenn der User ein Buch haben moechte

## [2.35.0] - 2026-05-21
### Added
- KI-Chat Info-Tools: `get_version`, `get_help`, `get_release_notes` — der Chatbot kann jetzt auf Fragen zu Bot-Version, verfuegbaren Commands und Release-Notes antworten
- System-Prompt ergaenzt: Claude nutzt die neuen Info-Tools wenn der User danach fragt

## [2.34.4] - 2026-05-21
### Fixed
- Puzzle-Kontext wird jetzt auf Disk persistiert (`config/puzzle_context.json`) — ueberlebt Bot-Neustarts. Vorher ging der Kontext bei jedem Restart verloren und `analyze_move` meldete "Kein aktives Puzzle vorhanden."

## [2.34.3] - 2026-05-21
### Fixed
- `_uci_line_to_san` fängt ungültige UCI-Züge ab statt ValueError-Crash
- `_analyze_move_sync` Crash bei leerer/whitespace-only PV-Zeile von Lichess Cloud-Eval behoben
- Logging in `_fetch_cloud_eval` bei Fehlern und non-200 Responses
- Memory-Limit (200 Einträge) für `_last_puzzle_context` — verhindert unbegrenztes Wachstum

### Added
- Tests: leere PV, whitespace PV, ungültiger UCI, Rochade, Promotion, Matt-Eval, leere pvs-Liste

## [2.34.2] - 2026-05-21
### Fixed
- `analyze_move` Solution-Parsing robuster: Fallback auf direktes SAN-Token-Parsing wenn PGN-Parser versagt (z.B. bei Zugnummern-Mismatch). Vorher wurden korrekte Zuege faelschlich als falsch gemeldet.
- Logging bei fehlgeschlagenem Solution-Parsing fuer Debugging
### Changed
- System-Prompt: Wenn ein "falscher" Zug laut Stockfish stark ist (eval > +300), erkennt Claude das und sagt "stark, aber das Puzzle sucht etwas anderes" statt die Widerlegungslinie durchzuspielen

## [2.34.1] - 2026-05-20
### Fixed
- Chat-History Sanitization: Verwaiste `tool_use`/`tool_result`-Blocks nach History-Kuerzen werden jetzt entfernt — verhinderte `BadRequestError` und die Fehlermeldung "da ist etwas schiefgelaufen"
- BadRequest-Recovery: Bei kaputter History wird diese automatisch geleert und die Nachricht nochmal gesendet statt Fehler anzuzeigen
### Changed
- `analyze_move` gibt `solution_first_move` nicht mehr zurueck — Claude kann die Loesung nicht mehr versehentlich verraten
- System-Prompt verschaerft: Claude darf NUR Stockfish-Antworten nennen, nie die Loesung. Antworten auf 1-2 Saetze begrenzt.

## [2.34.0] - 2026-05-20
### Changed
- System-Prompt ueberarbeitet: Claude erfindet keine eigenen Analysen mehr, nutzt immer das `analyze_move`-Tool, haelt Antworten bei Zuegen kurz (nur Widerlegung + Frage)
- Widerlegungs-Flow: Bei falschem Zug nennt Claude die beste Antwort und fragt was der User dann spielt — max. 3 Runden, dann Hinweis. Bei richtigem Zug loben.
- `analyze_move` gibt bei falschen Zuegen `fen_after_response` zurueck (FEN nach User-Zug + Gegenzug), damit Claude Folgezuege analysieren kann

## [2.33.3] - 2026-05-20
### Changed
- `analyze_move`: Deutsche Figurenbuchstaben (D=Q, S=N, T=R, L=B) und Annotationen (+, #, !, ?) werden jetzt akzeptiert — z.B. "Sf3!", "Dxf7+" oder "Lc4" funktionieren wie "Nf3", "Qxf7", "Bc4"

## [2.33.2] - 2026-05-20
### Fixed
- Puzzle-Kontext fehlte nach `/puzzle id:`, `/puzzle id:blind:` und `/next` — der KI-Chat hatte keine Info zum aktiven Puzzle. `save_puzzle_context()` wird jetzt in allen Puzzle-Sende-Pfaden aufgerufen.

## [2.33.1] - 2026-05-20
### Changed
- `analyze_move`: Bei korrektem Zug wird jetzt auch der Gegenzug aus der Loesung zurueckgegeben (`opponent_reply_san`), damit Claude die Fortsetzung erklaeren kann

## [2.33.0] - 2026-05-20
### Added
- `analyze_move` Chat-Tool: Claude kann jetzt Zugvorschlaege des Users im Puzzle-Kontext pruefen — validiert den Zug, vergleicht mit der Loesung und holt bei falschen Zuegen eine Stockfish-Bewertung via Lichess Cloud-Eval API
- System-Prompt um `analyze_move`-Hinweis ergaenzt: Claude nutzt das Tool automatisch wenn ein Zug vorgeschlagen wird

## [2.32.0] - 2026-05-20
### Added
- Chat-Tools: KI-Schachtrainer kann jetzt per Anthropic Tool Use echte Bot-Funktionen ausfuehren — Puzzles senden (`send_puzzle`, `send_next`), Training verwalten (`set_training`, `get_training_status`) und Buecher vorschlagen (`list_books`, `suggest_book`)
- Neue Datei `commands/chat_tools.py` mit 6 Tool-Schemas und Executor
- `send_next_training()` als wiederverwendbare Funktion aus `/next` extrahiert
- `books.json` um optionale Felder `tags` und `description` pro Buch erweitert
- Tool-Use-Loop in `commands/chat.py` mit max. 5 Runden pro Nachricht
- History-Format erweitert fuer Tool-Use-Blocks (backward-kompatibel mit alten String-Eintraegen)

## [2.31.1] - 2026-05-20
### Fixed
- Tests: Hardcodierte Datumswerte in Turnier-Parse-Tests durch dynamische Zukunftsdaten ersetzt — Tests liefen nach dem 14.05.2026 fehl

## [2.31.0] - 2026-05-20
### Added
- Spieler-Tagging bei Turnier-Freigabe: "Freigeben"-Button oeffnet jetzt ein Modal mit optionalem Spieler-Feld (kommagetrennt). Aufgeloeste Spieler werden im Channel-Post als Mentions getaggt. Nicht-aufloesbare Namen werden als Warnung im DM-Embed angezeigt.

## [2.30.0] - 2026-05-14
### Changed
- `docker-compose.yml`: `env_file` durch `environment` mit `${VAR}`-Syntax ersetzt — kompatibel mit Stack-Managern (Portainer, Dockge, Arcane)
- `docker-compose.yml`: `library/`-Volume für Schachbuch-Bibliothek hinzugefügt
- README und `.env.example` entsprechend aktualisiert

## [2.29.2] - 2026-05-14
### Fixed
- `_load_sidecar()`: Sidecar-JSONs die ein Array statt ein Objekt enthalten werden jetzt ignoriert statt `AttributeError: 'list' object has no attribute 'get'` beim `/reindex` auszulösen

## [2.29.1] - 2026-04-28
### Fixed
- `/wochenpost_remind` und automatischer Reminder: Entry-URL (Lichess-Study-Link) wird jetzt in der DM mitgeschickt

## [2.29.0] - 2026-04-28
### Changed
- `display_name_cached()` nach `core/permissions.py` extrahiert — `bot.py` und `wochenpost.py` nutzen jetzt dieselbe Implementierung
- Wochenpost-Reminder updaten `next` jetzt sofort pro User (nicht mehr gesammelt am Ende) — verhindert Doppel-DMs bei Bot-Crash
- Reviewer-Liste in `_parse_and_post()` wird jetzt innerhalb des `atomic_update` gelesen (kein TOCTOU-Race mehr)
- `/kurs` Detailansicht nutzt jetzt gecachten User-Done-Index statt 50k-Zeilen-Scan pro Aufruf

### Fixed
- `dm_log.py`: Done-Callback loggt Exceptions jetzt statt sie still zu schlucken
- `event_log.py`: `read_all()` haelt jetzt `_log_lock` um Race mit `rotate_log()` zu verhindern
- `wanted.py`: `_next_id()` nutzt `.get('id', 0)` statt direktem Key-Zugriff (KeyError bei defektem Eintrag)
- Thread-Safety: `_lines_cache`, `_ignore_cache`, `_chapter_ignore_cache`, `_books_config_cache`, `_sprueche_cache` mit `threading.Lock` geschuetzt

## [2.28.0] - 2026-04-28
### Added
- `/wochenpost_remind` — Admin-Command zum manuellen Senden einer Wochenpost-Erinnerung an einen beliebigen User (unabhaengig vom Abo-Status)

## [2.27.0] - 2026-04-28
### Fixed
- **Kritisch:** `rotate_log()` in `event_log.py` — `log.info` lag ausserhalb des Locks und referenzierte potenziell undefinierte Variablen bei Early Return
- **PDF-Verlust:** Discord CDN URLs fuer Wochenpost-PDFs verfallen nach Stunden — PDFs werden jetzt sofort lokal gespeichert (`config/wochenpost_pdfs/`)
- **Turnier-Review:** Kein Permission-Check bei Review-Buttons — jetzt nur noch konfigurierte Reviewer duerfen freigeben/ablehnen
- **Datums-Anzeige:** `<t:...:D>` Timestamps nutzten UTC Mitternacht — User in westlichen Zeitzonen sahen den Vortag. Jetzt UTC Mittag (12:00)
- **Event Loop blockiert:** `pick_random_blind_lines` lief synchron statt via `asyncio.to_thread` — blockierte den Event Loop bei PGN-Parsing
- **Reminder-Crash:** Fehlender `next`-Key in `reminder.json` oder `wochenpost_sub.json` crashte die gesamte Reminder-Iteration
- **DM-Log:** Untracked `asyncio.create_task` konnte "Task exception was never retrieved" Warnungen ausloesen
- **Chat-Truncation:** Claude-Antworten ueber 2000 Zeichen koennen jetzt nicht mehr mitten im Markdown abgeschnitten werden
- **Lichess-Executor:** `/test` nutzte den Default-ThreadPool fuer Lichess-Uploads statt den dedizierten `_lichess_executor`

### Changed
- `greeted`-Liste in `dm_state.json` wird bei Schreibvorgaengen automatisch dedupliziert

## [2.26.0] - 2026-04-28
### Changed
- `/turnier_pending` zeigt pro pending Event ein eigenes Embed mit Freigeben/Ablehnen-Buttons (statt einer einfachen Liste ohne Aktionen)
- Gemeinsame Embed-Bau-Logik in `_build_pending_embed()` extrahiert (Review-DMs + `/turnier_pending` nutzen denselben Code)

## [2.25.1] - 2026-04-28
### Added
- Erfolgreiche Wochenpost-Reminder-DMs werden jetzt im Log erfasst (`Wochenpost-Reminder an User X gesendet.`)

## [2.25.0] - 2026-04-28
### Changed
- Neue Turniere werden IMMER als `approved: false` angelegt und muessen per Review-DM freigegeben werden — kein automatisches Posten mehr, weder bei `/turnier_parse` noch beim taeglichen Auto-Parse

## [2.24.0] - 2026-04-28
### Fixed
- Rallye-Reminder pingte niemanden — Mentions standen im Embed-Description statt als `content` (Discord ignoriert Mentions in Embeds)
- `_write_health()` crashte bei `float('inf')` Latenz (vor erstem Heartbeat-ACK) mit `OverflowError` — verhinderte Start von `puzzle_task` und `_health_loop`
- Task-Loops (`_wochenpost_loop`, `_wochenpost_sub_loop`, `_rallye_reminder`) hatten kein top-level try/except — eine Exception killte den Loop permanent und lautlos
- `_reminder_loop` crashte wenn `reminder.json` valides JSON aber kein Dict enthielt (z.B. `[]`) — isinstance-Guard ergaenzt
- `dm_log.log_incoming()` blockierte den Event-Loop (synchroner `atomic_update` ohne `to_thread`)
- `upload_to_lichess` kuerzte Chapter-Name nicht auf 70 Zeichen — Lichess-API konnte rejecten (im Multi-Upload war es korrekt)
- Inkonsistenter PGN-Export: Single-Upload nutzte `comments=False`, Multi-Upload `comments=True` — Gamebook-Inhalte waren unterschiedlich
- `/puzzle id:X:blind:N` trackte keine `blind_puzzles`-Statistik — `stats.inc()` fehlte
- `pick_random_lines` blockierte den Event-Loop (synchroner PGN-Parse + JSON-I/O) — auf `asyncio.to_thread` umgestellt
- Buch-Nummerierung divergierte zwischen `/kurs` (aus geparsten Lines) und `/train`/`/puzzle buch:N` (aus Dateisystem) — `/kurs` nutzt jetzt `_list_pgn_files()`
- `/schachrallye_add` Bestaetigung war nicht ephemeral (oeffentlich sichtbar)
- `turnier_buttons.py` Reject-Pfad schrieb bei fehlender turnier.json ein leeres `{}` statt der Default-Struktur
- `/test modus:lichess` zeigte Cooldown permanent als aktiv (pruefte Datei-Existenz statt `_lichess_rate_limited()`)
- Context-Chapter-Name konnte 78 Zeichen werden (Prefix "Partie: " + 70 Zeichen) — Limit korrekt berechnet
- `_SuppressEmptyFen.write()` gab `None` statt `int` zurueck — verletzte `TextIO`-Protokoll

## [2.23.0] - 2026-04-28
### Fixed
- `_post_approved_event` aus `setup()`-Closure auf Modul-Ebene verschoben — Import aus `turnier_buttons.py` schlug fehl, Approve-Flow war komplett kaputt
- Shallow Copy von `_DEFAULT` durch `_fresh_default()` ersetzt — verschachtelte Listen/Dicts wurden zwischen allen Aufrufen geteilt (Shared-State-Bug)
- `TurnierReviewView` wird jetzt pro Reviewer-DM neu erstellt — Discord.py bindet eine View an eine Nachricht, eine geteilte Instanz fuer mehrere DMs funktioniert nicht
- `/wochenpost_sub user:@someone` ohne `zeit`-Parameter crashte mit `AttributeError: 'NoneType' object has no attribute 'strip'` — fehlende None-Pruefung ergaenzt

## [2.22.1] - 2026-04-28
### Added
- `/version` zeigt jetzt den Git-SHA des laufenden Builds an (`v2.22.1 (abc1234)`) — erleichtert die Identifikation von Dev-Images
- Dockerfile uebergibt `GIT_SHA` als Build-Arg/ENV, CI-Pipeline setzt ihn automatisch

## [2.22.0] - 2026-04-28
### Added
- CI-Pipeline baut bei jedem Push auf `main` ein Dev-Image (`ghcr.io/…:dev`) fuer Nutzer die immer aktuell sein wollen
- Release-Images bei Git-Tags wie bisher (`x.y.z`, `x.y`, `latest`)

## [2.21.1] - 2026-04-28
### Fixed
- `/wochenpost_sub` Admin-Ansicht zeigt jetzt Server-Nicknames statt globale Displaynamen (nutzt `guild.get_member()` statt `fetch_user()`)

## [2.21.0] - 2026-04-28
### Added
- `GUILD_ID` in `.env`: Server-ID fuer DM-Berechtigungen — Admins/Moderatoren koennen jetzt auch per DM Admin-Commands ausfuehren
- `core/permissions.set_guild_id()` zum Setzen der Heim-Server-ID
- `_display_name_cached()` bevorzugt bei fehlender Guild den Heim-Server fuer Namensaufloesung

## [2.20.2] - 2026-04-28
### Added
- Eingehende DMs werden im DM-Log mitgeschrieben (`[IN]`-Prefix zur Unterscheidung von ausgehenden Nachrichten)

## [2.20.1] - 2026-04-28
### Added
- `/wochenpost_sub` ohne Parameter zeigt jetzt den Status an: normaler User sieht eigenen Abo-Status (aktiv/inaktiv + Uhrzeit), Admins sehen alle aktiven Abos

## [2.20.0] - 2026-04-27
### Added
- Puzzle-Kontext fuer KI-Chat: Claude kennt jetzt das zuletzt gestellte Puzzle (Buch, Kapitel, FEN, Loesung, Schwierigkeit) und kann sinnvoll darauf eingehen
- System-Prompt wird dynamisch um Puzzle-Metadaten erweitert (per-User mit Channel-Fallback)
- Bei Blind-Puzzles wird die Loesung bewusst nicht mitgegeben

## [2.19.1] - 2026-04-27
### Changed
- KI-Chat vorerst fuer alle User freigeschaltet (Whitelist-Check deaktiviert)

## [2.19.0] - 2026-04-27
### Added
- Chat-Spark Eskalation: Sarkasmus steigert sich mit jeder Wochenpost-Erinnerung (4 Stufen: Augenzwinkern → frech → Drill-Sergeant → gnadenlos theatralisch)

## [2.18.2] - 2026-04-27
### Changed
- Wochenpost-DM-Logik in `_build_reminder_text()` extrahiert — /test und der produktive Loop nutzen jetzt dieselbe Funktion, keine Duplikation mehr

## [2.18.1] - 2026-04-27
### Fixed
- /test Wochenpost-Reminder nutzt jetzt auch Chat-Spark fuer whitelisted User (war eigener Code-Pfad ohne Claude-Integration)

## [2.18.0] - 2026-04-27
### Added
- Sarkastischer Chat-Spark bei Wochenpost-Reminders: whitelisted Chat-User erhalten eine von Claude generierte, sarkastisch-motivierende Nachricht statt nur einen Spruch
- Fallback auf normalen Spruch wenn User nicht whitelisted, kein API-Client, oder bei Fehler

## [2.17.1] - 2026-04-27
### Fixed
- KI-Chat Model-ID korrigiert: `claude-sonnet-4-20250514` (retired) → `claude-sonnet-4-6`

## [2.17.0] - 2026-04-27
### Added
- KI-Schachtrainer per DM: whitelisted User koennen dem Bot per DM schreiben und erhalten Antworten von einem strengen, lustigen Schachtrainer (Claude API)
- `/chat_whitelist [user] [aktion]` — Admin: User zur Chat-Whitelist hinzufuegen/entfernen/auflisten
- `/chat_clear` — Eigene KI-Chat-Historie loeschen (jeder User)
- `commands/chat.py` — Neues Modul mit DM-Listener (`bot.listen('on_message')`), Claude API Integration, History-Management
- Feature ist optional: ohne `CLAUDE_API_KEY` in `.env` aendert sich nichts am Verhalten
- Chat-History begrenzt auf 20 Nachrichten pro User (10 Austausche)
- `anthropic>=0.40.0` als neue Dependency

## [2.16.0] - 2026-04-27
### Added
- Turnier-Review-System: neue Turniere muessen von Reviewern freigegeben werden, bevor sie im Channel gepostet werden
- `/turnier_review` — Als Turnier-Reviewer subscriben/unsubscriben (Admin, Toggle)
- `/turnier_pending` — Alle ausstehenden (pending) Turniere anzeigen (Admin)
- `commands/turnier_buttons.py` — Persistente View mit Freigeben/Ablehnen-Buttons fuer Review-DMs
- Review-DMs an alle Reviewer bei neuen Turnieren mit Approve/Reject-Buttons
- Fallback: ohne Reviewer werden Turniere wie bisher direkt gepostet (auto-approve)
- Abwaertskompatibilitaet: existierende Events ohne `approved`-Feld gelten als freigegeben

### Changed
- `/turnier` zeigt nur noch freigegebene Events an (pending werden gefiltert)
- `/turnier_parse` zeigt "(pending)" im Status wenn Reviewer vorhanden sind
- Rallye-Reminder ignoriert pending Events
- `turnier.json` Datenmodell erweitert: `reviewers[]` (Root-Level) und `approved` (pro Event)

## [2.15.1] - 2026-04-27
### Added
- `/test` sendet nach jedem Modus automatisch Test-Reminder per DM, falls der auslösende Admin für `wochenpost_sub` oder `turnier_sub` subscribed ist (Wochenpost-Erinnerung + Turnier-Erinnerung mit nächsten Terminen)

## [2.15.0] - 2026-04-27
### Added
- `/test modus:` Parameter mit 7 Diagnose-Modi: `status` (Bot-Vitals, Latenz, Uptime, Task-Loops), `files` (JSON-Integritaet), `pgn` (PGN-Parsing + books.json-Abgleich), `lichess` (Token + API-Check), `rendering` (Board-Bild mit Vorschau), `assets` (SVG-Pieces, Sprueche, Icons), `snapshots` (bisheriger Default)
- `CheckResult` NamedTuple und `_build_result_embed()` fuer einheitliche Diagnose-Embeds
- `bot._task_loops` Dict: alle Task-Loops (puzzle_task, health_loop, reminder, wochenpost, wochenpost_sub, rallye_reminder, auto_parse) zentral registriert fuer `/test modus:status`
- 30 neue Tests in `test_cmd_admin.py` fuer alle /test-Modi

## [2.14.1] - 2026-04-27
### Fixed
- `/log` Interaction Timeout: defer() vor dem File-Read verhindert "Unknown interaction" nach 3s

## [2.14.0] - 2026-04-27
### Added
- `safe_render_board()` async Helper ersetzt 4x dupliziertes try/except Board-Rendering
- Dedizierter ThreadPoolExecutor fuer Lichess-Uploads (verhindert Default-Pool-Saturation)

### Changed
- Endless-Modus: `_sending`-Guard verhindert Doppel-Sends bei schnellen Klicks
- `_read_log_tail` nutzt `deque` statt `readlines()` (speicherschonend)
- `rotate_log` schreibt atomar via tempfile + `os.replace`
- HTTP-Session in `rendering.py` mit Pooling-Limit (2 Connections)
- User-Agent Header bei `_fetch_termine` (tirol.chess.at)
- DM-Log schreibt nach dem Send (fire-and-forget), blockiert nicht mehr die DM-Zustellung
- `_paginate_lines` respektiert Discord-Limit von 10 Embeds pro Nachricht
- Regex-Patterns in `library.py` `_auto_tag` vorkompiliert
- `greeted`-Lookup als Set (O(1) statt O(n))
- Log-Level fuer User-Studie-Lookups von info auf debug reduziert
- `_puzzle_msg_ids` Thread-Safety-Constraint dokumentiert

## [2.13.1] - 2026-04-27
### Changed
- Wochenpost-Erinnerungs-DM: Spruch steht jetzt oben, darunter "Mache deine Übungen!" statt "Wochenpost-Erinnerung"

## [2.13.0] - 2026-04-27
### Added
- Lokale SVG-Schachfiguren in `assets/pieces/` — kein Netzwerk-Download mehr noetig (Fallback auf lichess.org bleibt)
- Gemeinsame `ClickTracker`-Klasse in `core/button_tracker.py` fuer Puzzle- und Wochenpost-Buttons
- Gemeinsame Datumsfunktionen in `core/datetime_utils.py` (`parse_datum`, `parse_utc`)
- PDF-Groessenlimit (25 MB) beim Wochenpost-Download
- User-Feedback bei unbehandelten Command-Fehlern (ephemeral)
- Tests fuer `build_puzzle_embed`, `dm_log`-Internals, `_SuppressEmptyFen`

### Changed
- Berechtigungspruefung einheitlich ueber `is_privileged()` (Admin oder Moderator)
- `_display_name` in `bot.py` als sync-Helper, Duplikate entfernt
- Embed-Mentions in `/schachrallye` als `content` statt im Embed (Discord pingt jetzt korrekt)
- Button-Eviction: aelteste Nachricht wird zuerst entfernt (FIFO)
- `_find_chapter_prefix` und `_list_chapters` laufen jetzt in `asyncio.to_thread`
- TOCTOU-Race-Condition im Elo-Cache von `event_log.py` behoben

### Removed
- `_is_admin`-Aliases in `wochenpost.py` und `schachrallye.py` (ersetzt durch `is_privileged`)

## [2.12.1] - 2026-04-27
### Changed
- `/wochenpost_sub zeit:` akzeptiert jetzt auch Minuten: `17`, `17:30`, `1730`, `17 30`
- Bestehende Abos ohne Minuten-Feld bleiben abwaertskompatibel (default: 0)

## [2.12.0] - 2026-04-27
### Added
- Wochenpost-Erinnerungs-DMs enthalten jetzt einen zufälligen Spruch (500 Stück in `assets/sprueche.json` — Großmeister-Zitate, lustige und motivierende Sprüche)

## [2.11.0] - 2026-04-27
### Added
- `/log [zeilen]` — Letzte N Zeilen aus `bot.log` direkt in Discord anzeigen (Admin-only, ephemeral); bei >1900 Zeichen als Datei-Attachment

## [2.10.1] - 2026-04-27
### Changed
- `/wochenpost_sub` zeigt "MEZ/MESZ" statt "Wiener Zeit" an

## [2.10.0] - 2026-04-27
### Changed
- `/wochenpost_add` akzeptiert jetzt beliebige Daten, nicht nur Freitage
- Wochenpost-Loop postet taeglich statt nur freitags
- `_next_free_friday` → `_next_free_day`: ohne Datum wird der naechste freie Tag gewaehlt

## [2.9.2] - 2026-04-27
### Fixed
- `/test` im Docker-Container: `trim_snapshots.json` war durch `.dockerignore` ausgeschlossen

## [2.9.1] - 2026-04-26
### Changed
- `/wochenpost_sub` `zeit`-Parameter nutzt jetzt Wiener Zeit (Europe/Vienna) statt UTC

## [2.9.0] - 2026-04-26
### Added
- `/wochenpost_sub [zeit] [user]` — Taeglich DM-Erinnerung an den aktuellen Wochenpost (Uhrzeit UTC 0-23, Standard: 17); Admins/Mods koennen andere User subscriben
- `/wochenpost_unsub [user]` — Wochenpost-Erinnerungen abbestellen; Admins/Mods koennen andere User unsubscriben
- Automatischer Reminder-Loop (alle 30 Min): sendet DMs an Abonnenten bis sie den Post als erledigt markieren
- Resolution-Tracking: geschafft/nicht geschafft-Klicks auf Wochenpost-Buttons stoppen die Erinnerungen
- `msg_id` und `thread_id` werden beim Posten eines Wochenposts gespeichert (fuer Button-Zuordnung und Thread-Links in DMs)

## [2.8.0] - 2026-04-26
### Added
- `/wochenpost_add` neuer `json`-Parameter fuer Batch-Anlage mehrerer Wochenposts auf einmal
- JSON-Array mit `datum` (Pflicht), `text` und `url` (optional) pro Eintrag
- Validierung aller Eintraege vor Speicherung (Datum-Format, Freitag, URL); bei Fehlern wird keiner angelegt
- Limit: max 52 Eintraege pro Batch (1 Jahr Freitage)

## [2.7.1] - 2026-04-26
### Changed
- `tests/test_commands.py` (3.318 Zeilen) aufgeteilt in 8 Dateien: `test_helpers.py` (Shared Infrastructure), 6 Domain-Dateien (`test_cmd_puzzle.py`, `test_cmd_community.py`, `test_cmd_events.py`, `test_cmd_library.py`, `test_cmd_admin.py`, `test_cmd_info.py`) und minimaler Runner
- `python tests/test_commands.py` funktioniert weiterhin identisch (395 checks, gleiche Reihenfolge)

## [2.7.0] - 2026-04-26
### Added
- Docker HEALTHCHECK: Bot schreibt alle 60s `config/health.json` (Version, Latency, Guilds, Timestamp)
- `healthcheck.py` Script prueft ob Timestamp < 120s alt ist (Exit 0/1)
- Dockerfile HEALTHCHECK Directive fuer automatische Container-Ueberwachung

## [2.6.0] - 2026-04-26
### Added
- Rolle "Moderator" hat jetzt dieselben Rechte wie Admin bei allen Bot-Commands
- Zentrale Berechtigungspruefung in `core/permissions.py` (`is_privileged`)

### Changed
- Fehlermeldung bei fehlenden Rechten zeigt "Admins/Moderatoren" statt nur "Admins"

## [2.5.3] - 2026-04-26
### Fixed
- `json_store`: `PermissionError`/`OSError` wird jetzt in `atomic_read` und `atomic_update` abgefangen (verhindert Crash bei gesperrten Dateien)
- `json_store`: Temp-Dateien erhalten `chmod 644` vor `os.replace` (behebt restriktive Permissions durch `mkstemp` im Docker-Container)

## [2.5.2] - 2026-04-26
### Fixed
- `/dm-log`, `/stats`, `/greeted`: User-Namen nur noch aus Cache statt per API-Call (behebt Dauerschleife durch Discord-Rate-Limiting bei vielen Usern)

## [2.5.1] - 2026-04-26
### Fixed
- Wochenpost-Buttons werden jetzt direkt mit der Nachricht gesendet statt per nachtraeglichem Edit (behebt fehlende Buttons)

## [2.5.0] - 2026-04-26
### Added
- Wochenpost-Buttons: 4 Reaktions-Buttons unter jedem Wochenpost (geschafft/nicht geschafft + gut/schlecht)
- Mutex-Paare wie beim Puzzle: nur eins pro Paar, Toggle bei erneutem Klick
- JSONL-Logging aller Button-Klicks in `config/wochenpost_log.jsonl` fuer spaetere Auswertung pro User
- Persistente Views: Buttons funktionieren auch nach Bot-Neustart

## [2.4.5] - 2026-04-26
### Added
- Wochenpost Startup-Catchup: verpasste Posts der letzten 7 Tage werden beim Bot-Start automatisch nachgeholt
- Aeltere verpasste Posts (>7 Tage) werden ignoriert

## [2.4.4] - 2026-04-26
### Added
- Warnung bei allen 3 Wochenpost-Commands wenn `WOCHENPOST_CHANNEL_ID` nicht gesetzt ist

## [2.4.3] - 2026-04-26
### Added
- `/wochenpost_add` mit vergangenem Datum postet sofort in den Channel (Thread + Embed)
- Zukunfts-Daten werden wie bisher fuer den Freitags-Loop vorgemerkt

## [2.4.2] - 2026-04-26
### Changed
- `/wochenpost_add` braucht keinen Titel mehr — Datum wird automatisch als Titel verwendet (dd.mm.yyyy)

## [2.4.1] - 2026-04-26
### Changed
- `/wochenpost_add` Datum ist jetzt optional — ohne Angabe wird automatisch der naechste freie Freitag gewaehlt
- Mehrere Posts hintereinander ohne Datum belegen aufeinander folgende Freitage (1.5, 8.5, 15.5 usw.)

## [2.4.0] - 2026-04-26
### Added
- Wochenpost-Feature: woechentliche Link/PDF-Posts als Thread (Freitag 18:00 UTC)
- `/wochenpost` — Alle geplanten und vergangenen Wochenposts anzeigen (Admin)
- `/wochenpost_add` — Neuen Wochenpost anlegen mit Datum, Titel, Text, URL, PDF (Admin)
- `/wochenpost_del` — Wochenpost loeschen (Admin)
- Scheduled Loop: postet automatisch freitags 18:00 UTC in konfigurierten Channel als Thread
- PDF-Attachments werden beim Add gespeichert und beim Posten als Datei angehaengt
- ENV-Variable `WOCHENPOST_CHANNEL_ID` fuer den Ziel-Channel
- Tests: Wochenpost add/del/list, Loop-Logik, Admin-Enforcement, Validierung

## [2.3.0] - 2026-04-26
### Fixed
- `pick_random_lines` resettet jetzt nur den eigenen Pool statt alle Buecher (#20)
- `/kurs` Exception-Handler loggt jetzt den Fehler (`log.exception`)
- `/puzzle anzahl:100` gibt klare Fehlermeldung statt stiller Fehlschlaege (Limit 1-20)
- `/endless` defer vor Session-Start (kein verwaister State bei Netzwerkfehler)
- `_is_admin` Docstring korrigiert (False in DMs, nicht True)

### Added
- Duplikat-URL-Erkennung in `/resourcen` und `/youtube`
- Turnier-Auto-Prune: Events aelter als 90 Tage werden automatisch entfernt
- `/wanted` Liste zeigt dynamisch aufgeloeste Usernamen statt statischer Snapshots
- Tests: puzzle/buttons.py Click-Logik (Mutex, Toggle, Eviction, Counter)
- Tests: `_format_blind_moves` (Weiss/Schwarz-Start, Zugnummern)
- Tests: Collection Max-Entries-Limit und Input-Truncation
- Tests: Duplikat-URL-Ablehnung
- Tests: Turnier-Prune-Logik
- Tests: Posted-Reset-per-Pool-Logik
- Tests: `/puzzle anzahl` Validierung

### Removed
- Dead Import `CONFIG_DIR` in `puzzle/selection.py`
- Dead Imports `chess`/`chess.pgn` in `puzzle/commands.py`

## [2.2.0] - 2026-04-26
### Security
- Pickle-Cache (`puzzle_lines.pkl`) komplett entfernt — keine unsichere Deserialization mehr
- Runtime Admin-Checks auf allen Admin-Commands (schuetzt gegen Server-Integrations-Override)
- `/blind user:` erfordert jetzt Admin-Rechte (verhindert DM-Spam an andere User)
- Exception-Details werden nicht mehr an User geleakt (nur noch generische Fehlermeldung)
- User-Input in `/wanted`, `/resourcen`, `/youtube` auf 500 Zeichen begrenzt
- Dockerfile: Bot laeuft als non-root User (`botuser`)
- Cooldowns (10s) auf `/puzzle`, `/blind`, `/endless`
- SFTPGo-Passwort in Spoiler-Tags versteckt
- Books-Pfad wird nicht mehr in Fehlermeldungen an User angezeigt
- Reaction-Log wird automatisch taeglich rotiert
- Cooldown-Error-Handler zeigt freundliche Wartezeit-Meldung

## [2.1.0] - 2026-04-26
### Fixed
- Reminder-Loop crashte bei korruptem `hours: 0` in JSON (ZeroDivisionError fuer alle User)
- DM-Log: redundanter asyncio.Lock entfernt, der alle DM-Sends serialisierte
- Event-Log `rotate_log`: Read+Write jetzt komplett im Lock (keine verlorenen Eintraege mehr)
- Turnier-Import Dedup jetzt nach (Datum, Name) statt nur Datum (zwei Turniere am selben Tag moeglich)
- `_parse_utc` robust gegen Z-Suffix und naive Timestamps in Reminder-Daten
- Doppelter `_parse_stored`-Aufruf in Schachrallye/Turnier-Listen eliminiert

### Changed
- `library.py` nutzt jetzt `atomic_write` statt direktem File-Write (crash-sicher)
- `event_log.read_all` nutzt `deque(maxlen=...)` statt komplettes File in Memory
- PGN-Parser bricht nach 50 aufeinanderfolgenden Parse-Fehlern pro Datei ab (kein Endlos-Loop)
- Piece-Download nutzt `requests.Session` fuer TCP-Connection-Reuse

## [2.0.6] - 2026-04-26
### Fixed
- `_display_name()` findet Server-Nicks auch aus DM-Kontext (iteriert ueber alle Bot-Guilds statt nur interaction.guild)

## [2.0.5] - 2026-04-26
### Changed
- `/dm-log` ohne Parameter zeigt kompakte Uebersicht (eine Zeile pro User) statt alle DM-Inhalte
- PGN-Dateien aus Git-History entfernt und in `.gitignore` aufgenommen

## [2.0.4] - 2026-04-26
### Changed
- Admin-Commands `/greeted`, `/dm-log`, `/stats` zeigen Server-Nickname statt globalem Display-Name
- Neuer Helper `_display_name()` nutzt `guild.get_member`/`guild.fetch_member` fuer Server-Nicks

## [2.0.3] - 2026-04-26
### Fixed
- Dockerfile: libcairo2-dev statt libcairo2 (Dev-Header fuer pycairo Build)

## [2.0.2] - 2026-04-26
### Fixed
- Dockerfile: build-essential und pkg-config fuer svglib/reportlab Kompilierung

## [2.0.1] - 2026-04-26
### Added
- `/turnier_sub`, `/turnier_unsub` Commands mit Tag-basiertem Ping bei neuen Turnieren
- `/turnier_sub` ohne Parameter zeigt eigene Abos
- Automatischer Turnier-Import taeglich um 18:00 UTC
- Tags: jugend, senioren, klassisch (auto-erkannt beim Import)
- Willkommensnachricht um neue Features erweitert
- 234 Command-Tests

### Changed
- `RALLYE_CHANNEL_ID` → `TOURNAMENT_CHANNEL_ID` (Fallback auf alten Namen)
- `/schachrallye_sub` erwaehnt jetzt Ping + 7-Tage-Reminder
- Channel-Posts fuer alle neuen Turniere (nicht nur Nicht-Rallye)

### Fixed
- HTML-Parser: fehlende Leerzeichen bei `<br>`-Tags
- Turniernamen-Bereinigung (Start-Uhrzeiten, Chess-Results-Suffix)
- URL-Validierung fuer Embed-Links (Discord 400 Bad Request)

## [2.0.0] - 2026-04-26
### Added
- Dockerfile, docker-compose.yml und .dockerignore fuer Container-Deployment
- README um Docker-Sektion, alle aktuellen Commands und Konfigurationsvariablen erweitert

## [1.45.8] - 2026-04-26
### Changed
- `RALLYE_CHANNEL_ID` in `.env` umbenannt zu `TOURNAMENT_CHANNEL_ID` (Fallback auf alten Namen fuer bestehende Configs)

## [1.45.7] - 2026-04-26
### Changed
- Willkommensnachricht um `/turnier`, `/turnier_sub`, `/schachrallye` und `/wanted` erweitert

## [1.45.6] - 2026-04-26
### Added
- Automatischer Turnier-Import taeglich um 18:00 UTC (neue Turniere werden im Channel gepostet mit Subscriber-Mentions)

## [1.45.5] - 2026-04-26
### Added
- `/turnier_sub` ohne Parameter zeigt die eigenen abonnierten Tags an

## [1.45.4] - 2026-04-26
### Added
- Neuer Tag beim Turnier-Import: `klassisch` (matcht "Open" im Turniernamen)

## [1.45.3] - 2026-04-26
### Added
- Neue Tags beim Turnier-Import: `jugend` (Jugend*, U08-U18) und `senioren` (Senior*)

## [1.45.2] - 2026-04-26
### Fixed
- Turnier-Channel-Post: ungueltige URLs (z.B. `http://Rallye Jenbach: ...`) werden nicht mehr als Embed-URL gesetzt (Discord 400 Bad Request)
- `/turnier` Listenansicht: ungueltige Links werden nicht mehr als Markdown-Link gerendert
- HTML-Parser: `<br>`-Tags erzeugen jetzt ein Leerzeichen (verhindert Verkettungen wie "ZirlZirl")
- Name-Cleanup beim Import: "Start: HH Uhr", "HH:MM Uhr Turnierbeginn" und "auf Chess-Results" werden automatisch entfernt

## [1.45.1] - 2026-04-26
### Fixed
- Neue Rallye-Turniere werden jetzt auch im Channel gepostet (vorher nur Nicht-Rallye-Events)

## [1.45.0] - 2026-04-26
### Added
- `/turnier_sub <tag>` — Fuer Turnier-Tags subscriben (z.B. schnellschach, blitz, 960, schachrallye); bei neuen Turnieren mit passendem Tag wird man im Channel gepingt
- `/turnier_unsub <tag>` — Turnier-Tag-Abo abbestellen
- Channel-Posts bei neuen Turnieren enthalten jetzt Mentions fuer alle passenden Tag-Subscriber

### Changed
- `/schachrallye_sub` Bestaetigungs-Nachricht und DM erwaehnen jetzt beide Features (Ping bei neuen Turnieren + 7-Tage-Erinnerung)

## [1.44.3] - 2026-04-26
### Changed
- `/schachrallye_parse` umbenannt zu `/turnier_parse` (passt besser, da beide Kategorien importiert werden)

## [1.44.2] - 2026-04-26
### Changed
- Neue Turniere werden einzeln im Channel gepostet (je ein Embed pro Turnier statt eine Sammel-Nachricht)
- Turnier-Embed: Name als klickbarer Titel (Link), Datum + Ort + Tags in der Beschreibung

## [1.44.1] - 2026-04-26
### Added
- Neue Tags beim Turnier-Import: `schnellschach`, `blitz`, `960` (automatisch aus Turniernamen erkannt)

## [1.44.0] - 2026-04-26
### Changed
- Rallye- und Turnier-Daten in einer einzigen `turnier.json` zusammengefuehrt (statt getrennte `schachrallye.json` + `turniere.json`)
- Events haben jetzt ein `tags`-Feld — erster Tag: `schachrallye` (weitere koennen folgen)
- Subscribers sind jetzt tag-basiert: `subscribers.schachrallye` statt flache Liste
- `/turnier` Display komplett ueberarbeitet: einzeilig, kompakt, gut scannbar (`Datum` **Name** · Ort)
- Lange Ort-Beschreibungen werden automatisch gekuerzt
- HTML-Parser: Space vor `<a>`-Text verhindert "NameAusschreibung"-Verkettung
- "Ausschreibung"/"Anmeldung"-Artefakte werden aus Turniernamen entfernt

### Fixed
- `/schachrallye_parse` Followup nutzt jetzt Embed statt Content (Discord 2000-Zeichen-Limit, 400 Bad Request)
- Embed-Beschreibung bei Channel-Post und Followup auf 4096 Zeichen begrenzt

### Added
- Test: DM-Fehler bei Subscribe wird korrekt als Warning geloggt (kein Crash)
- Test: Tags-System und einheitliche JSON-Struktur geprueft
- CLAUDE.md: Bug-First-Test-Regel (bei gemeldeten Bugs erst Test, dann Fix)

## [1.43.1] - 2026-04-26
### Added
- Links aus tirol.chess.at werden beim Import erfasst und in `/turnier` als klickbare Markdown-Links angezeigt
- Neue Turniere werden beim Parse automatisch im Rallye-Channel gepostet

### Changed
- OeM U08/U10 und U12/U14 werden beim Import automatisch gefiltert (neben Training)

## [1.43.0] - 2026-04-26
### Added
- `/turnier` — Alle zukuenftigen Turniere anzeigen (aus tirol.chess.at/termine/)
- `/schachrallye_parse` importiert jetzt auch Turniere in `config/turniere.json`
- Datumsbereich-Parsing fuer mehrtaegige Turniere (z.B. `20.-24.05.2026`)
- Eintraege mit "training" im Titel werden beim Import automatisch gefiltert

## [1.42.2] - 2026-04-26
### Added
- DM-Benachrichtigung bei Schachrallye-Subscribe: User erhaelt Info ueber Termine, Unsub-Moeglichkeit und 7-Tage-Erinnerung

## [1.42.1] - 2026-04-26
### Added
- `/schachrallye_parse` — Rallye-Termine automatisch von tirol.chess.at/termine/ importieren (Admin)
  - HTML-Parser filtert Eintraege mit "Rallye" im Titel
  - Duplikat-Erkennung ueber Datum, kein doppeltes Importieren

## [1.42.0] - 2026-04-26
### Added
- `/schachrallye` — Alle zukuenftigen Schachrallye-Termine anzeigen
- `/schachrallye_add` — Neuen Termin anlegen (Admin, Datum als TT.MM.JJJJ)
- `/schachrallye_del` — Termin loeschen (Admin)
- `/schachrallye_sub` — Fuer Rallye-Erinnerungen subscriben (mit optionalem User-Param fuer Admins)
- `/schachrallye_unsub` — Rallye-Erinnerungen abbestellen
- Automatische Erinnerung 7 Tage vor jedem Termin im konfigurierten Channel (RALLYE_CHANNEL_ID)

## [1.41.6] - 2026-04-26
### Added
- `/dm-log` Admin-Command: DM-Log ephemeral im Discord anzeigen (alle User oder gefiltert nach User)

## [1.41.5] - 2026-04-26
### Added
- `tests/test_stats.py`: 12 Unit-Tests fuer `core/stats.py` — inc, get, get_all, negatives Delta, Multi-User

## [1.41.4] - 2026-04-26
### Added
- `tests/test_event_log.py`: 18 Unit-Tests fuer `core/event_log.py` — log_reaction, read_all, Limit, Rotation, Elo-Cache mit TTL

## [1.41.3] - 2026-04-26
### Added
- `tests/test_buttons.py`: 22 Unit-Tests fuer `puzzle/buttons.py` — _apply_click, _count, Mutex-Paare, Multi-User, LRU-Eviction, PuzzleView

## [1.41.2] - 2026-04-26
### Added
- `tests/test_selection.py`: 27 Unit-Tests fuer `puzzle/selection.py` — PGN-Listing, Linien-Cache, Chapter-Helpers, Random/Blind-Books, find_line_by_id, pick_sequential

## [1.41.1] - 2026-04-26
### Added
- `tests/test_state.py`: 36 Unit-Tests fuer `puzzle/state.py` — Msg-Registry, Ignore, Chapter-Ignore, Endless, Persistence

## [1.41.0] - 2026-04-26
### Added
- `tests/test_json_store.py`: 22 Unit-Tests fuer `core/json_store.py` — lock_for, atomic_read/write/update, Thread-Safety

## [1.40.6] - 2026-04-26
### Fixed
- /greeted + /stats: Embed-Paginierung bei >4096 Zeichen statt stiller Truncation (8.1/8.2)
- /kurs: Buch-Liste auf 25 Felder begrenzt mit Footer-Hinweis (8.3)

## [1.40.5] - 2026-04-26
### Changed
- `bot.py`: `json_store`-Imports auf Top-Level verschoben — 3x In-Function-Import entfernt (5.1)
- `lichess.py`: `_auth_headers()` Helper extrahiert — Auth-Header-Konstruktion an einer Stelle (5.2)
- `test.py`: `self.values` Bounds-Check vor Zugriff auf `[0]` (5.3)
- `library.py`: Jahr-Tie-Breaking deterministisch — hoechstes Jahr gewinnt bei Gleichstand (5.4)

## [1.40.4] - 2026-04-26
### Fixed
- Elo-Cache Zugriff unter `_log_lock` — Race-Condition bei parallelen Reactions behoben (3.1)
- Pickle-Cache in `selection.py` unter File-Lock via `_lock_for` (3.2)
- `find_line_by_id` Laengenlimit (200 Zeichen) gegen DoS-artige Suchen (4.2)
- URL-Validierung in `_collection.py` mit `urlparse` statt nur Prefix-Check (4.3)

## [1.40.3] - 2026-04-26
### Fixed
- TOCTOU in Greeting: nur `atomic_update` mit `nonlocal`-Flag — doppelte Begruessung unmoeglich (1.3)
- `log.exception('puzzle_task')` ohne redundantes `%s` (1.6)
- `asyncio.gather` mit `return_exceptions=True` in /greeted und /stats (2.4)
- `_get_piece()` mit Retry bei Netzwerk-Fehler (2.5)
- `svg2rlg` None-Check — kaputter SVG gibt klare Fehlermeldung (2.6)
- `_load_library()` loggt Warning bei korrupter JSON statt stiller Rueckgabe (2.7)
- Sidecar-Author: `str()` Typeguard gegen int/None in `join()` (2.8)
- `fromisoformat` in /elo mit try-except gegen korrupte Timestamps (2.9)

## [1.40.2] - 2026-04-26
### Fixed
- `CHANNEL_ID`, `PUZZLE_HOUR`, `PUZZLE_MINUTE`: try-except um int-Konvertierung — klare Fehlermeldung statt ValueError-Crash (2.1/2.2)
- `tree.sync()` mit Retry+Backoff (4 Versuche, 0/5/15/30s) — Bot startet auch bei Netzwerk-Problemen mit Commands (2.3)

## [1.40.1] - 2026-04-26
### Fixed
- `find_line_by_id`: Suffix-Match nur an `:`-Grenze — `"3"` matcht nicht mehr `"book:13"` (1.1)
- `upload_many_to_lichess`: `enumerate()` statt `list.index()` — korrekte Kapitel-Zuordnung bei Duplikaten (1.2)

## [1.40.0] - 2026-04-26
### Changed
- CLAUDE.md: Architektur-Tabelle aktualisiert (puzzle/ Module, wanted.py, _collection.py)
- CLAUDE.md: `POST_HOUR`/`POST_MINUTE` → `PUZZLE_HOUR`/`PUZZLE_MINUTE` (matcht .env.example)
- `log_setup.py`: Idempotent-Guard gegen doppeltes Handler-Wrapping
- Unused `import io` aus `processing.py` entfernt

## [1.39.0] - 2026-04-26
### Added
- Tests fuer `_parse_index_entry` (6 Checks), `_auto_tag` (7 Checks),
  `build_library_catalog` (6 Checks) in `test_commands.py`
- Admin-Enforcement-Tests: `/puzzle user:@X` non-admin, `/blind` Validierung
  (anzahl/buch), `/reminder buch:-1`
### Changed
- `_patch_file_constant` schlaegt jetzt laut fehl statt Fehler zu verschlucken

## [1.38.0] - 2026-04-26
### Changed
- **Performance**: Regex in `processing.py` auf Modul-Ebene vorkompiliert (6.6)
- **Performance**: Font-Cache in `rendering.py` — kein Dateisystem-Scan pro Render (6.7)
- **Performance**: `_is_chapter_ignored` O(1) Set-Lookup statt O(n) Iteration (6.9)
- **Performance**: Elo-Wert in `event_log.py` 60s gecached (6.4)
- **Performance**: `read_all()` begrenzt auf 50.000 Eintraege + `rotate_log()` (6.2/6.3)

## [1.37.0] - 2026-04-26
### Fixed
- `_find_game()` (test.py): Endlosschleife bei Parse-Fehlern verhindert (max 50 Fehler)
- `_load_snapshots()` (test.py): Klare Fehlermeldungen bei fehlender/korrupter Datei
- `/blind`: Validierung fuer `moves` (1–50), `anzahl` (1–20) und `buch` (nicht negativ)
- `/reminder`: `buch`-Parameter darf nicht negativ sein
- `_collection.py`: Discord-25-Felder-Limit bei >25 Eintraegen (Multi-Embed)
- `dm_log.install()`: Idempotent-Guard verhindert rekursive Monkey-Patch-Kette
- `post_blind_puzzle`: Thread-Channel-Check (kein `create_thread` auf bestehenden Thread)

## [1.36.0] - 2026-04-26
### Changed
- **Duplikation**: `resourcen.py` und `youtube.py` nutzen jetzt generisches
  `commands/_collection.py` — ~95% Code-Duplikation eliminiert
- **Duplikation**: `PUZZLE_HOUR`/`PUZZLE_MINUTE`/`CHANNEL_ID` aus `puzzle/commands.py`
  entfernt (nur noch in `bot.py` definiert, waren im Puzzle-Paket unbenutzt)
- **Duplikation**: `LICHESS_API_TIMEOUT` in `rendering.py` durch eigene
  `_PIECE_DOWNLOAD_TIMEOUT`-Konstante ersetzt (klarer Kontext)
- Unused `import os` aus `puzzle/commands.py` entfernt

## [1.35.0] - 2026-04-25
### Fixed
- `on_member_join` traegt User jetzt in greeted-Liste ein (kein Doppel-Willkommen mehr)
- Reminder-next wird nur noch bei erfolgreichem Send vorgerueckt (User verpasst
  Reminder nicht mehr still bei Fehler); Fehler-Loglevel auf WARNING erhoeht
- `/puzzle id:X` trackt jetzt Stats und speichert User-Study-ID zurueck
- Lichess-Fallback auf `/api/import` wird jetzt explizit geloggt
- `lichess.py`: `fromtimestamp()` nutzt jetzt UTC statt Lokalzeit
- `puzzle_task`: `log.exception` statt `log.error` (Traceback wird jetzt erhalten)

## [1.34.0] - 2026-04-25
### Fixed
- **Blocking I/O**: `on_message` DM-Handling nutzt jetzt `asyncio.to_thread`
  fuer JSON-Dateizugriffe (blockiert nicht mehr den Event-Loop bei jeder DM)
- **Blocking I/O**: `/kurs` — `load_all_lines()`, `load_puzzle_state()` und
  `read_all()` laufen jetzt in Threads
- **Blocking I/O**: `/train` und `/next` — schwere File-I/O-Aufrufe
  (`load_all_lines`, `pick_sequential_lines`) in Threads ausgelagert
- **Blocking I/O**: `/greeted` und `/stats` — JSON-Reads in Threads

## [1.33.0] - 2026-04-25
### Fixed
- **Race Conditions**: `_set_user_study_id`, `_set_user_training`, `_clear_user_training`
  nutzen jetzt `atomic_update` statt separatem `_load`/`_save` (kein Datenverlust mehr)
- **Race Conditions**: `/wanted` (vote, add, delete), `/resourcen`, `/youtube`, `/reminder`
  nutzen jetzt `atomic_update` statt `atomic_read`+`atomic_write`
- **Race Conditions**: Reminder-Loop aktualisiert `next`-Felder atomar (parallele
  `/reminder`-Aenderungen gehen nicht mehr verloren)
- **Datenintegritaet**: `json_store._lock_for()` normalisiert Pfade mit `os.path.abspath()`
  (verschiedene Pfadformen fuer dieselbe Datei teilen jetzt denselben Lock)
- **Datenintegritaet**: `event_log.log_reaction()` nutzt jetzt einen Lock fuer
  thread-sichere JSONL-Appends

## [1.32.0] - 2026-04-25
### Fixed
- **Sicherheit**: Path-Traversal-Schutz in `_local_path()` (library.py) —
  manipulierte index.txt kann keine Dateien ausserhalb des Library-Ordners mehr lesen
- **Sicherheit**: `/puzzle user:@X` erfordert jetzt Admin-Rechte wenn der Zieluser
  nicht der Aufrufer selbst ist
- **Sicherheit**: URL-Validierung in `/resourcen` und `/youtube` (nur http/https)
- **Sicherheit**: Eintrags-Limit (100) fuer `/resourcen`, `/youtube` und `/wanted`
- **Sicherheit**: `/daily` Fehler-Nachricht zeigt keine internen Details mehr

## [1.31.0] - 2026-04-25
### Added
- Neues `/wanted`-Feature: Feature-Wünsche einreichen, abstimmen und verwalten
  (`/wanted`, `/wanted_list`, `/wanted_vote`, `/wanted_delete`)
- CLAUDE.md: Test-Regeln-Sektion und Command-Test-Referenzen ergänzt

## [1.30.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 9: Alle Caller auf direkte Sub-Modul-Imports umgestellt,
  `puzzle/legacy.py` entfernt. `puzzle/__init__.py` re-exportiert jetzt direkt aus
  den 8 Sub-Modulen (state, processing, rendering, selection, lichess, embed, posting,
  commands). Phase 6 abgeschlossen.

## [1.29.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 8: Slash-Commands in `puzzle/commands.py` extrahiert
  (`_cmd_puzzle`, `_cmd_buecher`, `_cmd_train`, `_cmd_next`, `_cmd_endless`,
  `_cmd_ignore_kapitel`, `setup`). `legacy.py` ist jetzt ein reiner Re-Export-Shim (~70 Zeilen).

## [1.28.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 7: Discord-Posting in `puzzle/posting.py` extrahiert
  (`post_puzzle`, `post_blind_puzzle`, `post_next_endless`, `_resilient_send`,
  `_send_optional`, `_upload_puzzles_async`, `_send_puzzle_followups`). `legacy.py` re-exportiert.

## [1.27.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 6: Lichess-API in `puzzle/lichess.py` extrahiert
  (`upload_to_lichess`, `upload_many_to_lichess`, `_lichess_request`, Rate-Limiting,
  `_extract_study_id`, `_export_pgn_for_lichess`). `legacy.py` re-exportiert.

## [1.26.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 5: Puzzle-Auswahl/Caching in `puzzle/selection.py` extrahiert
  (`load_all_lines`, `clear_lines_cache`, `pick_random_lines`, `find_line_by_id`,
  `_find_chapter_prefix`, `_list_chapters`, `_list_pgn_files`, etc.). `legacy.py` re-exportiert.

## [1.25.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 4: Zustand/Persistenz in `puzzle/state.py` extrahiert
  (Puzzle-Msg-Registry, Ignore-System, Endless-Sessions, Puzzle-/Study-/Training-State,
  Books-Config-Cache). `legacy.py` re-exportiert.

## [1.24.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 3: `build_puzzle_embed` in `puzzle/embed.py` extrahiert.
  `legacy.py` re-exportiert.

## [1.23.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 2: PGN-Verarbeitung in `puzzle/processing.py` extrahiert
  (10 Funktionen: `_trim_to_training_position`, `_strip_pgn_annotations`, `_flatten_null_move_variations`,
  `_split_for_blind`, `_format_blind_moves`, `_prelude_pgn`, `_has_training_comment`,
  `_solution_pgn`, `_clean_book_name`, `_clean_pgn_for_lichess`). `legacy.py` re-exportiert.

## [1.22.0] - 2026-04-25
### Changed
- Refactor Phase 6, Schritt 1: Board-Rendering in `puzzle/rendering.py` extrahiert
  (`_svg_to_pil`, `_get_piece`, `_label_font`, `_render_board`). `legacy.py` re-exportiert.

## [1.21.0] - 2026-04-25
### Added
- Command-Tests fuer `/test`, `/bibliothek`, `/tag`, `/autor`, `/reindex`
  (21 neue Checks, gesamt 131). Alle 27 Slash-Commands haben jetzt
  mindestens einen Smoke-Test.

## [1.20.0] - 2026-04-25
### Added
- Puzzle-Command Smoke-Tests: `/puzzle`, `/kurs`, `/train`, `/next`, `/endless`,
  `/blind`, `/daily`, `/ignore_kapitel` (36 neue Checks, gesamt 110).

## [1.19.0] - 2026-04-25
### Added
- Command-Tests fuer `/reminder` (Status, aktivieren, stoppen, Validierung),
  `/announce` (Erfolg, Forbidden), `/greeted` (leer, mit Eintraegen),
  `/stats` (leer, mit Daten). 20 neue Checks, gesamt 74.

## [1.18.0] - 2026-04-25
### Added
- Command-Tests fuer `/wanted`, `/wanted_list`, `/wanted_vote`, `/wanted_delete`
  und `/release-notes` (22 neue Checks, gesamt 54).

## [1.17.0] - 2026-04-25
### Added
- `tests/test_commands.py`: Slash-Command-Testframework mit Mock-Infrastruktur
  (FakeInteraction, FakeBot, temp-CONFIG_DIR). Erste 32 Tests fuer `/help`,
  `/version`, `/elo`, `/resourcen`, `/youtube`.

## [1.16.0] - 2026-04-25
### Added
- `/wanted` Feature-Wunschliste: Vorschläge einreichen, für bestehende
  abstimmen (+1 Toggle), Liste nach Stimmen sortiert anzeigen.
- `/wanted_list` zeigt alle Wünsche als Embed (nach Votes sortiert).
- `/wanted_vote <id>` stimmt für einen Wunsch ab (Toggle).
- `/wanted_delete <id>` (Admin) löscht einen Wunsch.

## [1.15.0] - 2026-04-25
### Added
- `/greeted` (Admin): zeigt alle User, die die Begrüßungs-DM erhalten haben,
  mit aufgelösten Usernamen und IDs.

## [1.14.2] - 2026-04-25
### Changed
- `/stats`: User-Fetches jetzt parallel via `asyncio.gather` statt sequentiell
  (N+1 Problem behoben). Embed-Beschreibung wird bei >4096 Zeichen abgeschnitten.
- `/stats` nutzt jetzt `defer()` + `followup` für robuste Antwortzeiten.
- `command_prefix='!'` durch `when_mentioned` ersetzt (Prefix-Commands waren nie
  im Einsatz, `!` konnte falsch-positive Matches auslösen).

### Fixed
- Endless-Session wird jetzt bei DM-Fehler automatisch beendet statt
  endlos hängen zu bleiben.
- `/announce`: Exception-Details werden nicht mehr an User geleakt
  (generische Fehlermeldung + `log.exception()`).

## [1.14.1] - 2026-04-25
### Changed
- `puzzle/legacy.py`: 3 neue Helper-Funktionen extrahiert:
  - `_clean_book_name()` — ersetzt 9× dupliziertes `.removesuffix()`
  - `_list_pgn_files()` — ersetzt 6× dupliziertes `sorted(listdir(…))`
  - `_export_pgn_for_lichess()` — ersetzt 4× dupliziertes
    `StringExporter + _clean_pgn_for_lichess`

## [1.14.0] - 2026-04-25
### Changed
- `EMBED_COLOR` als zentrale Konstante in `core/version.py` — ersetzt 5×
  hardcoded `0x4e9e4e` in `bot.py`, `library.py`, `commands/test.py`.
- Lichess-/Discord-Limits als benannte Konstanten in `puzzle/legacy.py`:
  `_LICHESS_STUDY_NAME_MAX`, `_LICHESS_CHAPTER_NAME_MAX`,
  `_DISCORD_THREAD_NAME_MAX` — ersetzt 5× Magic Numbers.

## [1.13.3] - 2026-04-25
### Changed
- `commands/elo.py`, `commands/resourcen.py`, `commands/youtube.py`: manuelle
  `json.load/dump` durch `core.json_store` (`atomic_read`/`atomic_write`/
  `atomic_update`) ersetzt — einheitliche, thread-sichere JSON-Persistenz.
- `bot.py`: ungenutztes `import json` entfernt (DM-Greeting nutzt jetzt
  `json_store`).

## [1.13.2] - 2026-04-25
### Fixed
- `DISCORD_TOKEN`-Validierung: fehlendes Token bricht jetzt sofort mit
  klarer Fehlermeldung ab statt kryptischem Crash bei `bot.run()`.
- `PUZZLE_HOUR`/`PUZZLE_MINUTE` Range-Check (0-23 / 0-59) beim Start.
- Blind-Moves Obergrenze (max 50) gegen übermäßige Speicherallokation.
- Discord-Retry-Backoff mit Jitter gegen Thundering-Herd-Effekt.
- `_sftpgo_rel_path()` nutzt jetzt `pathlib.Path.resolve()` gegen
  Path-Traversal (Symlinks, `/../`).

## [1.13.1] - 2026-04-25
### Fixed
- Race Condition in DM-Greeting (`bot.py`): manuelles `json.load/dump` durch
  `atomic_update` aus `core/json_store` ersetzt.
- `on_ready()` feuert nur noch einmalig: Guard-Flag verhindert doppelte
  `PuzzleView`-Registrierung, `tree.sync()` und `puzzle_task.start()` bei
  Discord-Reconnects.
- `build_library_catalog()` Early-Return gibt jetzt 5-Tupel statt 4-Tupel
  zurück (passte nicht zur Signatur).
- `upload_many_to_lichess()` gibt `[]` statt `None` zurück wenn keine
  Study-ID erstellt werden konnte (Signatur: `-> list[str]`).
- Bot-Version wird jetzt im `on_ready`-Log angezeigt.

## [1.13.0] - 2026-04-25
### Added
- `core/json_store.py`: Atomare JSON-Persistenz mit per-Datei-Locks und
  `tempfile` → `os.replace`. Eliminiert Race Conditions bei gleichzeitigem
  Load-Modify-Save in `stats.py`, `dm_log.py`, `reminder.py` und allen
  JSON-Dateien in `puzzle/legacy.py`.
- Helper-Funktionen für duplizierte Patterns: `_extract_study_id()`,
  `_upload_puzzles_async()`, `_solution_pgn()`, `_send_puzzle_followups()`.
- In-Memory-Caches für `_load_ignore_list()`, `_load_chapter_ignore_list()`
  und `_load_books_config()` mit Write-Invalidierung.
- `LICHESS_API_TIMEOUT`-Modulkonstante (vorher 7× hardcoded `15`/`10`).
- Font-Fallbacks für Linux (DejaVu, Liberation) und macOS (Helvetica).

### Changed
- `_puzzle_msg_ids` und `_clicks` sind jetzt `OrderedDict` mit Cap 500 —
  älteste Einträge werden bei Überlauf automatisch entfernt (Memory Leak Fix).
- `_endless_sessions` haben jetzt `last_active`-Timestamp; Sessions >2h
  Inaktivität werden automatisch aufgeräumt (Memory Leak Fix).
- DM-Log (`core/dm_log.py`) entfernt Einträge älter als 30 Tage pro User
  bei jedem Append (Memory Leak Fix).
- `setup()` in `puzzle/legacy.py` von ~650 auf ~60 Zeilen reduziert: 6
  Command-Handler als top-level `async def` extrahiert.
- `puzzle/__init__.py`: Wildcard-Import `from .legacy import *` durch
  explizite Importliste ersetzt.
- `upload_to_lichess()`: Rekursionstiefe bei voller Studie auf max. 1
  begrenzt (verhindert Endlosrekursion).
- `CLAUDE.md`: Architektur-Sektion aktualisiert (aktuelles Modul-Layout
  statt veralteter "single file bot.py"-Beschreibung).

### Fixed
- `.gitignore`: Typo `scrennshots/` korrigiert.

## [1.12.7] - 2026-04-25
### Changed
- `/help` hat jetzt einen optionalen `bereich`-Parameter (`puzzle`,
  `bibliothek`, `community`, `info`, `admin`). Ohne Parameter wird
  eine kompakte Übersicht aller Bereiche angezeigt.

## [1.12.6] - 2026-04-25
### Changed
- README vollständig überarbeitet: aktuelle Modulstruktur, Befehle
  (inkl. Admin-only), Konfiguration, Tests.

## [1.12.5] - 2026-04-25
### Added
- `core/dm_log.py`: alle ausgehenden DMs werden pro User in
  `config/dm_log.json` mitgeschrieben (Timestamp + Textinhalt /
  Embed-Titel). Aktivierung via Monkey-Patch auf `discord.DMChannel.send`.

## [1.12.4] - 2026-04-25
### Changed
- `/stats` ist jetzt Admin-only.
- `/help` zeigt Admin-Befehle (`/stats`, `/daily`, `/announce`,
  `/ignore_kapitel`) nur wenn der anfragende User Admin ist.

## [1.12.3] - 2026-04-19
### Fixed
- Terminal-Log-Level von WARNING auf ERROR angehoben — nur noch echte
  Fehler im Terminal, Warnungen gehen nur ins Log-File.

## [1.12.2] - 2026-04-19
### Fixed
- 🚮-Ersatzpuzzle im Daily-Thread funktioniert jetzt — `post_puzzle`
  erkennt bestehende Threads und erstellt keinen Sub-Thread mehr.

## [1.12.1] - 2026-04-19
### Added
- `/daily` Slash-Command (Admin-only) löst manuell ein tägliches Puzzle
  im konfigurierten Channel aus.

## [1.12.0] - 2026-04-19
### Fixed
- Reminder nach Bot-Offline reicht nur noch 1 Puzzle nach statt alle
  verpassten Runden einzeln abzufeuern. User bekommt eine Erklärung
  wie viele Reminder verpasst wurden.

## [1.11.3] - 2026-04-19
### Changed
- Release-Regel in `CLAUDE.md` verankert (Version-Bump + Changelog bei jedem Commit).

## [1.11.2] - 2026-04-19
### Changed
- Daily-/Random-Pool auf 5 Bücher reduziert (Basic Endgames, Fundamentals 1–3,
  Ultimate Chess Puzzle Book, World Champion Calculation deaktiviert).

## [1.11.1] - 2026-04-14
### Fixed
- Lichess-Gamebook-Kapitel ohne Kommentare exportieren — Chessable-Annotationen
  störten den Gamebook-Modus.

## [1.11.0] - 2026-04-14
### Changed
- Lines ohne `[%tqu]`-Annotation werden in allen Puzzle-Modi übersprungen
  (Daily, `/puzzle`, `/endless`). Nur `/next` zeigt sie als offenes Kapitel an.
- `/puzzle id:` gibt eine Warnung aus wenn die ID auf eine Line ohne
  Trainingskommentar zeigt.
- `/next` rendert non-`[%tqu]`-Lines als "📖 Kapitel" mit offenen Zügen
  statt als Spoiler-Puzzle (keine Buttons, keine Reactions).
- `/test` zeigt ✅/❌ Emoji vor jedem Snapshot-Eintrag.
- Alle 12 PGN-Bücher aus frischem Chessable-Export aktualisiert.
  Trim-Snapshots an neue Solutions/Preludes angepasst; 5 Intro-Kapitel
  ohne `[%tqu]` aus Snapshots entfernt.

## [1.10.15] - 2026-04-14
### Fixed
- `_prelude_pgn` crashte mit `san() expect move to be legal` wenn das
  Original-Game von einer FEN-Position statt der Standardstellung startet.
  Prelude übernimmt jetzt die Startstellung vom Context-Game.

## [1.10.14] - 2026-04-14
### Changed
- `/train` zeigt Kursnummer in Klammern hinter dem Buchnamen an.

## [1.10.13] - 2026-04-14
### Fixed
- Alle 12 PGN-Bücher durch frischen Chessable-Export ersetzt. Mehrere
  Bücher hatten `[%tqu]`-Annotationen um einen Halbzug verschoben.

## [1.10.12] - 2026-04-14
### Removed
- Advance-Override-System komplett entfernt (`config/advance_overrides.json`,
  `trim_and_advance`, `_advance_past_answer`). Einzelne Puzzle-Fixes per
  Override-Datei sind nicht gewünscht — Korrekturen müssen musterbasiert sein.

## [1.10.11] - 2026-04-14
### Added
- `/test puzzle:1` zeigt Board-Bild, Seite am Zug und Lösung (Spoiler) pro Snapshot.
- `/test lichess:1` generiert Lichess-Studienlink pro Snapshot.

## [1.10.10] - 2026-04-14
### Added
- `/test kurs:`-Parameter zum Filtern der Snapshot-Tests nach Buch.
- `/test` splittet Ergebnisse auf mehrere Embeds bei >25 Snapshots
  (Discord-Limit 25 Felder pro Embed).

### Fixed
- Advance-Override-System für `_trim_to_training_position`: Puzzles, bei denen
  der Trim die Stellung VOR dem Setup-Zug liefert, werden per manueller
  Override-Datei (`config/advance_overrides.json`) einen Zug weiter vorgerückt.
  Betrifft 007.061 (h3→Nd4) und 035.119 (Nc3→Qh4+).

## [1.10.9] - 2026-04-14
### Added
- Snapshot-Tests für alle 12 Bücher (je 3 Testfälle: Anfang, Mitte, Ende).
  Insgesamt 37 Snapshots, sortiert nach Buchname.

## [1.10.8] - 2026-04-14
### Added
- 3 Snapshot-Tests aus *1001 Chess Exercises For Club Players*
  (003.003 Anfang, 009.091 Mitte, 013.152 Ende).

## [1.10.7] - 2026-04-14
### Fixed
- Auto-Advance in `_trim_to_training_position` komplett entfernt. Die
  Heuristik war nicht zuverlässig (funktionierte für 007.061 aber brach
  011.032). Trim gibt jetzt immer die exakte [%tqu]-Position zurück.

### Added
- Neuer Snapshot-Test für Puzzle 011.032 (Budapester Gambit, Dd5-Falle).

## [1.10.6] - 2026-04-14
### Fixed
- Trim-Advance nur noch bei Nicht-Root-`[%tqu]`-Knoten. Bei Root-`[%tqu]`
  (z.B. 014.010) ist die erste Variante der gesuchte Zug selbst, nicht
  ein Setup-Zug. Behebt falsche Stellung (Kh1 statt Kg1, Weiß statt
  Schwarz am Zug).

## [1.10.5] - 2026-04-14
### Added
- `/test`-Dropdown zeigt bei Puzzle-Vorschau einen Lichess-Studien-Link
  zur direkten Prüfung im Gamebook-Modus.

## [1.10.4] - 2026-04-14
### Fixed
- Lichess-Gamebook-Orientierung wird jetzt automatisch gesetzt: bei
  Schwarz am Zug `orientation=black`, damit der erste Zug als Aufgabe
  gestellt wird statt auto-gespielt.

## [1.10.3] - 2026-04-14
### Fixed
- `_trim_to_training_position` rückt jetzt auch bei Nicht-Root-`[%tqu]`-Knoten
  über den Antwort-Zug hinaus vor, wenn danach Varianten folgen. Behebt falsche
  Trainingsstellung bei Puzzles wie 007.061 (zeigte Weiß am Zug statt Schwarz).
- Lichess-Gamebook bekommt jetzt dieselbe Post-Advance-Stellung wie Discord
  (Schwarz am Zug, Schwarz-Perspektive statt Weiß-Perspektive).
- `_prelude_pgn` enthält jetzt den letzten Zug vor der Puzzle-Stellung
  (z.B. 9. h3 fehlte vorher im Vorspiel).
- Reminder-Fehler (illegaler Zug bei PGN-Parsing) nur noch im Log, nicht
  mehr im Terminal.

## [1.10.1] - 2026-04-14
### Added
- `/test` Slash-Command (Admin-only): fuehrt Trim-Snapshot-Regressionstests
  live im Discord aus und zeigt Ergebnisse als Embed (gruen/rot).

## [1.10.0] - 2026-04-14
### Added
- Zwei neue Bücher in der Bibliothek:
  - *The Fundamentals 2 Boost Your Chess* (Fortgeschritten, Rating 7)
  - *1001 Chess Exercises For Club Players* (Fortgeschritten, Rating 6)

## [1.9.9] - 2026-04-13
### Changed
- `/kurs buch:N` markiert ignorierte Kapitel mit ~~Durchstreichung~~ und
  🚫 im Feldnamen sowie *(ignoriert)* im Wert.

## [1.9.8] - 2026-04-13
### Changed
- `/kurs buch:N` zeigt im Fortschrittsbalken nicht mehr die globalen
  „geposteten" Puzzles, sondern die vom aufrufenden User persönlich
  bewerteten (✅ oder ❌, netto >0 laut `reaction_log.jsonl`). Header
  geändert zu „N/M von dir bewertet (✅/❌)".

## [1.9.7] - 2026-04-13
### Changed
- `/blind moves:` hat keine Obergrenze mehr. Hat ein Spiel weniger
  Vorlauf-Züge als angegeben, werden automatisch so viele wie möglich
  verwendet statt das Puzzle zu überspringen.

## [1.9.6] - 2026-04-13
### Added
- Blind-Puzzles haben jetzt eine eigene ID-Notation im Embed-Footer:
  `ID: datei.pgn:021.004:blind:4` (Suffix `:blind:<moves>`).
- `/puzzle id: datei.pgn:021.004:blind:4` erkennt das Suffix und sendet
  das Puzzle direkt im Blind-Modus mit der angegebenen Züge-Anzahl.
  Kombination mit `user:` funktioniert ebenfalls.
- `/blind user:@Name` — `user:`-Parameter auch für `/blind` (v1.9.5.1).

## [1.9.5] - 2026-04-13
### Added
- `/kurs buch:N` zeigt Detailansicht eines Buches: Schwierigkeit,
  Sterne, Flags (🎲/🙈), Fortschrittsbalken pro Kapitel (`████░░░░
  4/17`) mit Kapitelname aus dem PGN-`Black`-Header. Discord-Limit
  von 25 Feldern wird respektiert.

## [1.9.4] - 2026-04-13
### Changed
- Lösungs-Spoiler filtert jetzt grafische PGN-Annotationen heraus:
  `[%cal ...]` (farbige Pfeile) und `[%csl ...]` (eingefärbte Felder)
  sowie andere `[%cmd ...]`-Blöcke werden entfernt; reine Textkommentare
  bleiben erhalten. Implementiert via neuem `_strip_pgn_annotations()`.

## [1.9.3] - 2026-04-13
### Changed
- Lösungs-Spoiler enthält jetzt auch die PGN-Kommentare (Erklärungen
  zu den Zügen). Vorher war `comments=False`; alle Lösungs-Exporter
  (normal, blind, /train, endless) auf `comments=True` umgestellt.

## [1.9.2] - 2026-04-13
### Fixed
- „Ganze Partie" wurde auch gesendet, wenn der Kontext keine Züge vor
  der Puzzle-Stellung enthält (Rückgabe `*`). `_prelude_pgn()` gibt
  jetzt leeren String zurück, wenn kein echtes Vorspiel existiert.

## [1.9.1] - 2026-04-13
### Added
- Wenn `/puzzle user:@Name` verwendet wird, erscheint in der DM des
  Empfängers vor dem Rätsel: „**<Absender>** schickt dir ein Rätsel 🧩".

## [1.9.0] - 2026-04-13
### Added
- `/puzzle user:@Name` — Puzzle an einen anderen User schicken. Der
  optionale `user:`-Parameter akzeptiert ein Discord-Member. DM,
  Lichess-Studie und Stats werden dann dem Empfänger zugeordnet.
  Ohne `user:` bleibt alles wie bisher (an sich selbst). Bestätigung
  nennt den Empfänger, z.B. „✅ 2 Puzzle(s) wurde(n) an @Max per DM
  gesendet."

## [1.8.4] - 2026-04-13
### Fixed
- Discord-Bild war bei Puzzles mit `[%tqu]` im Root-Kommentar (z.B.
  The Chess Coach Companion `021.004`) einen Zug zu früh: das Brett
  zeigte die Stellung VOR dem Setup-Zug, das Embed sagte „Schwarz am
  Zug", und der User musste den im PGN markierten Setup-Zug selbst
  nachvollziehen. `_trim_to_training_position()` interpretiert das
  Root-`[%tqu]` jetzt analog zum Kindknoten-Fall: erste Variante ist
  der bekannte Setup-Zug, Trainingsstellung beginnt danach. Damit
  zeigen Discord-Bild und Lichess-Studie konsistent die Stellung, in
  der der User wirklich raten muss. Zusammen mit der `[SetUp "1"]`-
  Korrektur aus 1.8.2 sind beide Seiten jetzt wieder synchron.

## [1.8.3] - 2026-04-13
### Fixed
- `/puzzle id:` toleriert jetzt ein vorangestelltes `ID:` (Copy-Paste
  aus dem Embed-Footer „ID: foo.pgn:003.004"). Vorher schlug die Suche
  in dem Fall mit „⚠️ Puzzle nicht gefunden" fehl.

## [1.8.2] - 2026-04-13
### Fixed
- Lichess spielte bei Puzzles mit FEN „Black to move" (z.B. The Chess
  Coach Companion `021.004`) den ersten Zug automatisch ab und zeigte
  dem User die Stellung NACH dem Zug – während Discord die Stellung
  korrekt davor zeigte. Ursache: Quell-PGN enthält nur `[FEN "..."]`,
  aber kein `[SetUp "1"]`. Per PGN-Spec ist `SetUp` zwingend, sonst
  ignoriert/„repariert" Lichess die Stellung. Fix: `_clean_pgn_for_lichess()`
  ergänzt `[SetUp "1"]` automatisch direkt vor jedem `[FEN ...]`-Header,
  wenn es noch nicht da ist.

## [1.8.1] - 2026-04-13
### Fixed
- Discord-503 (transienter `DiscordServerError`) auf einem optionalen
  Followup (Lösung-Spoiler, „Ganze Partie", Lichess-Link) markierte das
  ganze Puzzle als gescheitert, obwohl Brett + Embed schon erfolgreich
  angekommen waren. Bei `/puzzle 5` kam der User dann mit „⚠️ Nur 4/5"
  raus, obwohl alle 5 Bretter sichtbar waren. Fix:
  - Neuer Helper `_resilient_send()` mit Retry (1s/2s/4s Backoff) für
    Discord-5xx.
  - `posted_ok` wird jetzt direkt nach dem erfolgreichen Embed-Send
    hochgezählt, nicht erst am Ende der Iteration.
  - Optionale Sends laufen über `_send_optional()` (Retry + Logging,
    aber kein Re-Raise) und können das Erfolgsergebnis nicht mehr kippen.
- Gleiche Härtung für `post_blind_puzzle()`.

## [1.8.0] - 2026-04-13
### Added
- `puzzle.load_all_lines()` cached jetzt zweistufig: in-memory + Pickle
  in `config/puzzle_lines.pkl`. Cache-Key ist Fingerprint aller PGN-
  Dateien + `books.json` (mtime + size); externe Edits triggern
  automatisch Re-Parse beim nächsten Aufruf.
- Performance: PGN-Re-Parse ~3.8 s → Pickle-Load ~0.4 s (~9× schneller),
  weitere Aufrufe in derselben Bot-Session ms-schnell aus dem
  Memory-Cache. Filterung (illegale Stellungen, leere FENs etc.) findet
  nur noch beim Re-Parse statt.
- `clear_lines_cache()` helper für manuelle Invalidierung.

### Changed
- `/reindex` (Admin) baut nun beides neu auf:
  Bibliotheks-Katalog **und** Puzzle-Pickle-Cache. Bibliotheks-Teil
  wird übersprungen, wenn `LIBRARY_INDEX` nicht in `.env` gesetzt ist
  (vorher kompletter Abbruch).

## [1.7.3] - 2026-04-13
### Fixed
- `/puzzle anzahl:N` brach bei einem einzigen kaputten Puzzle die ganze
  Schleife ab; der User sah nur die bis dahin geposteten (oft 1) plus
  ephemer ein "❌ Fehler"-Followup, das leicht übersehen wurde. Jetzt
  läuft jede Iteration in eigenem `try/except`, fehlgeschlagene Puzzles
  werden mit `log.exception` protokolliert, der Rest wird trotzdem
  gepostet. Folge-Message zeigt die echte Anzahl gesendeter Puzzles
  (z.B. „⚠️ Nur 4/5 Puzzle(s) konnten gesendet werden …").
- `post_puzzle()` gibt jetzt die Anzahl tatsächlich geposteter Puzzles
  zurück, der Stats-Counter wird entsprechend nur um die geposteten
  inkrementiert (vorher: optimistisch um die geplante Anzahl).

## [1.7.2] - 2026-04-13
### Fixed
- `load_all_lines()` filtert Linien mit grob illegaler Startstellung raus
  (fehlender weißer/schwarzer König, Bauern auf der Grundreihe, Nicht-am-
  Zug-Seite im Schach, leeres Brett, >2 Schach-Geber). Trifft praktisch
  nur PGNs mit kaputtem FEN-Header. 81 solcher Linien aus dem aktuellen
  Pool entfernt (61× weißer König fehlt, 6× schwarzer König fehlt, 14×
  beide). Kosmetische Defekte wie inkonsistente Rochaderechte oder
  En-passant-Square bleiben toleriert.

## [1.7.1] - 2026-04-13
### Added
- Pro-Ordner-Filter via `ignore.json`: ein JSON-Array von fnmatch-Patterns
  (`["*"]`, `["*.pgn"]`, `["A01.pgn", "A02.pgn"]`, …). Liegt im jeweiligen
  Ordner unterhalb des Library-Roots und gilt rekursiv für alle Dateien in
  diesem Ordner und allen Unterordnern. Greift bei `/bibliothek`, `/tag`,
  `/autor`. Vorteil: wenn der Ordner verschoben wird, wandert die
  ignore.json mit – Filter bleibt wirksam. `library.json` bleibt
  unverändert (View-Layer auf den in-memory-Cache); aktiv nach Bot-Restart
  oder `/reindex`.
- Erste ignore.json angelegt für `AAAnew/Encyclopedia of Chess Openings/`
  → blendet 505 ECO-Einträge (A01–E99) aus dem Trefferpool aus.

## [1.7.0] - 2026-04-13
### Added
- 6 neue Puzzle-Bücher in `books/`:
  - **The Chess Coach Companion Intermediate Syllabus** (587 Linien, Fortgeschritten ★★★★★)
  - **The Fundamentals 3 Chess Evolution** (542, Fortgeschritten ★★★★★★★, Yusupov)
  - **World Champion Calculation Training – Part 1** (342, Meister ★★★★★★)
  - **The Art of Exchanging Pieces** (125, Fortgeschritten ★★★★)
  - **Basic Endgames** (194, Anfänger ★★★★★)
  - **The Fundamentals 1 Build Up Your Chess** (548, Anfänger ★★★★★★★, Yusupov)
- Damit Pool insgesamt: **5949 Linien** (vorher 2630).
- Blind-Modus zusätzlich aktiviert für die Bücher mit ≥5% blind-fähigen
  Puzzles (Chess Coach Companion, Basic Endgames, Art of Exchanging
  Pieces, Fundamentals 1).

## [1.6.0] - 2026-04-13
### Added
- Per-Buch-Flag `random: true|false` in `books/books.json` (analog zu
  `blind`). Nur Bücher mit `random: true` (Default `true`) sind im Pool
  für `/puzzle` (ohne `buch:`-Parameter) und für den täglichen Daily-Post.
  Wird ein Buch explizit per `buch:N` gewählt, gilt das Flag nicht – der
  User bekommt ein Puzzle aus genau diesem Buch.
- `/kurs` zeigt 🎲 für Bücher, die im Zufalls-/Daily-Pool sind.
- Helper `puzzle.get_random_books()` analog zu `get_blind_books()`.

## [1.5.3] - 2026-04-13
### Fixed
- Nach 3–5 schnellen Klicks hängte der nächste Klick ~30 s. Ursache:
  `interaction.response.edit_message` lief in den Discord-Rate-Limit-Bucket
  fürs Editieren der Puzzle-Nachricht. Jetzt wird der Klick mit `defer()`
  bestätigt (eigener, viel großzügigerer Bucket), die Counter-Labels werden
  per `edit_original_response` im Background-Task nachgezogen. Folge:
  Klicks bleiben flüssig, das visuelle Counter-Update kann bei Bursts
  hinterherhinken, blockt aber nichts.

## [1.5.2] - 2026-04-13
### Fixed
- Button-Klicks blockierten den Event-Loop für teils Minuten, weil das
  sync Pillow-Rendering (`_render_board`) und sync File-I/O (Logging,
  Stats) den asyncio-Loop festhielten. Folge: ein Klick antwortete schnell,
  der nächste hing fest hinter dem Rendering-Task des Vorgängers.
  Fix in zwei Stufen:
  1. `_handle_click` bestätigt die Interaktion sofort via `edit_message`
     und schiebt alle Side-Effects (Logging, Stats, 🚮-DM, Endless-Next)
     in einen Background-Task (`asyncio.create_task`).
  2. Sync Blocking-Calls laufen jetzt in `asyncio.to_thread` —
     `_render_board` an allen 5 Aufrufstellen sowie `event_log.log_reaction`
     und `stats.inc` im Side-Effect-Task.

## [1.5.1] - 2026-04-13
### Fixed
- Button-Klicks blockierten teils sehr lange (Discord-Spinner), besonders
  wenn die mutex-Gegenstimme automatisch entfernt wurde. Jetzt wird zuerst
  die Interaktion bestätigt (3-Sekunden-Limit eingehalten), Logging und
  Stats laufen erst danach.

## [1.5.0] - 2026-04-13
### Changed
- Reaktions-Buttons sind jetzt **wechselseitig exklusiv pro User**:
  ✅ ↔ ❌ und 👍 ↔ 👎. Klick auf einen schaltet den eigenen Vorgänger
  automatisch ab (und protokolliert dies sauber im Reaction-Log).
- Alle 5 Buttons (✅ ❌ 👍 👎 🚮) liegen jetzt in einer Reihe.

### Removed
- ☠️-Button (ganzes Kapitel ignorieren) entfernt. Admins können Kapitel
  weiterhin per `/ignore_kapitel` ignorieren.

## [1.4.0] - 2026-04-13
### Changed
- Reaktionen ersetzt durch **Buttons**. Jedes Puzzle bekommt eine Reihe
  ✅ ❌ 👍 👎 plus 🚮 ☠️. Counter starten bei 0 (kein Bot-Vorklick mehr) und
  zählen pro User einmalig hoch — zweiter Klick desselben Users entfernt
  seine Stimme wieder (Toggle).
- ☠️ ist Admin-only (Klick eines Nicht-Admins → ephemerer Hinweis, keine Aktion).
- Gleiche Side-Effects wie zuvor: 🚮 ignoriert das Puzzle und postet im
  Thread ein Ersatz-Puzzle, ☠️ ignoriert das ganze Kapitel, ✅/❌ triggern
  im Endless-Modus das nächste Puzzle.
- Reaktions-Counter sind in-memory; nach Restart starten sie wieder bei 0,
  die vollständige Historie bleibt im Reaction-Log erhalten.

### Removed
- `on_raw_reaction_add` / `on_raw_reaction_remove` Handler in `bot.py`
- Lokales `_is_admin` in `bot.py` (wandert in `puzzle/buttons.py`)

## [1.3.0] - 2026-04-13
### Added
- Append-only Reaktions-Log `config/reaction_log.jsonl`. Jede ✅/❌/👍/👎/🚮/☠️
  (Add und Remove) wird mit Zeitstempel, User, `line_id`, Modus
  (`normal`/`blind`), Emoji, ±1-Delta und der aktuellen Elo des Users protokolliert.
- `puzzle.get_puzzle_mode(msg_id)` — verfügt jetzt über die Info, ob eine
  Reaktion auf ein normales oder ein Blind-Puzzle erfolgt.
- `core/event_log.py` mit `log_reaction()` und `read_all()` für Auswertungen.

## [1.2.1] - 2026-04-13
### Changed
- `/blind`: `moves` ist jetzt optional (Default 4 Halbzüge).

## [1.2.0] - 2026-04-13
### Added
- `/blind moves:X anzahl:Y buch:Z` — Blind-Modus. Zeigt die Stellung X Halbzüge
  vor der eigentlichen Trainingsposition. Der User muss die X Züge im Kopf
  spielen und dann das Puzzle lösen.
- Per-Buch-Flag `blind: true|false` in `books/books.json`. Nur Bücher mit
  `blind: true` werden für `/blind` ausgewählt.
- `/kurs` zeigt 🙈 für Blind-Mode-fähige Bücher.
- Stat-Counter `blind_puzzles` pro User.

### Changed
- `books.json` um `blind`-Feld erweitert; "100 Tactical Patterns" und
  "The Checkmate Patterns Manual" sind als Default freigegeben (haben echte
  Vorlauf-Züge), die anderen beiden Bücher (FEN-only) sind deaktiviert.

## [1.1.0] - 2026-04-13
### Added
- `/release-notes` zeigt die letzten Einträge aus diesem Changelog (optional `version:`).

### Changed
- Refactor: Code in Pakete `core/`, `commands/` und `puzzle/` aufgeteilt
  (3 bisectable Schritte, öffentliche API bleibt unverändert).
- Konvention: Bei jeder Änderung wird `core/version.py` angepasst und ein
  Eintrag in dieser Datei ergänzt.

## [1.0.0] - 2026-04-12
### Added
- `VERSION`-Konstante (`major.minor.bugfix`) und `/version` mit letzter Restartzeit.
- `/elo` — eigene Schach-Elo angeben (mit Historie).
- `/ignore_kapitel` und ☠️-Reaktion: Admins können ganze Kapitel ignorieren.
- `/reminder` — wiederkehrende Puzzle-DMs in einstellbarem Intervall.
- `/resourcen` und `/youtube` — Lernlinks bzw. Kanäle/Videos sammeln und anzeigen.
- Puzzle-ID im Embed-Footer; `/puzzle id:` für gezielten Aufruf.
- 🚮-Reaktion wird in den Statistiken mitgezählt.

### Changed
- Runtime-State (`*.json`) liegt unter `config/`, Bot-Icons unter `assets/`,
  Test-Skripte unter `tests/`.
- `CONFIG_DIR` zentral in `paths.py` (jetzt `core/paths.py`).
- `/help` versteckt Admin-Befehle (`/announce`, `/reindex`).

### Fixed
- Discord-Timestamps in Reminder/Stats nutzen `datetime.now(timezone.utc)`
  (zuvor falsche Anzeige "vor einer Stunde" wegen naiver UTC-Zeit).
- Leere PGN-Zeilen und Zeilen mit `1. -- *` werden beim Laden übersprungen.
- Korrekte Anzeige der Zugfarbe im Puzzle-Embed.
