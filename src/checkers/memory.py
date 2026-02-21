from core.profiler import Checker
from clang.cindex import Cursor, CursorKind


class PassByValueChecker(Checker):
    def run(self, node: Cursor) -> None:
        if node.kind == CursorKind.PARM_DECL:
            t = node.type.spelling
            # Simple check for complex types not passed by reference
            if ("std::vector" in t or "std::string" in t) and "&" not in t:
                print(f"[MEMORY] Energy Waste: PbV of {t} at line {node.location.line}")


class CArrayChecker(Checker):
    def run(self, node: Cursor) -> None:
        if node.kind == CursorKind.VAR_DECL and "[" in node.type.spelling:
            print(
                f"[MEMORY] Legacy Pattern: C-array detected at line {node.location.line}"
            )
