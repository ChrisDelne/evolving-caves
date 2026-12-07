# Organizzazione dei moduli

## 2.1 `initialization.py`

**Responsabilità:** generare e gestire le configurazioni iniziali del Cellular Automaton
- Creare una griglia tridimensionale composta inizialmente da voxel di roccia (24x16x24)
- Posizionare 5 voxel iniziali d'aria
- Garantire la distanza minima di Chebyshev pari a 3 tra i seed iniziali
- Escludere il bordo esterno, che deve rimanere composto da roccia
- Permettere la generazione riproducibile degli scenari attraverso seed casuali controllati  
    - Senza il controllo del seed non potremmo confrontare direttamente due regole di transizione, ognuna dipenderebbe in modo casuale dal suo scenario

**Scelte applicative:** la configurazione iniziale viene rappresentata tramite un array NumPy tridimensionale per l'efficienza computazionale a discapito della piena trasparenza.

**Limiti alla responsabilità:** il modulo non deve conoscere il funzionamento del Genetic Programming né occuparsi dell'evoluzione delle regole.

## 2.2 `cellular_automaton.py`

**Responsabilità:** implementare e simulare il Cellular Automaton tridimensionale, è il motore di generazione del sistema sotterraneo
- Gestire la griglia tridimensionale di 0 (aria) e 1 (roccia)  
- Calcolare il numero di vicini rocciosi secondo il vicinato di Moore 3D a 26 vicini  
- Applicare la regola locale di transizione ricevuta in ingresso  
- Garantire la persistenza dei voxel d'aria: dinamica di scavo/erosione non reversibile  
- Garantire che il bordo esterno rimanga roccia  
- Eseguire aggiornamenti sincroni, utilizzando lo stato precedente della griglia per calcolare quello successivo  
- Interrompere la simulazione quando non si verificano più modifiche oppure quando vengono raggiunte le 20 iterazioni  

**Scelte applicative:** la simulazione utilizza NumPy per eseguire efficientemente le operazioni sulla griglia.

**Limiti alla responsabilità:**  
- la regola locale deve essere fornita dall'esterno: il Cellular Automaton non deve conoscere i dettagli del Genetic Programming  
- I casi relativi ai voxel d'aria e ai voxel completamente circondati da roccia sono gestiti direttamente dal CA. La funzione evoluta dal GP interviene soltanto sui casi previsti dalla specifica  
    - Questi vincoli architetturali evitano che il GP generi regole patologiche che (es) creano altri punti di nucleazione

La funzione di transizione del CA risultante:  

$$f(s,n)=\begin{cases}0,&s=0\\0,&s=1,n=25\\1,&s=1,n=26\\g(n),&s=1,n\in[0,24]\end{cases}$$

## 2.3 `gp_representation.py`

**Responsabilità:** rappresentare, generare e valutare le regole prodotte dal Genetic Programming (un individuo). Questo modulo gestisce e valida la struttura degli alberi sintattici (expression trees) utilizzati per rappresentare le regole locali
- Definire la grammatica delle espressioni ammesse (es: (n<18) AND (n>=5))
    $$("var" + "confronto" + "cost") + "opBooleano"$$
- Generare alberi sintattici rispettando i vincoli di tipo (Strongly Typed Expression Tree)  
    - Operatori booleani (AND, OR, NOT)  
    - Operatori di confronto (<, >, ==, <=, >=)
    - Variabile $n$  
    - Costanti (0-24)   
- Valutare un'espressione per un determinato valore del numero di vicini rocciosi $g(n)\mid_{n\in[0,24]}$  
- Calcolare la profondità e validare gli alberi generati rispetto alla grammatica definita    
- Conversione dell'albero in una stringa lebbibile  
- Serializzazione/de-serializzazione tramite file JSON per salvataggio e caricamento  

**Scelte applicative:** 
- Ogni nodo è tipizzato secondo la `dataclass` `Node`:  
    - `node_type`: "numeric" o "boolean"  
    - `value`: "n" o un valore tra 0 e 24 se `node_type` è "numeric", un'operatore di confronto o booleano tra " se è invece "boolean"  
    - `children`: lista di 0, 1 o 2 `Node`
- Le espressioni devono restituire sempre un valore booleano:  
    - `True`: mantenere il voxel come roccia  
    - `False`: scavare il voxel e trasformarlo in aria  

