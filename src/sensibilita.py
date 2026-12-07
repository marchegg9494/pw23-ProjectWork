"""
sensibilita.py – analisi di sensibilità sui prezzi unitari.

Il confronto tra i due scenari viene ripetuto facendo variare un solo prezzo
unitario alla volta (quelli elencati in parametri.json: i due noleggi, il
gasolio e il costo orario dell'autista), mentre gli altri restano ai valori
attuali. I percorsi non vengono ricalcolati: il prezzo
modifica il costo di un giro, non i km né i minuti.

Per ogni prezzo p si calcola la differenza
    D(p) = costo scenario 1 - costo scenario 2.
Se D(p) > 0 conviene lo scenario 2, se D(p) < 0 lo scenario 1. Il punto di
pareggio p* è il prezzo per cui D(p*) = 0, cioè i due scenari costano uguale.

Ogni voce di costo dipende in modo lineare dal proprio prezzo, quindi D(p) è
una retta e bastano i suoi valori agli estremi dell'intervallo per trovare
dove si annulla:
    p* = p_min - D(p_min) · (p_max - p_min) / (D(p_max) - D(p_min)).
Esempio: D(20) = -10 e D(80) = +20 danno p* = 20 + 10 · 60 / 30 = 40.

La stessa formula vale anche quando p* cade fuori dall'intervallo provato:
in quel caso, dentro l'intervallo, conviene sempre lo stesso scenario, e p*
dice quanto il prezzo dovrebbe cambiare per ribaltare il risultato (a volte
un valore impossibile, per esempio negativo).
"""

import copy   # mi serve copy.deepcopy per cambiare un prezzo su una copia, senza toccare i prezzi veri

from costi import calcola_costi   # riuso lo stesso calcolo dei costi: i numeri coincidono con quelli del confronto principale


def leggi_prezzo(prezzi, nome):   # richiamata da analizza_prezzo per sapere il prezzo corrente
    """"veicolo_piccolo.tariffa_giornaliera" indica un prezzo dentro il dizionario del veicolo."""
    if "." in nome:   # il punto separa il furgone dal campo
        veicolo, campo = nome.split(".")   # split divide il testo sul punto: "veicolo_piccolo" e "tariffa_giornaliera"
        return prezzi[veicolo][campo]   # due livelli: prima il furgone, poi il prezzo
    return prezzi[nome]   # prezzo comune ai due scenari, come il gasolio


def costi_con_prezzo(tsp, vrp, prezzi, nome, valore):   # richiamata per ogni punto del grafico e da differenza
    """Costi dei due scenari con un solo prezzo cambiato, su una copia per non toccare l'originale."""
    prova = copy.deepcopy(prezzi)   # deepcopy e non copy: i prezzi dei furgoni sono dizionari dentro il dizionario
    if "." in nome:   # stessa logica di leggi_prezzo, ma qui scrivo invece di leggere
        veicolo, campo = nome.split(".")
        prova[veicolo][campo] = valore   # cambio solo questo prezzo, gli altri restano quelli di oggi
    else:
        prova[nome] = valore
    return calcola_costi(tsp, vrp, prova)   # richiamo calcola_costi: stessi giri, prezzi diversi


def differenza(tsp, vrp, prezzi, nome, valore):   # è la D(p) della formula in cima al file
    costi = costi_con_prezzo(tsp, vrp, prezzi, nome, valore)   # richiamo il calcolo dei costi con quel prezzo
    return costi["scenario_1"]["totale"] - costi["scenario_2"]["totale"]   # negativa quando costa meno lo scenario 1


def analizza_prezzo(tsp, vrp, prezzi, analisi):   # richiamata una volta per prezzo; analisi è un elemento della lista "sensibilita" di parametri.json
    nome, da, a, passo = analisi["parametro"], analisi["da"], analisi["a"], analisi["passo"]   # quale prezzo, da quanto a quanto, ogni quanto

    serie = []   # lista dei punti dei grafici, in ordine di prezzo
    for i in range(round((a - da) / passo) + 1):   # es. da 20 a 80 con passo 2: (80 - 20) / 2 + 1 = 31 punti, estremi compresi
        valore = round(da + i * passo, 4)   # calcolato da capo: sommando il passo i decimali sbaglierebbero ES: (0,1 + 0,2 = 0,30000000000004)
        costi = costi_con_prezzo(tsp, vrp, prezzi, nome, valore)   # richiamo il calcolo con quel prezzo
        serie.append({"valore": valore,   # un dizionario per punto: il prezzo e il costo dei due scenari
                      "scenario_1": round(costi["scenario_1"]["totale"], 2),   # ai centesimi, solo per il disegno
                      "scenario_2": round(costi["scenario_2"]["totale"], 2)})

    d_min = differenza(tsp, vrp, prezzi, nome, da)   # D al prezzo più basso dell'intervallo
    d_max = differenza(tsp, vrp, prezzi, nome, a)   # D al prezzo più alto
    if abs(d_max - d_min) < 1e-9:   # rette parallele, nessun pareggio; niente == perché coi decimali non torna mai esatto
        pareggio = None   # None: il grafico non disegna la linea del pareggio
    else:
        pareggio = round(da - d_min * (a - da) / (d_max - d_min), 2)   # la formula in cima al file; es. D(20) = -10, D(80) = +20: 20 + 10 · 60 / 30 = 40
    nell_intervallo = pareggio is not None and da <= pareggio <= a   # True se le due rette si incrociano dentro il grafico; es. intervallo 20-80: 40 sì, 500 no

    attuale = leggi_prezzo(prezzi, nome)   # richiamo leggi_prezzo: il prezzo di listino di oggi
    conviene = "scenario 1" if differenza(tsp, vrp, prezzi, nome, attuale) < 0 else "scenario 2"   # quale costa meno con il prezzo di oggi
    return {   # dizionario che main.py stampa e grafici.py disegna
        "parametro": nome,
        "descrizione": analisi["descrizione"],
        "unita": analisi["unita"],
        "valore_attuale": attuale,
        "conviene_oggi": conviene,
        "pareggio": pareggio,
        "pareggio_nell_intervallo": nell_intervallo,   # serve al grafico e alla stampa per dire se il pareggio si vede o no
        "serie": serie,
    }


def analisi_sensibilita(tsp, vrp, prezzi, lista_analisi):   # richiamata da main.py
    return [analizza_prezzo(tsp, vrp, prezzi, analisi) for analisi in lista_analisi]   # un'analisi per ogni prezzo elencato in parametri.json
