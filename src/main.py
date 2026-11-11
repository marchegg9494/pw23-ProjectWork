"""
main.py – punto di avvio. Dalla cartella del progetto: python3 src/main.py

Legge e controlla i dati, risolve i due scenari, calcola i costi di un giro
e l'analisi di sensibilità sui prezzi di noleggio; poi stampa un riepilogo,
salva i risultati in output/risultati.json e disegna grafi e grafici in
docs/img.
"""

import json
import os

from istanza import carica_istanza
from tsp import risolvi_tsp
from vrp import risolvi_vrp, arrivi_scenario_2
from costi import calcola_costi, arrotonda
from sensibilita import analisi_sensibilita
from grafici import crea_disegni
from percorsi import descrivi_giro

CARTELLA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # la cartella del progetto


def stampa(istanza, tsp, vrp, costi, sensibilita):
    nodi, limite = istanza["nodi"], istanza["tempo_massimo_consegna"]
    arrivi_2 = arrivi_scenario_2(vrp)

    print("SCENARIO 1 - un furgone grande:", tsp["soluzioni_generate"], "giri provati")
    print("  ", descrivi_giro(tsp["percorso"], nodi))
    print(f"   {tsp['km']} km, {tsp['minuti']} minuti, {tsp['carico']} cassette")
    print()
    print("SCENARIO 2 - due furgoni piccoli:", vrp["soluzioni_generate"], "soluzioni generate,",
          vrp["soluzioni_scartate"], "scartate per la capacità,", vrp["soluzioni_ammissibili"], "ammissibili")
    for numero, v in enumerate(vrp["veicoli"], start=1):
        print(f"   furgone {numero}: {descrivi_giro(v['percorso'], nodi)}")
        print(f"              {v['km']} km, {v['minuti']} minuti, {v['carico']} cassette")
    print(f"   totale {vrp['km']} km e {vrp['minuti_totali']} minuti di lavoro; "
          f"consegne finite dopo {vrp['minuti_giro_piu_lungo']} minuti")
    print()
    print(f"MINUTI DALLA PARTENZA ALLA CONSEGNA (tempo massimo {limite})")
    print(f"   {'cliente':<20}{'scenario 1':>12}{'scenario 2':>12}")
    for c in istanza["clienti"]:
        print(f"   {nodi[c]['comune']:<20}{tsp['arrivi'][c]:>12.0f}{arrivi_2[c]:>12.0f}")
    print(f"   con un furgone solo, nel migliore dei 120 ordini l'ultimo cliente riceve la merce "
          f"dopo {tsp['minimo_ultimo_arrivo']:.0f} minuti")
    print()
    print("COSTO DI UN GIRO (euro, prezzi di listino)")
    print(f"   {'voce':<12}{'scenario 1':>12}{'scenario 2':>12}")
    for voce in ("noleggio", "carburante", "autista", "totale"):
        print(f"   {voce:<12}{costi['scenario_1'][voce]:>12.2f}{costi['scenario_2'][voce]:>12.2f}")
    differenza = costi["scenario_2"]["totale"] - costi["scenario_1"]["totale"]
    print(f"   lo scenario {'1' if differenza > 0 else '2'} costa {abs(differenza):.2f} euro in meno a giro")
    print()
    print("ANALISI DI SENSIBILITÀ")
    for a in sensibilita:
        print(f"   {a['descrizione']}: oggi {a['valore_attuale']} {a['unita']}, conviene lo {a['conviene_oggi']}; "
              f"pareggio a {a['pareggio']} {a['unita']}")
    print()


def main():
    istanza = carica_istanza(os.path.join(CARTELLA, "data"))
    tsp = risolvi_tsp(istanza)
    vrp = risolvi_vrp(istanza)
    costi = arrotonda(calcola_costi(tsp, vrp, istanza["prezzi"]))
    sensibilita = analisi_sensibilita(tsp, vrp, istanza["prezzi"], istanza["sensibilita"])
    stampa(istanza, tsp, vrp, costi, sensibilita)

    os.makedirs(os.path.join(CARTELLA, "output"), exist_ok=True)
    risultati = {
        "domande": {istanza["nodi"][c]["comune"]: istanza["domande"][c] for c in istanza["clienti"]},
        "scenario_1": tsp,
        "scenario_2": vrp,
        "costi": costi,
        "sensibilita": sensibilita,
    }
    with open(os.path.join(CARTELLA, "output", "risultati.json"), "w", encoding="utf-8") as f:
        json.dump(risultati, f, indent=2, ensure_ascii=False)
    crea_disegni(istanza, tsp, vrp, costi, sensibilita, os.path.join(CARTELLA, "docs", "img"))
    print("Risultati salvati in output/risultati.json, disegni in docs/img")


if __name__ == "__main__":
    main()
