# set up RunPython macros and UDF

RunPython macro is to define new excel macros that runs python code.

UDF is to define new excel function that runs python code.

## 0. Install xlwings, install addin via cmd: xlwings addin install

run below in cmd:

```cmd
pip install -U xlwings

xlwings addin install
xlwings addin status
```

## 1. Make new xlsm file manually, save as xlsm.

## 2. Set up xlsm file

Add reference to xlwings in VBA project

- Open VBA editor via: alt + f11. 

- Click Tools ribbon at the top of the editor window > References > tick xlwings - then click OK.

**Only relevant for UDF**: Enable trust access to VBA project object model

- In Excel, go to `File` -> `Options` -> `Trust Center` -> `Trust Center Settings` -> `Macro Settings` and tick `Trust access to the VBA project object model`.

## 3 - A. For UDF, write up function in a py module, import it into excel.

Make Python module with same name as the xlsm file next to the xlsm file (e.g. `test.py`, in relation to `test.xlsm`), define a function with the `@func` decorator:

```python
import xlwings as xw
from xlwings import func

n = 0


@func
def hello(name):
    global n
    n += 1
    return f"Hello {name}! You have called this function {n} times."
```

Import the function in xlwings ribbon

In Excel, go to the `xlwings` tab in the ribbon and click on `Import Functions`.The functions decorated with `@func` will now be available as UDFs in your Excel workbook. Use in a cell.

## 3 - B. For RunPython macros, write up excel sub and python module, use the macro in excel.

Add module: Open VBA editor via: alt + f11, right click top VBA project -> insert -> Module

In the VBA module, write a sub that calls your Python function using `RunPython`. For example:

```vba
Sub my_macro()
    RunPython ("import test_mod; test_mod.test_func()")
End Sub
```

In your Python module (`test_mod.py`), define the function that you want to call from Excel:

```python
import xlwings as xw

def test_func():
    wb = xw.Book.caller()
    sheet = wb.sheets[0]
    if sheet["A1"].value == "Hello 2 xlwings!":
        sheet["A1"].value = "Bye 2 xlwings!"
    else:
        sheet["A1"].value = "Hello 2 xlwings!"

```
