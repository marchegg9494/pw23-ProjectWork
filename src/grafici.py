"""
grafici.py – disegna con matplotlib i grafi delle soluzioni e i grafici dei
costi, salvati in SVG in docs/img. La pagina docs/index.html li mostrerà assieme al testo
"""

import os   # per comporre i percorsi dei file SVG e creare docs/img

import matplotlib   # la libreria dei grafici: l'unica fuori dalla libreria standard, elencata in requirements.txt
matplotlib.use("Agg")   # disegna su file, senza aprire finestre; va scelto prima di importare pyplot
import matplotlib.pyplot as plt   # pyplot ha le funzioni per figure, barre e linee; plt è l'abbreviazione abituale

from vrp import arrivi_scenario_2   # per il grafico degli arrivi dello scenario 2

BLU, ARANCIO, VERDE, ROSSO, GRIGIO = "#1e40af", "#d97706", "#0f766e", "#b42318", "#4b5563"   # costanti: gli stessi colori in tutti i disegni, scritti una volta sola

plt.rcParams["font.size"] = 12   # rcParams: impostazioni valide per tutti i grafici, così non le ripeto in ogni funzione
plt.rcParams["axes.spines.top"] = False   # niente bordo in alto e a destra: grafici più puliti
plt.rcParams["axes.spines.right"] = False
plt.rcParams["legend.frameon"] = False   # legenda senza cornice
plt.rcParams["svg.hashsalt"] = "pw23"   # a dati uguali gli SVG restano identici


def virgola(valore, decimali=1):   # richiamata per ogni numero scritto nei disegni; decimali=1 se non indicato
    return f"{valore:.{decimali}f}".replace(".", ",")   # 4.8 diventa "4,8": numeri all'italiana


def salva(fig, file):   # richiamata alla fine di ogni disegno, così il salvataggio è uguale per tutti
    fig.tight_layout()   # stringe i margini perché titoli e scritte non escano dal riquadro
    fig.savefig(file, metadata={"Date": None})   # senza data dentro il file, rilanciando non cambia nulla
    plt.close(fig)   # chiude la figura e libera la memoria prima del disegno successivo


def disegna_grafo(istanza, giri, colori, nomi, titolo, file):   # richiamata due volte da crea_disegni: un giro nello scenario 1, due nello scenario 2
    """Nodi nella posizione dei municipi, una freccia con i km per ogni tratta percorsa."""
    nodi, km = istanza["nodi"], istanza["km"]
    fig, ax = plt.subplots(figsize=(9, 7))   # fig è la figura intera, ax l'area in cui si disegna; dimensioni in pollici
    for giro, colore, nome in zip(giri, colori, nomi):   # zip scorre le tre liste insieme: il primo giro con il primo colore e il primo nome
        for i in range(len(giro) - 1):   # una freccia per tratta
            da, a = nodi[giro[i]], nodi[giro[i + 1]]   # i dati dei due comuni; x = longitudine, y = latitudine, come su una carta
            ax.annotate("", xy=(a["lon"], a["lat"]), xytext=(da["lon"], da["lat"]),   # annotate senza testo disegna solo la freccia, da xytext a xy
                        arrowprops=dict(arrowstyle="-|>", color=colore, lw=2, shrinkA=12, shrinkB=12))   # shrink: la freccia si ferma prima del pallino
            ax.text((da["lon"] + a["lon"]) / 2, (da["lat"] + a["lat"]) / 2,   # i km a metà della tratta: media delle coordinate
                    virgola(km[giro[i]][giro[i + 1]]) + " km", color=colore, fontsize=10,
                    ha="center", va="center", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))   # fondo bianco per leggerli sopra la freccia
        ax.plot([], [], color=colore, lw=3, label=nome)   # linea vuota: non si vede, serve solo per la voce in legenda

    # Etichette sopra i nodi a nord del deposito e sotto quelli a sud (e sotto
    # il deposito stesso), così non finiscono sulle frecce.
    lat_deposito = nodi[0]["lat"]
    for n, dati in nodi.items():   # items() dà id e dati di ogni nodo
        if dati["ruolo"] == "deposito":
            ax.scatter(dati["lon"], dati["lat"], s=250, marker="s", color="black", zorder=3)   # quadrato nero; zorder 3 lo mette sopra le frecce
            testo = dati["comune"] + " (deposito)"
        else:
            ax.scatter(dati["lon"], dati["lat"], s=180, color=GRIGIO, zorder=3)   # pallino grigio per i clienti
            testo = f"{dati['comune']} ({istanza['domande'][n]} cassette)"
        sopra = dati["lat"] > lat_deposito   # True per i comuni più a nord del deposito
        ax.text(dati["lon"], dati["lat"] + (0.004 if sopra else -0.004), testo, ha="center",   # 0,004 gradi, circa 400 m sulla mappa
                va="bottom" if sopra else "top", fontsize=11, zorder=4,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))

    ax.set_title(titolo, loc="left", fontweight="bold")
    ax.legend(loc="lower left")   # raccoglie le voci create con label
    ax.set_aspect(1 / 0.70)   # a questa latitudine un grado di longitudine è più corto di uno di latitudine
    ax.margins(0.15)   # spazio attorno ai nodi per le etichette
    ax.axis("off")   # niente assi: le coordinate non servono a chi guarda
    salva(fig, file)


