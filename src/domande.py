"""
domande.py – ripartisce le cassette di un giro tra i clienti in proporzione
agli abitanti del comune. Le quote non sono intere: con il metodo dei resti
più grandi ogni cliente riceve la parte intera della sua quota e le cassette
che mancano al totale vanno al comune con la aprte decimale più alta
"""

import math   # mi serve math.floor per prendere la parte intera di ogni quota


def calcola_domande(nodi, totale_cassette):   # richiamata da istanza.py con i nodi letti dal CSV e il totale di cassette di parametri.json
    clienti = sorted(i for i in nodi if nodi[i]["ruolo"] == "cliente")   # gli id dei soli clienti; sorted li mette in ordine, così a parità di resto vince sempre lo stesso
    abitanti = sum(nodi[c]["abitanti"] for c in clienti)   # abitanti di tutti i clienti insieme: è il denominatore della proporzione

    domande, resti = {}, {}   # due dizionari id cliente -> valore: dall'id ritrovo subito il dato del cliente
    for c in clienti:   # un passaggio per cliente
        quota = totale_cassette * nodi[c]["abitanti"] / abitanti   # proporzione: es. 10 cassette × 2.000 abitanti / 7.000 = 2,86
        domande[c] = math.floor(quota)   # floor arrotonda sempre per difetto (2,86 -> 2); con round il totale potrebbe non tornare
        resti[c] = quota - domande[c]   # la parte decimale persa: 2,86 - 2 = 0,86

    mancanti = totale_cassette - sum(domande.values())   # cassette ancora da assegnare: arrotondando per difetto la somma resta sotto il totale
    for c in sorted(clienti, key=lambda c: resti[c], reverse=True)[:mancanti]:   # ordino per resto (key) dal più alto (reverse) e con [:mancanti] tengo solo i primi
        domande[c] += 1   # una cassetta in più a ciascuno di loro
    return domande   # dizionario id cliente -> cassette, che istanza.py salva nell'istanza
