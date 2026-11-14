# set up runpython

## 0. Install xlwings, install addin via cmd: xlwings addin install

run below in cmd:

```cmd
pip install -U xlwings

xlwings addin install
xlwings addin status
```

## 1. Make new xlsm file manually

## 2. Add VBA module and add reference to xlwings

add module: Open VBA editor via: alt + f11, right click top VBA project -> insert -> Module

Add a reference to xlwings from the VBA project: click Tools ribbon at the top of the editor window > References > tick xlwings - then click OK

## 3. write up sub and module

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