def disegna_costi(costi, file):   # richiamata da crea_disegni con i costi già arrotondati
    """Barre impilate: noleggio, carburante e autista nei due scenari, con il totale sopra."""
    voci = ["noleggio", "carburante", "autista"]   # il totale no: lo dà l'altezza della barra
    colori = ["#bfccef", "#f7d29b", "#a6d6cf"]   # colori chiari, per leggere i numeri scritti sopra
    scenari = ["Scenario 1\n1 furgone grande", "Scenario 2\n2 furgoni piccoli"]   # \n manda a capo l'etichetta sotto la barra
    fig, ax = plt.subplots(figsize=(8, 5))
    base = [0, 0]   # dove comincia la prossima fetta di ciascuna delle due barre
    for voce, colore in zip(voci, colori):   # una fetta per voce, in tutte e due le barre
        valori = [costi["scenario_1"][voce], costi["scenario_2"][voce]]
        ax.bar(scenari, valori, bottom=base, color=colore, label=voce, width=0.5)   # bottom: la fetta parte dove finisce la precedente
        for i in range(2):   # i = 0 scenario 1, i = 1 scenario 2: è anche la posizione della barra sull'asse x
            ax.text(i, base[i] + valori[i] / 2, virgola(valori[i], 2) + " €", ha="center", va="center", fontsize=11)   # importo al centro della fetta
        base = [base[0] + valori[0], base[1] + valori[1]]   # la voce dopo si appoggia su questa
    for i, chiave in enumerate(["scenario_1", "scenario_2"]):   # enumerate dà la posizione della barra e la chiave dello scenario
        ax.text(i, base[i] + 2, "totale " + virgola(costi[chiave]["totale"], 2) + " €",   # 2 euro sopra la cima della barra
                ha="center", fontsize=12, fontweight="bold")
    ax.set_ylabel("euro per giro")
    ax.set_ylim(0, max(base) * 1.18)   # il 18 % in più lascia spazio alla scritta del totale
    ax.legend(loc="upper left")
    ax.set_title("Costo di un giro, voce per voce", loc="left", fontweight="bold")
    salva(fig, file)


def disegna_arrivi(istanza, arrivi_1, arrivi_2, file):   # richiamata da crea_disegni con i due dizionari cliente -> minuti
    """Barre orizzontali con i minuti di arrivo da ogni cliente e la linea del tempo massimo."""
    nodi, clienti, limite = istanza["nodi"], istanza["clienti"], istanza["tempo_massimo_consegna"]
    fig, ax = plt.subplots(figsize=(8, 5))
    for riga, c in enumerate(clienti):   # riga = 0, 1, 2...: la posizione verticale del cliente
        ax.barh(riga - 0.2, arrivi_1[c], height=0.4, color=BLU, label="Scenario 1" if riga == 0 else None)   # barh: barre orizzontali; due per cliente, in legenda una volta sola
        ax.barh(riga + 0.2, arrivi_2[c], height=0.4, color=ARANCIO, label="Scenario 2" if riga == 0 else None)   # ± 0,2: una sopra e una sotto la riga
        ax.text(arrivi_1[c] + 1, riga - 0.2, f"{arrivi_1[c]:.0f} min", va="center", fontsize=10)   # i minuti subito dopo la fine della barra
        ax.text(arrivi_2[c] + 1, riga + 0.2, f"{arrivi_2[c]:.0f} min", va="center", fontsize=10)
    ax.axvline(limite, color=ROSSO, ls="--", lw=2, label=f"tempo massimo: {limite} minuti")   # axvline: linea verticale; chi la supera arriva tardi
    ax.set_yticks(range(len(clienti)))   # una tacca per riga
    ax.set_yticklabels([nodi[c]["comune"] for c in clienti])   # e su ogni tacca il nome del comune
    ax.invert_yaxis()   # il primo cliente in alto, come in una tabella
    ax.set_xlabel("minuti dalla partenza alla consegna")
    ax.set_xlim(0, max(max(arrivi_1.values()), max(arrivi_2.values())) * 1.2)   # spazio a destra per le scritte dei minuti
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3)   # sotto il grafico, per non coprire le barre; ncol=3 voci affiancate
    ax.set_title("Dopo quanto tempo i mirtilli arrivano a ogni cliente", loc="left", fontweight="bold")
    salva(fig, file)


