# **Il progetto**


## **1. Obiettivo e idea**

Il progetto, intitolato **“Evolving Cellular Automata Rules with Genetic Programming for Emergent 3D Cave Generation”**, studia l'utilizzo della Genetic Programming (GP) per evolvere automaticamente le regole locali di un Cellular Automaton (CA) tridimensionale, con l'obiettivo di generare strutture simili a sistemi di grotte.

L'idea centrale è combinare due paradigmi:

- **Cellular Automata:** un sistema dinamico nel quale ogni cella aggiorna il proprio stato in base a una regola locale e agli stati delle celle vicine.
- **Genetic Programming:** un algoritmo evolutivo che ricerca programmi o espressioni attraverso selezione, crossover e mutazione.

Il punto distintivo è che la Genetic Programming non genera direttamente la mappa tridimensionale della grotta. Piuttosto, evolve la **funzione di transizione locale del Cellular Automaton**. La struttura globale emerge quindi dall'applicazione ripetuta di una regola locale su una griglia tridimensionale.

Questo approccio permette di studiare come semplici decisioni locali, quando applicate iterativamente, possano produrre configurazioni spaziali complesse.

## **2. Il sistema**

### **2.1 Rappresentazione dell'ambiente**

L'ambiente è rappresentato da una griglia tridimensionale NumPy di dimensioni iniziali:

$$24\times16\times24$$

La griglia contiene voxel binari:

- `0`: aria;
- `1`: roccia.

La griglia viene inizializzata interamente a roccia, ad eccezione di cinque voxel d'aria scelti casualmente e distanziati tra loro. Questi voxel rappresentano i semi iniziali da cui può svilupparsi lo scavo.

La distanza minima tra i semi è definita tramite la distanza di Chebyshev, con valore minimo pari a 3. Questo evita che i semi iniziali siano immediatamente troppo vicini.

Lo strato esterno della griglia è mantenuto permanentemente roccioso, così da impedire che il processo di scavo raggiunga e oltrepassi i bordi dell'ambiente.

### **2.2 Dinamica del Cellular Automaton**

Il CA utilizza un vicinato di Moore tridimensionale: ogni voxel considera i 26 voxel circostanti, escludendo sé stesso.

L'aggiornamento è sincrono: tutti i nuovi stati vengono calcolati sulla base della configurazione precedente. Questo evita che l'ordine di visita dei voxel influenzi il risultato di una singola iterazione.

La simulazione rispetta inoltre due proprietà:

1. L'aria è persistente: un voxel una volta scavato non può tornare roccia.
2. La densità d'aria è monotona non decrescente: il processo può aggiungere aria, ma non eliminarla.

La simulazione termina quando non si verificano più cambiamenti oppure quando raggiunge il limite massimo di 20 iterazioni.

Il 35% di densità d'aria è utilizzato come obiettivo della funzione di fitness, non come condizione di arresto.

### **2.3 La regola locale e il ruolo della Genetic Programming**

La regola del CA riceve due informazioni:

- $s$: stato attuale del voxel;
- $n$: numero di vicini in stato roccia.

L'output determina se il voxel mantiene il proprio stato roccioso oppure viene scavato.

La regola complessiva è:

$$f(s,n)= \begin{cases} 0 & s=0\\\ 0 & s=1,\ n=25\\\ 1 & s=1,\ n=26\\\ g(n) & s=1,\ 0\le n\le24 \end{cases}$$

La funzione $g(n)$ è la parte effettivamente evoluta dalla Genetic Programming.

I casi $n=25$ e $n=26$ sono gestiti direttamente dal CA:

- $n=25$: il voxel viene scavato. Questo permette ai semi d'aria isolati di avviare lo scavo dei voxel circostanti.
- $n=26$: il voxel rimane roccia. In questo modo un voxel completamente circondato da roccia non viene scavato.

Questa scelta è importante perché permette di mantenere alcune proprietà fondamentali del sistema, lasciando alla GP il compito di ricercare il comportamento locale nei casi rimanenti.

### **2.4 Genetic Programming**

È stata implementata una rappresentazione ad albero (*tree-based GP*) con una grammatica fortemente tipizzata.

La funzione evoluta utilizza:

- la variabile intera $n$;
- costanti intere comprese tra 0 e 24;
- operatori di confronto: `<`, `>`, `==`, `<=`, `>=`;
- operatori booleani: `AND`, `OR`, `NOT`.

Ogni albero deve produrre un risultato booleano.

I parametri condivisi degli esperimenti sono raccolti in `configs/default.toml` e caricati dagli script tramite `experiments/config.py`. Le scelte che definiscono il modello e non sono impostazioni del singolo run, come la grammatica del GP e i casi speciali del CA, restano implementate nei moduli di `src/`.

I principali parametri dell'algoritmo sono:

I valori riportati corrispondono alla configurazione predefinita in `configs/default.toml`, usata anche nello snapshot del run corrente.

