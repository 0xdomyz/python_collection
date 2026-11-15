import xlwings as xw
from xlwings import func

n = 0


@func
def hello(name):
    global n
    n += 1
    return f"Hello {name}! You have called this function {n} times."