def disegna_sensibilita(analisi, file):   # richiamata da crea_disegni una volta per ogni prezzo analizzato
    """Costo dei due scenari al variare di un prezzo, con il valore di oggi e il punto di pareggio."""
    x = [p["valore"] for p in analisi["serie"]]   # i prezzi provati, sull'asse orizzontale
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x, [p["scenario_1"] for p in analisi["serie"]], color=BLU, lw=3, label="Scenario 1 (1 furgone grande)")   # una retta per scenario
    ax.plot(x, [p["scenario_2"] for p in analisi["serie"]], color=ARANCIO, lw=3, label="Scenario 2 (2 furgoni piccoli)")
    ax.axvline(analisi["valore_attuale"], color=GRIGIO, ls=":", lw=2)   # linea punteggiata sul prezzo di oggi
    ax.text(analisi["valore_attuale"], ax.get_ylim()[1], " oggi", color=GRIGIO, va="top")   # get_ylim()[1] è il bordo alto: la scritta va in cima alla linea
    pareggio = analisi["pareggio"]
    if analisi["pareggio_nell_intervallo"]:   # la linea si disegna solo se il pareggio cade dentro il grafico (calcolato in sensibilita.py)
        ax.axvline(pareggio, color="black", ls="--", lw=1.5)   # dove le due rette si incrociano
        ax.text(pareggio, ax.get_ylim()[0], " pareggio: " + virgola(pareggio, 2) + " " + analisi["unita"], va="bottom")   # in basso, per non coprire la scritta "oggi"
    elif pareggio is not None:   # le rette non si incrociano nel grafico: lo scrivo, altrimenti chi guarda non sa dove sarebbe il pareggio
        ax.text(0.5, 0.5, "nessun pareggio nell'intervallo\n(pareggio a " + virgola(pareggio, 2) + " " + analisi["unita"] + ")",
                transform=ax.transAxes, ha="center", va="center", color=GRIGIO,   # transAxes: posizione in frazioni del riquadro (0,5 = al centro), qualunque sia la scala; al centro cade tra le due rette
                bbox={"facecolor": "white", "edgecolor": "none"})   # sfondo bianco: la scritta resta leggibile anche sopra la linea "oggi"
    ax.set_xlabel(f"{analisi['descrizione']} ({analisi['unita']})")
    ax.set_ylabel("euro per giro")
    ax.grid(True, color="#e5e7eb")   # griglia chiara per leggere i valori a occhio
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)   # legenda sotto il grafico, su due colonne: così non copre le rette né la scritta "oggi"
    ax.set_title(analisi["descrizione"], loc="left", fontweight="bold")
    salva(fig, file)


def crea_disegni(istanza, tsp, vrp, costi, sensibilita, cartella):   # richiamata da main.py: l'unica funzione di questo file usata da fuori
    os.makedirs(cartella, exist_ok=True)   # crea docs/img se manca
    disegna_grafo(istanza, [tsp["percorso"]], [BLU], ["Furgone grande"],   # liste di un solo elemento: lo scenario 1 ha un giro
                  "Scenario 1: un furgone grande", os.path.join(cartella, "grafo_scenario_1.svg"))
    disegna_grafo(istanza, [v["percorso"] for v in vrp["veicoli"]], [ARANCIO, VERDE],   # due giri, due colori
                  ["Furgone piccolo 1", "Furgone piccolo 2"],
                  "Scenario 2: due furgoni piccoli", os.path.join(cartella, "grafo_scenario_2.svg"))
    disegna_costi(costi, os.path.join(cartella, "costi.svg"))
    disegna_arrivi(istanza, tsp["arrivi"], arrivi_scenario_2(vrp), os.path.join(cartella, "arrivi.svg"))   # richiamo arrivi_scenario_2 per avere i due furgoni insieme
    for analisi in sensibilita:   # un grafico per ogni prezzo fatto variare
        nome = analisi["parametro"].split(".")[0]   # la parte prima del punto: veicolo_piccolo, veicolo_grande; senza punto resta il nome intero, es. costo_orario_autista
        disegna_sensibilita(analisi, os.path.join(cartella, f"sensibilita_{nome}.svg"))
