from ctypes import *
from ctypes.wintypes import *

from comtypes_min import GUID, HRESULT, COMMETHOD, IUnknown
from comtypes_min.lib.istream import IStream

REFIID = POINTER(GUID)

gdi32 = windll.gdi32
gdi32.CreateBitmap.argtypes = (INT, INT, UINT, UINT, LPVOID)
gdi32.CreateBitmap.restype = HBITMAP
gdi32.CreateCompatibleDC.argtypes = (HDC,)
gdi32.CreateCompatibleDC.restype = HDC
gdi32.DeleteDC.argtypes = (HDC,)
gdi32.SelectObject.argtypes = (HDC, HANDLE)
gdi32.SelectObject.restype = HANDLE

kernel32 = windll.kernel32
kernel32.FindResourceW.argtypes = (HANDLE, LPCWSTR, LPCWSTR)
kernel32.FindResourceW.restype = HANDLE
#kernel32.GetModuleHandleW.argtypes = (LPCWSTR,)
#kernel32.GetModuleHandleW.restype = HMODULE
kernel32.LoadLibraryW.restype = HANDLE
kernel32.LoadResource.argtypes = (HANDLE, HANDLE)
kernel32.LoadResource.restype = HANDLE
kernel32.LockResource.argtypes = (HANDLE,)
kernel32.LockResource.restype = HANDLE
kernel32.SizeofResource.argtypes = (HANDLE, HANDLE)

oleaut32 = windll.OleAut32
oleaut32.OleLoadPicturePath.argtypes = (LPWSTR, LPVOID, DWORD, DWORD, REFIID, LPVOID)
oleaut32.OleLoadPicture.argtypes = (POINTER(IStream), LONG, BOOL, REFIID, LPVOID)

shlwapi = windll.shlwapi
shlwapi.SHCreateMemStream.argtypes = (LPBYTE, UINT)
shlwapi.SHCreateMemStream.restype = POINTER(IStream)


