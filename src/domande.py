"""
domande.py – ripartisce le cassette di un giro tra i clienti in proporzione
agli abitanti del comune. Le quote non sono intere: con il metodo dei resti
più grandi ogni cliente riceve la parte intera della sua quota e le cassette
che mancano al totale vanno, una per uno, a chi ha la parte decimale più alta.
"""

import math


def calcola_domande(nodi, totale_cassette):
    clienti = sorted(i for i in nodi if nodi[i]["ruolo"] == "cliente")
    abitanti = sum(nodi[c]["abitanti"] for c in clienti)

    domande, resti = {}, {}
    for c in clienti:
        quota = totale_cassette * nodi[c]["abitanti"] / abitanti
        domande[c] = math.floor(quota)
        resti[c] = quota - domande[c]

    mancanti = totale_cassette - sum(domande.values())
    for c in sorted(clienti, key=lambda c: resti[c], reverse=True)[:mancanti]:
        domande[c] += 1
    return domande
