"""
istanza.py – legge i dati della cartella data/ e controlla che rispettino le
condizioni della traccia prima di qualunque calcolo.
"""

import csv
import json
import os

from domande import calcola_domande

ID_DEPOSITO = 0


def carica_istanza(cartella_dati):
    nodi = {}
    with open(os.path.join(cartella_dati, "nodi.csv"), encoding="utf-8") as f:
        for riga in csv.DictReader(f):
            nodi[int(riga["id"])] = {
                "comune": riga["comune"],
                "ruolo": riga["ruolo"],
                "abitanti": int(riga["abitanti"] or 0),
                "lat": float(riga["lat"]),
                "lon": float(riga["lon"]),
            }

    # Due matrici come dizionari annidati: km[da][a] e minuti[da][a].
    km, minuti = {}, {}
    with open(os.path.join(cartella_dati, "distanze.csv"), encoding="utf-8") as f:
        for riga in csv.DictReader(f):
            da, a = int(riga["da"]), int(riga["a"])
            km.setdefault(da, {})[a] = float(riga["km"])   # la prima volta che incontro un nodo creo la sua riga
            minuti.setdefault(da, {})[a] = float(riga["minuti"])

    with open(os.path.join(cartella_dati, "parametri.json"), encoding="utf-8") as f:
        parametri = json.load(f)

    istanza = {
        "nodi": nodi,
        "clienti": sorted(i for i in nodi if nodi[i]["ruolo"] == "cliente"),
        "km": km,
        "minuti": minuti,
        "domande": calcola_domande(nodi, parametri["cassette_totali_giro"]),   # dagli abitanti, resti più grandi
        "capacita_grande": parametri["capacita_veicolo_grande"],
        "capacita_piccolo": parametri["capacita_veicolo_piccolo"],
        "tempo_scarico": parametri["tempo_scarico_minuti"],
        "tempo_massimo_consegna": parametri["tempo_massimo_consegna_minuti"],
        "prezzi": parametri["prezzi"],
        "sensibilita": parametri["sensibilita"],
    }
    controlla_istanza(istanza)
    return istanza


def controlla_istanza(istanza):
    """Si ferma con un messaggio se mancano tratte o se le quantità non rispettano la traccia."""
    nodi, km = istanza["nodi"], istanza["km"]
    totale = sum(istanza["domande"].values())
    q_grande, q_piccolo = istanza["capacita_grande"], istanza["capacita_piccolo"]
    errori = []
    for da in nodi:
        for a in nodi:
            if da != a and a not in km.get(da, {}):
                errori.append(f"manca la tratta da {da} a {a}")
    if totale > q_grande:
        errori.append(f"il furgone grande ({q_grande} cassette) non basta per {totale} cassette")
    if totale <= q_piccolo:   # se ne basta uno, il secondo furgone è inutile e lo scenario 2 non ha senso
        errori.append(f"un furgone piccolo ({q_piccolo} cassette) basterebbe da solo: "
                      f"lo scenario 2 non userebbe due veicoli")
    if totale > 2 * q_piccolo:
        errori.append(f"due furgoni piccoli ({2 * q_piccolo} cassette) non bastano per {totale} cassette")
    if max(istanza["domande"].values()) > q_piccolo:
        errori.append("un cliente chiede più cassette di quante ne entrano in un furgone piccolo")
    if errori:
        raise ValueError("Dati non validi: " + "; ".join(errori))