**Limiti alla responsabilità:** questo modulo non si occupa della selezione degli individui o della gestione delle generazioni.

## 2.4 `evolution.py`

**Responsabilità:** gestire il processo evolutivo (algoritmo) del Genetic Programming. Questo modulo coordina l'evoluzione della popolazione di regole  
- Creare la popolazione iniziale di 30 regole/individui con metodologia Ramped Half-and-Half  
    - 50% Full: genera nodi fino alla profondità massima di 5  
    - 50% Grow: genera nodi tra una profondità minima di 2 e massima di 5 con profondità variabili   
- Applicare la selezione tramite Tournament Selection con torneo di dimensione 3  
- Selezionare indipendentemente (con reinserimento) i genitori  
- Eseguire il subtree crossover con $p_{xover}=0.7$  
- Eseguire la subtree mutation con $p_{mut}=0.3$  
- Applicare l'elitismo a 2 individui  
- Generare la nuova popolazione rispettando il rapporto: 70% xover, 30% mutation, 2 individui elite  
- Gestire il numero di generazioni: 30  
- Registrare l'andamento della fitness durante l'evoluzione  

**Limiti alla responsabilità:** il modulo utilizza le funzionalità di `gp_representation.py` per manipolare gli alberi e quelle di `metrics.py` per valutare gli individui. Non deve implementare direttamente la simulazione del CA né duplicare il calcolo delle metriche.

## 2.5 `metrics.py`

**Responsabilità:** calcolare le metriche e la fitness delle grotte generate  
- Calcolare la densità d'aria sul solo volume interno, escludendo il bordo fisso  
- Identificare le componenti connesse utilizzando la connettività a 6 vicini (gli spigoli non contano)  
- Calcolare il rapporto tra la dimensione della componente più grande e il numero totale di voxel d'aria  
- Calcolare la fitness di densità d'aria nel volume totale  
    $$F_{density}=\max(0,1-\frac{|\rho-\rho_{target}|}{\rho_{target}}),\\\rho_{target}=35\%\text{ del volume}$$
- Calcolare la fitness di connettività  
    $$F_{connectivity}=\frac{L}A,\\L=\text{ volume componente d'aria connessa maggiore}\\A=\text{ volume d'aria totale}$$
- Combinare le due metriche pesate:  
    $$F_i=0.4\cdot F_{den}+0.6\cdot F_{conn}$$
- Calcolare la fitness media di un individuo su cinque scenari di training (seed 101-105), gli stessi per tutti gli individui:  
    $$F=\frac{1}5\sum_{i=1}^5F_i$$

    In questo modo si evita di premiare un individuo solo perché è stato fortunato con un particolare scenario iniziale e il confronto tra gli individui è più informativo
- Registrare la deviazione standard delle fitness ottenute sui diversi scenari per uno scopo di analisi. Questo valore non rientra nei calcoli della fitness  

**Limiti alla responsabilità:** le metriche morfologiche aggiuntive, come il numero di diramazioni, le dimensioni delle camere e la presenza di vicoli ciechi, potranno essere calcolate successivamente a scopo descrittivo, senza influenzare la fitness iniziale.

## 2.6 `visualization.py`

**Responsabilità:** visualizzare le griglie tridimensionali e i risultati delle simulazioni  
- Visualizzare le grotte generate dal CA.
- Distinguere visivamente aria e roccia.
- Confrontare i risultati prodotti da regole differenti.
- Produrre immagini utili per analizzare i risultati degli esperimenti.

**Scelte applicative:** la rappresentazione dello scavo avviene tramite la libreria *scikit-image* e con il metodo *Marching Cubes*, il quale approssima le superfici di transizione aria-roccia con dei triangoli rendendo la visualizzazione più efficiente.  

**Limiti alla responsabilità:** la visualizzazione non deve influenzare la simulazione (`evolution.py`) né il calcolo della fitness (`metrics.py`).

# 3. Moduli per gli esperimenti

La cartella `experiments/` contiene gli script utilizzati per eseguire le diverse fasi sperimentali e rispondere a delle domande di studio.  

## `baseline.py`

Esegue simulazioni del CA utilizzando una regola di riferimento definita manualmente: (n<22).

