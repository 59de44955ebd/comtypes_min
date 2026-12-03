""" Demo displays a JPEG file in a static control """

import os
from winapp.mainwin import *
from winapp.controls.static import *
from comtypes_min.lib.picture import *

main = MainWin(width=512, height=512, window_title='Demo JPEG')

static = Static(
    main,
    style = WS_CHILD | WS_VISIBLE | SS_BITMAP | SS_CENTERIMAGE,
)

h_bitmap = load_image_file(os.path.join(os.path.dirname(__file__), 'resources', 'test.jpg'))
static.send_message(STM_SETIMAGE, IMAGE_BITMAP, h_bitmap)

main.register_message_callback(WM_SIZE, lambda hwnd, wparam, lparam:
    static.set_window_pos(0, 0, lparam & 0xFFFF, (lparam >> 16) & 0xFFFF))

main.show()
main.run()
