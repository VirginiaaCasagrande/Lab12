from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """

    @staticmethod
    def get_all_magazzini():
        #Ottengo dal database tutti i magazzini presenti con i loro rispettivi attributi e valori
        #Li salvo come una lista di oggetti Magazzino

        try:
            conn = DBConnect.get_connection()
            try:
                cursor = conn.cursor(dictionary=True)
                query = '''select * from magazzino'''
                cursor.execute(query)

                result = []
                for row in cursor:
                    magazzino = Magazzino(row['id'], row['nome'], row['citta'], row['superficie'], row['capienza'], row['attivo'])
                    result.append(magazzino)
                return result

            finally:
                cursor.close()
        finally:
            conn.close()

    @staticmethod
    def get_all_magazzini_collegati(anno):
        #Ottengo dal database solo i magazzini che sono collegati da almeno una rotta fino
        #all'anno indicato. Ottengo così i nodi del grafo

        try:
            conn = DBConnect.get_connection()
            try:
                cursor = conn.cursor(dictionary=True)
                query = ('''
                            select  distinct m.id
                            from magazzino m, rotta r
                            where r.anno <= %s and (m.id=r.id_magazzino1 or m.id=r.id_magazzino2)
                ''')
                cursor.execute(query, (anno,))

                magazzini_collegati = []
                for magazzino in cursor:
                    magazzini_collegati.append(magazzino['id'])
                return magazzini_collegati

            finally:
                cursor.close()
        finally:
            conn.close()

    @staticmethod
    def get_all_rotte(anno):
        #Ottengo dal database tutte le rotte tra i magazzini fino all'anno selezionato

        try:
            conn = DBConnect.get_connection()
            try:
                cursor = conn.cursor(dictionary=True)
                query = '''
                        select  id_magazzino1, id_magazzino2, distanza, tipo_strada, anno
                        from rotta 
                        where anno <= %s
                        '''
                cursor.execute(query, (anno,))

                rotte = []
                for row in cursor:
                    rotta = Rotta(row['id_magazzino1'], row['id_magazzino2'], row['distanza'], row['tipo_strada'], row['anno'])
                    rotte.append(rotta)

                return rotte


            finally:
                cursor.close()
        finally:
            conn.close()



    # TODO