| Parametro                       | Valore               |
| ------------------------------- | -------------------- |
| Dimensione popolazione          | 30 individui         |
| Numero generazioni              | 30                   |
| Profondità massima degli alberi | 5                    |
| Selezione                       | Tournament Selection |
| Dimensione torneo               | 3                    |
| Slot non elitari assegnati al crossover | 70%           |
| Slot non elitari assegnati alla mutazione | 30%         |
| Elitismo                        | 2 individui          |
| Scenari di training             | 5                    |
| Scenari di test                 | 10                   |

La popolazione iniziale viene generata con il metodo *Ramped Half-and-Half*, combinando gli approcci Full e Grow per ottenere alberi di strutture e profondità differenti.

Il crossover scambia sottoalberi dello stesso tipo, mentre la mutazione sostituisce un sottoalbero con uno nuovo generato casualmente, mantenendo la compatibilità con la grammatica.

Le percentuali indicano come vengono ripartiti gli slot della nuova generazione dopo aver copiato i due individui elite; non sono probabilità indipendenti applicate a ciascun individuo. Con una popolazione di 30 individui, 2 slot elite e una quota crossover del 70%, 20 slot sono assegnati a figli prodotti tramite crossover e i restanti 8 a figli prodotti tramite mutazione. Il crossover opera a coppie, quindi in questo caso vengono eseguite 10 operazioni. I genitori sono selezionati dalla popolazione precedente tramite tornei e possono essere scelti più volte.

La selezione avviene mediante tornei di tre individui. I due genitori vengono selezionati con due tornei distinti.

L'elitismo conserva i due individui migliori di ogni generazione.

## **3. Funzione di fitness**

La fitness è progettata per valutare due caratteristiche fondamentali delle grotte:

1. Quanto la densità d'aria si avvicina al valore desiderato.
2. Quanto il volume d'aria è connesso e concentrato in una componente principale.

La funzione complessiva è:

$$F=0.4F_{\text{density}}+0.6F_{\text{connectivity}}$$

### **3.1 Densità d'aria**

La densità è calcolata come:

$$\rho=\frac{N_{\text{aria interna}}}{N_{\text{voxel interni}}}$$

Il calcolo esclude lo strato esterno fisso, ma include tutti i voxel della regione interna, anche quelli immediatamente adiacenti al bordo.

Il target scelto è:

$$\rho_{\text{target}}=0.35$$

La fitness relativa alla densità è:

$$F_{\text{density}}= \max\left(0,1-\frac{|\rho-0.35|}{0.35}\right)$$

La funzione restituisce 1 quando la densità è esattamente il 35%, e diminuisce progressivamente allontanandosi dal target.

### **3.2 Connettività**

La connettività viene misurata attraverso le componenti connesse del volume d'aria.

Si identificano:

- $A$: numero totale di voxel d'aria;
- $L$: dimensione della componente connessa più grande.

La fitness è:

$$F_{\text{connectivity}}=\frac{L}{A}$$

Se non esistono voxel d'aria, la fitness di connettività è definita pari a zero.

Per questa metrica viene utilizzata la connettività 6-neighbor, cioè due voxel sono considerati connessi soltanto se condividono una faccia.

La scelta è diversa dal vicinato 26-neighbor utilizzato nella dinamica del CA. È una distinzione intenzionale: due voxel che si toccano soltanto diagonalmente possono essere vicini dal punto di vista della regola locale, ma non necessariamente rappresentano un passaggio fisicamente attraversabile.

### **3.3 Valutazione su più scenari**

Ogni individuo viene valutato su cinque configurazioni iniziali differenti.

Tutti gli individui della popolazione vengono valutati sugli stessi cinque scenari: questa scelta rende il confronto più equo, perché le differenze di fitness dipendono principalmente dalle regole e non dalla casualità delle condizioni iniziali.

La fitness di un individuo è la media dei cinque punteggi:

$$F_{\text{individuale}}= \frac{1}{5}\sum_{i=1}^{5}F_i$$

Viene inoltre registrata la deviazione standard dei cinque punteggi, che permette di osservare quanto il comportamento dell'individuo sia stabile rispetto alle diverse configurazioni iniziali.

La deviazione standard non entra direttamente nella funzione di fitness.


# **Risultati sperimentali**

## **1. Risultato dell'evoluzione**

La migliore regola individuata durante l'evoluzione è stata trovata alla generazione 2.

Il suo punteggio medio sui cinque scenari di training è:

$$F_{\text{training}}=0.85628$$

La deviazione standard è:

$$\sigma_{\text{training}}=0.00629$$

La regola evoluta è rappresentata dall'albero:

```text
(NOT ((n <= 22) AND (n == 21)))
```

L'espressione contiene condizioni ridondanti; la sua analisi funzionale rivela un comportamento più semplice.

La funzione è equivalente a:

$$g_{\text{GP}}(n)= \begin{cases} 0 & n=21\\\ 1 & n\ne21 \end{cases}$$

Nel dominio considerato, quindi, la regola mantiene la roccia per tutti i valori di $n$, tranne quando il numero di vicini rocciosi è esattamente 21.

