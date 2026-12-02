# Roadmap  

1. Definizione del progetto: cosa voglio ottenere e come voglio farlo  
    - [x] Problema da affrontare: creazione sistema sotterraneo di grotte e caverne connesse
    - [x] Evoluzione del sistema sotterraneo: Cellular Automata 3D
    - [x] Evoluzione della regola di generazione: Genetic Programming
    - [x] Opzione finale: visualizzazione su Minecraft  
2. Progettazione CA: tecnica di scavo/erosione  
    - [x] Definire la griglia 3D e gli stati roccia/aria  
    - [x] Definire il vicinato: vicinato Moore a 26 celle  
    - [x] Definire update degli stati della griglia: aggiornamento sincrono  
    - [x] Definire l'inizializzazione della griglia con seed d'aria casuali distanziati (punti di nucleazione)  
    - [x] Decidere dinamica di scavo: irreversibile (erosione)
    - [x] Definire i bordi fissi di roccia: limite della griglia   
    - [x] Fissare dimensioni, numero di seed, distanza minima e iterazioni  
    - [x] Definire i test di correttezza del CA  
3. Progettazione del GP: come genera/modifica regole del CA
    - [x] Comprendere la rappresentazione ad alberi  
    - [x] Definire terminali e operatori  
    - [x] Definire la grammatica e i vincoli delle regole  
    - [x] Studiare selezione, crossover e mutazione  
    - [x] Definire popolazione, generazioni ed elitismo  
    - [ ] Decidere se utilizzare DEAP o implementare il GP autonomamente  
4. Metriche e funzione fitness: definire un metodo misurabile per stabilire cosa caratterizza una grotta "interessante"  
    - [x] Componenti della fitness: densità d'aria e connettività  
    - [x] Peso componenti nella prima fitness  
    - [x] Approfondire branching, dead ends e dimensioni delle camere  
    - [x] Decidere quali metriche entrano nella fitness  
    - [x] Definire come gestire risultati degeneri (tutto roccia o quasi tutto aria)  
    - [x] Verificare che le metriche siano coerenti con il modello 3D  
5. Implementazione del CA e della baseline: sistema di generazione di grotte funzionante senza GP  
    - [ ] Creare l'inizializzazione dei seed.
    - [ ] Implementare l'aggiornamento del CA.
    - [ ] Implementare l'irreversibilità dello scavo.
    - [ ] Implementare la regola baseline.
    - [ ] Realizzare le prime visualizzazioni 3D.
    - [ ] Scrivere test automatici.
    - [ ] Verificare la crescita e l'arresto dell'erosione.
6. Implementazione del GP: algoritmo di evoluzione delle regole di erosione  
    - [ ] Implementare la rappresentazione delle regole.
    - [ ] Implementare la generazione della popolazione.
    - [ ] Implementare selezione, crossover e mutazione.
    - [ ] Collegare GP, CA e fitness.
    - [ ] Registrare i risultati di ogni generazione.
    - [ ] Verificare che il processo evolutivo funzioni correttamente.
7. Esperimenti e valutazione: quanto prodotto risponde alla domanda iniziale (riesco con GA e GP a generare un sistema sotterraneo interessante?)  
    - [ ] Eseguire il training su 5 inizializzazioni.
    - [ ] Valutare la regola migliore.
    - [ ] Eseguire test su 10 inizializzazioni nuove.
    - [ ] Confrontare GP e baseline sugli stessi seed.
    - [ ] Analizzare fitness e metriche individuali.
    - [ ] Visualizzare le grotte generate.
    - [ ] Interpretare risultati positivi e negativi.
8. Considerazioni finali  
    - [ ] Architettura e scelte implementative  
    - [ ] README e risultati (anche negativi)  
    - [ ] Limiti e possibili estensioni  
    - [ ] Presentare visualizzazioni significative  

# 1. Definizione del problema  

## 1.1. Cosa voglio ottenere?  

> Da un volume 3D pieno voglio ottenere un sistema di caverne esplorabili e idealmente visualizzabile su Minecraft (fase finale opzionale)  

