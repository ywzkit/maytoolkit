from datetime import datetime

import customtkinter as ctk


class LogPanel(ctk.CTkFrame):
    """Kotak log berisi baris ber-timestamp. Panggil `add()` hanya dari thread UI."""

    MAX_LINES = 1500

    def __init__(self, master):
        super().__init__(master, corner_radius=10, fg_color=("#e5e7eb", "#14161b"))
        self.box = ctk.CTkTextbox(self, font=("Consolas", 11), fg_color="transparent",
                                  text_color=("#047857", "#00ffcc"), wrap="word")
        self.box.pack(fill="both", expand=True, padx=6, pady=6)
        self.box.configure(state="disabled")

    def add(self, message: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self.box.configure(state="normal")
        self.box.insert("end", f"[{stamp}] {message}\n")
        if int(self.box.index("end-1c").split(".")[0]) > self.MAX_LINES:
            self.box.delete("1.0", "500.0")
        self.box.see("end")
        self.box.configure(state="disabled")
