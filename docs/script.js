/* script.js – «Prova con altri prezzi», in fondo alla sezione 7 della pagina.

   Rifà il costo di un giro nei due scenari con i prezzi scelti sui cursori. Usa le
   stesse formule di src/costi.py e i dati dei giri (GIRI) che src/pagina.py scrive
   nella pagina. I percorsi non si ricalcolano: un prezzo cambia il costo di un giro,
   non i km né i minuti. Con i prezzi di oggi i totali coincidono con la tabella dei costi. */

const VOCI = ["noleggio", "carburante", "autista"];   // stesso ordine dei tre pezzi di ogni barra
const cursori = document.querySelectorAll(".prezzo input[type=range]");   // i quattro cursori scritti da pagina.py


function virgola(numero, decimali) {   // come virgola() in grafici.py: es. 4.5 con 2 decimali diventa "4,50"
  return numero.toFixed(decimali).replace(".", ",");
}


function centesimi(numero) {   // arrotonda al centesimo, come round(valore, 2) in Python
  return Math.round(numero * 100) / 100;
}


function leggiPrezzi(quale) {   // "value": i prezzi scelti sui cursori; "max": il prezzo più alto di ogni cursore
  const prezzi = {};   // es. { veicolo_piccolo: 50, prezzo_gasolio_eur_l: 2, ... }: l'id del cursore è il nome del prezzo
  for (const cursore of cursori) {
    prezzi[cursore.id] = Number(cursore[quale]);   // Number: il valore di un cursore è un testo, per i conti serve un numero
  }
  return prezzi;
}


function costoGiro(giro, prezzi) {   // come costo_giro e arrotonda in costi.py: voci al centesimo, il totale è la loro somma
  const costo = {
    noleggio: centesimi(giro.furgoni * prezzi[giro.noleggio]),   // es. 2 furgoni a 50 €/giorno = 100 €
    carburante: centesimi(giro.km * giro.consumo / 100 * prezzi.prezzo_gasolio_eur_l),   // es. 30 km a 7 l/100 km e 2 €/l = 4,20 €
    autista: centesimi(giro.minuti / 60 * prezzi.costo_orario_autista),   // es. 90 minuti a 24 €/h = 36 €
  };
  costo.totale = centesimi(costo.noleggio + costo.carburante + costo.autista);
  return costo;
}


// Barra piena = il costo più alto possibile, con tutti i cursori al massimo: così una barra non esce mai dal riquadro
const SCALA = Math.max(costoGiro(GIRI[0], leggiPrezzi("max")).totale, costoGiro(GIRI[1], leggiPrezzi("max")).totale);


function disegnaBarra(numero, costo) {   // numero è 1 o 2, come gli id barra_1, totale_1, barra_2, totale_2 della pagina
  const pezzi = document.getElementById("barra_" + numero).children;   // i tre pezzi della barra: noleggio, carburante, autista
  for (let i = 0; i < VOCI.length; i++) {
    const euro = costo[VOCI[i]];
    const larghezza = euro / SCALA * 100;   // in percentuale della barra: es. 50 € su una scala di 200 € = 25 %
    pezzi[i].style.width = larghezza + "%";
    pezzi[i].textContent = larghezza > 9 ? virgola(euro, 2) + " €" : "";   // il numero solo se ci sta: il carburante è una fetta sottile
    pezzi[i].title = VOCI[i] + ": " + virgola(euro, 2) + " €";   // compare passando sopra con il mouse, anche quando il numero non ci sta
  }
  document.getElementById("totale_" + numero).textContent = virgola(costo.totale, 2) + " €";
}


function aggiorna() {   // richiamata all'apertura della pagina e a ogni movimento di un cursore
  for (const cursore of cursori) {
    const minimo = Number(cursore.min), massimo = Number(cursore.max), valore = Number(cursore.value);
    const posizione = (valore - minimo) / (massimo - minimo) * 100;   // dove sta il pallino: es. 30 tra 20 e 40 è al 50 %
    cursore.style.setProperty("--pct", posizione + "%");   // la pista è blu fino a qui (vedi style.css)
    document.getElementById("valore_" + cursore.id).textContent =
      virgola(valore, Number(cursore.dataset.decimali)) + " " + cursore.dataset.unita;   // dataset legge data-decimali e data-unita, scritti da pagina.py
  }

  const prezzi = leggiPrezzi("value");
  const costo1 = costoGiro(GIRI[0], prezzi);   // scenario 1: un furgone grande
  const costo2 = costoGiro(GIRI[1], prezzi);   // scenario 2: due furgoni piccoli
  disegnaBarra(1, costo1);
  disegnaBarra(2, costo2);

  const differenza = costo2.totale - costo1.totale;   // positiva quando lo scenario 2 costa di più, come in pagina.py
  document.getElementById("vincitore").textContent = differenza > 0 ? "1" : "2";
  document.getElementById("scarto").textContent = virgola(Math.abs(differenza), 2) + " €";
}


for (const cursore of cursori) {
  cursore.addEventListener("input", aggiorna);   // "input" scatta mentre il cursore si muove, non solo quando lo si lascia
}
aggiorna();   // prima volta: disegna le barre con i prezzi di oggi
