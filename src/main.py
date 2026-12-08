"""
main.py – punto di avvio. Dalla cartella del progetto: python3 src/main.py

Legge e controlla i dati, risolve i due scenari, calcola i costi di un giro
e l'analisi di sensibilità sui prezzi unitari (noleggi, gasolio, autista);
poi stampa un riepilogo, salva i risultati in output/risultati.json,
disegna grafi e grafici in docs/img e scrive la pagina docs/index.html.
"""

import json   # per salvare i risultati in un file
import os   # per i percorsi delle cartelle

# Prendo da ogni modulo le funzioni che mi servono
from istanza import carica_istanza
from tsp import risolvi_tsp
from vrp import risolvi_vrp, arrivi_scenario_2
from costi import calcola_costi, arrotonda
from sensibilita import analisi_sensibilita
from grafici import crea_disegni
from pagina import genera_pagina
from percorsi import descrivi_giro

CARTELLA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # la cartella del progetto
PAGINA_ONLINE = "https://marchegg9494.github.io/pw23-ProjectWork/"   # pagina con i risultati su GitHub Pages
ROSSO, NORMALE = "\033[31m", "\033[0m"   # codici ANSI per colorare il link nel terminale


def stampa(istanza, tsp, vrp, costi, sensibilita):
    """Scrive a terminale il riepilogo dei risultati."""
    nodi, limite = istanza["nodi"], istanza["tempo_massimo_consegna"]
    arrivi_2 = arrivi_scenario_2(vrp)   # gli arrivi dei due furgoni in un solo dizionario

    # Scenario 1: il giro migliore del furgone grande
    print("SCENARIO 1 - un furgone grande:", tsp["soluzioni_generate"], "giri provati")
    print("  ", descrivi_giro(tsp["percorso"], nodi))
    print(f"   {tsp['km']} km, {tsp['minuti']} minuti, {tsp['carico']} cassette")
    print()

    # Scenario 2: i due giri dei furgoni piccoli
    print("SCENARIO 2 - due furgoni piccoli:", vrp["soluzioni_generate"], "soluzioni generate,",
          vrp["soluzioni_scartate"], "scartate per la capacità,", vrp["soluzioni_ammissibili"], "ammissibili")
    for numero, v in enumerate(vrp["veicoli"], start=1):   # numero parte da 1: furgone 1 e furgone 2
        print(f"   furgone {numero}: {descrivi_giro(v['percorso'], nodi)}")
        print(f"              {v['km']} km, {v['minuti']} minuti, {v['carico']} cassette")
    print(f"   totale {vrp['km']} km e {vrp['minuti_totali']} minuti di lavoro; "
          f"consegne finite dopo {vrp['minuti_giro_piu_lungo']} minuti")
    print()

    # Tempi: dopo quanti minuti ogni cliente riceve la merce, nei due scenari
    print(f"MINUTI DALLA PARTENZA ALLA CONSEGNA (tempo massimo {limite})")
    print(f"   {'cliente':<20}{'scenario 1':>12}{'scenario 2':>12}")   # colonne a larghezza fissa
    for c in istanza["clienti"]:
        print(f"   {nodi[c]['comune']:<20}{tsp['arrivi'][c]:>12.0f}{arrivi_2[c]:>12.0f}")
    print(f"   con un furgone solo, nel migliore dei 120 ordini l'ultimo cliente riceve la merce "
          f"dopo {tsp['minimo_ultimo_arrivo']:.0f} minuti")
    print()

    # Costi: le tre voci e il totale, poi quale scenario costa meno
    print("COSTO DI UN GIRO (euro, prezzi di listino)")
    print(f"   {'voce':<12}{'scenario 1':>12}{'scenario 2':>12}")
    for voce in ("noleggio", "carburante", "autista", "totale"):
        print(f"   {voce:<12}{costi['scenario_1'][voce]:>12.2f}{costi['scenario_2'][voce]:>12.2f}")
    differenza = costi["scenario_2"]["totale"] - costi["scenario_1"]["totale"]
    print(f"   lo scenario {'1' if differenza > 0 else '2'} costa {abs(differenza):.2f} euro in meno a giro")
    print()

    # Sensibilità: prezzo di oggi e punto di pareggio di ogni prezzo
    print("ANALISI DI SENSIBILITÀ")
    for a in sensibilita:
        nota = "" if a["pareggio_nell_intervallo"] else " (fuori dall'intervallo provato)"   # es. un gasolio a 100 euro al litro non è realistico
        print(f"   {a['descrizione']}: oggi {a['valore_attuale']} {a['unita']}, conviene lo {a['conviene_oggi']}; "
              f"pareggio a {a['pareggio']} {a['unita']}{nota}")
    print()


def main():
    # 1. Leggo e controllo i dati della cartella data/
    istanza = carica_istanza(os.path.join(CARTELLA, "data"))

    # 2. Risolvo i due scenari
    tsp = risolvi_tsp(istanza)   # un furgone grande
    vrp = risolvi_vrp(istanza)   # due furgoni piccoli

    # 3. Calcolo i costi di un giro e l'analisi di sensibilità
    costi = arrotonda(calcola_costi(tsp, vrp, istanza["prezzi"]))
    sensibilita = analisi_sensibilita(tsp, vrp, istanza["prezzi"], istanza["sensibilita"])

    # 4. Stampo il riepilogo
    stampa(istanza, tsp, vrp, costi, sensibilita)

    # 5. Salvo tutti i risultati in output/risultati.json
    os.makedirs(os.path.join(CARTELLA, "output"), exist_ok=True)   # creo la cartella se non c'è
    risultati = {
        "domande": {istanza["nodi"][c]["comune"]: istanza["domande"][c] for c in istanza["clienti"]},
        "scenario_1": tsp,
        "scenario_2": vrp,
        "costi": costi,
        "sensibilita": sensibilita,
    }
    with open(os.path.join(CARTELLA, "output", "risultati.json"), "w", encoding="utf-8") as f:
        json.dump(risultati, f, indent=2, ensure_ascii=False)

    # 6. Disegno grafi e grafici per la pagina HTML
    crea_disegni(istanza, tsp, vrp, costi, sensibilita, os.path.join(CARTELLA, "docs", "img"))

    # 7. Scrivo la pagina HTML: il modello src/modello_pagina.html con i numeri di questa esecuzione
    genera_pagina(istanza, tsp, vrp, costi, sensibilita, os.path.join(CARTELLA, "docs"))

    print("Risultati salvati in output/risultati.json, disegni in docs/img, pagina in docs/index.html")
    print(f"{ROSSO}Pagina con i risultati: {PAGINA_ONLINE}{NORMALE}")
    print()
    print("Marco Giani - L31 Unipegaso")


# Il programma parte da qui
if __name__ == "__main__":
    main()
