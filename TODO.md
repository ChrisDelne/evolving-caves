# Progettuali  

## Regola di transizione hard-coded del CA  

Una delle regole hard-coded attualmente scava direttamente un blocco vicino ad uno d'aria già presente per far partire l'erosione (25 vicini), ma così potrebbe scavare anche i bordi, che voglio invece rimangano solidi.  
1. Modificare regola per far sì che non scavi i bordi mantenendo comunque la filosofia  
2. Far decretare alla regola generata dal GP come partire dal punto d'origine


## Visualizzazione iniziale della grotta  

Meglio visualizzazione con cubi (voxel di matplotlib) o con superficie di transizione aria-roccia approssimata con l'ausilio di triangoli (libreria scikit-image e metodo Marching Cubes)?


# Software  

## `cellular_automaton.py`  

* Conteggio vettoriale del numero di vicini che sono roccia (stile "Prato Fiorito")  