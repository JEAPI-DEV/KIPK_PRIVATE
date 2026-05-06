

from typing import List
from termcolor import colored


class GameView:
    """
    Verwaltet die Darstellung des Spiels (Grid-Ansicht).
    Zeigt das Spielfeld, vervollständigte Boxen und den Punktestand an.
    """

    def __create_print_array(self, grid_size: int) -> List[List[str]]:

        array = []
        for i in range(grid_size):
            row = []
            for j in range(grid_size):
                row.append("*" if (i % 2 == 0 and j % 2 == 0) else " ")
            array.append(row)
        return array

    def __update_print_array(self, graph: dict) -> None:

        for point, edges in graph.items():
            for edge in edges:
                if edge.selected:
                    pos = edge.position
                    i, j = int(pos[0]), int(pos[1])
                    # Unterscheide horizontal und vertikal.
                    if edge.point_one.position[0] == edge.point_two.position[0]:
                        self.print_array[i][j] = colored(u'\u2500', edge.color)
                    else:
                        self.print_array[i][j] = colored("|", edge.color)

    def __update_boxes(self, boxes: list) -> None:
        """
        Zeigt vervollständigte Boxen mit der Farbe des Besitzers an.
        Die Box-Mitte befindet sich an der Position (row*2+1, col*2+1)
        im 5x5-Grid.
        """
        for idx, box in enumerate(boxes):
            if box.owner:
                row = idx // 2
                col = idx % 2
                center_i = row * 2 + 1
                center_j = col * 2 + 1
                self.print_array[center_i][center_j] = colored("B", box.owner)

    def display(self, graph_controller) -> None:
        """
        Zeigt das aktuelle Spielfeld inklusive Boxen und Punktestand an.
        Erwartet ein GraphController-Objekt.
        """
        self.print_array = self.__create_print_array(graph_controller.grid_size)
        self.__update_print_array(graph_controller.graph.adjacency)
        self.__update_boxes(graph_controller.boxes)

        for row in self.print_array:
            print("".join(row))

        # Punktestand anzeigen
        scores = graph_controller.get_scores()
        if scores:
            score_str = " | ".join(f"{color}: {count}" for color, count in scores.items())
            print(f"Punktestand: {score_str}")
