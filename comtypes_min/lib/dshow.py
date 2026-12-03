""" Minimal DirectShow implementation """

from ctypes import *
from ctypes.wintypes import *

from comtypes_min import *
from comtypes_min.automation import IDispatch

CLSID_FilterGraph = '{E436EBB3-524F-11CE-9F53-0020AF0BA770}'
CLSID_VideoMixingRenderer = '{B87BEB7B-8D29-423F-AE4D-6582C10175AC}'

LONG_PTR = ctypes.c_longlong
ULONG_PTR = ctypes.c_uint64

# values for enumeration 'FilterState'
#State_Stopped = 0
#State_Paused = 1
#State_Running = 2
FilterState = c_int # enum

# values for enumeration 'PinDirection'
#PINDIR_INPUT = 0
#PINDIR_OUTPUT = 1
PinDirection = c_int # enum

# values for enumeration VMR_ASPECT_RATIO_MODE
VMR_ARMODE_NONE = 0
VMR_ARMODE_LETTER_BOX = 1
VMR_ASPECT_RATIO_MODE = DWORD

REFERENCE_TIME = c_longlong

class IMediaFilter(IPersist):
    _case_insensitive_ = True
    _iid_ = GUID('{56A86899-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []

class IBaseFilter(IMediaFilter):
    _case_insensitive_ = True
    _iid_ = GUID('{56A86895-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []

class IFilterGraph(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{56A8689F-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []

class IGraphBuilder(IFilterGraph):
    _case_insensitive_ = True
    _iid_ = GUID('{56A868A9-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []

class IMediaControl(IDispatch):
    _case_insensitive_ = True
    _iid_ = GUID('{56A868B1-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = ['dual', 'oleautomation']

class IPin(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{56A86891-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []

class IReferenceClock(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{56A86897-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []

class IVideoWindow(IDispatch):
    _case_insensitive_ = True
    _iid_ = GUID('{56A868B4-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = ['dual', 'oleautomation']

class IEnumFilters(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{56A86893-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []

class IEnumMediaTypes(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{89C31040-846B-11CE-97D3-00AA0055595A}')
    _idlflags_ = []
    def __iter__(self):
        return self

    def next(self):
        item, fetched = self.Next(1)
        if fetched:
            return item
        raise StopIteration

    def __getitem__(self, index):
        self.Reset()
        self.Skip(index)
        item, fetched = self.Next(1)
        if fetched:
            return item
        raise IndexError(index)

class IEnumPins(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{56A86892-0AD4-11CE-B03A-0020AF0BA770}')
    _idlflags_ = []
    def __iter__(self):
        return self

    def next(self):
        item, fetched = self.Next(1)
        if fetched:
            return item
        raise StopIteration

    def __getitem__(self, index):
        self.Reset()
        self.Skip(index)
        item, fetched = self.Next(1)
        if fetched:
            return item
        raise IndexError(index)

class IVMRAspectRatioControl(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{EDE80B5C-BAD6-4623-B537-65586C9F8DFD}')
    _idlflags_ = []

########################################
# STRUCTS
########################################
class AMMediaType(Structure):
    _fields_ = [
        ('majortype', GUID),
        ('subtype', GUID),
        ('bFixedSizeSamples', c_int),
        ('bTemporalCompression', c_int),
        ('lSampleSize', c_ulong),
        ('formattype', GUID),
        ('punk', POINTER(IUnknown)),
        ('cbFormat', c_ulong),
        ('pbFormat', POINTER(c_ubyte)),
    ]

class FilterInfo(Structure):
    _fields_ = [
        ('achName', c_ushort * 128),
        ('pGraph', POINTER(IFilterGraph)),
    ]

class PinInfo(Structure):
    _fields_ = [
        ('pFilter', POINTER(IBaseFilter)),
        ('dir', PinDirection),
        ('achName', c_ushort * 128),
    ]

########################################
# INTERFACE IMPLEMENTATIONS
########################################

IMediaFilter._methods_ = [
    COMMETHOD([], HRESULT, 'Stop'),
    COMMETHOD([], HRESULT, 'Pause'),
    COMMETHOD([], HRESULT, 'Run',
              ( [], c_longlong, 'tStart' )),
    COMMETHOD([], HRESULT, 'GetState',
              ( ['in'], c_ulong, 'dwMilliSecsTimeout' ),
              ( ['out'], POINTER(FilterState), 'State' )),
    COMMETHOD([], HRESULT, 'SetSyncSource',
              ( ['in'], POINTER(IReferenceClock), 'pClock' )),
    COMMETHOD([], HRESULT, 'GetSyncSource',
              ( ['out'], POINTER(POINTER(IReferenceClock)), 'pClock' )),
]

IBaseFilter._methods_ = [
    COMMETHOD([], HRESULT, 'EnumPins',
              ( ['out', 'retval'], POINTER(POINTER(IEnumPins)), 'ppenum' )),
    COMMETHOD([], HRESULT, 'FindPin',
              ( ['in'], c_wchar_p, 'Id' ),
              ( ['out', 'retval'], POINTER(POINTER(IPin)), 'ppPin' )),
    COMMETHOD([], HRESULT, 'QueryFilterInfo',
              ( ['out', 'retval'], POINTER(FilterInfo), 'pInfo' )),
    COMMETHOD([], HRESULT, 'JoinFilterGraph',
              ( ['in'], POINTER(IFilterGraph), 'pGraph' ),
              ( ['in'], c_wchar_p, 'pName' )),
    COMMETHOD([], HRESULT, 'QueryVendorInfo',
              ( ['out', 'retval'], POINTER(c_wchar_p), 'pVendorInfo' )),
]

IEnumFilters._methods_ = [
    COMMETHOD([], HRESULT, 'Next',
              ( ['in'], c_ulong, 'cFilters' ),
              ( ['out'], POINTER(POINTER(IBaseFilter)), 'ppFilter' ),
              ( ['out'], POINTER(c_ulong), 'pcFetched' )),
    COMMETHOD([], HRESULT, 'Skip',
              ( ['in'], c_ulong, 'cFilters' )),
    COMMETHOD([], HRESULT, 'Reset'),
    COMMETHOD([], HRESULT, 'Clone',
              ( ['out'], POINTER(POINTER(IEnumFilters)), 'ppenum' )),
]

IFilterGraph._methods_ = [
    COMMETHOD([], HRESULT, 'AddFilter',
              ( ['in'], POINTER(IBaseFilter), 'pFilter' ),
              ( ['in'], c_wchar_p, 'pName' )),
    COMMETHOD([], HRESULT, 'RemoveFilter',
              ( ['in'], POINTER(IBaseFilter), 'pFilter' )),
    COMMETHOD([], HRESULT, 'EnumFilters',
              ( ['out'], POINTER(POINTER(IEnumFilters)), 'ppenum' )),
    COMMETHOD([], HRESULT, 'FindFilterByName',
              ( ['in'], c_wchar_p, 'pName' ),
              ( ['out'], POINTER(POINTER(IBaseFilter)), 'ppFilter' )),
    COMMETHOD([], HRESULT, 'ConnectDirect',
              ( ['in'], POINTER(IPin), 'ppinOut' ),
              ( ['in'], POINTER(IPin), 'ppinIn' ),
              ( ['in'], POINTER(AMMediaType), 'pmt' )),
    COMMETHOD([], HRESULT, 'Reconnect',
              ( ['in'], POINTER(IPin), 'pPin' )),
    COMMETHOD([], HRESULT, 'Disconnect',
              ( ['in'], POINTER(IPin), 'pPin' )),
    COMMETHOD([], HRESULT, 'SetDefaultSyncSource'),
]

IGraphBuilder._methods_ = [
    COMMETHOD([], HRESULT, 'Connect',
              ( ['in'], POINTER(IPin), 'ppinOut' ),
              ( ['in'], POINTER(IPin), 'ppinIn' )),
    COMMETHOD([], HRESULT, 'Render',
              ( ['in'], POINTER(IPin), 'ppinOut' )),
    COMMETHOD([], HRESULT, 'RenderFile',
              ( ['in'], c_wchar_p, 'lpcwstrFile' ),
              ( ['in'], c_wchar_p, 'lpcwstrPlayList' )),
    COMMETHOD([], HRESULT, 'AddSourceFilter',
              ( ['in'], c_wchar_p, 'lpcwstrFileName' ),
              ( ['in'], c_wchar_p, 'lpcwstrFilterName' ),
              ( ['out'], POINTER(POINTER(IBaseFilter)), 'ppFilter' )),
    COMMETHOD([], HRESULT, 'SetLogFile',
              ( ['in'], ULONG_PTR, 'hFile' )),
    COMMETHOD([], HRESULT, 'Abort'),
    COMMETHOD([], HRESULT, 'ShouldOperationContinue'),
]

IMediaControl._methods_ = [
    COMMETHOD([dispid(1610743808)], HRESULT, 'Run'),
    COMMETHOD([dispid(1610743809)], HRESULT, 'Pause'),
    COMMETHOD([dispid(1610743810)], HRESULT, 'Stop'),
    COMMETHOD([dispid(1610743811)], HRESULT, 'GetState',
              ( ['in'], c_int, 'msTimeout' ),
              ( ['out'], POINTER(c_int), 'pfs' )),
    COMMETHOD([dispid(1610743812)], HRESULT, 'RenderFile',
              ( ['in'], BSTR, 'strFilename' )),
    COMMETHOD([dispid(1610743813)], HRESULT, 'AddSourceFilter',
              ( ['in'], BSTR, 'strFilename' ),
              ( ['out'], POINTER(POINTER(IDispatch)), 'ppUnk' )),
    COMMETHOD([dispid(1610743814), 'propget'], HRESULT, 'FilterCollection',
              ( ['out', 'retval'], POINTER(POINTER(IDispatch)), 'ppUnk' )),
    COMMETHOD([dispid(1610743815), 'propget'], HRESULT, 'RegFilterCollection',
              ( ['out', 'retval'], POINTER(POINTER(IDispatch)), 'ppUnk' )),
    COMMETHOD([dispid(1610743816)], HRESULT, 'StopWhenReady'),
]

IMediaFilter._methods_ = [
    COMMETHOD([], HRESULT, 'Stop'),
    COMMETHOD([], HRESULT, 'Pause'),
    COMMETHOD([], HRESULT, 'Run',
              ( [], c_longlong, 'tStart' )),
    COMMETHOD([], HRESULT, 'GetState',
              ( ['in'], c_ulong, 'dwMilliSecsTimeout' ),
              ( ['out'], POINTER(FilterState), 'State' )),
    COMMETHOD([], HRESULT, 'SetSyncSource',
              ( ['in'], POINTER(IReferenceClock), 'pClock' )),
    COMMETHOD([], HRESULT, 'GetSyncSource',
              ( ['out'], POINTER(POINTER(IReferenceClock)), 'pClock' )),
]

IPin._methods_ = [
    COMMETHOD([], HRESULT, 'Connect',
              ( ['in'], POINTER(IPin), 'pReceivePin' ),
              ( ['in'], c_ulong, 'pmt' )),
    COMMETHOD([], HRESULT, 'ReceiveConnection',
              ( ['in'], POINTER(IPin), 'pConnector' ),
              ( ['in'], POINTER(AMMediaType), 'pmt' )),
    COMMETHOD([], HRESULT, 'Disconnect'),
    COMMETHOD([], HRESULT, 'ConnectedTo',
              ( ['out', 'retval'], POINTER(POINTER(IPin)), 'pPin' )),
    COMMETHOD([], HRESULT, 'ConnectionMediaType',
              ( ['out'], POINTER(AMMediaType), 'pmt' )),
    COMMETHOD([], HRESULT, 'QueryPinInfo',
              ( ['out', 'retval'], POINTER(PinInfo), 'pInfo' )),
    COMMETHOD([], HRESULT, 'QueryDirection',
              ( ['out', 'retval'], POINTER(PinDirection), 'pPinDir' )),
    COMMETHOD([], HRESULT, 'QueryId',
              ( ['out', 'retval'], POINTER(c_wchar_p), 'Id' )),
    COMMETHOD([], HRESULT, 'QueryAccept',
              ( ['in'], POINTER(AMMediaType), 'pmt' )),
    COMMETHOD([], HRESULT, 'EnumMediaTypes',
              ( ['out', 'retval'], POINTER(POINTER(IEnumMediaTypes)), 'ppenum' )),
    COMMETHOD([], HRESULT, 'QueryInternalConnections',
              ( ['out'], POINTER(POINTER(IPin)), 'apPin' ),
              ( ['in', 'out'], POINTER(c_ulong), 'nPin' )),
    COMMETHOD([], HRESULT, 'EndOfStream'),
    COMMETHOD([], HRESULT, 'BeginFlush'),
    COMMETHOD([], HRESULT, 'EndFlush'),
    COMMETHOD([], HRESULT, 'NewSegment',
              ( ['in'], c_longlong, 'tStart' ),
              ( ['in'], c_longlong, 'tStop' ),
              ( ['in'], c_double, 'dRate' )),
]

IReferenceClock._methods_ = [
    COMMETHOD([], HRESULT, 'GetTime',
              ( ['out'], POINTER(c_longlong), 'pTime' )),
    COMMETHOD([], HRESULT, 'AdviseTime',
              ( ['in'], c_longlong, 'baseTime' ),
              ( ['in'], c_longlong, 'streamTime' ),
              ( ['in'], ULONG_PTR, 'hEvent' ),
              ( ['out'], POINTER(ULONG_PTR), 'pdwAdviseCookie' )),
    COMMETHOD([], HRESULT, 'AdvisePeriodic',
              ( ['in'], c_longlong, 'startTime' ),
              ( ['in'], c_longlong, 'periodTime' ),
              ( ['in'], ULONG_PTR, 'hSemaphore' ),
              ( ['out'], POINTER(ULONG_PTR), 'pdwAdviseCookie' )),
    COMMETHOD([], HRESULT, 'Unadvise',
              ( ['in'], ULONG_PTR, 'dwAdviseCookie' )),
]

IVideoWindow._methods_ = [
    COMMETHOD([dispid(1610743808), 'propput'], HRESULT, 'Caption',
              ( ['in'], BSTR, 'strCaption' )),
    COMMETHOD([dispid(1610743808), 'propget'], HRESULT, 'Caption',
              ( ['out', 'retval'], POINTER(BSTR), 'strCaption' )),
    COMMETHOD([dispid(1610743810), 'propput'], HRESULT, 'WindowStyle',
              ( ['in'], c_int, 'WindowStyle' )),
    COMMETHOD([dispid(1610743810), 'propget'], HRESULT, 'WindowStyle',
              ( ['out', 'retval'], POINTER(c_int), 'WindowStyle' )),
    COMMETHOD([dispid(1610743812), 'propput'], HRESULT, 'WindowStyleEx',
              ( ['in'], c_int, 'WindowStyleEx' )),
    COMMETHOD([dispid(1610743812), 'propget'], HRESULT, 'WindowStyleEx',
              ( ['out', 'retval'], POINTER(c_int), 'WindowStyleEx' )),
    COMMETHOD([dispid(1610743814), 'propput'], HRESULT, 'AutoShow',
              ( ['in'], c_int, 'AutoShow' )),
    COMMETHOD([dispid(1610743814), 'propget'], HRESULT, 'AutoShow',
              ( ['out', 'retval'], POINTER(c_int), 'AutoShow' )),
    COMMETHOD([dispid(1610743816), 'propput'], HRESULT, 'WindowState',
              ( ['in'], c_int, 'WindowState' )),
    COMMETHOD([dispid(1610743816), 'propget'], HRESULT, 'WindowState',
              ( ['out', 'retval'], POINTER(c_int), 'WindowState' )),
    COMMETHOD([dispid(1610743818), 'propput'], HRESULT, 'BackgroundPalette',
              ( ['in'], c_int, 'pBackgroundPalette' )),
    COMMETHOD([dispid(1610743818), 'propget'], HRESULT, 'BackgroundPalette',
              ( ['out', 'retval'], POINTER(c_int), 'pBackgroundPalette' )),
    COMMETHOD([dispid(1610743820), 'propput'], HRESULT, 'Visible',
              ( ['in'], c_int, 'pVisible' )),
    COMMETHOD([dispid(1610743820), 'propget'], HRESULT, 'Visible',
              ( ['out', 'retval'], POINTER(c_int), 'pVisible' )),
    COMMETHOD([dispid(1610743822), 'propput'], HRESULT, 'Left',
              ( ['in'], c_int, 'pLeft' )),
    COMMETHOD([dispid(1610743822), 'propget'], HRESULT, 'Left',
              ( ['out', 'retval'], POINTER(c_int), 'pLeft' )),
    COMMETHOD([dispid(1610743824), 'propput'], HRESULT, 'Width',
              ( ['in'], c_int, 'pWidth' )),
    COMMETHOD([dispid(1610743824), 'propget'], HRESULT, 'Width',
              ( ['out', 'retval'], POINTER(c_int), 'pWidth' )),
    COMMETHOD([dispid(1610743826), 'propput'], HRESULT, 'Top',
              ( ['in'], c_int, 'pTop' )),
    COMMETHOD([dispid(1610743826), 'propget'], HRESULT, 'Top',
              ( ['out', 'retval'], POINTER(c_int), 'pTop' )),
    COMMETHOD([dispid(1610743828), 'propput'], HRESULT, 'Height',
              ( ['in'], c_int, 'pHeight' )),
    COMMETHOD([dispid(1610743828), 'propget'], HRESULT, 'Height',
              ( ['out', 'retval'], POINTER(c_int), 'pHeight' )),
    COMMETHOD([dispid(1610743830), 'propput'], HRESULT, 'Owner',
              ( ['in'], LONG_PTR, 'Owner' )),
    COMMETHOD([dispid(1610743830), 'propget'], HRESULT, 'Owner',
              ( ['out', 'retval'], POINTER(LONG_PTR), 'Owner' )),
    COMMETHOD([dispid(1610743832), 'propput'], HRESULT, 'MessageDrain',
              ( ['in'], LONG_PTR, 'Drain' )),
    COMMETHOD([dispid(1610743832), 'propget'], HRESULT, 'MessageDrain',
              ( ['out', 'retval'], POINTER(LONG_PTR), 'Drain' )),
    COMMETHOD([dispid(1610743834), 'propget'], HRESULT, 'BorderColor',
              ( ['out', 'retval'], POINTER(c_int), 'Color' )),
    COMMETHOD([dispid(1610743834), 'propput'], HRESULT, 'BorderColor',
              ( ['in'], c_int, 'Color' )),
    COMMETHOD([dispid(1610743836), 'propget'], HRESULT, 'FullScreenMode',
              ( ['out', 'retval'], POINTER(c_int), 'FullScreenMode' )),
    COMMETHOD([dispid(1610743836), 'propput'], HRESULT, 'FullScreenMode',
              ( ['in'], c_int, 'FullScreenMode' )),
    COMMETHOD([dispid(1610743838)], HRESULT, 'SetWindowForeground',
              ( ['in'], c_int, 'Focus' )),
    COMMETHOD([dispid(1610743839)], HRESULT, 'NotifyOwnerMessage',
              ( ['in'], LONG_PTR, 'hwnd' ),
              ( ['in'], c_int, 'uMsg' ),
              ( ['in'], LONG_PTR, 'wParam' ),
              ( ['in'], LONG_PTR, 'lParam' )),
    COMMETHOD([dispid(1610743840)], HRESULT, 'SetWindowPosition',
              ( ['in'], c_int, 'Left' ),
              ( ['in'], c_int, 'Top' ),
              ( ['in'], c_int, 'Width' ),
              ( ['in'], c_int, 'Height' )),
    COMMETHOD([dispid(1610743841)], HRESULT, 'GetWindowPosition',
              ( ['out'], POINTER(c_int), 'pLeft' ),
              ( ['out'], POINTER(c_int), 'pTop' ),
              ( ['out'], POINTER(c_int), 'pWidth' ),
              ( ['out'], POINTER(c_int), 'pHeight' )),
    COMMETHOD([dispid(1610743842)], HRESULT, 'GetMinIdealImageSize',
              ( ['out'], POINTER(c_int), 'pWidth' ),
              ( ['out'], POINTER(c_int), 'pHeight' )),
    COMMETHOD([dispid(1610743843)], HRESULT, 'GetMaxIdealImageSize',
              ( ['out'], POINTER(c_int), 'pWidth' ),
              ( ['out'], POINTER(c_int), 'pHeight' )),
    COMMETHOD([dispid(1610743844)], HRESULT, 'GetRestorePosition',
              ( ['out'], POINTER(c_int), 'pLeft' ),
              ( ['out'], POINTER(c_int), 'pTop' ),
              ( ['out'], POINTER(c_int), 'pWidth' ),
              ( ['out'], POINTER(c_int), 'pHeight' )),
    COMMETHOD([dispid(1610743845)], HRESULT, 'HideCursor',
              ( ['in'], c_int, 'HideCursor' )),
    COMMETHOD([dispid(1610743846)], HRESULT, 'IsCursorHidden',
              ( ['out'], POINTER(c_int), 'CursorHidden' )),
]

IVMRAspectRatioControl._methods_ = [
    COMMETHOD([], HRESULT, 'GetAspectRatioMode',
              ( ['out'], POINTER(VMR_ASPECT_RATIO_MODE), 'lpdwARMode' )),
    COMMETHOD([], HRESULT, 'SetAspectRatioMode',
              ( ['in'], VMR_ASPECT_RATIO_MODE, 'dwARMode' )),
]
