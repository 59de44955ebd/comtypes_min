# comtypes_min

`comtypes_min` is a simplified and reduced version of the [comtypes](https://pypi.org/project/comtypes/) Python package that is easier to integrate into (frozen) standalone desktop applications for Windows. It was mainly created as accompanying package for the [WinApp](https://github.com/59de44955ebd/winapp) GUI toolkit and the [webview2](https://github.com/59de44955ebd/webview2-for-python) package.

## Example

```python
""" A minimal custom Explorer """

from winapp.mainwin import *
from comtypes_min.lib.shellapi import *

main = MainWin(window_title = 'MyExplorer', class_style = 0)

browser = CoCreateInstance(GUID(CLSID_ExplorerBrowser), IExplorerBrowser, clsctx = CLSCTX_ALL)
browser.SetOptions(EBO_SHOWFRAMES | EBO_NOWRAPPERWINDOW | EBO_NOPERSISTVIEWSTATE)
browser.Initialize(main.hwnd, None, byref(FOLDERSETTINGS(FVM_DETAILS, FWF_AUTOARRANGE | FWF_NOWEBVIEW)))

pidl_this_pc = PIDL()
shell32.SHParseDisplayName('::' + CLSID_ThisPC, 0, byref(pidl_this_pc), 0, None)
browser.BrowseToIDList(pidl_this_pc, SBSP_ABSOLUTE)

main.register_message_callback(WM_SIZE, lambda hwnd, wparam, lparam:
    browser.SetRect(None, RECT(0, 0, lparam & 0xFFFF, (lparam >> 16) & 0xFFFF)))

main.show()
main.run()
```

Result:

![](screenshots/my_explorer.png)
