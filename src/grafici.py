"""
grafici.py – disegna con matplotlib i grafi delle soluzioni e i grafici dei
costi, salvati in SVG in docs/img. La pagina docs/index.html li mostrerà assieme al testo
"""

import os

import matplotlib
matplotlib.use("Agg")   # disegna su file, senza aprire finestre
import matplotlib.pyplot as plt

from vrp import arrivi_scenario_2

BLU, ARANCIO, VERDE, ROSSO, GRIGIO = "#1e40af", "#d97706", "#0f766e", "#b42318", "#4b5563"

plt.rcParams["font.size"] = 12
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["legend.frameon"] = False
plt.rcParams["svg.hashsalt"] = "pw23"   # a dati uguali gli SVG restano identici


def virgola(valore, decimali=1):
    return f"{valore:.{decimali}f}".replace(".", ",")


def salva(fig, file):
    fig.tight_layout()
    fig.savefig(file, metadata={"Date": None})
    plt.close(fig)


def disegna_grafo(istanza, giri, colori, nomi, titolo, file):
    """Nodi nella posizione dei municipi, una freccia con i km per ogni tratta percorsa."""
    nodi, km = istanza["nodi"], istanza["km"]
    fig, ax = plt.subplots(figsize=(9, 7))
    for giro, colore, nome in zip(giri, colori, nomi):
        for i in range(len(giro) - 1):
            da, a = nodi[giro[i]], nodi[giro[i + 1]]
            ax.annotate("", xy=(a["lon"], a["lat"]), xytext=(da["lon"], da["lat"]),
                        arrowprops=dict(arrowstyle="-|>", color=colore, lw=2, shrinkA=12, shrinkB=12))
            ax.text((da["lon"] + a["lon"]) / 2, (da["lat"] + a["lat"]) / 2,
                    virgola(km[giro[i]][giro[i + 1]]) + " km", color=colore, fontsize=10,
                    ha="center", va="center", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))
        ax.plot([], [], color=colore, lw=3, label=nome)   # voce in legenda

    # Etichette sopra i nodi a nord del deposito e sotto quelli a sud (e sotto
    # il deposito stesso), così non finiscono sulle frecce.
    lat_deposito = nodi[0]["lat"]
    for n, dati in nodi.items():
        if dati["ruolo"] == "deposito":
            ax.scatter(dati["lon"], dati["lat"], s=250, marker="s", color="black", zorder=3)
            testo = dati["comune"] + " (deposito)"
        else:
            ax.scatter(dati["lon"], dati["lat"], s=180, color=GRIGIO, zorder=3)
            testo = f"{dati['comune']} ({istanza['domande'][n]} cassette)"
        sopra = dati["lat"] > lat_deposito
        ax.text(dati["lon"], dati["lat"] + (0.004 if sopra else -0.004), testo, ha="center",
                va="bottom" if sopra else "top", fontsize=11, zorder=4,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))

    ax.set_title(titolo, loc="left", fontweight="bold")
    ax.legend(loc="lower left")
    ax.set_aspect(1 / 0.70)   # a questa latitudine un grado di longitudine è più corto di uno di latitudine
    ax.margins(0.15)
    ax.axis("off")
    salva(fig, file)


def disegna_costi(costi, file):
    """Barre impilate: noleggio, carburante e autista nei due scenari, con il totale sopra."""
    voci = ["noleggio", "carburante", "autista"]
    colori = ["#bfccef", "#f7d29b", "#a6d6cf"]
    scenari = ["Scenario 1\n1 furgone grande", "Scenario 2\n2 furgoni piccoli"]
    fig, ax = plt.subplots(figsize=(8, 5))
    base = [0, 0]
    for voce, colore in zip(voci, colori):
        valori = [costi["scenario_1"][voce], costi["scenario_2"][voce]]
        ax.bar(scenari, valori, bottom=base, color=colore, label=voce, width=0.5)
        for i in range(2):
            ax.text(i, base[i] + valori[i] / 2, virgola(valori[i], 2) + " €", ha="center", va="center", fontsize=11)
        base = [base[0] + valori[0], base[1] + valori[1]]
    for i, chiave in enumerate(["scenario_1", "scenario_2"]):
        ax.text(i, base[i] + 2, "totale " + virgola(costi[chiave]["totale"], 2) + " €",
                ha="center", fontsize=12, fontweight="bold")
    ax.set_ylabel("euro per giro")
    ax.set_ylim(0, max(base) * 1.18)
    ax.legend(loc="upper left")
    ax.set_title("Costo di un giro, voce per voce", loc="left", fontweight="bold")
    salva(fig, file)