Serve a:
1. verificare il corretto funzionamento del CA  
2. raccogliere dei risultati di base per effettuare un confronto con le regole prodotte successivamente dal Genetic Programming  
    - Altrimenti non saremmo in grado di dire se il GP abbia o meno portato giovamenti alla semplice definizione di una regola banale  

I risultati della baseline sui 5 scenari di training sono stati:  
- Fitness media: 0.7577  
- Densità media: circa 56.16%  
- Connettività media: circa 0.9991. Dove (reminder):  
    - conn $\rarr$ 0: il volume d'aria connesso più grande è molto piccolo rispetto alla totalità del volume scavato (es: tante cavità di piccole dimensioni)  
    - conn $\rarr$ 1: la cavità connessa più grande rappresenta quasi la totalità dello scavo (es: un'unica grande grotta)  
    - conn $\simeq$ 0.5: il volume d'aria connesso maggiore rappresenta la metà della totalità del volume scavato, il resto sono cavità più piccole

## `run_evolution.py`

Avvia il processo evolutivo utilizzando le configurazioni di training e i parametri definiti per il GP. Rappresenta il punto d'ingresso per l'esecuzione degli strumenti creati finora.

Registra i risultati delle generazioni e individua le migliori regole evolute, salvando l'esecuzione.  

Al termine dell'esecuzione ha salvato il miglior individuo - ossia la miglior regola di scavo - in un file JSON, pronto per il caricamento nel modulo di valutazione della capacità di generalizzazione della regola (`evaluate.py`).  

## `evaluate.py`

Valuta le migliori regole su 10 configurazioni iniziali indipendenti da quelle utilizzate durante l'evoluzione (seed: 201-210).  

Serve a verificare la capacità di generalizzazione delle regole e a raccogliere i risultati finali degli esperimenti: se la fitness calcolata rispetto a queste nuove configurazioni iniziali è simile a quella calcolata rispetto a quelle 5 utilizzate per il training allora possiamo affermare che i risultati trovati nel training sono veritieri.  

## `compare_baseline.py`  

Serve a capire se il GP abbia effettivamente prodotto una regola migliore rispetto a quella banale definita nella baseline.  

# 4. File prodotti  

- *best_tree.json* conserva il miglior individuo prodotto dal GP  
    - Permette il caricamento del miglior individuo senza dover effettuare nuovamente l'addestramento  
- *history.csv* conserva lo storico dell'evoluzione. Il miglior individuo infatti non comunica:  
    - come cresce la fitness  
    - quando compare il miglior individuo  
    - se la popolazione converge  
    - quanto varia la fitness media  
- *test_results.json* conserva i risultati dei test indipendenti senza dipendere dalla ricerca a terminale delle esecuzioni fatte  
- *baseline_comparison.json* conserva il confronto sperimentale  
- *experiment_config.json* documenta le configurazioni dell'esperimento

# 5. Principi di progettazione

L'implementazione deve rispettare i seguenti principi:

- **Single Responsibility:** ogni modulo deve avere una responsabilità chiara.
- **Semplicità:** evitare astrazioni e classi non necessarie.
- **Type hints:** tutte le funzioni devono dichiarare i tipi dei parametri e il tipo restituito.
- **Riproducibilità:** gli esperimenti devono poter essere ripetuti utilizzando gli stessi seed casuali.
- **Separazione delle responsabilità:** il CA non deve conoscere il GP; il GP non deve implementare direttamente il CA.
- **Efficienza:** utilizzare NumPy per le operazioni sulle griglie tridimensionali.
- **Verificabilità:** i componenti devono poter essere testati indipendentemente.

# 6. Flusso generale del sistema

Il processo completo segue questo flusso:

1. Vengono generate le configurazioni iniziali del CA.
2. Il GP genera una popolazione di regole candidate.
3. Ogni regola viene applicata alle configurazioni iniziali attraverso il CA.
4. Le grotte generate vengono valutate tramite le metriche definite.
5. La fitness viene utilizzata per selezionare gli individui e generare la popolazione successiva.
6. Il processo viene ripetuto per il numero stabilito di generazioni.
7. Le migliori regole vengono valutate su configurazioni indipendenti e i risultati vengono analizzati.

L'obiettivo dell'architettura è rendere questo processo comprensibile, riproducibile e sufficientemente efficiente, senza introdurre complessità non necessarie.