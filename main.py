import clang.cindex

# Configure the path to your libclang library if it's not in your PATH
# clang.cindex.Config.set_library_path('/usr/lib/llvm-14/lib')


def analyze_cpp(file_path):
    index = clang.cindex.Index.create()
    # Parse the file
    translation_unit = index.parse(file_path)

    print(f"Analyzing: {file_path}")
    traverse(translation_unit.cursor)


def traverse(node):
    """
    Recursively walk the AST.
    This is where Teammate A and B will hook in.
    """

    # EXAMPLE: Teammate B (Memory) - Detecting Pass-by-Value
    if node.kind == clang.cindex.CursorKind.PARM_DECL:
        # Check if the type is a complex object and NOT a reference/pointer
        type_kind = node.type.kind
        # Simplified check: if it's a 'record' (struct/class) and not a reference
        if "vector" in node.type.spelling and "&" not in node.type.spelling:
            print(
                f"[MEMORY ALERT] Line {node.location.line}: "
                f"Parameter '{node.spelling}' is passed by value (Potential unnecessary copy)."
            )

    # EXAMPLE: Teammate A (Algorithmic) - Detecting Nested Loops
    if node.kind == clang.cindex.CursorKind.FOR_STMT:
        # Check if this FOR_STMT has another FOR_STMT inside its children
        for child in node.get_children():
            # This is simplified; real logic would recurse deeper
            if any(
                c.kind == clang.cindex.CursorKind.FOR_STMT
                for c in child.walk_preorder()
            ):
                print(
                    f"[ALGO ALERT] Line {node.location.line}: Nested loop detected (Potential O(n^x))."
                )

    # Keep walking the tree
    for child in node.get_children():
        traverse(child)


if __name__ == "__main__":
    analyze_cpp("bad_code.cpp")
