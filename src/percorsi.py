"""
percorsi.py – funzioni comuni ai due scenari. Un giro è una lista di nodi che
parte dal deposito e vi torna, per esempio [0, 3, 4, 0].
"""

from istanza import ID_DEPOSITO   # importo la costante invece di scrivere 0: se il deposito cambiasse id, si cambia in un punto solo


def crea_giro(clienti):   # richiamata da tsp.py e vrp.py con una permutazione di clienti, cioè una tupla
    return [ID_DEPOSITO] + list(clienti) + [ID_DEPOSITO]   # list() trasforma la tupla in lista diventa [0, 3, 4, 0]


def somma_tratte(giro, matrice):   # una sola funzione per km e minuti: cambia solo la matrice che le passo
    """Somma km oppure minuti lungo le tratte del giro."""
    return sum(matrice[giro[i]][giro[i + 1]] for i in range(len(giro) - 1))   # con 4 nodi le tratte sono 3 (0→3, 3→4, 4→0): giro[i] è la partenza, giro[i + 1] l'arrivo


def minuti_giro(giro, istanza):   # richiamata da tsp.py e vrp.py: è il valore da rendere minimo
    """Tempo di guida più gli scarichi."""
    return somma_tratte(giro, istanza["minuti"]) + (len(giro) - 2) * istanza["tempo_scarico"]   # richiamo somma_tratte sui minuti; len - 2 sono i clienti, tolti i due depositi


def carico_giro(giro, istanza):   # richiamata da vrp.py per il controllo di capacità e da dettagli_giro
    return sum(istanza["domande"][n] for n in giro if n != ID_DEPOSITO)   # somma le cassette dei clienti; il deposito non ha domanda e l'if lo salta


def arrivi_giro(giro, istanza):   # richiamata da tsp.py e da dettagli_giro: serve per il confronto con il tempo massimo
    """Minuti dalla partenza all'arrivo da ogni cliente; dopo ogni consegna si aggiunge lo scarico."""
    arrivi, tempo = {}, 0   # arrivi: dizionario id cliente -> minuti; tempo: contatore dei minuti dalla partenza
    for i in range(len(giro) - 1):   # una volta per tratta, come in somma_tratte
        tempo += istanza["minuti"][giro[i]][giro[i + 1]]   # es. tratte da 10 e 15 minuti: arrivi a 10 e a 10 + 10 + 15 = 35
        if giro[i + 1] != ID_DEPOSITO:   # il rientro al deposito non è una consegna
            arrivi[giro[i + 1]] = tempo   # il cliente ha la merce quando arriva il furgone
            tempo += istanza["tempo_scarico"]   # lo scarico fa aspettare chi viene dopo, non chi riceve la merce
    return arrivi


def dettagli_giro(giro, istanza):   # richiamata alla fine di tsp.py e vrp.py, solo sui giri scelti: durante la ricerca bastano i minuti
    return {   # dizionario: ogni dato ha un nome, e così finisce leggibile anche nel JSON
        "percorso": giro,   # la lista dei nodi, es. [0, 3, 4, 0]
        "km": round(somma_tratte(giro, istanza["km"]), 1),   # richiamo somma_tratte sui km; un decimale, come le distanze rilevate
        "minuti": round(minuti_giro(giro, istanza)),   # minuti interi, come i tempi rilevati
        "carico": carico_giro(giro, istanza),   # per vedere subito se la capacità è rispettata
        "arrivi": arrivi_giro(giro, istanza),
    }


def descrivi_giro(giro, nodi):   # richiamata da main.py per la stampa
    return " -> ".join(nodi[n]["comune"] for n in giro)   # join unisce i nomi dei comuni con una freccia, al posto degli id
