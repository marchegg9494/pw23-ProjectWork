"""
tsp.py – scenario 1, un furgone grande che porta tutto. È il problema del
commesso viaggiatore: si provano tutti gli ordini di visita dei clienti
(n! = 120 con 5 clienti) e si tiene il giro con meno minuti. Si registra anche
il miglior arrivo all'ultimo cliente tra tutti gli ordini, per sapere se con
un furgone solo il tempo massimo di consegna sia rispettabile.
"""

from itertools import permutations

from percorsi import crea_giro, minuti_giro, arrivi_giro, dettagli_giro


def risolvi_tsp(istanza):
    migliore, miglior_valore, minimo_ultimo_arrivo = None, None, None
    generate = 0
    for sequenza in permutations(istanza["clienti"]):   # provo tutti gli ordini, 5! = 120
        giro = crea_giro(sequenza)
        generate += 1
        valore = minuti_giro(giro, istanza)
        if miglior_valore is None or valore < miglior_valore:
            miglior_valore, migliore = valore, giro
        ultimo = max(arrivi_giro(giro, istanza).values())
        if minimo_ultimo_arrivo is None or ultimo < minimo_ultimo_arrivo:
            minimo_ultimo_arrivo = ultimo

    risultato = dettagli_giro(migliore, istanza)
    risultato["soluzioni_generate"] = generate
    risultato["minimo_ultimo_arrivo"] = minimo_ultimo_arrivo
    return risultato
