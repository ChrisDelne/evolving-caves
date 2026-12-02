# Organizzazione dei moduli

## 2.1 `initialization.py`

**Responsabilità:** generare e gestire le configurazioni iniziali del Cellular Automaton.

Questo modulo si occupa di:

- Creare una griglia tridimensionale composta inizialmente da voxel di roccia.
- Posizionare i voxel iniziali d'aria.
- Garantire la distanza minima tra i seed iniziali.
- Escludere il bordo esterno, che deve rimanere composto da roccia.
- Permettere la generazione riproducibile degli scenari attraverso seed casuali controllati.

La configurazione iniziale viene rappresentata tramite un array NumPy tridimensionale.

Il modulo non deve conoscere il funzionamento del Genetic Programming né occuparsi dell'evoluzione delle regole.

## 2.2 `cellular_automaton.py`

**Responsabilità:** implementare e simulare il Cellular Automaton tridimensionale.

Questo modulo rappresenta il motore principale della generazione delle grotte.

Si occupa di:

- Gestire la griglia tridimensionale.
- Calcolare il numero di vicini rocciosi secondo il vicinato di Moore 3D (26 vicini).
- Applicare la regola locale di transizione ricevuta in ingresso.
- Garantire la persistenza dei voxel d'aria.
- Garantire che il bordo esterno rimanga roccia.
- Eseguire aggiornamenti sincroni, utilizzando lo stato precedente della griglia per calcolare quello successivo.
- Interrompere la simulazione quando non si verificano più modifiche oppure quando viene raggiunto il numero massimo di iterazioni.

La regola locale deve essere fornita dall'esterno: il Cellular Automaton non deve conoscere i dettagli del Genetic Programming.

I casi relativi ai voxel d'aria e ai voxel completamente circondati da roccia sono gestiti direttamente dal CA. La funzione evoluta dal GP interviene soltanto sui casi previsti dalla specifica.

La simulazione utilizza NumPy per eseguire efficientemente le operazioni sulla griglia.

## 2.3 `gp_representation.py`

**Responsabilità:** rappresentare, generare e valutare le regole prodotte dal Genetic Programming.

Questo modulo gestisce la struttura degli alberi sintattici (expression trees) utilizzati per rappresentare le regole locali.

Si occupa di:

- Definire la grammatica delle espressioni ammesse.
- Generare alberi sintattici rispettando i vincoli di tipizzazione.
- Rappresentare operatori booleani, confronti, variabili e costanti.
- Valutare un'espressione per un determinato valore del numero di vicini rocciosi.
- Calcolare la profondità e verificare la validità degli alberi.

Le espressioni devono restituire sempre un valore booleano.

Il significato del risultato è:
- `True`: mantenere il voxel come roccia.
- `False`: scavare il voxel e trasformarlo in aria.

Questo modulo non si occupa della selezione degli individui o della gestione delle generazioni.

## 2.4 `evolution.py`

**Responsabilità:** gestire il processo evolutivo del Genetic Programming.

Questo modulo coordina l'evoluzione della popolazione di regole.

Si occupa di:

- Creare la popolazione iniziale.
- Applicare la selezione tramite Tournament Selection.
- Selezionare i genitori.
- Eseguire il subtree crossover.
- Eseguire la subtree mutation.
- Applicare l'elitismo.
- Generare le nuove popolazioni.
- Gestire il numero di generazioni.
- Registrare l'andamento della fitness durante l'evoluzione.

Il modulo utilizza le funzionalità di `gp_representation.py` per manipolare gli alberi e quelle di `metrics.py` per valutare gli individui.

Non deve implementare direttamente la simulazione del CA né duplicare il calcolo delle metriche.

## 2.5 `metrics.py`

**Responsabilità:** calcolare le metriche e la fitness delle grotte generate.

Questo modulo si occupa di:

- Calcolare la densità d'aria sul solo volume interno, escludendo il bordo fisso.
- Identificare le componenti connesse utilizzando la connettività a 6 vicini.
- Calcolare il rapporto tra la dimensione della componente più grande e il numero totale di voxel d'aria.
- Calcolare la fitness di densità.
- Calcolare la fitness di connettività.
- Combinare le due metriche secondo i pesi stabiliti.
- Calcolare la fitness media di un individuo sui cinque scenari di training.
- Registrare la deviazione standard delle fitness ottenute sui diversi scenari.

Le metriche morfologiche aggiuntive, come il numero di diramazioni, le dimensioni delle camere e la presenza di vicoli ciechi, potranno essere calcolate successivamente a scopo descrittivo, senza influenzare la fitness iniziale.

## 2.6 `visualization.py`

**Responsabilità:** visualizzare le griglie tridimensionali e i risultati delle simulazioni.

Questo modulo si occupa di:

- Visualizzare le grotte generate dal CA.
- Distinguere visivamente aria e roccia.
- Confrontare i risultati prodotti da regole differenti.
- Produrre immagini utili per analizzare i risultati degli esperimenti.

La visualizzazione non deve influenzare la simulazione né il calcolo della fitness.

# 3. Moduli per gli esperimenti

La cartella `experiments/` contiene gli script utilizzati per eseguire le diverse fasi sperimentali.

## `baseline.py`

Esegue simulazioni del CA utilizzando una regola di riferimento definita manualmente.

Serve a verificare il corretto funzionamento del CA e a raccogliere i primi risultati prima di introdurre il Genetic Programming.

## `run_evolution.py`

Avvia il processo evolutivo, utilizzando le configurazioni di training e i parametri definiti per il GP.

Registra i risultati delle generazioni e individua le migliori regole evolute.

## `evaluate.py`

Valuta le migliori regole su configurazioni iniziali indipendenti da quelle utilizzate durante l'evoluzione.

Serve a verificare la capacità di generalizzazione delle regole e a raccogliere i risultati finali degli esperimenti.

# 4. Principi di progettazione

L'implementazione deve rispettare i seguenti principi:

- **Single Responsibility:** ogni modulo deve avere una responsabilità chiara.
- **Semplicità:** evitare astrazioni e classi non necessarie.
- **Type hints:** tutte le funzioni devono dichiarare i tipi dei parametri e il tipo restituito.
- **Riproducibilità:** gli esperimenti devono poter essere ripetuti utilizzando gli stessi seed casuali.
- **Separazione delle responsabilità:** il CA non deve conoscere il GP; il GP non deve implementare direttamente il CA.
- **Efficienza:** utilizzare NumPy per le operazioni sulle griglie tridimensionali.
- **Verificabilità:** i componenti devono poter essere testati indipendentemente.

# 5. Flusso generale del sistema

Il processo completo segue questo flusso:

1. Vengono generate le configurazioni iniziali del CA.
2. Il GP genera una popolazione di regole candidate.
3. Ogni regola viene applicata alle configurazioni iniziali attraverso il CA.
4. Le grotte generate vengono valutate tramite le metriche definite.
5. La fitness viene utilizzata per selezionare gli individui e generare la popolazione successiva.
6. Il processo viene ripetuto per il numero stabilito di generazioni.
7. Le migliori regole vengono valutate su configurazioni indipendenti e i risultati vengono analizzati.

L'obiettivo dell'architettura è rendere questo processo comprensibile, riproducibile e sufficientemente efficiente, senza introdurre complessità non necessarie.