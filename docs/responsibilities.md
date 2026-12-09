# `src/`  

Contiene tutti gli script principali del progetto, riguardanti la struttura e le scelte progettuali. Definisce CA, GP, fitness, processo evolutivo e visualizzazione.
I valori numerici descritti di seguito corrispondono alla configurazione predefinita. I parametri configurabili si modificano in `configs/default.toml`; le scelte del modello non esposte nel file sono indicate nei relativi commenti.

## `initialization.py`

**Responsabilità:** generare e gestire le configurazioni iniziali del Cellular Automaton
- Creare una griglia tridimensionale composta inizialmente da voxel di roccia (24x16x24)
- Posizionare 5 voxel iniziali d'aria
- Garantire la distanza minima di Chebyshev pari a 3 tra i seed iniziali
- Escludere il bordo esterno, che deve rimanere composto da roccia
- Permettere la generazione riproducibile degli scenari attraverso seed casuali controllati
    - Senza il controllo del seed non potremmo confrontare direttamente due regole di transizione: ognuna dipenderebbe casualmente dal proprio scenario

**Scelte applicative:** la configurazione iniziale viene rappresentata tramite un array NumPy tridimensionale per l'efficienza computazionale.

**Limiti alla responsabilità:** il modulo non deve conoscere il funzionamento del Genetic Programming né occuparsi dell'evoluzione delle regole.

## `cellular_automaton.py`

**Responsabilità:** implementare e simulare il Cellular Automaton tridimensionale; è il motore che genera le strutture sotterranee
- Gestire la griglia tridimensionale di 0 (aria) e 1 (roccia)
- Calcolare il numero di vicini rocciosi secondo il vicinato di Moore 3D a 26 vicini
- Applicare la regola locale di transizione ricevuta in ingresso
- Garantire la persistenza dei voxel d'aria: la dinamica di scavo/erosione è non reversibile
- Garantire che il bordo esterno rimanga roccia
- Eseguire aggiornamenti sincroni, utilizzando lo stato precedente della griglia per calcolare quello successivo
- Interrompere la simulazione quando non si verificano più modifiche oppure quando vengono raggiunte le 20 iterazioni

**Scelte applicative:** la simulazione utilizza NumPy per eseguire efficientemente le operazioni sulla griglia.

**Limiti alla responsabilità:**
- La regola locale deve essere fornita dall'esterno: il Cellular Automaton non deve conoscere i dettagli del Genetic Programming.
- I casi relativi ai voxel già d'aria e ai voxel completamente circondati da roccia sono gestiti direttamente dal CA. La funzione evoluta dal GP interviene soltanto sui casi previsti dalla specifica.
    - Questi vincoli architetturali impediscono, tra le altre cose, che la regola evoluta introduca ulteriori punti di nucleazione dell'aria.

La funzione di transizione del CA risultante:

$$f(s,n)=\begin{cases}0,&s=0\\0,&s=1,n=25\\1,&s=1,n=26\\g(n),&s=1,n\in[0,24]\end{cases}$$

## `gp_representation.py`

**Responsabilità:** rappresentare, generare e valutare le regole prodotte dal Genetic Programming (i singoli individui). Questo modulo gestisce e valida la struttura degli alberi sintattici (*expression trees*) utilizzati per rappresentare le regole locali
- Definire la grammatica delle espressioni ammesse (es. `(n < 18) AND (n >= 5)`)
- Generare alberi sintattici rispettando i vincoli di tipo (*Strongly Typed Expression Tree*)
    - Operatori booleani (AND, OR, NOT)
    - Operatori di confronto (<, >, ==, <=, >=)
    - Variabile \(n\)
    - Costanti intere da 0 a 24
- Valutare un'espressione per un determinato valore del numero di vicini rocciosi \(n\), ossia calcolare \(g(n)\)
- Validare gli alberi generati rispetto alla grammatica definita
- Convertire l'albero in una stringa leggibile
- Serializzare e deserializzare gli alberi tramite file JSON per il salvataggio e il caricamento

