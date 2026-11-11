"""
costi.py – costo di un giro nei due scenari. Le voci sono le tre che cambiano
tra un furgone grande e due piccoli: il noleggio a giornata (prodotto
stagionale, si paga solo nei giorni di consegna), il carburante dai km e dal
consumo dichiarato, l'autista dalla durata del giro. Nello scenario 2, noleggi
e autisti sono due. Prezzi di listino, in data/parametri.json.
"""


def costo_giro(km, minuti, veicolo, prezzi):
    noleggio = veicolo["tariffa_giornaliera"]
    carburante = km * veicolo["consumo_l_100km"] / 100 * prezzi["prezzo_gasolio_eur_l"]
    autista = minuti / 60 * prezzi["costo_orario_autista"]   # la tariffa è all'ora, il giro è in minuti
    return {"noleggio": noleggio, "carburante": carburante, "autista": autista,
            "totale": noleggio + carburante + autista}


def calcola_costi(tsp, vrp, prezzi):
    """Scenario 1: il giro del furgone grande. Scenario 2: somma, voce per voce, dei due furgoni piccoli."""
    # Se un giro superasse i km compresi nella tariffa il modello non varrebbe più.
    for giro, veicolo in [(tsp, "veicolo_grande")] + [(v, "veicolo_piccolo") for v in vrp["veicoli"]]:
        if giro["km"] > prezzi[veicolo]["km_inclusi_giorno"]:
            raise ValueError("Un giro supera i km inclusi nel noleggio giornaliero.")

    scenario_1 = costo_giro(tsp["km"], tsp["minuti"], prezzi["veicolo_grande"], prezzi)
    scenario_2 = {"noleggio": 0, "carburante": 0, "autista": 0, "totale": 0}
    for veicolo in vrp["veicoli"]:
        costi = costo_giro(veicolo["km"], veicolo["minuti"], prezzi["veicolo_piccolo"], prezzi)
        for voce in scenario_2:
            scenario_2[voce] += costi[voce]
    return {"scenario_1": scenario_1, "scenario_2": scenario_2}


def arrotonda(costi):
    """Voci ai centesimi; il totale è la somma delle voci arrotondate, come in una fattura."""
    risultato = {}
    for scenario, voci in costi.items():
        tonde = {voce: round(valore, 2) for voce, valore in voci.items() if voce != "totale"}
        tonde["totale"] = round(sum(tonde.values()), 2)
        risultato[scenario] = tonde
    return risultato
