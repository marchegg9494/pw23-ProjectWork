# PW23 – Pianificazione delle consegne di un'impresa agroalimentare

Project work del CdS Informatica per le Aziende Digitali (L-31), Università Telematica Pegaso.
Traccia PW 23: confronto tra un veicolo (TSP) e due veicoli (VRP) per le consegne
di un'azienda agricola, risolti per enumerazione completa in Python, con confronto
economico al variare dei prezzi unitari e pagina HTML dei risultati.

## Esecuzione

Serve Python 3 con matplotlib (`pip install -r requirements.txt`). Dalla cartella del progetto:

```
python3 src/main.py
```

Il programma stampa i risultati, li salva in `output/risultati.json`, disegna
grafi e grafici in `docs/img/` e scrive la pagina `docs/index.html`.

## Pagina dei risultati

Online: https://marchegg9494.github.io/pw23-ProjectWork/

In locale basta aprire `docs/index.html` nel browser (non serve eseguire il programma: la pagina e le
immagini sono già nel repository). La pagina non va modificata a mano: il testo sta nel modello
`src/modello_pagina.html`, dove al posto dei numeri ci sono i segnaposti (`$nome`) che `src/pagina.py`
riempie con i risultati a ogni esecuzione di `main.py`.

In fondo alla sezione 7 della pagina, «Prova con altri prezzi», quattro cursori permettono di cambiare
insieme i due noleggi, il prezzo del gasolio e il costo orario dell'autista: `docs/script.js` ricalcola
nel browser il costo di un giro dei due scenari, con le stesse formule di `src/costi.py`, e indica quale
conviene. I percorsi non si ricalcolano, perché i prezzi non cambiano km e minuti: i dati dei due giri
migliori li scrive `src/pagina.py` nella pagina. Con i prezzi di oggi i totali coincidono con quelli del programma.

## Struttura

- `data/nodi.csv`: deposito e cinque clienti, con abitanti (ISTAT al 1/1/2025) e coordinate.
- `data/distanze.csv`: km e minuti delle 30 tratte, rilevati su Google Maps il 03/11/2026 nei due sensi.
- `data/parametri.json`: cassette di un giro, capacità dei furgoni, tempo di scarico, tempo massimo di consegna, prezzi e intervalli dell'analisi di sensibilità.
- `src/istanza.py`: legge i dati e controlla le condizioni della traccia.
- `src/domande.py`: ripartizione delle cassette in proporzione agli abitanti, con il metodo dei resti più grandi.
- `src/percorsi.py`: km, minuti, carico e orari di arrivo di un giro.
- `src/tsp.py`: scenario 1, un furgone grande: tutti i 120 ordini di visita.
- `src/vrp.py`: scenario 2, due furgoni piccoli: tutte le 480 ripartizioni con vincolo di capacità.
- `src/costi.py`: costo di un giro per voce (noleggio, carburante, autista).
- `src/sensibilita.py`: confronto al variare di un prezzo alla volta (i due noleggi, il gasolio, il costo orario dell'autista) e punti di pareggio.
- `src/grafici.py`: grafi e grafici con matplotlib.
- `src/pagina.py`: scrive `docs/index.html` inserendo i risultati nel modello `src/modello_pagina.html`.
- `src/main.py`: il programma da lanciare.

- `docs/index.html`: pagina con i risultati dello studio, scritta dal programma
- `docs/style.css`: foglio di stile per index.html
- `docs/script.js`: cursori dei prezzi, ricalcolo dei costi nel browser e barre dei due scenari
- `docs/img/`: cartella in cui vengono salvati i grafici generati da matplotlib

- `output/risultati.json`: risultati dell'esecuzione del programma


Le fonti dei dati, con link e data di consultazione, sono nel rapporto.
