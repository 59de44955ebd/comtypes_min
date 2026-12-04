# comtypes_min

`comtypes_min` is a simplified and reduced version of the [comtypes](https://pypi.org/project/comtypes/) Python package that is easier to integrate into (frozen) standalone desktop applications for Windows. It was mainly created as accompanying package for the [WinApp](https://github.com/59de44955ebd/winapp) GUI toolkit and the [webview2](https://github.com/59de44955ebd/webview2-for-python) package.

## Setup

```
pip install git+https://github.com/59de44955ebd/comtypes_min.git
```

## Examples

Both examples depend on the `WinApp` package:  

```
pip install git+https://github.com/59de44955ebd/winapp.git
```

### 1.) Minimal custom Explorer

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

### 2.) Minimal DirectShow video player

```python
""" A minimal DirectShow video player """

import os
from winapp.mainwin import *
from comtypes_min.lib.dshow import *

main = MainWin(
    window_title = 'DirectShow Player',
    width = 854, height = 580,
    h_brush = gdi32.GetStockObject(BLACK_BRUSH),
    class_style = 0
)

filter_graph = CoCreateInstance(GUID(CLSID_FilterGraph), IFilterGraph)
graph_builder = filter_graph.QueryInterface(IGraphBuilder)
graph_builder.RenderFile(os.path.join(os.path.dirname(__file__), 'resources', 'bbb.avi'), None)

media_control = filter_graph.QueryInterface(IMediaControl)

try:
    # If it's a video file
    video_window = filter_graph.QueryInterface(IVideoWindow)
    video_window.Owner = main.hwnd
    video_window.WindowStyle = WS_CHILD | WS_CLIPCHILDREN | WS_CLIPSIBLINGS

    enum = filter_graph.EnumFilters()
    while True:
        filt, fetched = enum.Next(1)
        if not fetched:
            break
        if str(filt.GetClassID()) == CLSID_VideoMixingRenderer:
            aspect_control = filt.QueryInterface(IVMRAspectRatioControl)
            aspect_control.SetAspectRatioMode(VMR_ARMODE_LETTER_BOX)
            aspect_control.Release()
            filt.Release()
            break
        filt.Release()

    main.register_message_callback(WM_SIZE, lambda hwnd, wparam, lparam:
        video_window.SetWindowPosition(0, 0, lparam & 0xFFFF, (lparam >> 16) & 0xFFFF))
except:
    # Maybe just audio or midi
    pass

media_control.Run()

main.show()
main.run()
```

Result:

![](screenshots/dshow_player.png)