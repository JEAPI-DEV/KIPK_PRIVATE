from abc import ABC, abstractmethod
from typing import List, Tuple
import random


class Player(ABC):
    """
    Abstrakte Basisklasse für alle Spielertypen.
    Ermöglicht den Austausch zwischen menschlichen und KI-Spielern (OCP).
    """

    def __init__(self, name: str, color: str):
        self.name = name
        self.color = color

    @abstractmethod
    def get_move(self, available_moves: List[Tuple[int, int]]) -> Tuple[int, int]:
        """
        Wählt einen Zug aus den verfügbaren Kanten aus.
        Gibt ein Tupel (point_index_a, point_index_b) zurück.
        """
        pass


class HumanPlayer(Player):
    """
    Menschlicher Spieler, der Züge über die Konsole eingibt.
    """

    def get_move(self, available_moves: List[Tuple[int, int]]) -> Tuple[int, int]:
        print(f"\n{self.name} ({self.color}) ist am Zug.")
        print("Verfügbare Kanten: ", end="")
        print(", ".join(f"{a}-{b}" for a, b in available_moves))

        while True:
            try:
                point1 = input("Punkt 1 (Index 0-8): ")
                point2 = input("Punkt 2 (Index 0-8): ")
                move = (int(point1), int(point2))
                if move in available_moves or (move[1], move[0]) in available_moves:
                    return move
                print("Ungültige Kante. Bitte wählen Sie eine verfügbare Kante.")
            except ValueError:
                print("Ungültige Eingabe. Bitte geben Sie ganze Zahlen ein.")


class RandomNPC(Player):
    """
    KI-Spieler, der zufällig einen erlaubten Zug ausführt.
    """

    def get_move(self, available_moves: List[Tuple[int, int]]) -> Tuple[int, int]:
        move = random.choice(available_moves)
        print(f"\n{self.name} ({self.color}) wählt: {move[0]}-{move[1]}")
        return move
