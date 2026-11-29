# Definizione del problema  

## 1. Cosa voglio ottenere?  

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

## 2. Formalizzazione matematica  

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

## 3. GP  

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

## 4. Ottimizzazione  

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

Quindi si può capire che il modo in cui assegnamo i punteggi è tanto importante quanto il modo in cui andiamo a definire il [comportamento della funzione](#formalizzazione-matematica). Se definito male infatti, rischia di valorizzare funzioni generative non interessanti.  

Sulla base della metrica la GP esplora l'insieme delle regole da me definito in precedenza e cerca quelle con valore maggiore.  

### Parallelo con Mathematical Optimization  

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

### Fitness complessiva  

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

# Definizione del progetto

## 1. Baseline  

Come baseline definisco una regola di erosione semplice, valutata sugli stessi seed iniziali usati dal GP per la generazione della sua regola. Ad esempio:  

$$g_{basseline}(n)=\begin{cases}0,&n\lt24\\1,&n\ge24\end{cases}$$

## 2. Protocollo sperimentale  

Necessario per differenziare tra una regola "fortunata" da una che sistematicamente "si comporta bene".  

1. Sviluppo: configurazione iniziale fissa per verificare che CA, erosione e metriche funzionino  
2. Training: ogni regola generata dal GP viene valutata sulle stesse 5 configurazioni iniziali. La fitness utilizzata per valutarla è la media tra questi risultati  
3. Test: confronto la regola selezionata con la baseline sugli stessi 10 seed mai usati per il training  
4. Analisi: confronto fitness, densità, connettività, metriche strutturali e visualizzazioni 3D  

## 3. Parametri da valutare  

* Numero iniziale di seed per il training  
* Distanza minima tra i seed  
* Numero di iterazioni  
* Implementazione della grammatica GP  

## 4. Comportamento di erosione  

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

cioù quelle che potrebbero essere scavate all'istante $t$.  

> Il CA definisce quali celle sono raggiungibili dall'erosione e il GP decide quali di queste vengono effettivamente erose  

### Osservazioni sulla crescita della zona scavata  

#### 1

Una cella non può tornare roccia, quindi la funzione che regola la crescita del volume d'aria è monotona non decrescente:  

$$A_{t+1}^{air}\ge A_t^{air}\Rarr\rho_{t+1}^{air}\ge\rho_t^{air}$$

Lo spazio delle possibili funzioni che definiscono l'erosione si restringe quindi:
* non si possono verificare oscillazioni di aria e roccia  
* non si possono perdere cavità già formate  
* una regola potrebbe fermare l'erosione ad esempio dopo aver raggiunto una configurazione stabile:  
    > Quando $A_{t+1}=A_t\Rarr A_{t+1}^{air}-A_t^{air}=0$  

Ha senso introdurre uno storico della crescita del volume vuoto (aria) per capire come sta operando la funzione. L'obiettivo è evitare che venga scoperta una regola troppo rigida o troppo permissiva che rispettivamente fermi troppo presto la crescita o permetta di occupare tutto il volume pieno a disposizione.  

#### 2  

Grotte molto diverse in morfologia possono avere la stessa fitness con le proprietà attuali (densità d'aria e connettività).  

È necessario introdurre una terza proprietà per descrivere la qualità strutturale di una grotta. La scelta ricade tra:  
* branching: quanto il sistema sotterraneo presenta diramazioni  
* dead ends: quanti passaggi terminano senza aver realizzato connessioni  
* chamber size: quanto sono grandi e distribuite le regioni più ampie (es: rapporto tra volume di aria derivato da ampie camere e volume di aria derivato da diramazioni)

## 5. Importante limitazione  

Attualmente la scelta di erosione di un blocco dipende solo dal numero di vicini che sono aria/roccia, ma non dalla loro posizione.  

Questo può limitare la forma delle strutture generate e la variabilità della generazione.  

> In futuro potrebbe essere interessante (in caso di limiti evidenti del modello attuale) andare ad aggiungere un'informazione riguardo la disposizione spaziale dei vicini  

Opzioni:  
1. aggiungere distribuzione dei vicini lungo gli assi (es: $n=(n_x,n_y,n_z)\Rarr g(n)=g(n_x,n_y,n_z)$)  
2. aggiungere direzione di erosione rispetto al nucleo originale, per poter generare strutture consce dello spazio percorso (es: campo spaziale e gradiente)  

Per adesso cerco di ottenere un risultato più interessante scientificamente: tramite regole semplici è possibile generare strutture sufficientemente varie e complesse.  