**Scelte applicative:**
- Ogni nodo è tipizzato secondo la `dataclass` `Node`:
    - `node_type`: `"numeric"` o `"boolean"`
    - `value`: `"n"` o un valore tra 0 e 24 per i nodi numerici; un operatore di confronto o booleano per i nodi booleani
    - `children`: lista di 0, 1 o 2 nodi `Node`
- Le espressioni complete devono restituire sempre un valore booleano:
    - `True`: mantenere il voxel come roccia
    - `False`: scavare il voxel e trasformarlo in aria

**Limiti alla responsabilità:** questo modulo non si occupa della selezione degli individui, della gestione delle generazioni o della valutazione delle grotte tramite la fitness.

## `evolution.py`

**Responsabilità:** gestire il processo evolutivo del Genetic Programming e coordinare l'evoluzione della popolazione di regole
- Creare la popolazione iniziale di 30 regole/individui con metodologia Ramped Half-and-Half
    - 50% Full: genera alberi con profondità comprese nell'intervallo previsto, fino al massimo di 5
    - 50% Grow: genera alberi con profondità variabili, nell'intervallo da 2 a 5
- Applicare la selezione tramite Tournament Selection con torneo di dimensione 3
- Selezionare indipendentemente i genitori tramite due tornei
- Eseguire il subtree crossover per il 70% degli slot della nuova generazione
- Eseguire la subtree mutation per il 30% degli slot della nuova generazione
- Applicare l'elitismo a 2 individui
- Generare ogni nuova popolazione rispettando la composizione: 2 individui elite, 20 individui ottenuti tramite crossover e 8 tramite mutazione
- Gestire il numero massimo di generazioni: 30
- Valutare gli individui tramite le funzionalità di `metrics.py`
- Registrare l'andamento della fitness durante l'evoluzione

**Limiti alla responsabilità:** il modulo utilizza le funzionalità di `gp_representation.py` per manipolare gli alberi e quelle di `metrics.py` per valutare gli individui. Non implementa direttamente la simulazione del CA né duplica il calcolo delle metriche.

## `metrics.py`

**Responsabilità:** calcolare le metriche e la fitness delle grotte generate
- Calcolare la densità d'aria sul solo volume interno, escludendo il bordo fisso
- Identificare le componenti connesse utilizzando la connettività a 6 vicini (gli spigoli e gli angoli non contano)
- Calcolare il rapporto tra la dimensione della componente d'aria più grande e il numero totale di voxel d'aria
- Calcolare la fitness di densità d'aria rispetto al target del 35% del volume interno
    $$F_{density}=\max\left(0,1-\frac{|\rho-\rho_{target}|}{\rho_{target}}\right),\ \rho_{target}=0.35$$
- Calcolare la fitness di connettività
    $$F_{connectivity}=\frac{L}{A},\\L=\text{numero di voxel nella componente d'aria più grande},\\A=\text{numero totale di voxel d'aria}$$
- Combinare le due metriche pesate:
    $$F_i=0.4\cdot F_{density}+0.6\cdot F_{connectivity}$$
- Calcolare la fitness media di un individuo su cinque scenari di training (seed 101-105), gli stessi per tutti gli individui:
    $$F=\frac{1}{5}\sum_{i=1}^{5}F_i$$
    In questo modo si evita di premiare un individuo soltanto perché è stato fortunato con un particolare scenario iniziale e il confronto tra gli individui è più informativo.
- Registrare la deviazione standard delle fitness ottenute sui diversi scenari a scopo di analisi:  
    $$\sigma_F=\sqrt{\frac{1}{m}\sum_{i=1}^{m}(F_i-F)^2}$$
    La deviazione standard è calcolata sui punteggi dei singoli scenari con denominatore \(m\). Questo valore non rientra nel calcolo della fitness.

**Limiti alla responsabilità:** le metriche morfologiche non fanno parte della fitness. Sono calcolate separatamente da `morphology.py` a scopo descrittivo e di analisi. Il loro risultato non influenza la selezione degli individui né il processo evolutivo.

## `morphology.py`

**Responsabilità:** estrarre e calcolare caratteristiche morfologiche delle grotte generate, senza influenzare la selezione evolutiva
- Calcolare le componenti connesse e la dimensione della componente più grande
- Calcolare il rapporto tra la componente più grande e il volume d'aria totale
- Eseguire la skeletonization tridimensionale della struttura d'aria
- Stimare il numero di estremità e di giunzioni dello scheletro

