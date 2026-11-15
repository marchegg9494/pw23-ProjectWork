"""
istanza.py – legge i dati della cartella data/ e controlla che rispettino le
condizioni della traccia prima di qualunque calcolo.
"""

import csv   # per leggere nodi.csv e distanze.csv riga per riga, usando i nomi delle colonne
import json   # per leggere parametri.json e trasformarlo in un dizionario Python
import os   # per costruire i percorsi dei file con os.path.join, validi sia su Mac sia su Windows

from domande import calcola_domande   # le cassette dei clienti si calcolano dagli abitanti, in domande.py

ID_DEPOSITO = 0   # costante: il deposito è sempre il nodo 0; la importa anche percorsi.py, così il numero è scritto in un posto solo


def carica_istanza(cartella_dati):   # restituisce l'istanza completa
    nodi = {}   # dizionario id -> dati del comune: dall'id che compare nelle tratte risalgo subito al comune
    with open(os.path.join(cartella_dati, "nodi.csv"), encoding="utf-8") as f:   # with chiude il file da solo; utf-8 per leggere bene gli accenti
        for riga in csv.DictReader(f):   # DictReader usa la prima riga come intestazione: ogni riga diventa un dizionario colonna -> testo
            nodi[int(riga["id"])] = {   # dal CSV arriva solo testo: l'id diventa intero per usarlo come chiave
                "comune": riga["comune"],   # serve per le stampe e i disegni
                "ruolo": riga["ruolo"],   # "deposito" oppure "cliente": serve per distinguere i nodi
                "abitanti": int(riga["abitanti"] or 0),   # il deposito ha la cella vuota: "" o vale 0
                "lat": float(riga["lat"]),   # coordinate dei municipi in gradi decimali: servono solo per disegnare i grafi
                "lon": float(riga["lon"]),
            }

    # Due matrici come dizionari annidati: km[da][a] e minuti[da][a].
    km, minuti = {}, {}   # dizionari e non liste: km[0][3] si legge direttamente "da 0 a 3"
    with open(os.path.join(cartella_dati, "distanze.csv"), encoding="utf-8") as f:   # stesso schema del file dei nodi
        for riga in csv.DictReader(f):   # colonne da, a, km, minuti
            da, a = int(riga["da"]), int(riga["a"])   # es. la riga del file distanze.csv è "0,1,4.8,11" dà km[0][1] = 4.8 e minuti[0][1] = 11
            km.setdefault(da, {})[a] = float(riga["km"])   # setdefault crea il dizionario interno la prima volta che incontra "da", poi lo riusa
            minuti.setdefault(da, {})[a] = float(riga["minuti"])   # andata e ritorno sono righe diverse: la matrice è asimmetrica

    with open(os.path.join(cartella_dati, "parametri.json"), encoding="utf-8") as f:
        parametri = json.load(f)   # json.load trasforma il file in un dizionario: capacità, tempi, prezzi e sensibilità

    istanza = {   # un unico dizionario con tutti i dati: gli altri moduli ricevono solo questo, già pronto
        "nodi": nodi,
        "clienti": sorted(i for i in nodi if nodi[i]["ruolo"] == "cliente"),   # lista ordinata degli id dei clienti: tsp.py e vrp.py ne fanno le permutazioni
        "km": km,   # matrice delle distanze: per i km del giro e il carburante
        "minuti": minuti,   # matrice dei tempi: per il criterio di scelta e gli arrivi
        "domande": calcola_domande(nodi, parametri["cassette_totali_giro"]),   # richiamo domande.py: cassette dagli abitanti, resti più grandi
        "capacita_grande": parametri["capacita_veicolo_grande"],   # cassette nel furgone grande
        "capacita_piccolo": parametri["capacita_veicolo_piccolo"],   # cassette in ciascuno dei due furgoni piccoli
        "tempo_scarico": parametri["tempo_scarico_minuti"],   # minuti di sosta da ogni cliente
        "tempo_massimo_consegna": parametri["tempo_massimo_consegna_minuti"],   # indicatore di servizio, non vincolo: non scarta soluzioni
        "prezzi": parametri["prezzi"],   # gasolio, autista, tariffe e consumi dei furgoni: li usa costi.py
        "sensibilita": parametri["sensibilita"],   # quali prezzi far variare, da quanto a quanto e con che passo
    }
    controlla_istanza(istanza)   # richiamo il controllo prima di restituire: con dati sbagliati il programma si ferma qui
    return istanza

"""
Controllo sui dai in input
"""
def controlla_istanza(istanza):   # non restituisce niente: o il controllo è ok oppure solleva un errore
    """Si ferma con un messaggio se mancano tratte o se le quantità non rispettano la traccia."""
    nodi, km = istanza["nodi"], istanza["km"]   # nomi brevi, per non ripetere istanza[...] nelle righe sotto
    totale = sum(istanza["domande"].values())   # values() dà le sole cassette, senza gli id: la somma è il carico di un giro
    q_grande, q_piccolo = istanza["capacita_grande"], istanza["capacita_piccolo"]
    errori = []   # raccolgo tutti gli errori in una struttura dati
    for da in nodi:   # due cicli annidati: tutte le coppie (da, a)
        for a in nodi:
            if da != a and a not in km.get(da, {}):   # se partenza ed arrivo sono in comuni diversi & la tratta non è nella matrice
                errori.append(f"manca la tratta da {da} a {a}")   # f-string: inserisce i numeri dei nodi nel messaggio
    if totale > q_grande:   # scenario 1: il furgone grande deve bastare da solo
        errori.append(f"il furgone grande ({q_grande} cassette) non basta per {totale} cassette")
    if totale <= q_piccolo:   # se ne basta uno, il secondo furgone è inutile e lo scenario 2 non ha senso
        errori.append(f"un furgone piccolo ({q_piccolo} cassette) basterebbe da solo: "
                      f"lo scenario 2 non userebbe due veicoli")
    if totale > 2 * q_piccolo:   # scenario 2: i due piccoli insieme devono bastare
        errori.append(f"due furgoni piccoli ({2 * q_piccolo} cassette) non bastano per {totale} cassette")
    if max(istanza["domande"].values()) > q_piccolo:   # un cliente non si divide tra due furgoni
        errori.append("un cliente chiede più cassette di quante ne entrano in un furgone piccolo")
    if errori:   # lista non vuota: almeno un problema
        raise ValueError("Dati non validi: " + "; ".join(errori))   # raise ferma il programma; join unisce i messaggi 
