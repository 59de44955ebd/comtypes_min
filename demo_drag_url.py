""" Demo allows to drag a virtual URL from its window to Explorer """

from winapp.mainwin import *
from comtypes_min.lib.url import *

ole32.OleInitialize(0)

main = MainWin(window_title = 'Drag URL to Explorer', width = 320, height = 320)

main.register_message_callback(WM_LBUTTONDOWN,
    lambda *args: drop_url('https://google.com/', 'Google.url'))

main.show()
main.run()
