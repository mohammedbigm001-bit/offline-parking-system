import customtkinter as ctk
from tkinter import messagebox

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, translator, db_manager, user, on_logout):
        super().__init__(master, fg_color="transparent")
        self.translator = translator
        self.db = db_manager
        self.user = user
        self.on_logout = on_logout
        self.active_view = "dashboard"
        self.build_ui()

    def build_ui(self):
        for widget in self.winfo_children():
            widget.destroy()

        sidebar_side = "right" if self.translator.is_rtl else "left"
        content_side = "left" if self.translator.is_rtl else "right"

        # --- الشريط الجانبي (Sidebar) ---
        self.sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color="#1E1E2E")
        self.sidebar.pack(side=sidebar_side, fill="y")
        self.sidebar.pack_propagate(False)

        # اسم النظام في أعلى الشريط الجانبي
        logo_lbl = ctk.CTkLabel(
            self.sidebar,
            text="🅿️ SMART PARK",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4CC9F0"
        )
        logo_lbl.pack(pady=(25, 5))

        user_lbl = ctk.CTkLabel(
            self.sidebar,
            text=f"{self.translator.t('welcome_msg')} {self.user['full_name']}",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        user_lbl.pack(pady=(0, 25))

        # أزرار التنقل
        nav_items = [
            ("dashboard", self.translator.t("nav_dashboard"), self.show_map_view),
            ("checkin", self.translator.t("nav_checkin"), lambda: self.open_placeholder("nav_checkin")),
            ("checkout", self.translator.t("nav_checkout"), lambda: self.open_placeholder("nav_checkout")),
            ("subscriptions", self.translator.t("nav_subscriptions"), lambda: self.open_placeholder("nav_subscriptions")),
            ("reports", self.translator.t("nav_reports"), lambda: self.open_placeholder("nav_reports")),
        ]

        # زر الإعدادات يظهر للأدمن فقط
        if self.user["role"] == "Admin":
            nav_items.append(("settings", self.translator.t("nav_settings"), lambda: self.open_placeholder("nav_settings")))

        for key, text, cmd in nav_items:
            is_selected = (self.active_view == key)
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                height=40,
                corner_radius=8,
                fg_color="#3A86FF" if is_selected else "transparent",
                hover_color="#2B2D42",
                anchor="e" if self.translator.is_rtl else "w",
                font=ctk.CTkFont(size=14, weight="bold" if is_selected else "normal"),
                command=cmd
            )
            btn.pack(fill="x", padx=15, pady=4)

        # أزرار أسفل الشريط الجانبي (تغيير اللغة + تسجيل الخروج)
        bottom_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        bottom_frame.pack(side="bottom", fill="x", padx=15, pady=20)

        lang_btn = ctk.CTkButton(
            bottom_frame,
            text=self.translator.t("switch_lang"),
            height=36,
            fg_color="#2B2D42",
            hover_color="#3D405B",
            command=self.handle_language_switch
        )
        lang_btn.pack(fill="x", pady=5)

        logout_btn = ctk.CTkButton(
            bottom_frame,
            text=self.translator.t("logout"),
            height=36,
            fg_color="#D90429",
            hover_color="#EF233C",
            command=self.on_logout
        )
        logout_btn.pack(fill="x", pady=5)

        # --- منطقة المحتوى الرئيسية ---
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.pack(side=content_side, fill="both", expand=True, padx=20, pady=20)

        self.show_map_view()

    def show_map_view(self):
        self.active_view = "dashboard"
        for widget in self.main_area.winfo_children():
            widget.destroy()

        # 1. شريط الإحصائيات العلوي (KPI Cards)
        stats = self.db.get_dashboard_stats()
        stats_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))

        cards_data = [
            (self.translator.t("total_spots"), str(stats["total"]), "#3A86FF"),
            (self.translator.t("available_spots"), str(stats["available"]), "#2EC4B6"),
            (self.translator.t("occupied_spots"), str(stats["occupied"]), "#E63946"),
            (self.translator.t("today_revenue"), f"{stats['revenue']:,.0f}", "#FF9F1C"),
        ]

        if self.translator.is_rtl:
            cards_data.reverse()

        for title, value, color in cards_data:
            card = ctk.CTkFrame(stats_frame, height=95, corner_radius=12, fg_color="#252636")
            card.pack(side="left", fill="x", expand=True, padx=6)
            card.pack_propagate(False)

            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=13), text_color="gray").pack(pady=(15, 2))
            ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=24, weight="bold"), text_color=color).pack()

        # 2. عنوان خريطة المواقف وزر التحديث
        header_bar = ctk.CTkFrame(self.main_area, fg_color="transparent")
        header_bar.pack(fill="x", pady=(5, 10))

        title_side = "right" if self.translator.is_rtl else "left"
        btn_side = "left" if self.translator.is_rtl else "right"

        ctk.CTkLabel(
            header_bar,
            text=self.translator.t("nav_dashboard"),
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side=title_side)

        ctk.CTkButton(
            header_bar,
            text=self.translator.t("refresh"),
            width=110,
            height=32,
            command=self.show_map_view
        ).pack(side=btn_side)

        # 3. شبكة المواقف الحية (Scrollable Grid)
        grid_container = ctk.CTkScrollableFrame(self.main_area, corner_radius=12, fg_color="#1A1B26")
        grid_container.pack(fill="both", expand=True)

        spots = self.db.get_all_spots_with_active_tickets()
        columns = 5
        for idx, spot in enumerate(spots):
            row = idx // columns
            col = idx % columns
            if self.translator.is_rtl:
                col = (columns - 1) - col

            status = spot["status"]
            if status == "Available":
                bg_color = "#1B4332"
                border_color = "#2EC4B6"
                status_txt = self.translator.t("spot_available")
                sub_txt = spot["vehicle_type"]
            elif status == "Occupied":
                bg_color = "#590D22"
                border_color = "#E63946"
                status_txt = self.translator.t("spot_occupied")
                sub_txt = spot["plate_number"] or "---"
            else:
                bg_color = "#5C4D00"
                border_color = "#FFBE0B"
                status_txt = self.translator.t("spot_reserved")
                sub_txt = "---"

            spot_btn = ctk.CTkButton(
                grid_container,
                text=f"{spot['spot_code']}\n{status_txt}\n[{sub_txt}]",
                width=140,
                height=95,
                corner_radius=10,
                fg_color=bg_color,
                border_width=2,
                border_color=border_color,
                hover_color="#2B2D42",
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda s=spot: self.on_spot_click(s)
            )
            spot_btn.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        for c in range(columns):
            grid_container.grid_columnconfigure(c, weight=1)

    def on_spot_click(self, spot):
        messagebox.showinfo(
            spot["spot_code"],
            f"Spot: {spot['spot_code']} ({spot['zone']})\nStatus: {spot['status']}"
        )

    def open_placeholder(self, key):
        messagebox.showinfo(self.translator.t(key), self.translator.t("coming_soon"))

    def handle_language_switch(self):
        self.translator.toggle_language()
        self.master.title(self.translator.t("app_title"))
        self.build_ui()