Questa equivalenza è stata verificata valutando la regola su tutti i 25 possibili valori di input.

L'albero originale presenta:

- profondità: 3;
- numero di nodi: 8.

Anche in questo caso la forma sintattica contiene condizioni ridondanti rispetto alla funzione equivalente, ma l'albero non è particolarmente grande.

## **2. Valutazione su scenari non utilizzati durante il training**

La migliore regola è stata valutata su dieci configurazioni iniziali nuove, mai utilizzate durante l'evoluzione.

I risultati medi sono:

| Metrica                     | GP      |
| --------------------------- | ------- |
| Fitness media               | 0.85656 |
| Deviazione standard fitness | 0.00523 |
| Densità media d'aria        | 46.68%  |
| Connettività media          | 0.98336 |

La fitness sui test è molto vicina a quella ottenuta durante il training.

Questo rappresenta un primo risultato positivo: la regola non sembra aver semplicemente adattato il proprio comportamento alle cinque configurazioni iniziali utilizzate durante l'evoluzione.

La densità media di aria, pari a circa il 46.68%, è superiore al target del 35%. La funzione di fitness, tuttavia, non richiede che ogni simulazione raggiunga esattamente il target: valuta il compromesso tra densità e connettività.

La connettività media pari a circa 0.983 indica che, mediamente, quasi tutto il volume d'aria appartiene alla componente connessa più grande.

## **3. Confronto con la baseline**

Per valutare l'efficacia dell'evoluzione è stata definita una regola di riferimento:

$$g_{\text{baseline}}(n)=n<22$$

La baseline è stata valutata sugli stessi dieci scenari utilizzati per la GP.

Questo è un confronto appaiato (*paired comparison*): ciascuna regola viene valutata sulle medesime configurazioni iniziali, riducendo l'influenza della casualità nel confronto.

I risultati sono:

| Metrica                     | Baseline | GP      |
| --------------------------- | -------- | ------- |
| Fitness media               | 0.76155  | 0.85656 |
| Deviazione standard fitness | 0.00495  | 0.00523 |
| Densità media d'aria        | 55.83%   | 46.68%  |
| Connettività media          | 0.99936  | 0.98336 |

La differenza media di fitness è:

$$\Delta F=0.85656-0.76155=0.09500$$

La GP ottiene quindi un miglioramento relativo di circa il 12.47% rispetto alla baseline.

Il risultato più importante è che la regola evoluta ha ottenuto una fitness superiore in tutti e dieci gli scenari:

- GP migliore: 10 scenari;
- Baseline migliore: 0 scenari;
- Pareggi: 0.

Questo non significa che la GP sia superiore sotto ogni possibile criterio. La baseline presenta infatti una connettività media più elevata e una densità d'aria maggiore.

La GP ottiene un punteggio complessivo migliore perché realizza un compromesso più favorevole secondo i pesi scelti nella funzione di fitness.

In particolare, la baseline produce un volume d'aria molto ampio e quasi completamente connesso, ma si allontana maggiormente dal target di densità del 35%.

La regola GP produce invece una densità più vicina al target, pur mantenendo una connettività elevata.

## **4. Analisi di robustezza**

È stata realizzata un'analisi aggiuntiva delle prestazioni sui dieci scenari di test.

| Indicatore                 | Baseline | GP      |
| -------------------------- | -------- | ------- |
| Fitness media              | 0.76155  | 0.85656 |
| Deviazione standard        | 0.00495  | 0.00523 |
| Fitness minima             | 0.75456  | 0.85084 |
| Fitness massima            | 0.76807  | 0.86827 |
| Coefficiente di variazione | 0.00651  | 0.00611 |

Il coefficiente di variazione è:

$$CV=\frac{\sigma}{\mu}$$

Esprime la variabilità relativa rispetto alla media.

Entrambe le regole presentano una variabilità contenuta. La GP ha un coefficiente di variazione leggermente inferiore, nonostante una deviazione standard assoluta leggermente superiore.

La differenza di fitness tra GP e baseline è positiva in tutti i dieci scenari. Il miglioramento medio è di circa 0.095 punti, con una deviazione standard delle differenze pari a circa 0.00846.

Questi risultati costituiscono un'evidenza preliminare di robustezza rispetto alle configurazioni iniziali considerate.

È importante non generalizzare eccessivamente: dieci scenari sono un campione relativamente piccolo e non dimostrano una robustezza universale.

## **5. Analisi morfologica**

Oltre alla fitness, è stata realizzata un'analisi descrittiva della morfologia delle strutture generate.

L'obiettivo è osservare caratteristiche che non entrano direttamente nella funzione di fitness.

Sono state considerate:

- numero di componenti d'aria;
- dimensione della componente più grande;
- rapporto tra componente più grande e volume d'aria totale;
- numero di endpoint;
- numero di junction.

Per endpoint e junction è stata utilizzata una rappresentazione scheletrica del volume d'aria (*skeletonization*).

