"""
vrp.py – scenario 2, due furgoni piccoli identici che da soli non bastano.
È un problema di instradamento con vincolo di capacità (VRP): quali clienti
dare a ciascun furgone e in che ordine, senza superare la capacità, con la
somma dei due giri minima.

Enumerazione completa: ogni ordine dei clienti viene tagliato in due pezzi,
uno per furgone, in tutti i punti possibili (120 ordini per 4 tagli = 480
soluzioni).
"""

from itertools import permutations

from percorsi import crea_giro, carico_giro, minuti_giro, dettagli_giro


def risolvi_vrp(istanza):
    clienti, capacita = istanza["clienti"], istanza["capacita_piccolo"]
    migliore, miglior_valore = None, None
    generate, scartate = 0, 0
    for sequenza in permutations(clienti):
        for taglio in range(1, len(clienti)):   # mai agli estremi, altrimenti un furgone parte vuoto
            generate += 1
            giro_a = crea_giro(sequenza[:taglio])
            giro_b = crea_giro(sequenza[taglio:])
            if carico_giro(giro_a, istanza) > capacita or carico_giro(giro_b, istanza) > capacita:   # un solo furgone troppo carico e la soluzione è da scartare
                scartate += 1
                continue
            valore = minuti_giro(giro_a, istanza) + minuti_giro(giro_b, istanza)
            if miglior_valore is None or valore < miglior_valore:
                miglior_valore, migliore = valore, (giro_a, giro_b)

    if migliore is None:
        raise ValueError("Nessuna soluzione con due veicoli rispetta la capacità.")

    veicoli = [dettagli_giro(giro, istanza) for giro in migliore]
    return {
        "veicoli": veicoli,
        "km": round(veicoli[0]["km"] + veicoli[1]["km"], 1),
        "minuti_totali": veicoli[0]["minuti"] + veicoli[1]["minuti"],
        "minuti_giro_piu_lungo": max(veicoli[0]["minuti"], veicoli[1]["minuti"]),
        "soluzioni_generate": generate,
        "soluzioni_scartate": scartate,
        "soluzioni_ammissibili": generate - scartate,
    }


def arrivi_scenario_2(vrp):
    """Gli arrivi dei due furgoni in un solo dizionario cliente -> minuti."""
    arrivi = {}
    for veicolo in vrp["veicoli"]:
        arrivi.update(veicolo["arrivi"])
    return arrivi
