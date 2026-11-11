"""
percorsi.py – funzioni comuni ai due scenari. Un giro è una lista di nodi che
parte dal deposito e vi torna, per esempio [0, 3, 4, 0].
"""

from istanza import ID_DEPOSITO


def crea_giro(clienti):
    return [ID_DEPOSITO] + list(clienti) + [ID_DEPOSITO]


def somma_tratte(giro, matrice):
    """Somma km oppure minuti lungo le tratte del giro."""
    return sum(matrice[giro[i]][giro[i + 1]] for i in range(len(giro) - 1))


def minuti_giro(giro, istanza):
    """Tempo di guida più gli scarichi."""
    return somma_tratte(giro, istanza["minuti"]) + (len(giro) - 2) * istanza["tempo_scarico"]   # primo e ultimo nodo sono il deposito: lì non si scarica


def carico_giro(giro, istanza):
    return sum(istanza["domande"][n] for n in giro if n != ID_DEPOSITO)


def arrivi_giro(giro, istanza):
    """Minuti dalla partenza all'arrivo da ogni cliente; dopo ogni consegna si aggiunge lo scarico."""
    arrivi, tempo = {}, 0
    for i in range(len(giro) - 1):
        tempo += istanza["minuti"][giro[i]][giro[i + 1]]
        if giro[i + 1] != ID_DEPOSITO:
            arrivi[giro[i + 1]] = tempo
            tempo += istanza["tempo_scarico"]   # lo scarico fa aspettare chi viene dopo, non chi riceve la merce
    return arrivi


def dettagli_giro(giro, istanza):
    return {
        "percorso": giro,
        "km": round(somma_tratte(giro, istanza["km"]), 1),
        "minuti": round(minuti_giro(giro, istanza)),
        "carico": carico_giro(giro, istanza),
        "arrivi": arrivi_giro(giro, istanza),
    }


def descrivi_giro(giro, nodi):
    return " -> ".join(nodi[n]["comune"] for n in giro)
