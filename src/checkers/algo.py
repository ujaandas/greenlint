from core.profiler import Checker
from clang.cindex import Cursor, CursorKind


class NestedLoopChecker(Checker):
    def run(self, node: Cursor) -> None:
        if node.kind == CursorKind.FOR_STMT:
            for child in node.get_children():
                if any(c.kind == CursorKind.FOR_STMT for c in child.walk_preorder()):
                    print(
                        f"[ALGO] High Complexity: Nested loop at line {node.location.line}"
                    )


class PollingChecker(Checker):
    def run(self, node: Cursor) -> None:
        # Detects usleep or sleep calls which often indicate polling
        if node.kind == CursorKind.CALL_EXPR and node.spelling in ["sleep", "usleep"]:
            print(
                f"[ALGO] Efficiency Warning: Polling/Sleep at line {node.location.line}"
            )