def disegna_arrivi(istanza, arrivi_1, arrivi_2, file):
    """Barre orizzontali con i minuti di arrivo da ogni cliente e la linea del tempo massimo."""
    nodi, clienti, limite = istanza["nodi"], istanza["clienti"], istanza["tempo_massimo_consegna"]
    fig, ax = plt.subplots(figsize=(8, 5))
    for riga, c in enumerate(clienti):
        ax.barh(riga - 0.2, arrivi_1[c], height=0.4, color=BLU, label="Scenario 1" if riga == 0 else None)
        ax.barh(riga + 0.2, arrivi_2[c], height=0.4, color=ARANCIO, label="Scenario 2" if riga == 0 else None)
        ax.text(arrivi_1[c] + 1, riga - 0.2, f"{arrivi_1[c]:.0f} min", va="center", fontsize=10)
        ax.text(arrivi_2[c] + 1, riga + 0.2, f"{arrivi_2[c]:.0f} min", va="center", fontsize=10)
    ax.axvline(limite, color=ROSSO, ls="--", lw=2, label=f"tempo massimo: {limite} minuti")
    ax.set_yticks(range(len(clienti)))
    ax.set_yticklabels([nodi[c]["comune"] for c in clienti])
    ax.invert_yaxis()
    ax.set_xlabel("minuti dalla partenza alla consegna")
    ax.set_xlim(0, max(max(arrivi_1.values()), max(arrivi_2.values())) * 1.2)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3)   # sotto il grafico, per non coprire le barre
    ax.set_title("Dopo quanto tempo i mirtilli arrivano a ogni cliente", loc="left", fontweight="bold")
    salva(fig, file)


def disegna_sensibilita(analisi, file):
    """Costo dei due scenari al variare di un prezzo, con il valore di oggi e il punto di pareggio."""
    x = [p["valore"] for p in analisi["serie"]]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x, [p["scenario_1"] for p in analisi["serie"]], color=BLU, lw=3, label="Scenario 1 (1 furgone grande)")
    ax.plot(x, [p["scenario_2"] for p in analisi["serie"]], color=ARANCIO, lw=3, label="Scenario 2 (2 furgoni piccoli)")
    ax.axvline(analisi["valore_attuale"], color=GRIGIO, ls=":", lw=2)
    ax.text(analisi["valore_attuale"], ax.get_ylim()[1], " oggi", color=GRIGIO, va="top")
    pareggio = analisi["pareggio"]
    if pareggio is not None and x[0] <= pareggio <= x[-1]:
        ax.axvline(pareggio, color="black", ls="--", lw=1.5)
        ax.text(pareggio, ax.get_ylim()[0], " pareggio: " + virgola(pareggio, 2) + " " + analisi["unita"], va="bottom")
    ax.set_xlabel(f"{analisi['descrizione']} ({analisi['unita']})")
    ax.set_ylabel("euro per giro")
    ax.grid(True, color="#e5e7eb")
    ax.legend(loc="upper left")
    ax.set_title(analisi["descrizione"], loc="left", fontweight="bold")
    salva(fig, file)


def crea_disegni(istanza, tsp, vrp, costi, sensibilita, cartella):
    os.makedirs(cartella, exist_ok=True)
    disegna_grafo(istanza, [tsp["percorso"]], [BLU], ["Furgone grande"],
                  "Scenario 1: un furgone grande", os.path.join(cartella, "grafo_scenario_1.svg"))
    disegna_grafo(istanza, [v["percorso"] for v in vrp["veicoli"]], [ARANCIO, VERDE],
                  ["Furgone piccolo 1", "Furgone piccolo 2"],
                  "Scenario 2: due furgoni piccoli", os.path.join(cartella, "grafo_scenario_2.svg"))
    disegna_costi(costi, os.path.join(cartella, "costi.svg"))
    disegna_arrivi(istanza, tsp["arrivi"], arrivi_scenario_2(vrp), os.path.join(cartella, "arrivi.svg"))
    for analisi in sensibilita:
        nome = analisi["parametro"].split(".")[0]   # veicolo_piccolo, veicolo_grande
        disegna_sensibilita(analisi, os.path.join(cartella, f"sensibilita_{nome}.svg"))