class IPicture(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{7BF80980-BF32-101A-8BBB-00AA00300CAB}')
    _idlflags_ = []

IPicture._methods_ = [
    COMMETHOD([], HRESULT, 'get_Handle',
        ( ['out'], POINTER(HANDLE), 'pHandle' )),  # OLE_HANDLE *pHandle

    COMMETHOD([], HRESULT, 'get_hPal',
        ( ['out'], POINTER(HANDLE), 'phPal' )),  # OLE_HANDLE *phPal

    COMMETHOD([], HRESULT, 'get_Type',
        ( ['out'], POINTER(SHORT), 'pType' )),

    COMMETHOD([], HRESULT, 'get_Width',
        ( ['out'], LPLONG, 'pWidth' )),  # OLE_XSIZE_HIMETRIC = LONG

    COMMETHOD([], HRESULT, 'get_Height',
        ( ['out'], LPLONG, 'pHeight' )),  # OLE_YSIZE_HIMETRIC = LONG

    COMMETHOD([], HRESULT, 'Render',
        ( ['in'], HDC, 'hDC' ),
        ( ['in'], LONG, 'x' ),
        ( ['in'], LONG, 'y' ),
        ( ['in'], LONG, 'cx' ),
        ( ['in'], LONG, 'cy' ),
        ( ['in'], LONG, 'xSrc' ),  # OLE_XPOS_HIMETRIC = LONG
        ( ['in'], LONG, 'ySrc' ),  # OLE_YPOS_HIMETRIC = LONG
        ( ['in'], LONG, 'cxSrc' ),  # OLE_XSIZE_HIMETRIC = LONG
        ( ['in'], LONG, 'cySrc' ),  # OLE_YSIZE_HIMETRIC = LONG
        ( ['in'], LPRECT, 'pRcWBounds' )),

    COMMETHOD([], HRESULT, 'set_hPal',
        ( ['in'], HANDLE, 'hPal' )),

    COMMETHOD([], HRESULT, 'get_CurDC',
        ( ['in'], POINTER(HDC), 'phDC' )),

    COMMETHOD([], HRESULT, 'SelectPicture',
        ( ['in'], HDC, 'hDCIn' ),
        ( ['out'], POINTER(HDC), 'phDCOut' ),
        ( ['out'], POINTER(HANDLE), 'phBmpOut' )),  # OLE_HANDLE *phBmpOut

    COMMETHOD([], HRESULT, 'get_KeepOriginalFormat',
        ( ['out'], LPBOOL, 'pKeep' )),

    COMMETHOD([], HRESULT, 'put_KeepOriginalFormat',
        ( ['in'], BOOL, 'keep' )),

    COMMETHOD([], HRESULT, 'PictureChanged'),

    COMMETHOD([], HRESULT, 'SaveAsFile',
        ( ['in'], LPVOID, 'pStream' ),  # LPSTREAM pStream,
        ( ['in'], BOOL, 'fSaveMemCopy' ),
        ( ['out'], LPLONG, 'pCbSize' )),

    COMMETHOD([], HRESULT, 'get_Attributes',
        ( ['out'], LPDWORD, 'pDwAttr' )),
]

########################################
# Memory associated with resources loaded through FindResource and LoadResource will be released
# once the module has been unloaded by a call to FreeLibrary. Any resources which remain unloaded
# at application termination will be automatically released by the system
########################################
def load_rcdata(h_module, resource_id):
    h_res = kernel32.FindResourceW(h_module, LPCWSTR(resource_id), 'Image')
    if not h_res:
        return
    data_size = kernel32.SizeofResource(h_module, h_res)
    if not data_size:
        return
    h_global = kernel32.LoadResource(h_module, h_res)
    if not h_global:
        return
    data_locked = kernel32.LockResource(h_global)
    return shlwapi.SHCreateMemStream(cast(data_locked, LPBYTE), data_size)

########################################
# Supports BMP, GIF, JPG
########################################
def load_image_file(path: str, dest_w: int = None, dest_h: int = None):
    pic = (POINTER(IPicture))()

    hr = oleaut32.OleLoadPicturePath(
        path,
        None,
        0, 0,
        IPicture._iid_,
        byref(pic)
    )
    if hr < 0:
        return

    src_w, src_h = pic.get_Width(), pic.get_Height()
    if src_w == 0 or src_h == 0:
        return

    # Conversion from .01 mm units to px, assumes 96 dpi
    dest_w = dest_w or int(src_w * 24 / 635)
    dest_h = dest_h or int(src_h * 24 / 635)

    if dest_w != src_w or dest_h != src_h:
        # Always keep original aspect ratio, crop if needed
        src_ratio = src_w / src_h
        dest_ratio = dest_w / dest_h
        if src_ratio > dest_w / dest_h:
            w_new = round(src_h * dest_ratio)
            x = (src_w - w_new) // 2
            y = 0
            src_w = round(src_h * dest_ratio)
        else:
            h_new = round(src_w / dest_ratio)
            x = 0
            y = (src_h - h_new) // 2
            src_h = h_new
    else:
        x, y = 0, 0

    h_bitmap = gdi32.CreateBitmap(dest_w, dest_h, 1, 32, None)
    hdc = gdi32.CreateCompatibleDC(None)
    gdi32.SelectObject(hdc, h_bitmap)
    hr = pic.Render(
        hdc,
        0, 0, dest_w, dest_h,
        x, y + src_h, src_w, -src_h,
        None
    )
    gdi32.DeleteDC(hdc)
    return h_bitmap

########################################
# Supports BMP, GIF, JPG
########################################
def load_image_resource(h_module: int, resource_id: int, dest_w: int = None, dest_h: int = None):
    pic = (POINTER(IPicture))()

    istream = load_rcdata(h_module, resource_id)

    hr = oleaut32.OleLoadPicture(
        istream,
        0,
        0,  # FALSE
        IPicture._iid_,
        byref(pic)
    )
    if hr < 0:
        return

    src_w, src_h = pic.get_Width(), pic.get_Height()
    if src_w == 0 or src_h == 0:
        return

    # Conversion from .01 mm units to px, assumes 96 dpi
    dest_w = dest_w or int(src_w * 24 / 635)
    dest_h = dest_h or int(src_h * 24 / 635)

    if dest_w != src_w or dest_h != src_h:
        # Always keep original aspect ratio, crop if needed
        src_ratio = src_w / src_h
        dest_ratio = dest_w / dest_h
        if src_ratio > dest_w / dest_h:
            w_new = round(src_h * dest_ratio)
            x = (src_w - w_new) // 2
            y = 0
            src_w = round(src_h * dest_ratio)
        else:
            h_new = round(src_w / dest_ratio)
            x = 0
            y = (src_h - h_new) // 2
            src_h = h_new
    else:
        x, y = 0, 0

    h_bitmap = gdi32.CreateBitmap(dest_w, dest_h, 1, 32, None)
    hdc = gdi32.CreateCompatibleDC(None)
    gdi32.SelectObject(hdc, h_bitmap)
    hr = pic.Render(
        hdc,
        0, 0, dest_w, dest_h,
        x, y + src_h, src_w, -src_h,
        None
    )
    gdi32.DeleteDC(hdc)
    return h_bitmap


if __name__ == '__main__':
    """ Demo displays a JPEG file in a static control """

    import os
    import sys
    from winapp.mainwin import *
    from winapp.controls.static import *

    main = MainWin(width=512, height=512, window_text='Static')

    static = Static(
        main,
        style = WS_CHILD | WS_VISIBLE | SS_BITMAP | SS_CENTERIMAGE,
    )

#    h_bitmap = load_image_file('D:\\test\\test.png')

    APP_DIR = os.path.dirname(__file__)
    IS_FROZEN = getattr(sys, 'frozen', False)

    if IS_FROZEN:
        HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
    else:
        HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, 'resources.dll'))

    h_bitmap = load_image_resource(HMOD_RESOURCES, 100)

    static.send_message(STM_SETIMAGE, IMAGE_BITMAP, h_bitmap)

    main.register_message_callback(WM_SIZE, lambda hwnd, wparam, lparam:
        static.set_window_pos(0, 0, lparam & 0xFFFF, (lparam >> 16) & 0xFFFF))

    main.show()
    main.run()
