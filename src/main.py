from core.profiler import Profiler
from checkers.algo import NestedLoopChecker, PollingChecker
from checkers.memory import PassByValueChecker, CArrayChecker

if __name__ == "__main__":
    p = Profiler()

    p.add_checker(NestedLoopChecker())
    p.add_checker(PollingChecker())

    p.add_checker(PassByValueChecker())
    p.add_checker(CArrayChecker())

    p.analyze("bad_code.cpp")
