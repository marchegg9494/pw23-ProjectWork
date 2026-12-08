"""
pagina.py – scrive la pagina docs/index.html con i risultati del programma.

Inizialmente la pagina HTML era scritta a mani ed i numeri andavano
ricopiati da output/risultati.json. Quella pagina è diventata il modello
src/modello_pagina.html: il testo è rimasto lo stesso, ma al posto di ogni
numero c'è un segnaposto, per esempio $totale_1 per il costo dello scenario 1.
Qui Python calcola il valore di ogni segnaposto e le righe delle tabelle, poi
string.Template li inserisce nel modello. Così, a ogni esecuzione di main.py,
numeri, tabelle e grafici vengono dagli stessi calcoli e restano allineati.
"""

import html   # html.escape protegge i caratteri speciali (<, >, &) dei testi che arrivano dai file di dati
import json   # json.dumps scrive i dati dei giri in una forma che il JavaScript della pagina legge così com'è
import os   # per comporre i percorsi del modello e della pagina
from string import Template   # sostituisce i segnaposti $nome di un testo con i valori di un dizionario

from grafici import virgola   # la stessa funzione dei grafici: numeri con la virgola, es. 4.8 diventa "4,8"
from percorsi import descrivi_giro   # la stessa descrizione dei giri usata nella stampa a terminale
from sensibilita import leggi_prezzo   # il prezzo di oggi a partire dal nome scritto in parametri.json
from vrp import arrivi_scenario_2   # gli arrivi dei due furgoni piccoli in un solo dizionario

MODELLO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modello_pagina.html")   # il modello sta accanto a questo file, in src/


def con_segno(valore):   # per le differenze tra i due scenari: es. 3.5 diventa "+3,50", -1 diventa "-1,00"
    return ("+" if valore >= 0 else "") + virgola(valore, 2)   # il meno c'è già nei numeri negativi, il più lo aggiungo io


def riga(celle):   # una riga di tabella HTML a partire da una lista di celle
    return "    <tr>" + "".join(f"<td>{cella}</td>" for cella in celle) + "</tr>"   # es. ["a", 1] diventa <tr><td>a</td><td>1</td></tr>


def righe(lista):   # più righe, una sotto l'altra, da inserire dentro <tbody> nel modello
    return "\n".join(riga(celle) for celle in lista)


def grassetto(testo):
    return f"<strong>{testo}</strong>"


def testo(valore):   # un testo che arriva dai dati (comuni, modelli, descrizioni), protetto per l'HTML
    return html.escape(valore, quote=False)   # quote=False: l'apostrofo di "dell'autista" resta com'è, nel testo non crea problemi


def comune(nodi, n):   # il nome di un comune
    return testo(nodi[n]["comune"])


def entro_limite(arrivi, limite):   # quanti clienti ricevono la merce entro il tempo massimo
    return sum(1 for minuti in arrivi.values() if minuti <= limite)   # es. arrivi 20, 50, 70 e limite 60 danno 2


def condizione(analisi):   # la frase della colonna "Condizione di convenienza": l'unico testo che dipende dai risultati
    p, oggi, unita = analisi["pareggio"], analisi["valore_attuale"], analisi["unita"]
    altro = "scenario 2" if analisi["conviene_oggi"] == "scenario 1" else "scenario 1"   # quello che oggi non conviene
    if p is None or p <= 0:   # nessun pareggio, oppure un prezzo nullo o negativo: impossibile
        return f"Nessun pareggio con prezzi positivi: conviene sempre lo {analisi['conviene_oggi']}"
    verso = "scende sotto" if p < oggi else "sale oltre"   # da che parte bisogna spostarsi per arrivare al pareggio
    if not analisi["pareggio_nell_intervallo"]:   # pareggio lontanissimo dai valori provati: la percentuale non direbbe nulla
        verso = verso.replace("scende", "scendesse").replace("sale", "salisse")   # condizionale: è un'ipotesi lontana dalla realtà
        return f"Lo {altro} converrebbe solo se il prezzo {verso} {virgola(p, 2)} {unita}, valore irrealistico"
    variazione = (p - oggi) / oggi * 100   # di quanto dovrebbe cambiare il prezzo, in percentuale: es. da 50 a 40 è −20 %
    return f"Lo {altro} conviene se il prezzo {verso} {virgola(p, 2)} {unita} ({'+' if variazione > 0 else ''}{virgola(variazione)} %)"