La struttura tridimensionale di partenza sarà composta prevalentemente di roccia (spazi pieni) e in piccola parte di aria (singoli spazi vuoti), i punti di nucleazione da cui partirà la dinamica di erosione generante una struttura che evita:  
* una disposizione "a scacchiera" di blocchi pieni/vuoti  
* un'unica cavità o uno spazio completamente pieno  
* tunnel non connessi tra loro  

in quanto poco interessanti purché valide matematicamente.  

> L'obiettivo non è generare il sistema di caverne in sé, ma trovare una regola per la sua generazione  

Cioè trovare una funzione matematica che, ripetutamente applicata ad una griglia tridimensionale rappresentante lo spazio, generi strutture interessanti.  

> Oggetto di ottimizzazione: regola di transizione del Cellular Automation  

GP deve quindi trovare una regola generalizzabile per la generazione di un sistema di caverne in un ambiente 3D attraverso dei parametri scelti dall'esterno (es: non voglio che le caverne siano collegate tra loro, voglio che in ogni grande caverna ci siano dei pilastri che collegano il pavimento con il soffitto, ...). Non vengono dati i parametri di generazione delle grotte, ma solo che "aspetto" deve avere la soluzione attesa.  

## 1.2. Idea preliminare: CA 

Griglia tridimensionale $W\times H\times D$ con ogni posizione identificata dalle coordinate $(x,y,z)$ e possedente uno stato binario $A_t(x,y,z)\in\{0,1\}$, dove:  
* $A_t=0$: aria  
* $A_t=1$: roccia  
* $t$: iterazione corrente del CA  

La griglia completa al tempo $t$ è quindi:  

$$A_t\in\{0,1\}^{W\times H\times D}$$

Le celle attorno ad una posizione $(x,y,z)$ appartengono al vicinato di Moore. Considero inizialmente un vicinato di 26 voxel ($3^3-1$, che è il punto di riferimento).

La funzione di transizione del CA riceve due informazioni:  

$$f(s,n)\to\{0,1\}$$

* $s\in\{0,1\}$: stato corrente della cella  
* $n\in\{0,1,\dots,26\}$: numero di vicini che sono in stato roccioso  

e restituisce il nuovo stato del punto di riferimento che dipende dal n° di vicini "vuoti" attualmente presenti nel vicinato (es: $n\lt26$ significa che il punto è in prossimità di una cavità già scavata, $n=26$ indica invece che il punto è un'origine della nucleazione).  

### Versione iniziale  

La griglia completa $A_0$ è inizializzata con valori casuali di roccia e aria e la funzione trovata era in grado di scavare o riempire lo spazio. Questa veniva applicata a diversi seed casuali iniziali con diverse configurazioni di $A_0$ per poi fare una media e valutarne la fitness.  

### Versione attuale  

La griglia completa $A_0$ è inizializzata a quasi tutta roccia con solo dei punti di nucleazione da cui parte l'erosione irreversibile dello spazio tramite la funzione trovata. La componente casuale è ridotta anche se sempre presente (assegnazione casuale dei punti di nucleazione in seed non troppo vicini) ma la prestazione di una funzione è più evidente perché la baseline è meno impattante sulle prestazioni.  

$$A_0(x,y,z)=\begin{cases}0,&\text{se }(x,y,z)\text{ è un seed}\\1,&\text{altrimenti}\end{cases}$$

> Oss: non avrebbe senso partire da una configurazione di pienezza totale perché ogni punto non avrebbe discriminanti dagli altri per essere cambiato in aria dalla funzione di transizione, prevenendo la generazione spontanea sdi strutture asimmetriche.  

La regola avrà quindi una forma del tipo:  

$$f(s,n)=\begin{cases}0,&\text{se }s=0\\g(n),&\text{se }s=1\end{cases}$$

con $g(n)$ che è la funzione che dev'essere evoluta dal GP. Questa deve possedere un vincolo strutturale per evitare il comportamento della versione iniziale: $g(26)=1$. Questo previene la possibilità che un punto pieno completamente circondato da roccia venga tramutato in aria arbitrariamente (l'erosione può partire solo da punti già erosi o punti di nucleazione).

