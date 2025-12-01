from customtkinter import *

from entry import Entry

# --- Theme Path Logic ---
if getattr(sys, 'frozen', False):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = sys.path[0]
    theme_path = os.path.join(base_path, "theme.json")
else:
    theme_path = "theme.json"


def center_window(window, width=None, height=None):
    window.update_idletasks()
    if width is None: width = window.winfo_width()
    if height is None: height = window.winfo_height()
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


class App(CTk):
    characters: list[Entry]

    def __init__(self):
        super().__init__()

        # app config
        self.title("OrganizadorV2")
        self.geometry("400x600")
        self.characters = []

        # Initialize the timer variable for debouncing
        self.search_timer = None

        # top frame
        self.top_frame = CTkFrame(self)
        self.top_frame.pack(fill="x")
        self.top_frame.configure(fg_color="transparent")

        # --- SEARCH BAR SETUP ---
        self.search_var = StringVar()
        self.search_var.trace_add("write", self._on_search_change)

        self.search_bar = CTkEntry(self.top_frame,
                                   placeholder_text="Search...",
                                   textvariable=self.search_var)
        self.search_bar.pack(pady=10, padx=10, fill="x")
        # ------------------------

        # characters list button
        self.characters_list_button = CTkButton(self.top_frame, text="Characters", width=90,
                                                command=self.character_list_dialog)
        self.characters_list_button.pack(pady=10, padx=10, side="left", expand=True, fill="x")

        # get command button
        self.get_command_button = CTkButton(self.top_frame, text="Get command", width=95, command=self.get_command)
        self.get_command_button.pack(pady=10, padx=10, side="left", expand=True, fill="x")

        # update list button
        self.update_list_button = CTkButton(self.top_frame, text="Update List", width=90, command=self.update_list)
        self.update_list_button.pack(pady=10, padx=10, side="left", expand=True, fill="x")

        # list
        self.list_frame = CTkScrollableFrame(self)
        self.list_frame.pack(fill=BOTH, expand=True, padx=10, pady=10, ipadx=10, ipady=10)

        self.after(100, lambda: center_window(self))

    def _on_search_change(self, *args):
        """
        Called every time a character is typed.
        Implements Debouncing: waits 300ms before updating.
        """
        # 1. If a timer is already counting down, cancel it
        if self.search_timer is not None:
            self.after_cancel(self.search_timer)

        # 2. Start a new timer. If no new input comes in 300ms, run update_list
        self.search_timer = self.after(300, self.update_list)

    def character_list_dialog(self):
        top_level = CTkToplevel(self)
        top_level.geometry("500x500")
        top_level.title("Characters")

        text_box: CTkTextbox = CTkTextbox(top_level)
        text_box.pack(pady=10, padx=10, fill="both", expand=True)

        def save_and_close():
            raw_text = text_box.get("1.0", END)
            lines = [line for line in raw_text.split("\n") if line.strip() != ""]

            start_index = len(self.characters) + 1

            for i, line in enumerate(lines):
                new_entry = Entry(
                    self.list_frame,
                    position=str(start_index + i),
                    name=line,
                    button_callbacks=(self.on_up_button, self.on_down_button),
                    on_manual_change=self.on_manual_reorder
                )
                self.characters.append(new_entry)

            self.update_list()
            top_level.destroy()

        save_button = CTkButton(top_level, text="Save", command=save_and_close)
        save_button.pack(pady=10, padx=10)

        top_level.focus()
        top_level.grab_set()
        top_level.protocol("WM_DELETE_WINDOW", save_and_close)

    def on_manual_reorder(self, entry: Entry):
        try:
            target_index = int(entry.position.get()) - 1
        except ValueError:
            self.update_list()
            return

        if target_index < 0: target_index = 0
        if target_index >= len(self.characters): target_index = len(self.characters) - 1

        if entry in self.characters:
            self.characters.remove(entry)
            self.characters.insert(target_index, entry)

        # Clear search so user sees the result of the move
        self.search_var.set("")
        # Note: Setting search_var triggers _on_search_change, which triggers update_list.
        # So we technically don't even need to call self.update_list() explicitly here,
        # but calling it ensures instant feedback without the debounce delay.
        self.update_list()

    def swap_positions(self, entry: Entry, direction: int):
        if entry not in self.characters: return

        current_index = self.characters.index(entry)
        target_index = current_index + direction

        if 0 <= target_index < len(self.characters):
            self.characters[current_index], self.characters[target_index] = \
                self.characters[target_index], self.characters[current_index]

            self.update_list()

    def on_up_button(self, entry: Entry):
        self.swap_positions(entry, -1)

    def on_down_button(self, entry: Entry):
        self.swap_positions(entry, 1)

    def get_command(self):
        dialog = CTkToplevel(self)
        dialog.geometry("300x100")
        dialog.title("Command Status")

        if not self.characters:
            label = CTkLabel(dialog, text="No characters")
            label.pack(expand=True)
        else:
            names = [entry.label.cget("text") for entry in self.characters]
            command = "$sm " + "$".join(names)

            label = CTkLabel(dialog, text="Command has been copied to clipboard!")
            label.pack(expand=True)

            self.clipboard_clear()
            self.clipboard_append(command)

        dialog.focus()
        dialog.grab_set()
        self.after(2000, lambda: dialog.destroy())

    def update_list(self):
        """
        Refreshes the GUI based on search and list order.
        """
        # Clear the pending timer if this was called manually (e.g. by a button)
        if self.search_timer is not None:
            self.after_cancel(self.search_timer)
            self.search_timer = None

        for entry in self.list_frame.winfo_children():
            entry.pack_forget()

        search_query = self.search_var.get().lower().strip()

        for i, character in enumerate(self.characters, 1):
            character.position.set(str(i))

            name = character.label.cget("text").lower()

            if search_query == "" or search_query in name:
                character.pack(side="top", fill="x", pady=(0, 10))
                character.lift()


def main():
    set_default_color_theme(theme_path)
    set_appearance_mode("dark")
    app = App()
    app.mainloop()


if __name__ == '__main__':
    main()