def cursori(istanza):   # un cursore per ogni prezzo elencato in parametri.json, già fermo sul prezzo di oggi
    blocchi = []
    for analisi in istanza["sensibilita"]:   # stessi prezzi e stessi intervalli dei grafici di sensibilità
        nome = analisi["parametro"].split(".")[0]   # es. "veicolo_piccolo": diventa l'id del cursore, che script.js cerca per nome
        oggi = leggi_prezzo(istanza["prezzi"], analisi["parametro"])
        decimali = 3 if oggi < 10 else 2   # il gasolio si muove al millesimo, gli altri prezzi al centesimo
        blocchi.append(
            f'  <div class="prezzo">\n'
            f'    <label for="{nome}">{testo(analisi["descrizione"])}</label>\n'
            f'    <output id="valore_{nome}">{virgola(oggi, decimali)} {analisi["unita"]}</output>\n'   # il valore scritto accanto al cursore
            f'    <input type="range" id="{nome}" min="{analisi["da"]}" max="{analisi["a"]}" step="{10 ** -decimali}" '   # es. 10 ** -2 = 0.01
            f'value="{oggi}" data-decimali="{decimali}" data-unita="{analisi["unita"]}">\n'   # data-: informazioni in più che script.js legge dal cursore
            f'  </div>')
    return "\n".join(blocchi)


def dati_giri(tsp, vrp, prezzi):   # i numeri dei due scenari che servono al JavaScript per rifare il conto con altri prezzi
    giri = [
        {"furgoni": 1, "km": tsp["km"], "minuti": tsp["minuti"],
         "consumo": prezzi["veicolo_grande"]["consumo_l_100km"], "noleggio": "veicolo_grande"},
        {"furgoni": len(vrp["veicoli"]), "km": vrp["km"], "minuti": vrp["minuti_totali"],   # i due furgoni piccoli consumano uguale: bastano i km e i minuti totali
         "consumo": prezzi["veicolo_piccolo"]["consumo_l_100km"], "noleggio": "veicolo_piccolo"},   # "noleggio": l'id del cursore con la tariffa di quel furgone
    ]
    return json.dumps(giri)   # es. [{"furgoni": 1, "km": 30.0, ...}]: è già scritto come un elenco JavaScript


def tabelle(istanza, tsp, vrp, costi, sensibilita):   # le righe delle tabelle: tante quanti sono i dati
    nodi, clienti = istanza["nodi"], istanza["clienti"]
    arrivi_2 = arrivi_scenario_2(vrp)
    giri = [["Un furgone grande", tsp]] + [[f"Furgone piccolo {i}", v] for i, v in enumerate(vrp["veicoli"], start=1)]   # coppie nome-giro
    voci = ("noleggio", "carburante", "autista")
    return {
        "righe_clienti": righe([[comune(nodi, c), f'{nodi[c]["abitanti"]:,}'.replace(",", "."), istanza["domande"][c]] for c in clienti]),   # :, separa le migliaia con la virgola, io la cambio in punto: 14715 diventa "14.715"
        "righe_km": righe([[comune(nodi, da)] + ["–" if da == a else virgola(istanza["km"][da][a]) for a in sorted(nodi)]
                           for da in sorted(nodi)]),   # matrice: una riga per comune di partenza; sulla diagonale non c'è tratta
        "righe_minuti": righe([[comune(nodi, da)] + ["–" if da == a else virgola(istanza["minuti"][da][a], 0) for a in sorted(nodi)]
                               for da in sorted(nodi)]),
        "righe_giri": righe([[nome, testo(descrivi_giro(g["percorso"], nodi)).replace("-&gt;", "→"),   # escape trasforma ">" in "&gt;": lo sostituisco con la freccia
                              virgola(g["km"]), g["minuti"], g["carico"]] for nome, g in giri]
                            + [[grassetto("Due furgoni piccoli, totale"), "", grassetto(virgola(vrp["km"])),
                                grassetto(vrp["minuti_totali"]), grassetto(sum(v["carico"] for v in vrp["veicoli"]))]]),
        "righe_arrivi": righe([[comune(nodi, c), istanza["domande"][c], virgola(tsp["arrivi"][c], 0), virgola(arrivi_2[c], 0)]
                               for c in clienti]),
        "righe_costi": righe([[voce.capitalize(), virgola(costi["scenario_1"][voce], 2), virgola(costi["scenario_2"][voce], 2)] for voce in voci]
                             + [[grassetto("Totale"), grassetto(virgola(costi["scenario_1"]["totale"], 2)),
                                 grassetto(virgola(costi["scenario_2"]["totale"], 2))]]),
        "righe_pareggi": righe([[testo(a["descrizione"]), f"{virgola(a['valore_attuale'], 3 if a['valore_attuale'] < 10 else 2)} {a['unita']}",   # il gasolio ha tre decimali
                                 f"{virgola(a['pareggio'], 2)} {a['unita']}" if a["pareggio"] is not None else "–", condizione(a)]
                                for a in sensibilita]),
        "cursori": cursori(istanza),
    }