I risultati medi sui dieci scenari sono:

| Metrica                                    | Baseline | GP      |
| ------------------------------------------ | -------- | ------- |
| Componenti d'aria                          | 3.0      | 34.9    |
| Dimensione componente maggiore             | 3780.7   | 3110.3  |
| Rapporto componente maggiore / aria totale | 0.99936  | 0.98336 |
| Endpoint                                   | 0.5      | 1.1     |
| Junction                                   | 13.9     | 6.5     |
| Iterazioni medie                           | 14.6     | 19.5    |

La baseline genera un volume d'aria più compatto e quasi completamente connesso.

La GP genera mediamente più componenti, ma la componente principale contiene comunque circa il 98.34% dell'aria.

Questo significa che molte delle componenti aggiuntive sono probabilmente piccoli frammenti isolati, non necessariamente camere o ambienti significativi.

La differenza tra i risultati morfologici è coerente con le differenze osservate nella densità e nella connettività.

Tuttavia, non è possibile affermare che la GP generi grotte più ramificate o morfologicamente più complesse soltanto sulla base del numero di junction e endpoint.

Questi valori sono ottenuti da euristiche applicate allo scheletro tridimensionale. In particolare, il conteggio dei junction può essere influenzato dai contatti diagonali tra voxel e non corrisponde necessariamente al numero di intersezioni di un grafo topologico dei tunnel.

Inoltre, i conteggi assoluti non sono normalizzati rispetto alla dimensione dello scheletro.

Questa analisi deve quindi essere considerata descrittiva ed esplorativa, non una dimostrazione quantitativa della qualità morfologica delle grotte.


# **Punti di forza**

## **1. Integrazione CA - GP**

Il Cellular Automaton rappresenta il sistema generativo: partendo da una configurazione iniziale, applica ripetutamente una regola locale e produce una struttura tridimensionale.

La Genetic Programming rappresenta invece il sistema di ottimizzazione: cerca automaticamente una regola locale che migliori le caratteristiche desiderate delle strutture generate.

La distinzione tra evolvere una regola e generare direttamente una struttura è importante. La GP non impara una singola grotta, ma cerca un comportamento che possa essere riutilizzato su configurazioni iniziali differenti.

## **2. Emergenza di strutture da regole locali**

Il progetto offre uno spunto di riflessione su un principio interessante dei sistemi complessi: un comportamento globale può emergere dall'applicazione ripetuta di decisioni locali relativamente semplici.

La regola non contiene informazioni esplicite sulla forma finale della grotta, sul numero di camere o sulla posizione dei tunnel. Ogni voxel prende una decisione sulla base del proprio stato e del numero di vicini rocciosi.

La morfologia risultante è quindi una conseguenza della dinamica collettiva del sistema.

## **3. Ottimizzazione automatica anziché progettazione manuale**

La regola baseline è stata definita manualmente, mentre la regola GP è stata ricercata attraverso un processo evolutivo.

Questo permette di confrontare un approccio basato su una regola progettata a priori con uno basato sull'ottimizzazione automatica.

Il risultato è particolarmente interessante perché la regola evoluta ha ottenuto prestazioni migliori secondo la funzione di fitness scelta, su tutti e dieci gli scenari di test.

## **4. Separazione tra training e test**

La GP viene addestrata su cinque scenari e valutata su dieci scenari differenti.

Questa scelta consente di verificare se la regola evoluta conserva le proprie prestazioni anche quando cambia la configurazione iniziale.

Il fatto che la fitness media sui test sia molto vicina a quella ottenuta durante il training costituisce un risultato positivo.

## **5. Confronto sperimentale equo**

Il confronto tra baseline e GP utilizza gli stessi dieci scenari iniziali, così facendo entrambe le regole affrontano le medesime condizioni di partenza.

La differenza osservata è quindi più direttamente riconducibile al comportamento delle regole, anziché a una diversa difficoltà degli scenari.

## **6. Semplicità e controllo della rappresentazione**

La grammatica della GP è stata progettata per essere semplice, tipizzata e coerente con il problema.

L'utilizzo di operatori booleani e confronti interi permette di evolvere regole interpretabili, senza introdurre inizialmente una complessità matematica eccessiva.

La tipizzazione forte impedisce la generazione di espressioni non valide, mentre il limite di profondità controlla parzialmente la crescita degli alberi.

Separazione tra i casi gestiti dal CA e la funzione evoluta: alcune proprietà fondamentali del sistema sono garantite dall'architettura, mentre la GP può concentrarsi sulla parte da ottimizzare.

## **7. Riproducibilità e organizzazione degli esperimenti**

L'utilizzo di seed numerici fissati permette di riprodurre le configurazioni iniziali e gli esperimenti.


# **Limiti**

## **1. Numero di scenari**

L'evoluzione utilizza cinque configurazioni iniziali, mentre la valutazione finale ne utilizza dieci.

