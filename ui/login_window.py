import customtkinter as ctk

class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, translator, db_manager, on_login_success):
        super().__init__(master, fg_color="transparent")
        self.translator = translator
        self.db = db_manager
        self.on_login_success = on_login_success
        self.build_ui()

    def build_ui(self):
        for widget in self.winfo_children():
            widget.destroy()

        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=15)

        lang_side = "left" if self.translator.is_rtl else "right"
        self.lang_btn = ctk.CTkButton(
            top_bar,
            text=self.translator.t("switch_lang"),
            width=90,
            height=32,
            fg_color="#2B2D42",
            hover_color="#3D405B",
            command=self.handle_language_switch
        )
        self.lang_btn.pack(side=lang_side)

        card = ctk.CTkFrame(self, width=400, height=420, corner_radius=15)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        title_lbl = ctk.CTkLabel(
            card,
            text=self.translator.t("login_title"),
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_lbl.pack(pady=(40, 5))

        subtitle_lbl = ctk.CTkLabel(
            card,
            text=self.translator.t("login_subtitle"),
            font=ctk.CTkFont(size=13),
            text_color="gray"
        )
        subtitle_lbl.pack(pady=(0, 30))

        justify_dir = "right" if self.translator.is_rtl else "left"

        self.username_entry = ctk.CTkEntry(
            card,
            width=300,
            height=42,
            placeholder_text=self.translator.t("username"),
            justify=justify_dir
        )
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(
            card,
            width=300,
            height=42,
            placeholder_text=self.translator.t("password"),
            show="*",
            justify=justify_dir
        )
        self.password_entry.pack(pady=10)
        self.password_entry.bind("<Return>", lambda e: self.handle_login())

        self.error_lbl = ctk.CTkLabel(
            card,
            text="",
            text_color="#E63946",
            font=ctk.CTkFont(size=12)
        )
        self.error_lbl.pack(pady=(5, 10))

        login_btn = ctk.CTkButton(
            card,
            text=self.translator.t("login_btn"),
            width=300,
            height=44,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self.handle_login
        )
        login_btn.pack(pady=10)

    def handle_language_switch(self):
        self.translator.toggle_language()
        self.master.title(self.translator.t("app_title"))
        self.build_ui()

    def handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            self.error_lbl.configure(text=self.translator.t("error_empty_fields"))
            return

        user = self.db.verify_user(username, password)
        if user:
            self.error_lbl.configure(text="")
            self.on_login_success(user)
        else:
            self.error_lbl.configure(text=self.translator.t("error_invalid_login"))
