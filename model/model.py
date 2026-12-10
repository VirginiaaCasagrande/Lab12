import networkx as nx

from database.dao import DAO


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
        grafo_targhet = nx.Graph()  #nuovo grafo che conterrà solo gli archi con peso maggiore della soglia indicata

        #Costruisco grafo_targhet scorrendo tutti gli archi del grafo originale.
        #Verifico se il peso dell'arco supera la soglia indicata e, in caso affermativo,, aggiungo l'arco al nuovo grafo (grafo_targhet)
        for u,v in self.G.edges():
            if self.G[u][v]['weight'] > soglia:
                grafo_targhet.add_edge(u, v, weight=self.G[u][v]['weight'])

        #Uso il metodo di NetworkX per trovare i cammini minimi tra tutte le coppie di nodi del grafo filtrato
        all_cammini_min = nx.all_pairs_dijkstra_path(grafo_targhet, weight='weight')

        cammini_min_validi= []  #lista che conterrà tutti i cammini validi, ossia quelli che hanno alemno 3 nodi

        #Scorro i cammini minimi individuati con Dijkstra. Per ogni nodo di partenza ottengo un dizionario che associa
        #a ogni nodo di arrivo il cammino minimo
        for nodo_partenza, dizionario_cammini in all_cammini_min:
            for nodo_arrivo, cammino in dizionario_cammini.items():

                #Considero solo i cammini con almeno 3 nodi e li aggiungo alla lista dei cammini validi
                if len(cammino) >=3:
                    cammini_min_validi.append(cammino)

        peso_minimo=float('inf')  #Inizializzo il peso minimo a infinito così qualsiasi cammino valido avrà un peso inferiore
        cammino_minimo = []  #lista che conterra il cammino con il peso complessivo più basso

        #Scorro tutti i cammini validi
        for cammino in cammini_min_validi:
            peso_cammino = 0

            #Scorro le coppie di nodi consecutivi del cammino
            for i in range(len(cammino)-1):
                u = cammino[i]
                v = cammino[i+1]

                peso_cammino += self.G[u][v]['weight']  #Sommo il peso dell'arco che collega i due nodi

            #Verifico se il peso totale del cammino è minore di quello minimo trovato fino ad ora. In caso affermativo
            #aggiorno la variabile cammino_minimo con il peso del cammino esaminato
            if peso_cammino < peso_minimo:
                peso_minimo = peso_cammino
                cammino_minimo = cammino

        lista_collegamenti_cammino = []  #lista che conterra tutti i collegamenti del cammino minimo.

        #Scorro tutti i collegamenti del cammino minimo
        for i in range(len(cammino_minimo)-1):
                #Recupero fli id dei magazzini collegati
                id1=cammino_minimo[i]
                id2=cammino_minimo[i+1]

                #Recupero gli oggetti Magazzino corrispondenti agli ID trovati
                magazzino1=self.dizionario_magazzini_tot[id1]
                magazzino2=self.dizionario_magazzini_tot[id2]

                #Recupero il peso dell'arco dal grafo filtrato
                peso=grafo_targhet[id1][id2]['weight']

                #Aggiungo alla lista il collegamento e il suo peso
                lista_collegamenti_cammino.append((magazzino1, magazzino2, peso))


        return lista_collegamenti_cammino





    # TODO
