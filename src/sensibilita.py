"""
sensibilita.py – ripete il confronto dei costi facendo variare un prezzo
unitario alla volta (le tariffe di noleggio elencate in parametri.json) e
trova il punto di pareggio, cioè il prezzo a cui i due scenari costano
uguale. I giri non si ricalcolano: un prezzo cambia quanto costano, non
quanto sono lunghi.

Ogni voce di costo è lineare nel proprio prezzo, quindi la differenza
D(p) = costo scenario 1 - costo scenario 2 è una retta: bastano i valori di
D agli estremi dell'intervallo per trovare dove si annulla,
    p* = p_min - D(p_min) · (p_max - p_min) / (D(p_max) - D(p_min)).
"""

import copy

from costi import calcola_costi


def leggi_prezzo(prezzi, nome):
    """"veicolo_piccolo.tariffa_giornaliera" indica un prezzo dentro il dizionario del veicolo."""
    if "." in nome:
        veicolo, campo = nome.split(".")
        return prezzi[veicolo][campo]
    return prezzi[nome]


def costi_con_prezzo(tsp, vrp, prezzi, nome, valore):
    """Costi dei due scenari con un solo prezzo cambiato, su una copia per non toccare l'originale."""
    prova = copy.deepcopy(prezzi)   # deepcopy e non copy: i prezzi dei furgoni sono dizionari dentro il dizionario
    if "." in nome:
        veicolo, campo = nome.split(".")
        prova[veicolo][campo] = valore
    else:
        prova[nome] = valore
    return calcola_costi(tsp, vrp, prova)


def differenza(tsp, vrp, prezzi, nome, valore):
    costi = costi_con_prezzo(tsp, vrp, prezzi, nome, valore)
    return costi["scenario_1"]["totale"] - costi["scenario_2"]["totale"]


def analizza_prezzo(tsp, vrp, prezzi, analisi):
    nome, da, a, passo = analisi["parametro"], analisi["da"], analisi["a"], analisi["passo"]

    serie = []
    for i in range(round((a - da) / passo) + 1):
        valore = round(da + i * passo, 4)   # calcolato da capo: sommando il passo i decimali sbaglierebbero
        costi = costi_con_prezzo(tsp, vrp, prezzi, nome, valore)
        serie.append({"valore": valore,
                      "scenario_1": round(costi["scenario_1"]["totale"], 2),
                      "scenario_2": round(costi["scenario_2"]["totale"], 2)})

    d_min = differenza(tsp, vrp, prezzi, nome, da)
    d_max = differenza(tsp, vrp, prezzi, nome, a)
    if abs(d_max - d_min) < 1e-9:   # rette parallele, nessun pareggio; niente == perché coi decimali non torna mai esatto
        pareggio = None
    else:
        pareggio = round(da - d_min * (a - da) / (d_max - d_min), 2)

    attuale = leggi_prezzo(prezzi, nome)
    conviene = "scenario 1" if differenza(tsp, vrp, prezzi, nome, attuale) < 0 else "scenario 2"
    return {
        "parametro": nome,
        "descrizione": analisi["descrizione"],
        "unita": analisi["unita"],
        "valore_attuale": attuale,
        "conviene_oggi": conviene,
        "pareggio": pareggio,
        "serie": serie,
    }


def analisi_sensibilita(tsp, vrp, prezzi, lista_analisi):
    return [analizza_prezzo(tsp, vrp, prezzi, analisi) for analisi in lista_analisi]
