import customtkinter as ctk
from utils.translator import Translator
from database.db_manager import DatabaseManager
from ui.login_window import LoginFrame

class ParkingApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.translator = Translator(default_lang="ar")
        self.db = DatabaseManager()
        self.current_user = None

        self.title(self.translator.t("app_title"))
        self.geometry("1100x700")
        self.minsize(950, 600)

        self.show_login()

    def show_login(self):
        self._clear_window()
        login_frame = LoginFrame(
            master=self,
            translator=self.translator,
            db_manager=self.db,
            on_login_success=self.on_login_success
        )
        login_frame.pack(fill="both", expand=True)

    def on_login_success(self, user):
        self.current_user = user
        self._clear_window()
        welcome_text = f"{self.translator.t('welcome_msg')} {user['full_name']} ({user['role']})"
        lbl = ctk.CTkLabel(self, text=welcome_text, font=ctk.CTkFont(size=22, weight="bold"))
        lbl.pack(expand=True)

    def _clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    app = ParkingApp()
    app.mainloop()
