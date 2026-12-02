import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

class SubscriptionsView(ctk.CTkFrame):
    def __init__(self, master, translator, db_manager):
        super().__init__(master, fg_color="transparent")
        self.translator = translator
        self.db = db_manager
        self.build_ui()

    def build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        justify_dir = "right" if self.translator.is_rtl else "left"
        anchor_dir = "e" if self.translator.is_rtl else "w"

        ctk.CTkLabel(self, text=self.translator.t("sub_title"), font=ctk.CTkFont(size=20, weight="bold"), anchor=anchor_dir).pack(fill="x", pady=(0, 15))

        form_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#1E1E2E")
        form_card.pack(fill="x", pady=(0, 15))

        row1 = ctk.CTkFrame(form_card, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=12)

        self.plate_entry = ctk.CTkEntry(row1, placeholder_text=self.translator.t("plate_number"), justify=justify_dir, width=150)
        self.plate_entry.pack(side="left", padx=5, expand=True, fill="x")

        self.name_entry = ctk.CTkEntry(row1, placeholder_text=self.translator.t("owner_name"), justify=justify_dir, width=180)
        self.name_entry.pack(side="left", padx=5, expand=True, fill="x")

        self.phone_entry = ctk.CTkEntry(row1, placeholder_text=self.translator.t("phone"), justify=justify_dir, width=140)
        self.phone_entry.pack(side="left", padx=5, expand=True, fill="x")

        self.months_var = ctk.StringVar(value="1")
        ctk.CTkOptionMenu(row1, values=["1", "3", "6", "12"], variable=self.months_var, width=80).pack(side="left", padx=5)

        ctk.CTkButton(row1, text=self.translator.t("add_sub_btn"), fg_color="#2EC4B6", hover_color="#20A498", command=self.save_sub).pack(side="left", padx=5)

        list_frame = ctk.CTkScrollableFrame(self, corner_radius=12, fg_color="#1A1B26")
        list_frame.pack(fill="both", expand=True)

        subs = self.db.get_all_subscriptions()
        today = datetime.now().strftime("%Y-%m-%d")

        for s in subs:
            row = ctk.CTkFrame(list_frame, fg_color="#252636", corner_radius=8)
            row.pack(fill="x", padx=8, pady=5)

            is_valid = (s["is_active"] == 1 and s["end_date"] >= today)
            status_txt = self.translator.t("sub_active") if is_valid else self.translator.t("sub_expired")
            status_col = "#2EC4B6" if is_valid else "#E63946"

            info = f"🚗 {s['plate_number']}  |  👤 {s['owner_name']}  |  📞 {s['phone'] or '-'}  |  📅 {s['start_date']} ➔ {s['end_date']}"
            ctk.CTkLabel(row, text=info, font=ctk.CTkFont(size=13)).pack(side="left", padx=15, pady=10)

            ctk.CTkButton(row, text=self.translator.t("toggle_sub_btn"), width=110, height=28, fg_color="#3D405B", command=lambda sub=s: self.toggle_sub(sub)).pack(side="right", padx=10)
            ctk.CTkLabel(row, text=status_txt, text_color=status_col, font=ctk.CTkFont(weight="bold")).pack(side="right", padx=10)

    def save_sub(self):
        plate = self.plate_entry.get().strip()
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        if not plate or not name:
            messagebox.showerror("Error", self.translator.t("error_empty_fields"))
            return
        self.db.upsert_subscription(plate, name, phone, self.months_var.get())
        messagebox.showinfo("Success", self.translator.t("sub_saved"))
        self.build_ui()

    def toggle_sub(self, sub):
        new_st = 0 if sub["is_active"] == 1 else 1
        self.db.toggle_subscription_status(sub["id"], new_st)
        self.build_ui()
