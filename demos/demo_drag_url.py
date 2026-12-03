""" Demo allows to drag a virtual URL from its window to Explorer or webbrowsers """

from winapp.mainwin import *
from comtypes_min.lib.url import *

ole32.OleInitialize(0)

main = MainWin(window_title = 'Drag URL to Explorer or Browser', width = 400, height = 400)

main.register_message_callback(WM_LBUTTONDOWN,
    lambda *args: drop_url('https://google.com/', 'Google.url'))

main.show()
main.run()