Questi sono sufficienti per una prima analisi sperimentale, ma non permettono di affermare che la regola sia robusta rispetto a qualsiasi configurazione iniziale.

Un campione più ampio potrebbe evidenziare comportamenti differenti, soprattutto in presenza di seed iniziali distribuiti in modo diverso.

Inoltre, l'esperimento non considera una grande varietà di configurazioni iniziali: il numero di seed è cinque e la loro distanza minima è tre nella configurazione predefinita.

Di conseguenza, la generalizzazione osservata riguarda principalmente nuove posizioni dei seed, mantenendo invariati gli altri parametri.

## **2. Una sola esecuzione dell'evoluzione**

L'esperimento evolutivo è stato eseguito con seed fissati, così da rendere riproducibili i risultati.

Tuttavia, non sono state eseguite più evoluzioni indipendenti con seed differenti.

Questo significa che non sappiamo quanto il risultato dipenda dalla particolare traiettoria evolutiva osservata.

La GP è un algoritmo stocastico: popolazioni iniziali differenti, selezioni differenti e operazioni genetiche differenti potrebbero portare a regole diverse.

Non possiamo quindi concludere che la stessa regola venga ritrovata sistematicamente.

**Possibile miglioramento:** eseguire più run indipendenti, confrontando la fitness migliore, la fitness media e le regole ottenute.

## **3. Semplicità della funzione di fitness**

La fitness considera soltanto densità e connettività.

Questa è una semplificazione intenzionale, ma comporta una conseguenza importante: due grotte con geometrie molto differenti possono ottenere punteggi simili, se presentano valori simili di densità e connettività.

La funzione non valuta direttamente:

- numero e dimensione delle camere;
- lunghezza dei tunnel;
- numero di diramazioni;
- presenza di vicoli ciechi;
- varietà geometrica;
- distribuzione spaziale delle aperture.

Di conseguenza, una fitness elevata non implica necessariamente una struttura morfologicamente articolata o varia.

Il sistema ottimizza le proprietà esplicitamente incluse nella funzione obiettivo, non tutte le caratteristiche geometriche che potrebbero essere desiderabili in una grotta.

## **4. Target di densità e pesi scelti manualmente**

Il target del 35% e i pesi 0.4 e 0.6 sono stati scelti come decisioni progettuali.

Non derivano da un'ottimizzazione separata né da una valutazione sistematica della qualità percepita delle grotte.

Cambiare il target o i pesi potrebbe cambiare il comportamento favorito dalla GP e quindi la regola evoluta.

In particolare:

- aumentando il peso della densità, il sistema darebbe maggiore importanza alla vicinanza al 35%;
- aumentando il peso della connettività, favorirebbe strutture con una componente d'aria principale più grande;
- modificando il target, cambierebbe la quantità di aria considerata desiderabile.

La regola attualmente trovata è quindi ottimale soltanto rispetto alla specifica funzione di fitness e agli esperimenti effettuati, non rispetto a un concetto universale di grotta migliore.

## **5. Dinamica di erosione del CA**

Una scelta fondamentale del progetto è rendere l'aria persistente (dinamica di erosione).

Una volta scavato, un voxel non può tornare roccia.

Questo garantisce una densità d'aria monotona non decrescente e rende la dinamica semplice da interpretare.

Tuttavia, limita le possibilità del sistema: non può richiudere passaggi, correggere tunnel indesiderati o modificare una camera già scavata.

Il processo è quindi orientato esclusivamente allo scavo progressivo.

Un CA reversibile o con regole capaci di aggiungere e rimuovere voxel d'aria potrebbe produrre dinamiche più articolate, ma introdurrebbe anche una maggiore complessità.

## **6. Casi hard-coded del CA**

I casi $n=25$ e $n=26$ non vengono evoluti dalla GP, ma sono gestiti direttamente dal CA.

Questa scelta è stata introdotta per garantire l'avvio dello scavo dai seed iniziali e impedire lo scavo di voxel completamente circondati da roccia.

Il vantaggio è un comportamento più controllato e una ricerca evolutiva concentrata sui casi rimanenti.

Il limite è che la GP non ricerca liberamente l'intera funzione di transizione: una parte del comportamento è fissata a priori.

Ne deriva che la regola evoluta $g(n)$ non coincide con l'intera funzione $f(s,n)$.

## **7. Complessità dell'albero e ridondanza espressiva**

La regola migliore di questo run presenta 8 nodi e profondità 3, ma è funzionalmente equivalente a:

$$g(n)=(n\ne21)$$

Questo run non mostra un caso marcato di *bloat*, ma l'equivalenza evidenzia come alberi sintatticamente diversi possano rappresentare la stessa funzione.

L'implementazione attuale limita la profondità, ma non introduce una penalizzazione diretta della dimensione dell'albero.

Inoltre, non elimina gli individui funzionalmente equivalenti: due alberi diversi possono produrre esattamente gli stessi risultati per tutti i possibili input.

La popolazione può quindi contenere individui strutturalmente diversi ma equivalenti dal punto di vista del comportamento.

