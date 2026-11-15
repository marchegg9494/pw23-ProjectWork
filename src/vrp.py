"""
vrp.py – scenario 2, due furgoni piccoli identici che da soli non bastano a consegnare tutte le cassette.
È un problema di VRP: quali clienti assegnare ad ogni furgone, quale ordine assegnare a ciascun furgone,
no superamento capacità & somma dei due giri minima

Enumerazione completa: ogni ordine dei clienti viene tagliato in due pezzi,
uno per furgone, in tutti i punti possibili (120 ordini per 4 tagli = 480
soluzioni).
"""

from itertools import permutations   # come nello scenario 1: tutti gli ordini dei clienti

from percorsi import crea_giro, carico_giro, minuti_giro, dettagli_giro   # le stesse funzioni dello scenario 1, più carico_giro per la capacità


def risolvi_vrp(istanza):   # richiamata da main.py; restituisce i due giri scelti e i contatori delle soluzioni
    clienti, capacita = istanza["clienti"], istanza["capacita_piccolo"]   # i furgoni sono identici: basta una capacità
    migliore, miglior_valore = None, None   # migliore sarà una tupla (giro_a, giro_b): i due giri vanno scelti insieme
    generate, scartate = 0, 0   # contatori, per mostrare quante soluzioni ho controllato e quante non rispettano la capacità
    for sequenza in permutations(clienti):   # gli stessi 120 ordini dello scenario 1
        for taglio in range(1, len(clienti)):   # taglio = 1, 2, 3, 4 clienti al primo furgone; mai 0 o 5, altrimenti un furgone parte vuoto
            generate += 1   # lo stesso paio di giri può uscire più volte (es. furgoni scambiati): non cambia il migliore
            giro_a = crea_giro(sequenza[:taglio])   # [:taglio] prende i primi clienti: ordine 1-2-3-4-5, taglio 2 -> [0, 1, 2, 0]
            giro_b = crea_giro(sequenza[taglio:])   # [taglio:] prende tutti gli altri -> [0, 3, 4, 5, 0]
            if carico_giro(giro_a, istanza) > capacita or carico_giro(giro_b, istanza) > capacita:   # un solo furgone troppo carico --> la soluzione è da scartare
                scartate += 1
                continue   # passo al taglio successivo senza calcolare i minuti
            valore = minuti_giro(giro_a, istanza) + minuti_giro(giro_b, istanza)   # i minuti di lavoro dei due autisti, cioè quelli che concorrono ai costi
            if miglior_valore is None or valore < miglior_valore:   # stesso confronto dello scenario 1
                miglior_valore, migliore = valore, (giro_a, giro_b)

    if migliore is None:   # succederebbe solo se ogni divisione superasse la capacità
        raise ValueError("Nessuna soluzione con due veicoli rispetta la capacità.")

    veicoli = [dettagli_giro(giro, istanza) for giro in migliore]   # richiamo dettagli_giro su tutti e due i giri: una lista di due dizionari
    return {   # dizionario con nomi parlanti, che viene salvato così nel JSON
        "veicoli": veicoli,
        "km": round(veicoli[0]["km"] + veicoli[1]["km"], 1),   # km dei due furgoni insieme, per il confronto con lo scenario 1
        "minuti_totali": veicoli[0]["minuti"] + veicoli[1]["minuti"],   # minuti pagati ai due autisti
        "minuti_giro_piu_lungo": max(veicoli[0]["minuti"], veicoli[1]["minuti"]),   # partono insieme: le consegne finiscono con il giro più lungo
        "soluzioni_generate": generate,
        "soluzioni_scartate": scartate,
        "soluzioni_ammissibili": generate - scartate,   # quelle che rispettano la capacità
    }


def arrivi_scenario_2(vrp):   # richiamata da main.py e da grafici.py
    """Gli arrivi dei due furgoni in un solo dizionario cliente -> minuti."""
    arrivi = {}
    for veicolo in vrp["veicoli"]:   # i due furgoni
        arrivi.update(veicolo["arrivi"])   # update copia le coppie cliente -> minuti; ogni cliente sta in un solo giro, nessuno viene sovrascritto
    return arrivi
