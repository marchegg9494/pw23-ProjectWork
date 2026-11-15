"""
costi.py – costo di un giro nei due scenari. Le voci che cambiano tra gli scenari sono:
il noleggio a giornata (prodotto stagionale, si paga solo nei giorni di consegna), il carburante dai km percorsi e dal
consumo dichiarato, l'autista dalla durata del giro. Nello scenario 2, noleggi
e autisti sono da considerarsi doppi. Prezzi di listino in data/parametri.json.
"""


def costo_giro(km, minuti, veicolo, prezzi):   # richiamata per ogni furgone; veicolo è il dizionario del furgone (tariffa, consumo), prezzi quello generale
    noleggio = veicolo["tariffa_giornaliera"]   # fisso: si paga la giornata intera, qualunque sia la lunghezza del giro
    carburante = km * veicolo["consumo_l_100km"] / 100 * prezzi["prezzo_gasolio_eur_l"]   # litri = km × consumo / 100, poi × prezzo: es. 30 km a 7 l/100 km = 2,1 l, a 2 €/l = 4,20 €
    autista = minuti / 60 * prezzi["costo_orario_autista"]   # la tariffa è all'ora, il giro è in minuti: es. 90 min a 24 €/h = 36 €
    return {"noleggio": noleggio, "carburante": carburante, "autista": autista,   # dizionario con una chiave per voce: lo scenario 2 le somma con un ciclo
            "totale": noleggio + carburante + autista}   # valori non ancora arrotondati: si arrotonda solo alla fine


def calcola_costi(tsp, vrp, prezzi):   # richiamata da main.py e da sensibilita.py, che le passa prezzi modificati
    """Scenario 1: il giro del furgone grande. Scenario 2: somma, voce per voce, dei due furgoni piccoli."""
    # Se un giro superasse i km compresi nella tariffa il modello non varrebbe più.
    for giro, veicolo in [(tsp, "veicolo_grande")] + [(v, "veicolo_piccolo") for v in vrp["veicoli"]]:   # lista di coppie (giro, furgone): il giro grande e i due piccoli
        if giro["km"] > prezzi[veicolo]["km_inclusi_giorno"]:   # oltre i km inclusi si pagherebbe un extra che il modello non conta
            raise ValueError("Un giro supera i km inclusi nel noleggio giornaliero.")

    scenario_1 = costo_giro(tsp["km"], tsp["minuti"], prezzi["veicolo_grande"], prezzi)   # richiamo costo_giro con il giro del TSP e il furgone grande
    scenario_2 = {"noleggio": 0, "carburante": 0, "autista": 0, "totale": 0}   # contatori a zero, uno per voce
    for veicolo in vrp["veicoli"]:   # i due furgoni piccoli
        costi = costo_giro(veicolo["km"], veicolo["minuti"], prezzi["veicolo_piccolo"], prezzi)   # stessa funzione, con il furgone piccolo
        for voce in scenario_2:   # scorre le chiavi: noleggio, carburante, autista, totale
            scenario_2[voce] += costi[voce]   # due noleggi, due autisti, il carburante dei due giri
    return {"scenario_1": scenario_1, "scenario_2": scenario_2}   # stesse chiavi nei due scenari: si confrontano voce per voce


def arrotonda(costi):   # richiamata da main.py: i valori arrotondati servono per la stampa, il JSON e i grafici
    """Voci al centesimo; il totale è la somma delle voci arrotondate"""
    risultato = {}   # dizionario nuovo: quello ricevuto resta com'era
    for scenario, voci in costi.items():   # items() dà chiave e valore insieme: "scenario_1" e il dizionario delle sue voci
        tonde = {voce: round(valore, 2) for voce, valore in voci.items() if voce != "totale"}   # arrotondo ogni voce tranne il totale: es. 10,004 diventa 10,00
        tonde["totale"] = round(sum(tonde.values()), 2)   # 10,004 + 5,004 + 3,004 darebbe 18,01; le voci stampate sommano 18,00
        risultato[scenario] = tonde
    return risultato
