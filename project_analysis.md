# Definizione del problema  

## Cosa voglio ottenere?  

> Da un volume 3D pieno voglio ottenere un sistema di caverne esplorabili idealmente visualizzabile su Minecraft (fase finale opzionale)  

Idea: la struttura tridimensionale sarà divisa in aria (spazi vuoti) e roccia (spazi pieni) e avrà una struttura che evita:  
* una disposizione "a scacchiera" di blocchi pieni/vuoti  
* un'unica cavità o uno spazio completamente pieno  
* tunnel non connessi tra loro  

in quanto poco interessanti purché valide matematicamente.  

> L'obiettivo non è generare il sistema di caverne in sé, ma trovare una regola per la sua generazione  

Cioè trovare una funzione matematica che, ripetutamente applicata ad una griglia tridimensionale rappresentante lo spazio, generi strutture interessanti.  

> Oggetto di ottimizzazione: regola di transizione del Cellular Automation  

GP deve quindi trovare una regola generalizzabile per la generazione di un sistema di caverne in un ambiente 3D attraverso dei parametri scelti dall'esterno (es: non voglio che le caverne siano collegate tra loro, voglio che in ogni grande caverna ci siano dei pilastri che collegano il pavimento con il soffitto, ...). Non vengono dati i parametri di generazione delle grotte, ma solo che "aspetto" deve avere la soluzione attesa.  

## Formalizzazione matematica  

Griglia tridimensionale $W\times H\times D$ con ogni posizione identificata dalle coordinate $(x,y,z)$ e possedente uno stato binario $A_t(x,y,z)\in\{0,1\}$, dove:  
* $A_t=0$: aria  
* $A_t=1$: roccia  
* $t$: iterazione corrente del CA  

La griglia completa al tempo $t$ è quindi:  

$$A_t\in\{0,1\}^{W\times H\times D}$$

La funzione di transizione del CA è:  

$$f(s,n)\to\{0,1\}$$

Dove:  
* $s$: stato corrente della cella  
* $n$: numero di vicini che sono in stato roccioso  
* $f$: restituisce il nuovo stato  

Per la transizione di uno specifico punto $(x,y,z)$ si può quindi scrivere:  

$$A_{t+1}(x,y,z)=f(A_t(x,y,z),n_t(x,y,z))$$

Dove $A_t$ ritorna un unico valore (stato del punto all'istante $t$) e $n_t\in\N$ rispetto al punto di riferimento.  

La funzione viene quindi applicata a tutte le celle della griglia e dopo un certo numero di iterazioni otteniamo il sistema di caverne finale.  

## Ottimizzazione  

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

## Introduzione della casualità  

Ho scelto che la configurazione di partenza non sia sempre la stessa, ...


-> da valutare: meglio configurazione di partenza sempre uguale/poco randomica e sistema di erosione come scorrere dell'acqua in passaggi e spazi più ampi più o meno casuali. Cambiamento dei blocchi non reversibile secondo le dinamiche di erosione/scavo (roccia -> aria). Riduzione iterazioni e risultato più intuitivo ma probabile overfitting su stessa configurazione iniziale. **Variazione del modello iniziale** probabilmente necessaria.  
-> Deriva dall'idea di sfruttare un volume pieno in Minecraft superflat e scavarlo tramite l'algoritmo.