**Scelte applicative:** la skeletonization viene eseguita tramite `scikit-image`, utilizzando il metodo Lee. Le estremità e le giunzioni sono stimate contando i vicini dello scheletro nel vicinato a 26; le giunzioni, individuate tra i voxel con almeno 3 vicini, vengono raggruppate con connettività a 26 per ridurre il conteggio multiplo di voxel appartenenti alla stessa zona.

**Limiti alla responsabilità:** queste misure sono descrittive e dipendono da euristiche di analisi dello scheletro. Non dimostrano da sole che una grotta sia più esplorabile, giocabile o qualitativamente migliore e non contribuiscono alla fitness.

## `visualization.py`

**Responsabilità:** visualizzare le griglie tridimensionali e i risultati delle simulazioni
- Visualizzare le grotte generate dal CA
- Rappresentare la superficie del volume d'aria e le sezioni della griglia
- Fornire visualizzazioni utili per analizzare e confrontare qualitativamente i risultati degli esperimenti

**Scelte applicative:** la rappresentazione delle superfici avviene tramite la libreria *scikit-image* e il metodo *Marching Cubes*, che approssima le superfici di transizione aria-roccia mediante triangoli, rendendo possibile la visualizzazione tridimensionale.

Le visualizzazioni vengono mostrate a schermo e non salvate automaticamente come file.

**Limiti alla responsabilità:** la visualizzazione non deve influenzare la simulazione (`cellular_automaton.py`), l'evoluzione (`evolution.py`) né il calcolo della fitness (`metrics.py`).

# `experiments/`  

La cartella contiene gli script utilizzati per eseguire le diverse fasi sperimentali e rispondere alle domande di studio. Gli script coordinano i moduli di `src/`, ma non ne sostituiscono le responsabilità.

## Configurazione degli esperimenti

### `configs/default.toml`, `config.py` e `rules.py`

`configs/default.toml` raccoglie i parametri condivisi degli esperimenti: dimensioni della griglia, seed, limite di iterazioni, parametri del GP, pesi e target della fitness, baseline e directory dei risultati.

`experiments/config.py` carica e valida questi valori. Gli script sperimentali li passano ai moduli di `src/`, che non leggono direttamente il file TOML. I parametri che non compaiono nel TOML perché definiscono il modello, come la grammatica del GP, i casi speciali del CA e la connettività a 6 vicini, sono indicati nei commenti di `configs/default.toml` insieme ai file in cui modificarli.

`experiments/rules.py` fornisce la regola baseline configurabile e la sua rappresentazione testuale, condivise dagli script di valutazione e analisi.

## `baseline_demo.py`

Mostra un esempio visivo del CA usando la regola baseline predefinita $n<22$.

Utilizza lo scenario indicato da `visualization.seed` (201 nella configurazione predefinita), stampa alcune metriche e apre una visualizzazione. È una demo facoltativa, non un confronto statistico.

## `evaluate_baseline_training.py`

Valuta la baseline sui seed di training (101-105 nella configurazione predefinita), gli stessi usati durante l'evoluzione. È un controllo facoltativo: il confronto principale con GP viene eseguito sui seed di test.

Per ogni scenario stampa densità d'aria, connettività e fitness; al termine riporta media e deviazione standard. Ogni scenario viene simulato una sola volta. I risultati vengono stampati a console e non salvati su file.

La connettività va interpretata come segue:
- Connessione vicina a 0: la componente d'aria più grande è piccola rispetto alla totalità del volume scavato.
- Connessione vicina a 1: quasi tutto il volume d'aria appartiene a un'unica componente connessa.

## `run_evolution.py`

Avvia il processo evolutivo utilizzando le configurazioni di training e i parametri definiti per il GP. Rappresenta il punto d'ingresso per l'esecuzione dell'esperimento evolutivo.

Stampa un riepilogo conciso per generazione e registra lo storico completo in `evolution_history.csv`. Al termine salva il miglior individuo e la configurazione del run, pronti per essere utilizzati dagli script di valutazione e analisi.

