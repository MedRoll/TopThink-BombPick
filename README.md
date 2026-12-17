# TopThink · BombPick

Giochi a classifica da fare in live o con gli amici.

**Gioca:** apri la pagina GitHub Pages di questo repository (Settings → Pages mostra l'indirizzo).

- `index.html` — grafica originale
- `neo.html` — grafica alternativa Neo (stesso gioco; liste e impostazioni sono in comune tra le due versioni)
- `gioca.html` — pagina per i telefoni dei giocatori

## Come pubblicarlo

1. Crea un repository su GitHub (pubblico, o privato con un piano che include Pages).
2. Carica i file di questa cartella: `index.html`, `neo.html`, `.nojekyll`, `README.md`.
3. Vai su **Settings → Pages**, alla voce *Build and deployment* scegli **Deploy from a branch**, branch `main`, cartella `/ (root)`, e salva.
4. Dopo un minuto il gioco è su `https://<tuo-utente>.github.io/<nome-repository>/`.

## Da sapere

- **Liste e impostazioni** restano nel browser di chi gioca (localStorage), non sul sito. Per portarle dal file usato finora: nel vecchio file *Opzioni › Dati e profili › Backup completo › Esporta*, poi nella versione online *Importa*.
- **Regia separata:** il pulsante "Apri regia separata" apre una seconda finestra sullo stesso indirizzo con `#regia`. Se il browser blocca il popup, consenti i popup per il sito.
- **OBS:** aggiungi una *Sorgente browser* con l'indirizzo del gioco, 1920×1080. La regia si apre da una normale finestra del browser.
- La chiave OMDb (liste IMDb) è scritta nel file ed è visibile a chiunque apra il codice: è una chiave gratuita, al massimo si esauriscono le richieste giornaliere.

## Giocare dal telefono

1. Apri il gioco **dal sito** (non dal file sul computer).
2. In regia, scheda **Partita › 📱 Telefoni**, premi **Apri la stanza**.
3. Codice e QR sono sfocati per non mostrarli in live: toccali per vederli 15 secondi e mandali agli amici in privato (o attiva "Mostra QR sullo schermo" solo se non sei in diretta).
4. Gli amici aprono `gioca.html` (o inquadrano il QR), scrivono il codice e toccano il proprio nome.
5. Quando sono entrati tutti, attiva **Chiudi gli ingressi**: da lì rientra solo chi aveva già un posto.

Il telefono non riceve mai la classifica, le bombe nascoste o le previsioni degli altri. Se il PC ricarica la pagina, la stanza si riapre con lo stesso codice e i telefoni rientrano da soli. Il collegamento è diretto PC↔telefoni con PeerJS (gratis, senza account): in rarissime reti molto chiuse potrebbe non funzionare.
