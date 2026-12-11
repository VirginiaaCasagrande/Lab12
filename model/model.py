import networkx as nx

from database.dao import DAO

import copy


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""

        self.G = nx.Graph()
        self.lista_magazzini_collegati=[]  #lista che conterra tutti i magazzini collegati fino all'anno selezionato ossia i nodi
        self.lista_rotte=[]  #lista che conterrà tutti i collegamenti tra i magazzini fino all'anno selezionato, ossia gli archi
        self.lista_magazzini_tot=[]
        self.dizionario_magazzini_tot={}

        self.lista_magazzini_collegati_tot = DAO.get_all_magazzini()
        for magazzino in self.lista_magazzini_collegati_tot:
            self.dizionario_magazzini_tot[magazzino.id] = magazzino


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """

        self.G.clear()

        #Recupero dal database tramite il DAO tutti i magazzini collegati tra loro fino all'anno indicato
        self.lista_magazzini_collegati = DAO.get_all_magazzini_collegati(year)

        #Ogni magazzino nella lista è un nodo che aggiungo al grafo
        self.G.add_nodes_from(self.lista_magazzini_collegati)

        #Recupero dal database tramite il DAO tutti i collegamenti tra i magazzini fino all'anno indicato
        self.lista_rotte = DAO.get_all_rotte(year)

        fattore_strada = {'autostrada' : 1, 'statale' : 1.5, 'sterrata': 2}

        #Ogni rotta presente nella lista è un arco del grafo.
        #Per ogni arco calcolo il peso secondo il metodo richiesto (peso = distanza * fattore_strada)
        #Dopo aver calcolato il peso, aggiungo l'arco con il rispettivo peso al grafo
        for rotta in self.lista_rotte:
            peso = float(rotta.distanza) * fattore_strada[rotta.tipo_strada]

            self.G.add_edge(rotta.id1, rotta.id2, weight = peso)



    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """

        peso_minimo = float('inf')   #Imposto il valore minimo a infinito così sono sicura che qualsiasi valore del peso dell'arco è inferiore

        #Ottengo il valore del peso dell'arco e controllo se è inferiore al valore di default del peso minimo
        #In caso affermativo aggiorno il peso_minimo con il nuovo valore, corrsipondente al peso dell'arco considerato
        for u, v in self.G.edges():
            if self.G[u][v]['weight'] < peso_minimo:
                peso_minimo = self.G[u][v]['weight']


        peso_massimo = 0  #Inizializzo il peso massimo a 0, poichè nel grafo esiste almeno un collegamento e il peso di ogni arco
                          #è sempre positivo

        # Ottengo il valore del peso dell'arco e controllo se è superiore al valore di default del peso massimo
        # In caso affermativo aggiorno il peso_massimo con il nuovo valore, corrsipondente al peso dell'arco considerato
        for u,v in self.G.edges():
            if self.G[u][v]['weight'] > peso_massimo:
                peso_massimo = self.G[u][v]['weight']

        return peso_minimo, peso_massimo



    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """

        minori = 0  #Contatore degli archi con peso minore alla soglia indicata

        # Ottengo il valore del peso dell'arco e controllo se è inferiore al valore soglia indicato dall'utente
        # In caso affermativo incremento il conteggio del numero di archi con peso minore alla soglia indicata
        for u,v in self.G.edges():
            if self.G[u][v]['weight'] < soglia:
                minori +=1

        maggiori = 0  #Contatore degli archi con peso maggiore alla soglia indicata

        # Ottengo il valore del peso dell'arco e controllo se è superiore al valore soglia indicato dall'utente
        # In caso affermativo incremento il conteggio del numero di archi con peso maggiore alla soglia indicata
        for u,v in self.G.edges():
            if self.G[u][v]['weight'] > soglia:
                maggiori +=1

        return minori, maggiori



    """Implementare la parte di ricerca del cammino minimo"""

    def calcolo_cammino_minimo_nx(self, soglia):

        grafo_targhet = nx.Graph()  #nuovo grafo che conterrà solo gli archi richiesti,
                                                                 #ossia quelli con peso maggiore della soglia indicata
        for u, v in self.G.edges():
            if self.G[u][v]['weight'] > soglia:
                grafo_targhet.add_edge(u, v, weight=self.G[u][v]['weight'])

        soluzione_migliore = None
        peso_minimo = float('inf')  #inizializzo il peso a infinito, qualsiasi peso reale trovato sarà minore

        nodi = list(grafo_targhet.nodes())  #recupero tutti i nodi del grafo filtrato

        #ciclo su tutte le coppie di nodi possibili, evitando di considerare due volte la stessa coppia
        for i in range(len(nodi)):
            for j in range(i + 1, len(nodi)):

                nodo_partenza = nodi[i]
                nodo_arrivo = nodi[j]

                #verifico se esiste alemno un percorso che collega il nodo di partenza al nodo di arrivo
                if nx.has_path(grafo_targhet, nodo_partenza, nodo_arrivo):

                    #shortest_simple_paths() genera tutti i cammini semplici (non ripete mai lo stesso nodo)
                    # dal nodo di partenza a quello di arrivo dal più corto al più lungo
                    cammini = nx.shortest_simple_paths(
                        grafo_targhet,
                        nodo_partenza,
                        nodo_arrivo,
                        weight='weight'
                    )

                    #Seleziono solo i cammini che contengono alemno tre nodi e ne calcolo il peso
                    for cammino in cammini:

                        if len(cammino) >= 3:

                            peso = self.calcola_peso_cammino(
                                grafo_targhet, cammino
                            )

                            #Confronto il peso calcolato con quello minimo trovato fino a questo momento.
                            #Se il peso calcolato è minore del peso_minimo allora aggiorno la variabile con il nuovo valore trovato
                            if peso < peso_minimo:
                                peso_minimo = peso
                                soluzione_migliore = cammino

                            break

        #Verifico di aver trovato almeno una soluzione, se no restituisco la lista vuota
        if soluzione_migliore is None:
            return None, []

        risultato = []

        #Recupero gli id dei magazzini che costitusicono il cammino migliore
        for i in range(len(soluzione_migliore) - 1):
            id1 = soluzione_migliore[i]
            id2 = soluzione_migliore[i + 1]

            #Associo al ogni id il rispettivo oggetto Magazzino
            magazzino1 = self.dizionario_magazzini_tot[id1]
            magazzino2 = self.dizionario_magazzini_tot[id2]

            peso_collegamento = grafo_targhet[id1][id2]['weight']

            risultato.append(
                (magazzino1, magazzino2, peso_collegamento)
            )

        return peso_minimo, risultato


    def calcola_cammino_minimo_ricorsione(self, soglia):
        self.peso_minimo = float('inf')
        self.soluzione_migliore = None

        grafo_targhet = nx.Graph()   #nuovo grafo che conterrà solo gli archi richiesti,
                                                                 #ossia quelli con peso maggiore della soglia indicata
        for u,v in self.G.edges():
            if self.G[u][v]['weight'] > soglia:
                grafo_targhet.add_edge(u, v, weight = self.G[u][v]['weight'])

        for nodo in grafo_targhet.nodes():
            parziale =[nodo]  #Non conosco il punto di partenza, ogni nodo può esserlo

            #Avvio la ricorsione
            self.ricorsione(grafo_targhet, parziale)

        #Se non ho trovato nessun cammino migliore, restituisco la lista vuota
        if self.soluzione_migliore is None:
            return None, []

        #Altrimenti recupero gli id dei magazzini e li associo ai corrispondenti oggetti Magazzino
        lista_collegamenti_cammino = []
        for i in range(len(self.soluzione_migliore)-1):
            id1 = self.soluzione_migliore[i]
            id2 = self.soluzione_migliore[i+1]

            magazzino1 = self.dizionario_magazzini_tot[id1]
            magazzino2 = self.dizionario_magazzini_tot[id2]

            peso = grafo_targhet[id1][id2]['weight']

            lista_collegamenti_cammino.append((magazzino1, magazzino2, peso))

        return self.peso_minimo, lista_collegamenti_cammino


    def ricorsione(self, grafo_targhet, parziale):

        if len(parziale) >=3:
            peso = self.calcola_peso_cammino(grafo_targhet, parziale)

            #Se il peso calcolato è minore del peso_minimo trovato fino a questo momento, aggiorno la variabile
            #peso_minimo con il nuovo valore
            if peso < self.peso_minimo:
                self.peso_minimo = peso
                self.soluzione_migliore = copy.deepcopy(parziale)


        #Se non ho ancora raggiunto i 3 magazzini procedo con l'esplorare i vicini dell'ultimo magazzino del cammino
        for vicino in grafo_targhet.neighbors(parziale[-1]):
            #Controllo di non aver già considerato il nodo nel calcolo della soluzione migliore
            if vicino not in parziale:
                parziale.append(vicino)
                self.ricorsione(grafo_targhet, parziale)
                parziale.pop()

    def calcola_peso_cammino(self, grafo_targhet, cammino):

        peso = 0

        for i in range(len(cammino)-1):
            u = cammino[i]
            v = cammino[i+1]

            peso += grafo_targhet[u][v]['weight']

        return peso