## **8. Grammatica limitata**

La grammatica utilizza soltanto confronti tra $n$ e costanti intere, insieme agli operatori booleani.

Non sono presenti operatori aritmetici, funzioni matematiche o altre variabili locali.

Questa scelta rende la ricerca più controllabile e le regole più interpretabili, ma limita lo spazio delle soluzioni esplorabili.

Una grammatica più ricca potrebbe consentire l'evoluzione di comportamenti differenti e più articolati.

D'altra parte, una maggiore espressività aumenterebbe anche la complessità della ricerca e potrebbe rendere più difficile interpretare gli alberi ottenuti.

## **9. Limite massimo di iterazioni**

La simulazione termina quando non si verificano più cambiamenti oppure quando raggiunge il limite di 20 iterazioni.

Nei dieci scenari di test, la GP ha utilizzato:

- 5 scenari con 20 iterazioni;
- 5 scenari con 19 iterazioni.

La media è quindi pari a 19.5 iterazioni.

Questo indica che in alcuni scenari la simulazione potrebbe essere stata interrotta dal limite massimo senza aver raggiunto uno stato stabile.

Di conseguenza, alcune strutture potrebbero non rappresentare la configurazione finale che il CA avrebbe prodotto continuando a evolversi.

Il limite di 20 iterazioni è una scelta progettuale fissata per contenere il costo computazionale. I risultati devono essere interpretati tenendo presente questa condizione.

Non è stata effettuata un'analisi di sensibilità rispetto al numero massimo di iterazioni.

## **10. Limiti dell'analisi morfologica**

L'analisi morfologica è descrittiva e utilizza una skeletonization tridimensionale per identificare endpoint e junction.

Il conteggio dei junction è euristico: i contatti diagonali tra voxel possono aumentare il grado apparente di un punto e influenzare il risultato.

Inoltre, non sono stati implementati indicatori normalizzati rispetto alla dimensione dello scheletro.

Questo significa che non è corretto confrontare direttamente i conteggi assoluti come se rappresentassero una misura completa della complessità geometrica.

L'analisi permette di osservare differenze, ma non dimostra che una regola generi grotte più ramificate o più interessanti.  

> Le interpretazioni morfologiche sono volutamente prudenti: non abbiamo dimostrato che le grotte GP siano più ramificate, più articolate o qualitativamente superiori.


# **Possibili ampliamenti futuri**

## **1. Migliorare la valutazione delle grotte**

Attualmente la fitness valuta densità e connettività. Si potrebbero introdurre ulteriori caratteristiche morfologiche:

- numero di camere;
- dimensione media delle camere;
- numero di diramazioni;
- lunghezza media dei tunnel;
- numero di vicoli ciechi;
- distribuzione delle dimensioni degli ambienti;
- rapporto tra volume delle camere e volume dei passaggi.

Queste metriche permetterebbero di distinguere meglio strutture che, pur avendo densità e connettività simili, presentano forme molto differenti.

Per esempio, una fitness più articolata potrebbe essere:

$$F=w_1F_{\text{density}}+ w_2F_{\text{connectivity}}+ w_3F_{\text{branching}}+ w_4F_{\text{chambers}}$$

dove i pesi rappresentano l'importanza assegnata a ciascuna proprietà.

Questa estensione trasformerebbe il problema in un'ottimizzazione multi-caratteristica, permettendo di distinguere strutture con caratteristiche geometriche differenti.

## **2. Introdurre una penalizzazione della complessità degli alberi**

Per ridurre il problema del bloat si potrebbe modificare la funzione di fitness:

$$F_{\text{new}}=F_{\text{original}}-\lambda C$$

dove:

- $C$ rappresenta una misura della complessità dell'albero, ad esempio il numero di nodi;
- $\lambda$ controlla quanto penalizzare gli alberi complessi.

In questo modo, tra due regole con prestazioni simili, verrebbe favorita quella con una rappresentazione più semplice.

Un'alternativa sarebbe utilizzare la dimensione dell'albero come secondo obiettivo di un algoritmo multi-obiettivo.

La regola corrente è già relativamente piccola, ma potrebbe comunque essere rappresentata in forma più semplice, ad esempio come $n\ne21$.

## **3. Ampliare la grammatica del GP**

Si potrebbero introdurre:

- operatori aritmetici;
- funzioni matematiche;
- ulteriori variabili locali;
- funzioni che considerano anche la distribuzione spaziale dei vicini.

Per esempio, oltre al numero totale di vicini rocciosi, la regola potrebbe considerare quanti voxel d'aria si trovano sopra, sotto o lateralmente.

Questo permetterebbe di evolvere regole anisotrope, capaci di distinguere diverse direzioni spaziali.

L'ampliamento aumenterebbe però la complessità della ricerca e richiederebbe una nuova valutazione della tipizzazione e della sicurezza delle espressioni.

## **4. Utilizzare più run evolutivi indipendenti**

Una direzione importante sarebbe ripetere l'evoluzione con differenti seed casuali.

