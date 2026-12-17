# Giocare dal telefono — piano di implementazione

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** i giocatori scelgono dal telefono (pagina `gioca.html`), il PC resta schermo e regia.
**Architecture:** la finestra di gioco apre una "stanza" PeerJS (`topthink-<codice>`); ogni telefono si collega, rivendica un giocatore con un token e invia azioni; l'host le valida con le regole esistenti (`CMD.pick`, `setCall`, `setGuess`, `shield`) e rimanda a ciascuno una vista personale senza segreti.
**Tech Stack:** HTML/JS in file unico, PeerJS 1.5.4, qrcode-generator 1.4.4, test con Playwright (Python) e un finto PeerJS basato su BroadcastChannel.
**Spec:** `docs/superpowers/specs/2026-12-17-telefoni-online-design.md`

## Global Constraints
- Codice stanza: 6 caratteri da `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`; peer id `topthink-<codice>`.
- Codice e QR sfocati di default in regia (si ri-sfocano dopo 15 s); QR sul palco solo con "Mostra QR sullo schermo", spento di default.
- Mai inviare al telefono: indice di classifica (`ci`), bombe non esplose, previsioni altrui, ordine segreto.
- Le caselle sul telefono sono identificate dallo slot `s` (`r.board[s]===ci`).
- Senza stanza aperta il gioco si comporta esattamente come oggi.
- Testi in italiano, stessi nomi della regia ("Chiamata Ultimo!", "Indovina la posizione", "Scudo").

## Review Focus
1. Telefono che invia una scelta fuori turno o una casella già presa → rifiutata con messaggio, nessun cambio di stato. (Task 1)
2. Stanza chiusa + telefono nuovo → rifiutato; telefono con token già noto → rientra. (Task 1)
3. Vista telefono di TopThink e BombPick → non contiene `ci`, ordine né bombe nascoste. (Task 1)
4. PC che ricarica la pagina → stessa stanza, i telefoni rientrano da soli. (Task 3)
5. Due telefoni sullo stesso giocatore → il secondo resta in attesa finché l'host non libera il posto. (Task 1)

---

### Task 1: Stanza lato host (logica)
**Files:** Modify `TopThink-BombPick.html` (nuovo blocco "stanza online"); Test `tests/room_host.py`
**Interfaces — Produces:**
- `ROOM={open:bool,code:string,locked:bool,peers:Map<connId,{conn,token,pi|null}>,seats:{[token]:pi}}`
- `roomOpen()`, `roomClose()`, `roomNewCode()`, `roomLock(bool)`, `roomFree(pi)` (anche come `CMD.room*` per la regia)
- `roomHandle(connId,msg)` → gestisce `hello{token}`, `claim{pi}`, `act{a:'pick'|'call'|'guess'|'shield',s?,pos?}`
- `phoneView(pi)` → `{mode,phase,intro,round,of,title,turn,me,players:[{name,color,score}],board:[{s,name,state:'free'|'taken'|'found'|'boom',by}],mine:[s],rules:{callLast,guessPos},call:s|null,guess:{s,pos}|null,canCall,canGuess,shield:{can,on,used}}`
- invio `view` a ogni `save()` (debounce 150 ms) solo se `ROOM.open`
- [ ] Test: finto Peer, claim di due giocatori, pick fuori turno rifiutata, pick nel turno → `R().picks` cresce, vista senza chiavi `ci`/ordine, stanza chiusa rifiuta token nuovo e accetta token noto, secondo telefono sullo stesso posto → `denied:'occupato'`.
- [ ] Implementazione, test verdi, commit.

### Task 2: Regia — sezione "📱 Telefoni"
**Files:** Modify `TopThink-BombPick.html`; Test `tests/room_regia.py`
- Sezione in scheda Partita: Apri/Chiudi stanza, codice + QR sfocati (clic = visibili 15 s), "Nuovo codice", "Chiudi gli ingressi", "Mostra QR sullo schermo", elenco giocatori con stato (collegato/non collegato) e "Libera posto".
- Riquadro QR sul palco (`#roomqr`) solo con l'opzione attiva.
- [ ] Test: dopo Apri, codice presente ma con classe sfocata; clic lo mostra; QR sul palco assente finché non si attiva l'opzione. Commit.

### Task 3: Pagina telefono `gioca.html`
**Files:** Create `gioca.html`; Test `tests/room_phone.py` (host + telefono con finto Peer)
- Schermate: inserisci codice (precompilato da `#CODICE`) → scegli il tuo nome → gioco (griglia slot, "Tocca a te" + vibrazione, la tua squadra, Chiamata Ultimo!, Indovina la posizione, Scudo) → messaggi chiari se rifiutato/scollegato; riconnessione automatica con token in localStorage.
- [ ] Test end-to-end: il telefono entra, sceglie "Sara", nel suo turno tocca uno slot → sul PC la scelta risulta di Sara; previsione inviata dal telefono → `R().guesses`; host ricaricato → telefono rientra. Commit.

### Task 4: Neo, zip e repository
- Rigenera `neo.html` (build), aggiorna README, prova completa; pubblicazione nella repository solo con conferma.