def valori(istanza, tsp, vrp, costi, sensibilita):   # i singoli numeri citati nel testo del modello
    prezzi, limite = istanza["prezzi"], istanza["tempo_massimo_consegna"]
    grande, piccolo = prezzi["veicolo_grande"], prezzi["veicolo_piccolo"]
    s1, s2 = costi["scenario_1"], costi["scenario_2"]
    arrivi_2 = arrivi_scenario_2(vrp)
    scarto = s2["totale"] - s1["totale"]   # quanto costa in più lo scenario 2 (negativo se costa meno)
    v = {
        "limite": limite, "cassette": sum(istanza["domande"].values()), "scarico": istanza["tempo_scarico"],
        "capacita_grande": istanza["capacita_grande"], "capacita_piccolo": istanza["capacita_piccolo"],
        "modello_grande": testo(grande["modello"]), "modello_piccolo": testo(piccolo["modello"]),
        "noleggio_grande": virgola(grande["tariffa_giornaliera"], 2), "noleggio_piccolo": virgola(piccolo["tariffa_giornaliera"], 2),
        "km_inclusi_grande": grande["km_inclusi_giorno"], "km_inclusi_piccolo": piccolo["km_inclusi_giorno"],
        "consumo_grande": virgola(grande["consumo_l_100km"]), "consumo_piccolo": virgola(piccolo["consumo_l_100km"]),
        "gasolio": virgola(prezzi["prezzo_gasolio_eur_l"], 3), "autista": virgola(prezzi["costo_orario_autista"], 2),
        "ordini_tsp": tsp["soluzioni_generate"], "soluzioni_vrp": vrp["soluzioni_generate"],
        "scartate_vrp": vrp["soluzioni_scartate"], "ammissibili_vrp": vrp["soluzioni_ammissibili"],
        "km_1": virgola(tsp["km"]), "km_2": virgola(vrp["km"]), "minuti_1": tsp["minuti"], "minuti_2": vrp["minuti_totali"],
        "entro_1": entro_limite(tsp["arrivi"], limite), "entro_2": entro_limite(arrivi_2, limite),
        "minimo_ultimo_1": virgola(tsp["minimo_ultimo_arrivo"], 0),   # il miglior arrivo all'ultimo cliente tra tutti gli ordini del TSP
        "ultimo_1": virgola(max(tsp["arrivi"].values()), 0), "ultimo_2": virgola(max(arrivi_2.values()), 0),
        "totale_1": virgola(s1["totale"], 2), "totale_2": virgola(s2["totale"], 2), "differenza": virgola(abs(scarto), 2),
        "scarto_noleggio": con_segno(s2["noleggio"] - s1["noleggio"]), "scarto_autista": con_segno(s2["autista"] - s1["autista"]),
        "scarto_carburante": con_segno(s2["carburante"] - s1["carburante"]),
        "scarto_totale": f"{virgola(abs(scarto), 2)} € {'in più' if scarto > 0 else 'in meno'}",
        "vincitore": "1" if scarto > 0 else "2",   # lo scenario che costa meno con i prezzi di oggi
        "dati_giri": dati_giri(tsp, vrp, prezzi),
    }
    for a in sensibilita:   # per ogni prezzo analizzato, il valore di oggi e il pareggio: es. $pareggio_veicolo_piccolo
        nome = a["parametro"].split(".")[0]   # la parte prima del punto, come i nomi dei file dei grafici
        v["oggi_" + nome] = virgola(a["valore_attuale"], 2)
        v["pareggio_" + nome] = virgola(a["pareggio"], 2) if a["pareggio"] is not None else "–"
        v["calo_" + nome] = virgola(abs(a["valore_attuale"] - a["pareggio"]), 2) if a["pareggio"] is not None else "–"   # distanza dal pareggio: es. da 50 a 40 sono 10
    return v


def genera_pagina(istanza, tsp, vrp, costi, sensibilita, cartella_docs):   # richiamata da main.py, dopo i disegni
    with open(MODELLO, encoding="utf-8") as f:
        modello = Template(f.read())   # il testo del modello, pronto per la sostituzione
    dati = valori(istanza, tsp, vrp, costi, sensibilita) | tabelle(istanza, tsp, vrp, costi, sensibilita)   # | unisce i due dizionari
    pagina = modello.substitute(dati)   # substitute si ferma con un errore se nel modello c'è un segnaposto senza valore
    with open(os.path.join(cartella_docs, "index.html"), "w", encoding="utf-8") as f:   # "w": la pagina viene riscritta da capo a ogni esecuzione
        f.write(pagina)