Si potrebbero confrontare:

- fitness migliore raggiunta;
- fitness media della popolazione;
- generazione in cui viene trovato il miglior individuo;
- complessità degli alberi;
- equivalenza funzionale tra le regole migliori;
- prestazioni su un insieme di test comune.

Questo permetterebbe di capire se la soluzione attuale è un risultato ricorrente oppure il prodotto di una particolare esecuzione.

## **5. Aumentare il numero di scenari di training e test**

Si potrebbero utilizzare più configurazioni iniziali, variando non soltanto la posizione dei seed, ma anche:

- il numero di seed;
- la distanza minima tra i seed;
- le dimensioni della griglia;
- la distribuzione spaziale delle condizioni iniziali.

In questo modo la GP sarebbe spinta a evolvere regole meno dipendenti da una particolare configurazione.

Una possibile estensione sarebbe valutare una stessa regola su griglie di dimensioni differenti, verificando quanto il comportamento sia indipendente dalla scala dell'ambiente.

## **6. Ottimizzazione multi-obiettivo**

La fitness attuale combina densità e connettività in un unico valore.

Un'alternativa sarebbe utilizzare un algoritmo evolutivo multi-obiettivo, come NSGA-II.

Invece di assegnare pesi fissi alle metriche, l'algoritmo cercherebbe un insieme di soluzioni non dominate.

Si otterrebbe quindi un *Pareto front* di regole differenti:

- alcune più connesse;
- altre più vicine alla densità desiderata;
- altre ancora potenzialmente più ramificate.

Questo permetterebbe di scegliere successivamente una regola in base alle caratteristiche desiderate per l'ambiente generato.

## **7. Migliorare l'analisi topologica delle grotte**

Si potrebbe trasformare lo scheletro tridimensionale in un grafo:

- nodi corrispondenti a intersezioni e punti terminali;
- archi corrispondenti a tunnel;
- pesi degli archi proporzionali alla lunghezza dei passaggi.

Questo consentirebbe di misurare caratteristiche più significative:

- numero di intersezioni reali;
- numero di tunnel;
- lunghezza media dei tunnel;
- distanza tra camere;
- numero di vicoli ciechi;
- centralità dei nodi;
- percorsi più brevi tra due ambienti.

Un grafo topologico fornirebbe una descrizione più interpretabile della struttura generata rispetto al semplice conteggio dei voxel dello scheletro.

## **8. Rendere la dinamica del CA più flessibile**

Un'altra possibilità sarebbe introdurre regole capaci di modificare anche voxel d'aria già esistenti.

Questo permetterebbe di sperimentare sistemi in cui i tunnel possono restringersi, ampliarsi o modificarsi durante la simulazione.

Si potrebbe inoltre introdurre un numero maggiore di stati, per esempio distinguendo:

- roccia;
- aria;
- materiale distruttibile;
- acqua o altri elementi ambientali.

Si tratterebbe però di un'evoluzione più sostanziale del modello, non di una semplice modifica della GP.

## **9. Integrazione con Minecraft e valutazione in un ambiente di gioco**

Una possibile estensione applicativa sarebbe esportare le griglie tridimensionali generate in un formato utilizzabile da Minecraft o da un altro ambiente 3D. Questa integrazione non è necessaria per il funzionamento del sistema CA-GP né per gli esperimenti di ottimizzazione svolti: rappresenterebbe un livello applicativo aggiuntivo, utile per visualizzare le strutture generate in un contesto concreto.

L'esportazione su Minecraft potrebbe prevedere l'associazione dei voxel d'aria e roccia a blocchi del gioco e la conversione automatica della griglia in una struttura esplorabile. In questo modo sarebbe possibile osservare direttamente la geometria dei tunnel e degli spazi generati, affiancando alle visualizzazioni volumetriche una rappresentazione immersiva.

Un ulteriore sviluppo consisterebbe nel valutare le strutture anche dal punto di vista della loro effettiva attraversabilità. La connettività matematica utilizzata nel progetto misura la presenza di una componente d'aria principale, ma non garantisce da sola che un personaggio possa muoversi agevolmente nell'ambiente. Per esempio, non considera direttamente la larghezza dei passaggi, l'altezza libera, gli ostacoli o la presenza di percorsi accessibili da un ingresso.

In un'estensione di questo tipo si potrebbero introdurre agenti virtuali o test automatici per analizzare:

- raggiungibilità degli ambienti a partire da uno o più ingressi;
- possibilità di movimento attraverso tunnel e camere;
- larghezza e altezza dei passaggi;
- presenza di percorsi alternativi e vicoli ciechi;
- distanze di percorrenza e difficoltà di esplorazione.

Si potrebbe infine affiancare alle metriche geometriche una valutazione qualitativa. Questo consentirebbe di studiare il rapporto tra proprietà misurabili della struttura e percezione dell'esperienza di esplorazione.


# **Conclusioni scientifiche**

