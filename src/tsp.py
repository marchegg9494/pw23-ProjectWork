"""
tsp.py – scenario 1, un furgone grande che porta tutto. È il problema del
commesso viaggiatore: si provano tutti gli ordini di visita dei clienti
(n! = 120 con 5 clienti) e si tiene il giro con meno minuti. Si valuta anche il tempo 
massimo di consegna in questo scenario
"""

from itertools import permutations   # genera tutti gli ordini possibili dei clienti, senza scriverli a mano e senza ripeterne nessuno

from percorsi import crea_giro, minuti_giro, arrivi_giro, dettagli_giro   # le funzioni sui giri stanno in percorsi.py perché servono anche a vrp.py


def risolvi_tsp(istanza):   # richiamata da main.py; restituisce il giro migliore con i suoi dettagli
    migliore, miglior_valore, minimo_ultimo_arrivo = None, None, None   # None = nessun valore ancora: il primo giro provato diventa subito il migliore
    generate = 0   # contatore, per controllare che li ho provati tutti
    for sequenza in permutations(istanza["clienti"]):   # ogni sequenza è una tupla, es. (3, 4, 1, 2, 5)
        giro = crea_giro(sequenza)   # richiamo crea_giro: aggiungo il deposito in testa e in coda
        generate += 1
        valore = minuti_giro(giro, istanza)   # criterio: i minuti
        if miglior_valore is None or valore < miglior_valore:   # None solo al primo giro; con < a parità resta il primo trovato
            miglior_valore, migliore = valore, giro   # aggiorno il record: tengo sia il valore sia il giro
        ultimo = max(arrivi_giro(giro, istanza).values())   # richiamo arrivi_giro e prendo il valore più alto, cioè l'arrivo all'ultimo cliente
        if minimo_ultimo_arrivo is None or ultimo < minimo_ultimo_arrivo:   # se anche il minimo supera il limite, nessun ordine lo rispetta
            minimo_ultimo_arrivo = ultimo

    risultato = dettagli_giro(migliore, istanza)   # richiamo dettagli_giro solo sul giro scelto: km, minuti, carico, arrivi
    risultato["soluzioni_generate"] = generate   # aggiungo al dizionario quanti giri ho provato, per mostrarlo
    risultato["minimo_ultimo_arrivo"] = minimo_ultimo_arrivo   # e il miglior arrivo all'ultimo cliente, da confrontare con il tempo massimo
    return risultato
