from collections.abc import Callable
from customtkinter import *


class Entry(CTkFrame):
    position_entry: CTkEntry
    position: StringVar
    label: CTkLabel
    u: CTkButton
    d: CTkButton
    button_callbacks: tuple[Callable[["Entry"], None], ...]
    on_manual_change: Callable[["Entry"], None]
    def __init__(self,
                 *args,
                 position: str = " ",
                 name: str = "_",
                 button_callbacks: tuple[Callable[["Entry"], None], ...],
                 on_manual_change: Callable[["Entry"], None],
                 **kwargs):
        super().__init__(*args, fg_color="#494d64", **kwargs)

        # Order entry
        self.button_callbacks = button_callbacks
        self.position = StringVar()
        self.position.set(str(position))
        self.position_entry = CTkEntry(self, textvariable=self.position, width=50, justify="center")
        self.position_entry.pack(side="left", padx=(10, 5), pady=10)

        # BIND THE RETURN KEY (Enter)
        self.on_manual_change = on_manual_change
        self.position_entry.bind("<Return>", self._handle_manual_input)

        # Label
        self.label = CTkLabel(self, text=name)
        self.label.pack(side="left", padx=(5, 10), pady=10, fill="x")

        # Up button
        self.u = CTkButton(self,
                           text="↑",
                           fg_color="#a6da95",
                           hover_color="#6e738d",
                           text_color="#1e2030",
                           width=20,
                           command=lambda: self.button_callbacks[0](self))
        self.u.pack(side="right", padx=10)

        # Down button
        self.d = CTkButton(self,
                           text="↓",
                           fg_color="#ed8796",
                           hover_color="#6e738d",
                           text_color="#1e2030",
                           width=20,
                           command=lambda: self.button_callbacks[1](self))
        self.d.pack(side="right", padx=(10, 0))

    def _handle_manual_input(self, _=None):
        """Triggered when user presses Enter inside the number box."""
        # Shift focus to main window so the cursor leaves the box
        self.focus_set()
        self.on_manual_change(self)
