# Giocare dal telefono (TopThink · BombPick) — design

## Perché
Oggi la regia sceglie per tutti. Gli amici (in chiamata su Discord, vedono lo schermo del PC) devono poter scegliere da soli dal proprio telefono: più veloce, più coinvolgente, e le previsioni di "Indovina la posizione" diventano davvero segrete.

## Obiettivi
- Il PC resta lo schermo del gioco e la regia resta all'host (avvio round, rivelazione, annulla).
- Ogni giocatore entra dal telefono con codice stanza o QR, sceglie il proprio nome tra i giocatori della partita e da lì: sceglie i nomi (TopThink) o scopre le caselle (BombPick) solo nel suo turno; fa la chiamata "Ultimo!" e la previsione segreta se le regole sono attive; usa lo scudo in BombPick.
- Il gioco funziona identico senza telefoni; l'host può sempre scegliere al posto di qualcuno.
- **Codice e QR oscurabili** (richiesta esplicita): non devono finire in live per sbaglio, così nessun estraneo entra.

## Non-obiettivi
- Il telefono non mostra rivelazione, animazioni o classifica completa (si guarda lo schermo condiviso).
- Niente account, niente server nostro, niente chat.

## Anti-obiettivi
- Il telefono non deve mai ricevere informazioni segrete: ordine della classifica, posizione delle bombe, previsioni altrui.
- Un estraneo non deve poter entrare né prendere il posto di un giocatore.

## Approcci considerati
1. **PeerJS (scelto)** — collegamento diretto PC↔telefoni tramite il server pubblico gratuito di PeerJS per il primo contatto; nessun account; stesso metodo già scelto per Risiko. Rischio: rare reti che bloccano WebRTC.
2. Firebase/Supabase — più robusto, ma serve creare e collegare un account.
3. Telefono che apre la pagina intera del gioco — pesante e mostrerebbe i segreti.

## Decisioni
- **Pagina telefono separata** `gioca.html` nella stessa repository (leggera, mobile). Il QR apre `…/gioca.html#CODICE`. La modalità online richiede il sito GitHub Pages (un file aperto dal disco non è raggiungibile dal telefono; il PC può comunque usare il file locale come host).
- **Host = finestra di gioco** (fonte della verità). La regia (anche separata) comanda la stanza con i normali comandi.
- **Codice stanza**: 6 caratteri senza ambigui (A–Z senza I/O, 2–9), salvato nelle impostazioni così se il PC ricarica i telefoni rientrano da soli. Peer id `topthink-<codice>`.
- **Privacy codice/QR**: in regia il codice e il QR sono sfocati finché non li tocchi (si ri-sfocano dopo 15 s); sul palco compaiono solo se attivi "Mostra QR sullo schermo" (spento di default); pulsante "Nuovo codice" che butta fuori tutti; **"Chiudi gli ingressi"**: con stanza chiusa entra solo chi aveva già un posto (token salvato sul suo telefono).
- **Identità**: il telefono genera un token casuale salvato in localStorage; l'host associa token→giocatore. Un giocatore = un telefono; un nuovo telefono sullo stesso nome prende il posto solo se l'host lo libera ("Libera posto") o se la stanza è aperta e il vecchio è disconnesso.
- **Segreti**: le caselle viaggiano come indice di posizione sul tabellone (slot), mai come indice di classifica. Le bombe non sono mai indicate finché non esplodono.
- **Libreria**: PeerJS 1.5.4 (UMD da cdnjs/unpkg) caricata solo quando si apre la stanza; QR con qrcode-generator 1.4.4.

## Lasciato a chi costruisce
Grafica della pagina telefono (stile coerente con Neo), testi, gestione riconnessione.
