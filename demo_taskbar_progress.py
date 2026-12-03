""" Demo for showing progress in the taskbar """

from winapp.mainwin import *
from comtypes_min.lib.taskbar import *

main = MainWin(window_title='TaskBar Progress', width = 320, height = 320)

main.prog = 0

def update_progress():
    main.prog += 1
    taskbar.SetProgressValue(main.hwnd, main.prog, 100)
    if main.prog >= 100:
        main.kill_timer(main.timer_id)
        # Wait 2 more sec., then remove the green progress color from taskbar button
        main.create_timer(lambda: taskbar.SetProgressState(main.hwnd, TBPF.NOPROGRESS), 2000, True)

taskbar.SetProgressState(main.hwnd, TBPF.NORMAL)
main.timer_id = main.create_timer(update_progress, 50)

main.show()
main.run()
