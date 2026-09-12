import threading
import tkinter as tk

from command_handler import CommandHandler

class ControlPanel:

    def __init__(self, command_handler: CommandHandler = CommandHandler(), background_thread: bool = True):

        self.command_handler = command_handler
        self.background_thread = background_thread
        self.is_running = False

        self.set_user_interface()

        if not background_thread:
            self.open()

    def set_user_interface(self):
        """ Setup user interface """

        """ ------------ Window Settings ------------ """
        self.root = tk.Tk()
        self.root.title("Motor Control Panel")
        self.root.configure(bg="white")
        
        window_width, window_height = 400, 400
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        center_x = int(screen_width / 2 - window_width / 2)
        center_y = int(screen_height / 2 - window_height / 2)

        self.root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')

        """ ------------ Buttons ------------ """
        arrow_button_font = ('TkDefaultFont', 24)
        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=1)
        self.root.columnconfigure(2, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        self.root.rowconfigure(2, weight=1)

        button_up = tk.Button(self.root, text="y-", font=arrow_button_font, command=lambda: self.command_handler.move(y=-100, relative=True))
        button_down = tk.Button(self.root, text="y+", font=arrow_button_font, command=lambda: self.command_handler.move(y=100, relative=True))
        button_left = tk.Button(self.root, text="x+", font=arrow_button_font, command=lambda: self.command_handler.move(x=100, relative=True))
        button_right = tk.Button(self.root, text="x-", font=arrow_button_font, command=lambda: self.command_handler.move(x=-100, relative=True))

        button_up.grid(row=0, column=1, sticky="nsew")
        button_down.grid(row=2, column=1, sticky="nsew")
        button_left.grid(row=1, column=0, sticky="nsew")
        button_right.grid(row=1, column=2, sticky="nsew")

    def open(self):

        if not self.is_running:

            if self.background_thread:
                tkinter_thread = threading.Thread(target=self.root.mainloop(), daemon=True)
                tkinter_thread.start()

            else:
                self.mainloop()

    def mainloop(self):
        self.is_running = True
        self.root.mainloop()
        self.is_running = False

if __name__ == "__main__":

    ControlPanel(background_thread=False)