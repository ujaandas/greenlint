from clang.cindex import Index, Cursor
from abc import ABC, abstractmethod


# Change my return type to something!
class Checker(ABC):
    @abstractmethod
    def run(self, node: Cursor) -> None:
        pass


class Profiler:
    def __init__(self):
        self.index = Index.create()
        self.checkers: list[Checker] = []

    def add_checker(self, checker: Checker) -> None:
        self.checkers.append(checker)

    def analyze(self, fp: str) -> None:
        tu = self.index.parse(fp, args=["-std=c++17"])
        print(f"--- Profiling: {fp} ---")
        self._walk(tu.cursor, fp)

    def _walk(self, node: Cursor, fp: str) -> None:
        # Ignore included headers
        if node.location.file and node.location.file.name == fp:
            # Check each node
            for checker in self.checkers:
                checker.run(node)

        # Keep digging into the tree
        for child in node.get_children():
            self._walk(child, fp)
