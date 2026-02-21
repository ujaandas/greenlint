from core.profiler import Profiler, Checker
from clang.cindex import Cursor, CursorKind


class LoopProfiler(Checker):
    def run(self, node: Cursor) -> None:
        if node.kind == CursorKind.FOR_STMT:
            print(f"Found Loop at line {node.location.line}")


class MemoryProfiler(Checker):
    def run(self, node: Cursor) -> None:
        if node.kind == CursorKind.PARM_DECL:
            print(f"Found Parameter '{node.spelling}' at line {node.location.line}")


if __name__ == "__main__":
    p = Profiler()

    p.add_checker(LoopProfiler())
    p.add_checker(MemoryProfiler())

    p.analyze("bad_code.cpp")