Per la transizione di uno specifico punto $(x,y,z)$ si può quindi scrivere:  

$$A_{t+1}(x,y,z)=f(A_t(x,y,z),n_t(x,y,z))$$

Dove $A_t$ ritorna un unico valore (stato del punto all'istante $t$) e $n_t\in\N$ rispetto al punto di riferimento.  

La funzione viene quindi applicata a tutte le celle della griglia in maniera sincrona e dopo un certo numero di iterazioni otteniamo il sistema di caverne finale.  

Oss: non aggiorno la griglia mentre la attraverso.  

> Iterativamente: stato attuale dell'intera griglia -> calcolo stato successivo di tutte le celle -> applico  

In questo modo permetto la creazione di sistemi di caverne separati che idealmente dovrebbero incontrarsi.  

La regola determina come il fronte di espansione/erosione si comporta ad ogni iterazione, ma il vicinato di Moore non è sufficiente a determinare la logica di espansione (es: direzione, larghezza, altezza, ...). Per verificare che tunnel e camere siano presenti nel sistema sotterraneo utilizzo il GP.

## 1.3. Idea preliminare: GP  

La rappresentazione del modello attuale è semplificata rispetto a quella iniziale perché ho eliminato un comportamento importante: la possibilità che una cella vuota possa trasformarsi in piena. Ora la dinamica da modellare è quella di erosione, quindi le celle possono subire un'unica trasformazione: da piene a vuote.  

L'evoluzione è passata da $f(s,n)$ a $g(n)$, riducendo lo spazio delle regole (escludendo tutte quelle per cui uno spazio vuoto può essere riempito) e - auspicabilmente - diminuendo il numero di iterazioni necessarie per trovare una regola accettabile.  

### Rappresentazione degli alberi  

Il GP costruirà alberi utilizzando nodi terminali:  
* $n$  
* costanti numeriche 0, 1, 5, 10, 15, 20, 26  

Operatori:  
* aritmetici: +, -, *  
* confronti: >, <, ==  
* logici: AND, OR, NOT  

La grammatica dovrà garantire espressioni valide con decisione booleana (es: $g(n)=(n\lt24)$ oppure $g(n)=((n\lt20)\land(n\gt5))$).  

Dei possibili parametri candidati potrebbero essere:  
* popolazione: 30  
* generazioni: 30-50  
* tournament selection: 3  
* crossover: 70%  
* mutation: 25%  
* reproduction: 5%  
* elitismo: 2  
* profondità massima degli alberi: 5-7  

### Ottimizzazione  

Ho definito il dominio e il codominio di $f$ (funzione di generazione del sistema sotteraneo), quindi il suo comportamento, ma so quale funzione specifica lo rispetti.  

> Non è mio compito trovarla  

Voglio che sia l'algoritmo a trovarla in modo che:  
1. si comporti matematicamente come esplicitato  
2. generi un risultato interessante  

> Definisco quindi una misurazione della qualità della funzione trovata: la mia fitness $F(f)$  

In modo da poter valutare il risultato prodotto dal mio algoritmo, altrimenti non sarei in grado di dire se la soluzione trovata all'iterazione $i$ è migliore di quella trovata all'iterazione $i-1$.  

Il problema diventa quindi:  

$$f^*=\arg\max_{f\in\mathcal{F}}F(f)$$

Dove:  
* $\mathcal{F}$: insieme regole ammissibili  
* $F(f)$: punteggio ottenuto dalla regola $f$  
* $f^*$: regola che ottiene il punteggio migliore  

Quindi si può capire che il modo in cui assegnamo i punteggi è tanto importante quanto il modo in cui andiamo a definire il [comportamento della funzione](#12-idea-preliminare-ca). Se definito male infatti, rischia di valorizzare funzioni generative non interessanti.  

Sulla base della metrica la GP esplora l'insieme delle regole da me definito in precedenza e cerca quelle con valore maggiore.  

#### Parallelo con Mathematical Optimization  

Abbiamo:  
* uno spazio delle soluzioni discreto: le regole ammissibili  
* una funzione obiettivo: la fitness  
* un algoritmo di ricerca: GP  
* dei vincoli: le regole devono essere valide e lo stato ritornato dev'essere binario  
* un criterio di confronto: regole valutate usando gli stessi scenari iniziali  

> Attenzione però: la ricerca nello spazio delle soluzioni tramite GP non è esaustivo, ma euristico  

### Comportamenti da valutare  

#### Densità d'aria  

Voglio evitare volumi completamente pieni o vuoti. Definisco:  

$$\rho=\frac{N_{air}}{N_{total}}\\\rho_{target}=0.35$$

Dove $N_{air}$ è il n° di celle d'aria su tutto il volume considerato.  

La fitness relativa sarà:  

$$F_{density}=\max(0,1-\frac{|\rho-\rho_{target}|}{\rho_{target}})$$

Funzionamento: il punteggio maggiore è assegnato alle grotte con una percentuale d'aria vicina al target.  

#### Connettività  

Voglio ottenere cavità connesse, un vero e proprio sistema sotterraneo, non spazi isolati.  

Utilizzo la connettività 6-neighbor (uno per faccia del cubetto che rappresenta una posizione nello spazio) per verificare l'accessibilità tra voxel adiacenti tramite facce condivise:  

$$F_{connectivity}=\frac{L}A$$
* $A$: n° celle d'aria totali nella griglia  
* $L$: n° celle appartenenti alla componente d'aria connessa più grande  

Il punteggio tende a 1 quando quasi tutta l'aria appartiene ad un unico sistema connesso. 

### Fitness  

Scelgo di privilegiare la connettività delle grotte piuttosto che ottenere un volume d'aria maggiore:  

$$F=0.4\cdot F_{density}+0.6\cdot F_{connectivity}$$

Possibili ampliamenti futuri della fitness:  
* n° componenti connesse  
* dimensione componenti  
* n° diramazioni  
* n° estremità dei passaggi  
* dimensioni cavità  
* complessità superficie interna  
* diversità sistema generato a fronte di seed differenti  

## 1.4 Idea progettuale

### Baseline  

Come baseline definisco una regola di erosione semplice, valutata sugli stessi seed iniziali usati dal GP per la generazione della sua regola. Ad esempio:  

$$g_{basseline}(n)=\begin{cases}0,&n\lt24\\1,&n\ge24\end{cases}$$

## Protocollo sperimentale  

Necessario per differenziare tra una regola "fortunata" da una che sistematicamente "si comporta bene".  

1. Sviluppo: configurazione iniziale fissa per verificare che CA, erosione e metriche funzionino  
2. Training: ogni regola generata dal GP viene valutata sulle stesse 5 configurazioni iniziali. La fitness utilizzata per valutarla è la media tra questi risultati  
3. Test: confronto la regola selezionata con la baseline sugli stessi 10 seed mai usati per il training  
4. Analisi: confronto fitness, densità, connettività, metriche strutturali e visualizzazioni 3D  

# 2. CA

## 2.1. Dinamica di erosione  

Con l'attuale definizione del problema, se una cella ha 20 vicini rocciosi significa che 6 vicini d'aria.  

> Come deve agire la regola: deve scavare tutte le celle che hanno almeno 6 vicini d'aria o solo alcune?  

Scenari:  
1. erosione aggressiva: pochi vicini d'aria bastano a innescare uno scavo (il fronte procede velocemente)  
2. erosione selettiva: se una cella è sufficientemente esposta all'aria innesca uno scavo (fronte più contenuto)  
3. erosione condizionata: lo scavo avviene solo in un intervallo specifico di vicini rocciosi (es: tra 24 e 10)  

La più interessante è la (3), in quanto ritengo possa aiutare nella definizione di situazioni più complesse.  

> Ricordo: non devo scrivere regole ma devo capire quali sono le proprietà che la regola dovrebbe avere attraverso l'idea delle grotte che voglio che generi  

Vincoli fisici del modello - definiscono il modello:  
* irreversibilità (erosione, non generazione)  
* bordi fissi (dimensione del volume)  
* nessuno scavo in celle completamente isolate (solo roccia)  

Proprietà desiderate - valutano il modello:  
* densità d'aria  
* connettività  
* diramazioni  
* camere  
* varietà  

Una cella nella griglia 3D quindi si ritroverà in una di queste situazioni:  
1. è vuota: già scavata  
2. appartiene al fronte di erosione: è piena ma ha almeno un vicino vuoto  
3. è dormiente: completamente circondata da roccia  

La maggior parte del comportamento di erosione si concentra nello scenario (2). Per il quale definisco l'insieme delle celle interessate (al fronte):  

$$E_t=\{v|A_t(v)=1\lor n_t(v)\lt26\}$$

cioè quelle che potrebbero essere scavate all'istante $t$.  

> Il CA definisce quali celle sono raggiungibili dall'erosione e il GP decide quali di queste vengono effettivamente erose  

## 2.2. Osservazioni sulla crescita della zona scavata  

### 1

Una cella non può tornare roccia, quindi la funzione che regola la crescita del volume d'aria è monotona non decrescente:  

$$A_{t+1}^{air}\ge A_t^{air}\Rarr\rho_{t+1}^{air}\ge\rho_t^{air}$$

Lo spazio delle possibili funzioni che definiscono l'erosione si restringe quindi:
* non si possono verificare oscillazioni di aria e roccia  
* non si possono perdere cavità già formate  
* una regola potrebbe fermare l'erosione ad esempio dopo aver raggiunto una configurazione stabile:  
    > Quando $A_{t+1}=A_t\Rarr A_{t+1}^{air}-A_t^{air}=0$  

Ha senso introdurre uno storico della crescita del volume vuoto (aria) per capire come sta operando la funzione. L'obiettivo è evitare che venga scoperta una regola troppo rigida o troppo permissiva che rispettivamente fermi troppo presto la crescita o permetta di occupare tutto il volume pieno a disposizione.  

### 2  

Grotte molto diverse in morfologia possono avere la stessa fitness con le proprietà attuali (densità d'aria e connettività).  

È necessario introdurre una terza proprietà per descrivere la qualità strutturale di una grotta. La scelta ricade tra:  
* branching: quanto il sistema sotterraneo presenta diramazioni  
* dead ends: quanti passaggi terminano senza aver realizzato connessioni  
* chamber size: quanto sono grandi e distribuite le regioni più ampie (es: rapporto tra volume di aria derivato da ampie camere e volume di aria derivato da diramazioni)

## 2.3. Importante limitazione  

Attualmente la scelta di erosione di un blocco dipende solo dal numero di vicini che sono aria/roccia, ma non dalla loro posizione.  

Questo può limitare la forma delle strutture generate e la variabilità della generazione.  

> In futuro potrebbe essere interessante (in caso di limiti evidenti del modello attuale) andare ad aggiungere un'informazione riguardo la disposizione spaziale dei vicini  

Opzioni:  
1. aggiungere distribuzione dei vicini lungo gli assi (es: $n=(n_x,n_y,n_z)\Rarr g(n)=g(n_x,n_y,n_z)$)  
2. aggiungere direzione di erosione rispetto al nucleo originale, per poter generare strutture consce dello spazio percorso (es: campo spaziale e gradiente)  

Per adesso cerco di ottenere un risultato più interessante scientificamente: tramite regole semplici è possibile generare strutture sufficientemente varie e complesse.  

## 2.4. Distanza tra i punti di nucleazione  

Utilizzo il concetto di distanza di Chebyshev: tra due voxel $(x_1,y_1,z_1),(x_2,y_2,z_2)$ impongo  

$$d_{\infin}=\max(|x_1-x_2|,|y_1-y_2|,|z_1-z_2|)\ge3$$

in modo che le immediate vicinanze dei seed non si sovrappongano. Inoltre in questo modo vado anche a scegliere punti interni alla griglia e non di frontiera, i quali rimangono sempre roccia e non possono essere scavati (semplificazione delle condizioni di contorno).  

Scelgo di utilizzare 5 seed (voxel) iniziali scelti con distribuzione uniforme tra tutti quelli possibili nel volume per 5 configurazioni diverse e per ognuno valuterò le regole generate sulla base degli altri seed.  

Passaggi logici:  
* Leggiamo la griglia attuale: consideriamo la configurazione $A_t$  
* Individuiamo le celle di roccia: le celle già aria rimangono aria  
* Calcoliamo $n$: per ogni cella di roccia contiamo i vicini rocciosi
* Applichiamo la regola: il risultato di $g(n)$ stabilisce se la cella rimane roccia o diventa aria
* Creiamo la nuova griglia: salviamo tutti i risultati in $A_{t+1}$, senza modificare $A_t$ durante il calcolo  

Proprietà fondamentale:  

$$A_{t+1}=F(A_t)$$

## 2.5. Condizioni d'arresto dello scavo  

Mediante il verificarsi di una di queste due condizioni:  
1. Nell'ultima iterazione nessuna cella è stata scavata (condizione di stabilità): essendo infatti la regola deterministica, qualsiasi altra iterazione produrrà lo stesso risultato  
2. Si è raggiunto il budget di iterazioni disponibile (es: 20)  

> Oss: non imposto come limite il raggiungimento del 35% del volume come aria perché quella dev'essere una metrica di valutazione e non una condizione di generazione del sistema sotterraneo. In questo modo il sistema può avere meno o più percentuale di aria nel volume generale.  

## 2.6. Relazione CA - GP  

CA non deve conoscere intera struttura dell'albero GP, riceve solo una funzione $g(n)$ che dato $n$ restituisce una decisione (scavo o non scavo):  

$$g:\{0,\dots,24\}\to\{0,1\}\\g(25)=0\\g(26)=1$$

Dove il primo vincolo serve a partire sempre dai punti di nucleazione e il secondo a non scavarne degli altri.  

Quindi l'evoluzione lasciata a GP è solo nel range 0-24.  

Regola baseline (aggressiva):  

$$g_{baseline}(n)=\begin{cases}0,&n\le25\\1,&n=26\end{cases}$$

$\hookrightarrow$ scava ogni cella che almeno un vicino d'aria.  

## 2.7. Test del comportamento iniziale  

|Test|Comportamento atteso|
|---|---|
|Inizializzazione|Esattamente 5 seed d'aria|
|Distanza seed|	Distanza Chebyshev almeno 3|
|Bordi|	Rimangono sempre roccia|
|Irreversibilità	|Nessuna cella aria torna roccia|
|Aggiornamento	|Sincrono, indipendente dall'ordine di scansione|
|Isolamento	|Una cella con 26 vicini rocciosi non viene scavata|
|Avvio erosione	|Con g(25)=0, il primo fronte può avanzare|
|Arresto	|La simulazione termina se non ci sono cambiamenti|
|Limite temporale|	Non supera 20 iterazioni|
|Riproducibilità | Due inizializzazioni con lo stesso seed del generatore casuale devono produrre esattamente la stessa matrice iniziale|

> Oss. possibile limitazione del movimento nelle grotte: vicinato di Moore a 26 celle determina come si propaga l'erosione, mentre la connettività a 6 celle determina la qualità della soluzione. Quindi una connettività diagonale viene considerata valida dal CA nonostante potrebbe impossibilitare l'esplorazione => da valutare in fase di fitness.  

## Specifiche finali del CA  

Rappresentazione
- Griglia binaria 3D NumPy.
- Dimensioni: 24 × 16 × 24.
- 0 = air, 1 = rock.  

Inizializzazione
- Volume inizialmente pieno di roccia.
- 5 voxel d'aria singoli per configurazione.
- Posizioni casuali uniformi tra quelle ammissibili.
- Distanza minima Chebyshev: 3.
- Seed casuale registrato per riproducibilità.  

Dinamica
- Vicinato Moore 3D: 26 celle.
- Aggiornamento sincrono.
- Bordi fissi di roccia.
- Scavo irreversibile.
- Nessuna creazione di aria in celle con 26 vicini rocciosi.  

Regola

$$f(s,n)=\begin{cases}0,&s=0\\0,&s=1,\ n=25\\1,&s=1,\ n=26\\g(n),&s=1,\ 0\leq n\leq24\end{cases}$$

Terminazione
- Massimo 20 iterazioni, inizialmente.
- Arresto anticipato se non cambia nessuna cella.
Valutazione
- Densità d'aria.
- Connettività 6-neighbor.
- Registrazione delle nuove celle scavate a ogni iterazione.  

# 3. GP  

## 3.1. Definizione della grammatica  

Nodi degli alberi:  
* variabile $n$  
* costanti $\{0,\dots,24\}$  
* operatori di confronto: $\gt,\lt,=, \ge,\le$  
* operatori booleani: AND, OR, NOT  

Vincoli:  
* ogni regola (albero) deve restituire un booleano *True/False* che rappresenta lo stato della cella (rispettivamente *roccia/aria*)  
* l'albero ha un limite di profondità impostato a (es) 5  
* non si possono modificare i casi $n=25,26$, gestiti internamente dal CA  

Quindi i nodi di confronto devono ricevere costanti e una variabile, mentre i nodi booleani devono ricevere solo condizioni booleane.  

> Possibile limitazione e ampliamento futuro: operazioni matematiche (+,-,*,/). Nel caso le grotte generate siano troppo limitate  

$\hookrightarrow$ È possibile ottenere strutture sotterranee interessanti facendo evolvere esclusivamente regole basate sul numero di vicini rocciosi, senza informazioni spaziali aggiuntive e senza operazioni matematiche complesse?  

## 3.2. Concetto di popolazione  

Un individuo è una regola di transizione del CA (es: ind1 = $n\gt18$, ind2 = $(n\lt23)\ \&\&\ (n\gt10)$), quindi una popolazione è un insieme di regole.  

Ogni regola è rappresentata come un albero.  

Ognuna di queste può essere usata nel CA per ottenere una caverna ed essere valutata con la fitness.

### Generazione di una popolazione iniziale  

Sfrutto Ramped-Half-and-Half:  
* 50% della popolazione viene generato con metodo Full: fino a che non raggiungono profondità massima  
* 50% viene generato con metodo Grow: con dimensione variabile tra la minima e la massima  

Parametri iniziali:  
* dimensione della popolazione: 30 individui (regole/alberi)  
* profondità consentite: da 2 a 5  
* distribuzione metodo Ramped Half-and-Half: 50-50  

> Oss. possibile limitazione: individuazione delle regole duplicate. Da implementare in futuro se monitoro troppi duplicati  

### Concetto di diversità funzionale  

Alberi diversi non vuol dire necessariamente costruzioni diverse in pratica, anzi, bisognerebbe verificare che funzioni simili come $n\lt18$ e $n\le17$ producano lo stesso risultati per tutti i valori del dominio ($n\in\{0,\dots,24\}$).  

## 3.3. Selection: tournament  

Scelgo la tournament selection con $k=3$ inizialmente, così da non arrivare a convergenza prematura con una pressione selettiva troppo alta per 30 individui.  

I genitori verranno selezionati in tornei separati.  

## 3.4. Crossover: subtree  

Scelgo subtree crossover con validazione post-scambio, in modo da verificare che la logica della regola sia mantenuta e la profondità dell'albero che la rappresenta non sia superiore alla profondità massima dei genitori (in tal caso scelgo un altro punto di crossover). 

Parametri:  
* probabilità di crossover: 70%  
* selezione nodi: dipende dalla strongly typed grammar  
    * lo scambio può avvenire solo sottoalberi che ritornano lo stesso tipo: booleani con booleani (sia operatori di confronto che booleani) e costanti/variabili con costanti/variabili
    * casuale tra quelli compatibili  

> Oss: così è possibile scambiare anche sottoalberi con un numero diverso di figli (es: AND con NOT)  

## 3.5. Mutation: subtree  

In modo molto simile al crossover, con le stesse accortezze sulla tipizzazione e sulla profondità massima dell'albero ottenuto.  

Parametri:  
* probabilità di mutazione fissata inizialmente al 30%  
* profondità massima del sottoalbero generato pari a 2 (per introdurre non troppe variazioni alla regola originale)  

## 3.6. Elitism  

Scelgo di mantenere i migliori 2 individui della popolazione precedente in quella successiva, andando a generare solo gli individui rimanenti (28).  

Come primo valore è una percentuale ragionevole (6,7%) della popolazione.  

## 3.7. Reproduction  

> Oss: si potrebbe valutare di riutilizzare così come sono un 5% di individui dalla popolazione precedente, come se sopravvivessero fino alla prossima generazione, indipendentemente dalla loro fitness (al contrario dell'elitismo)  

## Specifiche finali del GP  

* Rappresentazione: Tree-based GP  
* Grammatica: Boolean expression  
* Terminali: $n$, interi 0–24  
* Confronti: $\lt,\gt,=,\le,\ge$  
* Operatori booleani: AND, OR, NOT  
* Popolazione: 30  
* Generazione iniziale:	Ramped Half-and-Half  
* Profondità: 2-5  
* Selezione: Tournament, k = 3  
* Crossover: Strongly typed subtree crossover 70%  
* Mutazione: Subtree mutation 30%  
* Elitismo:	2 individui  
* Generazioni: 30–50, da verificare  

# 4. Metriche e fitness  

## Metriche  

Metriche iniziali individuate:  
* densità d'aria: $\rho=\frac{N_{air}}{N_{tot}}$ con $\rho_{target}=35%$  
    * ottenendo $F_{density}=\max(0,1-\frac{|\rho-\rho_{target}|}{\rho_{target}})$  
    * > Oss: va calcolata rispetto ai blocchi effettivamente modificabili dall'algoritmo, e non anche quelli esterni, di bordo, che rimangono sempre roccia
* connettività: $F_{connectivity}=\frac{L}A$  
    * dove $L$ è il n° di voxel appartenenti alla componente d'aria connessa più grande e $A$ sono i voxel d'aria totali

L'accessibilità effettiva è valutata attraverso la 6-neighbor connectivity, quindi due voxel sono considerati collegati solo nel caso in cui condividono una faccia del cubo che li rappresenta nello spazio 3D.  

Infine avevo ipotizzato una fitness del tipo:  

$$F=0.4\cdot F_{density}+0.6\cdot F_{connectivity}$$

> Oss: la fitness definita in questo modo potrebbe essere troppo semplice per permettere la generazione di strutture sufficientemente complesse, quindi inizialmente va bene ma da valutare l'implementazione di ulteriori campi che adesso sono definiti come "descrittivi"  

Campi descrittivi non utilizzati per la valutazione:  
* Numero di diramazioni  
* Numero e dimensione delle camere
* Numero di vicoli ciechi
* Lunghezza dei passaggi
* Complessità geometrica  
* Diversità morfologica tra le grotte  

## Fitness  

Prevedo di valutare un individuo su 5 scenari diversi in modo che le prestazioni su uno solo non identifichino automaticamente la sua bravura.  

Verrà eseguita la media sugli scenari (generazioni differenti dei voxel di nucleazione).  

Ogni scenario prevede:  
* Un volume inizialmente pieno di roccia  
* 5 voxel d'aria iniziali, posizionati casualmente e distanziati  
* Una configurazione iniziale deterministica, generata con un seed fissato  

$$\hookrightarrow F_{individual}=\frac{1}5\sum_{i=1}^5F_i$$

Dove $F_i$ è la fitness di un individuo calcolata sullo scenario $i$.  

> Nota: tecnica chiamata Common Random Numbers. Tutti gli individui che vengono dalla stessa generazione devono essere valutati sugli stessi 5 scenari, per non confondere le fitness. Ciò rende il loro confronto più equo.  

Oss: può essere utilie tenere conto anche della deviazione standard della fitness di un individuo per i 5 scenari:  

$$\sigma_F=\sqrt{F_{individual}}$$

## Casi degeneri  

Le metriche utilizzate e la fitness già tengono conto e gestiscono (dal punto di vista di assegnazione dei punteggi) i casi degeneri come:  
* Nessun voxel d'aria  
* Pochissimi voxel d'aria: connettività bassa  
* Quasi tutto il volume scavato: la densità penalizzerà il risultato  
* Più componenti isolate: la connettività ne terrà conto  