**1: la Genetic Programming è stata in grado di evolvere una regola locale che migliora la fitness rispetto alla baseline.**

La regola GP ha ottenuto una fitness media di 0.85656 contro 0.76155 della baseline, vincendo in tutti e dieci gli scenari di test considerati.

**2: la regola evoluta conserva le proprie prestazioni su configurazioni iniziali non utilizzate durante il training.**

La fitness media sui test è molto vicina a quella ottenuta durante l'evoluzione. Questo costituisce un'indicazione positiva di generalizzazione rispetto alle condizioni iniziali considerate.

**3: la qualità di una struttura dipende dalla funzione di valutazione adottata.**

La baseline genera strutture con una connettività più elevata, mentre la GP ottiene una fitness complessiva migliore grazie a un compromesso più favorevole tra densità e connettività.

Non esiste quindi una regola migliore in assoluto: esiste una regola migliore rispetto agli obiettivi definiti.

**4: la complessità sintattica della soluzione non coincide necessariamente con la sua complessità funzionale.**

La regola evoluta è rappresentata da un albero di 8 nodi, ma è equivalente a una condizione più semplice.

Questo mostra sia la capacità della GP di trovare soluzioni non progettate manualmente, sia l'utilità di considerare la semplicità delle espressioni durante l'evoluzione.

**5: densità e connettività non sono sufficienti a descrivere completamente la qualità morfologica di una grotta.**

L'analisi morfologica evidenzia differenze tra baseline e GP, ma per descrivere in modo più completo la complessità geometrica delle strutture sarebbero necessarie metriche più specifiche.


# **Possibili domande**

**1. Perché hai scelto la Genetic Programming invece di un algoritmo genetico classico?**

Perché l'oggetto da ottimizzare è una funzione locale, che può essere rappresentata naturalmente come un albero di espressioni. La GP permette di evolvere direttamente la struttura della funzione, mentre un algoritmo genetico classico richiederebbe una codifica alternativa, ad esempio un vettore di parametri o una tabella di lookup.

**2. Perché hai scelto un vicinato di 26 voxel per il CA, ma una connettività a 6 vicini per la fitness?**

Perché le due operazioni hanno finalità differenti. Il vicinato di Moore considera tutte le adiacenze spaziali, incluse quelle diagonali, nella dinamica locale. La connettività a 6 vicini considera invece soltanto i contatti tra facce, fornendo un'approssimazione più prudente dell'attraversabilità fisica.

**3. Perché la GP non evolve l'intera funzione di transizione?**

Perché alcuni comportamenti sono stati fissati per garantire proprietà fondamentali del sistema: persistenza dell'aria, avvio dello scavo dai semi e conservazione della roccia completamente circondata da roccia. La GP si concentra quindi sulla parte della funzione che si vuole ottimizzare.

**4. Come fai a sapere che la regola non ha semplicemente memorizzato gli scenari di training?**

La regola è stata valutata su dieci configurazioni iniziali distinte da quelle utilizzate durante l'evoluzione. La fitness media è rimasta vicina a quella del training. Questo suggerisce generalizzazione rispetto agli scenari considerati, pur non essendo una prova di generalizzazione universale.

**5. Perché la GP ha prodotto un albero così complesso se la regola equivalente è semplice?**

Perché la funzione di fitness considera soltanto il comportamento del CA, non la complessità della rappresentazione. Senza una penalizzazione della dimensione dell'albero, la GP può accumulare operatori e sottoespressioni ridondanti. Una possibile soluzione sarebbe introdurre una parsimony pressure.

**6. La regola GP è migliore della baseline?**

È migliore rispetto alla funzione di fitness adottata e sui dieci scenari di test: ha ottenuto una fitness maggiore in tutti e dieci. Non è però migliore sotto ogni singola metrica, perché la baseline ha una connettività media superiore. La conclusione corretta è che la GP ha trovato un compromesso complessivamente più favorevole secondo gli obiettivi definiti.

**7. Perché non hai usato direttamente una metrica di complessità delle grotte nella fitness?**

Per mantenere inizialmente il problema gestibile e studiare il comportamento fondamentale del sistema. L'analisi morfologica è stata aggiunta come valutazione descrittiva separata. In futuro si potrebbero integrare metriche più specifiche, ma sarebbe necessario definire con attenzione che cosa si intende per una grotta morfologicamente interessante.

---

Il risultato sperimentale è positivo: la GP ha individuato una regola che migliora il compromesso tra densità e connettività rispetto alla baseline, mantenendo prestazioni simili su scenari di test non utilizzati durante l'evoluzione.

Allo stesso tempo, il lavoro presenta limiti riconoscibili e scientificamente interessanti: il numero contenuto di scenari, l'assenza di run evolutivi indipendenti, la funzione di fitness semplificata, la complessità ridondante dell'albero e la valutazione morfologica ancora euristica.

Questi limiti non annullano il risultato. Delimitano ciò che è stato effettivamente dimostrato e indicano le direzioni nelle quali il sistema potrebbe essere migliorato.