import os
import csv
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

class ReportsView(ctk.CTkFrame):
    def __init__(self, master, translator, db_manager):
        super().__init__(master, fg_color="transparent")
        self.translator = translator
        self.db = db_manager
        self.tickets = []
        self.build_ui()

    def build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        self.tickets = self.db.get_completed_tickets()
        cash_sum = sum(t["total_amount"] for t in self.tickets if t["payment_method"] == "Cash")
        bank_sum = sum(t["total_amount"] for t in self.tickets if t["payment_method"] == "Bank Transfer")

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(top, text=self.translator.t("rep_title"), font=ctk.CTkFont(size=20, weight="bold")).pack(side="right" if self.translator.is_rtl else "left")
        ctk.CTkButton(top, text=self.translator.t("export_csv"), fg_color="#2EC4B6", hover_color="#20A498", command=self.export_to_csv).pack(side="left" if self.translator.is_rtl else "right")

        kpi = ctk.CTkFrame(self, fg_color="transparent")
        kpi.pack(fill="x", pady=(0, 15))

        for title, val, col in [
            (self.translator.t("cash_total"), f"{cash_sum:,.2f}", "#2EC4B6"),
            (self.translator.t("bank_total"), f"{bank_sum:,.2f}", "#4CC9F0"),
        ]:
            c = ctk.CTkFrame(kpi, height=80, corner_radius=12, fg_color="#252636")
            c.pack(side="left", fill="x", expand=True, padx=6)
            c.pack_propagate(False)
            ctk.CTkLabel(c, text=title, text_color="gray").pack(pady=(10, 2))
            ctk.CTkLabel(c, text=val, font=ctk.CTkFont(size=20, weight="bold"), text_color=col).pack()

        table = ctk.CTkScrollableFrame(self, corner_radius=12, fg_color="#1A1B26")
        table.pack(fill="both", expand=True)

        for t in self.tickets:
            row = ctk.CTkFrame(table, fg_color="#252636", corner_radius=8)
            row.pack(fill="x", padx=8, pady=4)

            tx_info = f" | TxID: {t['transaction_id']}" if t["transaction_id"] else ""
            summary = f"{t['ticket_code']} | {t['plate_number']} ({t['spot_code']}) | {t['payment_method']}{tx_info} | {t['total_amount']:,.2f} | {t['exit_time']}"
            ctk.CTkLabel(row, text=summary, font=ctk.CTkFont(size=12)).pack(side="left", padx=12, pady=8)

            if t["receipt_image_path"]:
                ctk.CTkButton(row, text=self.translator.t("view_receipt"), width=100, height=26, fg_color="#3A86FF", command=lambda p=t["receipt_image_path"]: self.open_receipt_preview(p)).pack(side="right", padx=10)

    def open_receipt_preview(self, rel_path):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        full_path = os.path.join(base_dir, rel_path)
        if not os.path.exists(full_path):
            messagebox.showerror("Error", "Image file not found on disk.")
            return

        win = ctk.CTkToplevel(self)
        win.title(self.translator.t("view_receipt"))
        win.geometry("450x600")
        pil_img = Image.open(full_path)
        pil_img.thumbnail((420, 560))
        ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
        ctk.CTkLabel(win, text="", image=ctk_img).pack(expand=True, pady=10)

    def export_to_csv(self):
        filename = f"parking_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(filename, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Ticket Code", "Plate", "Spot", "Entry", "Exit", "Amount", "Method", "Transaction ID", "Cashier"])
            for t in self.tickets:
                writer.writerow([t["ticket_code"], t["plate_number"], t["spot_code"], t["entry_time"], t["exit_time"], t["total_amount"], t["payment_method"], t["transaction_id"] or "", t["cashier_name"]])
        messagebox.showinfo("Export", f"{self.translator.t('export_success')} {filename}")
