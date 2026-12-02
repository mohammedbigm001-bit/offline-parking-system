import shutil
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox

class SettingsView(ctk.CTkScrollableFrame):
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

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(header, text=self.translator.t("set_title"), font=ctk.CTkFont(size=20, weight="bold")).pack(side="right" if self.translator.is_rtl else "left")
        ctk.CTkButton(header, text=self.translator.t("backup_btn"), fg_color="#FF9F1C", text_color="black", command=self.backup_db).pack(side="left" if self.translator.is_rtl else "right")

        bank_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#1E1E2E")
        bank_card.pack(fill="x", pady=10, padx=5)
        ctk.CTkLabel(bank_card, text=self.translator.t("bank_sec_title"), font=ctk.CTkFont(size=16, weight="bold"), text_color="#4CC9F0", anchor=anchor_dir).pack(fill="x", padx=20, pady=(15, 10))

        bank = self.db.get_bank_settings() or {"bank_name": "", "beneficiary_name": "", "account_number": "", "is_active": 1}

        self.bank_name_e = ctk.CTkEntry(bank_card, placeholder_text=self.translator.t("bank_name_lbl"), justify=justify_dir)
        self.bank_name_e.insert(0, bank["bank_name"])
        self.bank_name_e.pack(fill="x", padx=20, pady=5)

        self.beneficiary_e = ctk.CTkEntry(bank_card, placeholder_text=self.translator.t("beneficiary_lbl"), justify=justify_dir)
        self.beneficiary_e.insert(0, bank["beneficiary_name"])
        self.beneficiary_e.pack(fill="x", padx=20, pady=5)

        self.acc_num_e = ctk.CTkEntry(bank_card, placeholder_text=self.translator.t("account_num_lbl"), justify=justify_dir)
        self.acc_num_e.insert(0, bank["account_number"])
        self.acc_num_e.pack(fill="x", padx=20, pady=5)

        self.bank_active_var = ctk.BooleanVar(value=bool(bank["is_active"]))
        ctk.CTkCheckBox(bank_card, text=self.translator.t("enable_bank"), variable=self.bank_active_var).pack(anchor=anchor_dir, padx=20, pady=8)

        ctk.CTkButton(bank_card, text=self.translator.t("save_bank_btn"), fg_color="#2EC4B6", hover_color="#20A498", command=self.save_bank).pack(padx=20, pady=(5, 15), anchor=anchor_dir)

        price_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#1E1E2E")
        price_card.pack(fill="x", pady=10, padx=5)
        ctk.CTkLabel(price_card, text=self.translator.t("pricing_sec_title"), font=ctk.CTkFont(size=16, weight="bold"), text_color="#4CC9F0", anchor=anchor_dir).pack(fill="x", padx=20, pady=(15, 10))

        self.price_entries = {}
        for rule in self.db.get_all_pricing():
            r_frame = ctk.CTkFrame(price_card, fg_color="transparent")
            r_frame.pack(fill="x", padx=20, pady=5)
            ctk.CTkLabel(r_frame, text=rule["vehicle_type"], width=80, font=ctk.CTkFont(weight="bold")).pack(side="left")

            e1 = ctk.CTkEntry(r_frame, width=100)
            e1.insert(0, str(rule["first_hour_rate"]))
            e1.pack(side="left", padx=5)

            e2 = ctk.CTkEntry(r_frame, width=100)
            e2.insert(0, str(rule["extra_hour_rate"]))
            e2.pack(side="left", padx=5)

            e3 = ctk.CTkEntry(r_frame, width=100)
            e3.insert(0, str(rule["daily_max_rate"]))
            e3.pack(side="left", padx=5)

            self.price_entries[rule["vehicle_type"]] = (e1, e2, e3)

        ctk.CTkButton(price_card, text=self.translator.t("save_pricing_btn"), fg_color="#3A86FF", command=self.save_prices).pack(padx=20, pady=(8, 15), anchor=anchor_dir)

        user_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#1E1E2E")
        user_card.pack(fill="x", pady=10, padx=5)
        ctk.CTkLabel(user_card, text=self.translator.t("user_sec_title"), font=ctk.CTkFont(size=16, weight="bold"), text_color="#4CC9F0", anchor=anchor_dir).pack(fill="x", padx=20, pady=(15, 10))

        u_row = ctk.CTkFrame(user_card, fg_color="transparent")
        u_row.pack(fill="x", padx=20, pady=(0, 15))

        self.u_fullname = ctk.CTkEntry(u_row, placeholder_text=self.translator.t("full_name"), justify=justify_dir)
        self.u_fullname.pack(side="left", padx=4, expand=True, fill="x")

        self.u_username = ctk.CTkEntry(u_row, placeholder_text=self.translator.t("username"), justify=justify_dir)
        self.u_username.pack(side="left", padx=4, expand=True, fill="x")

        self.u_pass = ctk.CTkEntry(u_row, placeholder_text=self.translator.t("password"), show="*", justify=justify_dir)
        self.u_pass.pack(side="left", padx=4, expand=True, fill="x")

        self.u_role = ctk.StringVar(value="Cashier")
        ctk.CTkOptionMenu(u_row, values=["Cashier", "Admin"], variable=self.u_role, width=100).pack(side="left", padx=4)

        ctk.CTkButton(u_row, text=self.translator.t("add_user_btn"), fg_color="#2EC4B6", command=self.create_user).pack(side="left", padx=4)

    def save_bank(self):
        self.db.update_bank_settings(self.bank_name_e.get().strip(), self.beneficiary_e.get().strip(), self.acc_num_e.get().strip(), self.bank_active_var.get())
        messagebox.showinfo("Success", self.translator.t("bank_updated"))

    def save_prices(self):
        try:
            for v_type, (e1, e2, e3) in self.price_entries.items():
                self.db.update_pricing_rule(v_type, e1.get(), e2.get(), e3.get())
            messagebox.showinfo("Success", self.translator.t("pricing_updated"))
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric rates.")

    def create_user(self):
        if not self.u_username.get() or not self.u_pass.get() or not self.u_fullname.get():
            messagebox.showerror("Error", self.translator.t("error_empty_fields"))
            return
        if self.db.add_user(self.u_username.get(), self.u_pass.get(), self.u_role.get(), self.u_fullname.get()):
            messagebox.showinfo("Success", self.translator.t("user_added"))
            self.build_ui()
        else:
            messagebox.showerror("Error", "Username already exists!")

    def backup_db(self):
        backup_name = f"backup_parking_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy2(self.db.db_name, backup_name)
        messagebox.showinfo("Backup", f"{self.translator.t('backup_done')} {backup_name}")
