import flet as ft
from UI.view import View
from model.model import Model


class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model

    def handle_grafo(self, e):
        """Callback per il pulsante 'Crea Grafo'."""
        if getattr(self._model, "G", None) is None:
            return

        try:
            anno = int(self._view.txt_anno.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per l'anno.")
            return
        if anno < 1950 or anno > 2024:
            self._view.show_alert("Anno fuori intervallo (1950-2024).")
            return

        self._model.build_weighted_graph(anno)
        self._view.lista_visualizzazione_1.controls.clear()
        self._view.lista_visualizzazione_1.controls.append(
            ft.Text(f"Grafo calcolato: {self._model.G.number_of_nodes()} nodi, {self._model.G.number_of_edges()} archi")
        )
        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.lista_visualizzazione_1.controls.append(ft.Text("Nessuna rotta fino all'anno indicato."))
        else:
            self._view.lista_visualizzazione_1.controls.append(ft.Text(f"Peso min: {min_p:.2f}, Peso max: {max_p:.2f}"))
        self._view.page.update()

    def handle_conta_archi(self, e):
        """Callback per il pulsante 'Conta Archi'."""
        if getattr(self._model, "G", None) is None:
            return

        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return

        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.show_alert("Crea prima il grafo.")
            return
        if soglia < min_p or soglia > max_p:
            self._view.show_alert(f"Soglia fuori range ({min_p:.2f}-{max_p:.2f})")
            return

        minori, maggiori = self._model.count_edges_by_threshold(soglia)
        self._view.lista_visualizzazione_2.controls.clear()
        self._view.lista_visualizzazione_2.controls.append(ft.Text(f"Archi < {soglia}: {minori}, Archi > {soglia}: {maggiori}"))
        self._view.page.update()

    """Implementare la parte di ricerca del cammino minimo"""

    def handle_calcolo_cammino_min_nx(self, e):

        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return


        peso_minimo, lista_cammini=self._model.calcolo_cammino_minimo_nx(soglia)

        self._view.lista_visualizzazione_3.controls.clear()


        self._view.lista_visualizzazione_3.controls.append(ft.Text(f"Cammino minimo:"))


        for magazzino1, magazzino2, peso in lista_cammini:
            self._view.lista_visualizzazione_3.controls.append(ft.Text(f"[{magazzino1.id}] {magazzino1.nome} ({magazzino1.citta}) --> [{magazzino2.id}] {magazzino2.nome} ({magazzino2.citta}) [{peso:.2f}] "))

        self._view.page.update()


    def handle_calcolo_cammino_min_ricorsione(self, e):
        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return

        peso_minimo, lista_collegamenti = self._model.calcola_cammino_minimo_ricorsione(soglia)

        self._view.lista_visualizzazione_3.controls.clear()

        self._view.lista_visualizzazione_3.controls.append(ft.Text(f"Cammino minimo:"))

        for magazzino1, magazzino2, peso in lista_collegamenti:
            self._view.lista_visualizzazione_3.controls.append(ft.Text(
                f"[{magazzino1.id}] {magazzino1.nome} ({magazzino1.citta}) --> [{magazzino2.id}] {magazzino2.nome} ({magazzino2.citta}) [{peso:.2f}] "))


        self._view.page.update()