## `compare_gp_with_baseline.py`

Risponde con un'unica valutazione a due domande: come si comporta la regola GP sui seed di test indipendenti dal training (201-210 nella configurazione predefinita) e come si confronta con la baseline sugli stessi scenari?

Ogni griglia iniziale viene generata una volta e valutata con entrambe le regole. In questo modo la valutazione della generalizzazione e il confronto appaiato condividono le stesse simulazioni GP, senza ricalcolarle in due script distinti.

Lo script salva i risultati dettagliati GP in `test_results.json`, il confronto appaiato in `baseline_comparison.json` e le statistiche descrittive di variabilità in `robustness_analysis.json`.

## `analyze_morphology.py`

Confronta le caratteristiche morfologiche delle grotte generate dalla baseline e dal GP, usando le misure di `morphology.py`. È un'analisi descrittiva separata dalla fitness e produce `morphology_analysis.json`.

## `interpret_evolved_rule.py`

Aiuta a interpretare la regola salvata in `best_tree.json`, mostrando profondità, numero di nodi e tabella di verità rispetto alla baseline. Non esegue un nuovo test di prestazione.

## `visualize_comparison.py`

Mostra le grotte baseline e GP sullo stesso scenario per un'ispezione qualitativa. La visualizzazione è facoltativa e non viene salvata automaticamente.

# `results/`

I risultati degli esperimenti vengono organizzati in una cartella separata per mantenere distinti il codice e i relativi output. Le visualizzazioni, invece, vengono mostrate a schermo e non salvate automaticamente.

I principali file prodotti dagli esperimenti sono:
- *best_tree.json* conserva il miglior individuo prodotto dal GP.
    - Permette di caricare la migliore regola senza dover eseguire nuovamente l'evoluzione.
- *best_rule.txt* conserva la rappresentazione leggibile della migliore regola.
- *evolution_history.csv* conserva lo storico dell'evoluzione. Il solo miglior individuo, infatti, non comunica:
    - come cresce la fitness;
    - quando compare il miglior individuo;
    - se e come varia la fitness media della popolazione;
    - quanto varia la fitness tra le generazioni.
- *test_results.json* conserva i risultati dei test indipendenti.
- *baseline_comparison.json* conserva i risultati del confronto sperimentale tra baseline e GP.
- *morphology_analysis.json* conserva i risultati dell'analisi morfologica.
- *robustness_analysis.json* conserva le statistiche descrittive di variabilità prodotte insieme al confronto; non costituisce una prova di robustezza universale.
- *experiment_config.json* documenta le configurazioni utilizzate nell'esperimento.


# Principi di progettazione

L'implementazione deve rispettare i seguenti principi:

- **Single Responsibility:** ogni modulo deve avere una responsabilità chiara.
- **Semplicità:** evitare astrazioni e classi non necessarie.
- **Riproducibilità:** gli esperimenti devono poter essere ripetuti utilizzando gli stessi seed casuali.
- **Separazione delle responsabilità:** il CA non deve conoscere il GP; il GP non deve implementare direttamente il CA.
- **Efficienza:** utilizzare NumPy per le operazioni sulle griglie tridimensionali.
- **Verificabilità:** i componenti principali devono poter essere testati indipendentemente.

# Flusso generale del sistema

Il processo completo segue questo flusso:

1. Vengono generate le configurazioni iniziali del CA.
2. Il GP genera una popolazione di regole candidate.
3. Ogni regola viene applicata alle configurazioni iniziali attraverso il CA.
4. Le grotte generate vengono valutate tramite le metriche definite in `metrics.py`.
5. La fitness viene utilizzata per selezionare gli individui e generare la popolazione successiva.
6. Il processo viene ripetuto per il numero stabilito di generazioni.
7. La migliore regola viene salvata e successivamente valutata su configurazioni indipendenti.
8. I risultati vengono confrontati con la baseline e analizzati anche attraverso visualizzazioni, misure morfologiche e analisi di robustezza.

L'obiettivo dell'architettura è rendere il processo comprensibile, riproducibile e sufficientemente efficiente, senza introdurre complessità non necessarie.
