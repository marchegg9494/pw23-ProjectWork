/* script.js – «Prova con altri prezzi», in fondo alla sezione 7 della pagina.

   Rifà il costo di un giro nei due scenari con i prezzi scelti sui cursori. Usa le
   stesse formule di src/costi.py e i dati dei giri (GIRI) che src/pagina.py scrive
   nella pagina. I percorsi non si ricalcolano: un prezzo cambia il costo di un giro,
   non i km né i minuti. Con i prezzi di oggi i totali coincidono con la tabella dei costi.
   Il movimento delle barre lo fa style.css; qui scorrono i numeri dei totali. */

const VOCI = ["noleggio", "carburante", "autista"];   // stesso ordine dei tre pezzi di ogni barra
const cursori = document.querySelectorAll(".prezzo input[type=range]");   // i quattro cursori scritti da pagina.py
const MENO_MOVIMENTO = window.matchMedia("(prefers-reduced-motion: reduce)").matches;   // true se nel sistema è attivo «riduci movimento»


function virgola(numero, decimali) {   // come virgola() in grafici.py: es. 4.5 con 2 decimali diventa "4,50"
  return numero.toFixed(decimali).replace(".", ",");
}


function centesimi(numero) {   // arrotonda al centesimo, come round(valore, 2) in Python
  return Math.round(numero * 100) / 100;
}


function scorri(elemento, arrivo) {   // fa scorrere un importo dal valore mostrato a quello nuovo in 0,4 secondi, come un contatore
  const partenza = elemento.mostrato ?? arrivo;   // la prima volta non c'è un valore precedente: si parte già dall'arrivo
  const inizio = performance.now();
  cancelAnimationFrame(elemento.animazione);   // se un movimento è ancora in corso lo fermo: il nuovo riparte da dove era arrivato
  function passo(ora) {
    const t = Math.min((ora - inizio) / 400, 1);   // tempo trascorso, da 0 all'inizio a 1 dopo 400 millisecondi
    const k = MENO_MOVIMENTO ? 1 : 1 - Math.pow(1 - t, 3);   // rallenta verso la fine: a metà tempo ha già fatto l'88 % della strada
    elemento.mostrato = partenza + (arrivo - partenza) * k;
    elemento.textContent = virgola(elemento.mostrato, 2) + " €";
    if (k < 1) {
      elemento.animazione = requestAnimationFrame(passo);   // il browser richiama passo al prossimo fotogramma, circa 60 volte al secondo
    }
  }
  elemento.animazione = requestAnimationFrame(passo);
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
  scorri(document.getElementById("totale_" + numero), costo.totale);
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

  const differenza = centesimi(costo2.totale - costo1.totale);   // positiva quando lo scenario 2 costa di più; al centesimo, per riconoscere la parità
  const riga1 = document.getElementById("riga_1"), riga2 = document.getElementById("riga_2");
  riga1.classList.toggle("vince", differenza > 0);   // toggle aggiunge la classe se la condizione è vera e la toglie se è falsa
  riga1.classList.toggle("perde", differenza < 0);   // con la parità nessuna delle due: nessuna etichetta, nessuna riga schiarita
  riga2.classList.toggle("vince", differenza < 0);
  riga2.classList.toggle("perde", differenza > 0);

  document.getElementById("frase_conviene").hidden = differenza === 0;   // hidden nasconde la frase, come se non ci fosse
  document.getElementById("frase_pari").hidden = differenza !== 0;   // «I due scenari costano uguale.»
  if (differenza !== 0) {
    document.getElementById("vincitore").textContent = differenza > 0 ? "1" : "2";
    scorri(document.getElementById("scarto"), Math.abs(differenza));
  }
}


for (const cursore of cursori) {
  cursore.addEventListener("input", aggiorna);   // "input" scatta mentre il cursore si muove, non solo quando lo si lascia
}

document.getElementById("ripristina").addEventListener("click", function () {   // pulsante «Torna ai prezzi di oggi»
  for (const cursore of cursori) {
    cursore.value = cursore.defaultValue;   // defaultValue è il value scritto da pagina.py, cioè il prezzo di oggi
  }
  aggiorna();
});

aggiorna();   // prima volta: disegna le barre con i prezzi di oggi
