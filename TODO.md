1. Definizione del progetto: cosa voglio ottenere e come voglio farlo  
    - [x] Problema da affrontare: generazione procedurale di sistemi sotterranei di grotte e caverne connesse
    - [x] Evoluzione del sistema sotterraneo: Cellular Automata 3D
    - [x] Evoluzione della regola di generazione: Genetic Programming
    - [x] Definire l'obiettivo della generazione: equilibrio tra densità d'aria e connettività
    - [ ] Opzionale: visualizzazione e integrazione su Minecraft  

2. Progettazione CA: tecnica di scavo/erosione  
    - [x] Definire la griglia 3D e gli stati roccia/aria
    - [x] Definire il vicinato: vicinato Moore a 26 celle
    - [x] Definire update degli stati della griglia: aggiornamento sincrono
    - [x] Definire l'inizializzazione della griglia con seed d'aria casuali distanziati (punti di nucleazione)
    - [x] Decidere dinamica di scavo: irreversibile (erosione)
    - [x] Definire i bordi fissi di roccia: limite della griglia
    - [x] Fissare dimensioni, numero di seed, distanza minima e iterazioni massime
    - [x] Definire condizioni di arresto della simulazione
    - [x] Definire la gestione dei casi particolari della regola (n=25 e n=26)
    - [x] Definire i test di correttezza del CA

3. Progettazione del GP: come genera/modifica regola del CA
    - [x] Comprendere la rappresentazione ad alberi
    - [x] Definire terminali e operatori
    - [x] Definire la grammatica e i vincoli delle regole
    - [x] Definire la tipizzazione forte degli alberi
    - [x] Studiare selezione, crossover e mutazione
    - [x] Definire popolazione, generazioni, profondità massima ed elitismo
    - [x] Definire la generazione della popolazione iniziale (Ramped Half-and-Half)
    - [x] Definire le quote di crossover e mutazione nella generazione successiva
    - [x] Implementare il GP autonomamente
    - [x] Implementare la serializzazione e il caricamento degli alberi

4. Metriche e funzione fitness: definire un metodo misurabile per stabilire cosa caratterizza una grotta "interessante"  
    - [x] Componenti della fitness: densità d'aria e connettività
    - [x] Definire il target di densità d'aria
    - [x] Definire il peso delle componenti nella prima fitness
    - [x] Approfondire branching, dead ends e dimensioni delle camere
    - [x] Decidere quali metriche entrano nella fitness e quali vengono utilizzate solo per analisi descrittiva
    - [x] Definire come gestire risultati degeneri (tutto roccia o quasi tutto aria)
    - [x] Verificare che le metriche siano coerenti con il modello 3D
    - [x] Distinguere il vicinato del CA (26-neighbor) dalla connettività per l'accessibilità (6-neighbor)
    - [x] Implementare la valutazione della fitness su più scenari iniziali
    - [x] Definire la media e la deviazione standard dei risultati sui diversi scenari

5. Implementazione del CA e della baseline: sistema di generazione di grotte funzionante senza GP  
    - [x] Creare l'inizializzazione dei seed
    - [x] Implementare l'aggiornamento del CA
    - [x] Implementare l'irreversibilità dello scavo
    - [x] Implementare la regola baseline
    - [x] Realizzare le prime visualizzazioni 3D
    - [x] Scrivere test automatici
    - [x] Verificare la crescita e l'arresto dell'erosione

6. Implementazione del GP: algoritmo di evoluzione delle regole di erosione  
    - [x] Implementare la rappresentazione delle regole
    - [x] Implementare la generazione della popolazione
    - [x] Implementare selezione, crossover e mutazione
    - [x] Collegare GP, CA e fitness
    - [x] Registrare i risultati di ogni generazione
    - [x] Verificare che il processo evolutivo funzioni correttamente
    - [x] Salvare e ricaricare il miglior individuo evoluto

7. Esperimenti e valutazione: quanto prodotto risponde alla domanda iniziale (riesco con GP a generare un sistema sotterraneo interessante?)  
    - [x] Eseguire il training su 5 inizializzazioni
    - [x] Individuare e salvare la migliore regola evoluta
    - [x] Valutare la regola migliore
    - [x] Eseguire test su 10 inizializzazioni nuove, non utilizzate durante il training
    - [x] Confrontare GP e baseline sugli stessi seed
    - [x] Analizzare fitness e metriche individuali
    - [x] Analizzare la variabilità dei risultati sui diversi scenari
    - [x] Realizzare un'analisi di robustezza del confronto GP-baseline
    - [x] Analizzare la morfologia delle grotte generate (componenti, endpoint e junction)
    - [x] Interpretare la regola evoluta attraverso la truth table e individuare la sua forma funzionale equivalente
    - [x] Visualizzare le grotte generate
    - [x] Interpretare risultati positivi e negativi
    - [x] Individuare limiti e possibili spiegazioni dei risultati ottenuti

8. Considerazioni finali e completamento del progetto  
    - [x] Definire e documentare l'architettura e le scelte implementative
    - [x] Analizzare i punti di forza, i limiti e le possibili estensioni del progetto
    - [x] Creare file di configurazione centralizzato e loader per ridurre configurazioni ridondanti e migliorare trasparenza
    - [x] Organizzare file, cartelle e documenti
    - [x] Completare il README con descrizione e istruzioni di esecuzione
    - [x] Documentare i risultati sperimentali, includendo anche quelli negativi e i limiti
    - [ ] Organizzare e selezionare le visualizzazioni più significative
    - [ ] Preparare la presentazione con visualizzazioni e risultati quantitativi
    - [ ] Preparare la discussione orale e le possibili domande del professore
    - [ ] Pubblicare e verificare il repository GitHub