import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from oop_models import PatientNotifier, DoctorNotifier, PharmacyNotifier, InventoryManager, RefillService

NOW = datetime.now()
USERS = {
    "doctor@pharmaflow.com": {"role": "doctor", "password": "doctor123", "name": "Dr. Sarah Johnson"},
    "pharmacy@pharmaflow.com": {"role": "pharmacy", "password": "pharmacy123", "name": "City Pharmacy"},
    "patient@pharmaflow.com": {"role": "patient", "password": "patient123", "name": "Patient", "profile_complete": True},
}

MEDICATIONS = {
    "patient@pharmaflow.com": [
        {"name": "Lisinopril", "dose": "10mg", "frequency": "Once daily", "refills_left": 2, "prescribed_by": "Dr. Sarah Johnson", "status": "Active", "next_dose": (NOW + timedelta(hours=12)).strftime("%Y-%m-%d %H:%M:%S"), "tags": []},
        {"name": "Metformin", "dose": "500mg", "frequency": "Twice daily", "refills_left": 0, "prescribed_by": "Dr. Michael Chen", "status": "Active", "next_dose": (NOW - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"), "tags": ["Low Stock"]},
        {"name": "Atorvastatin", "dose": "20mg", "frequency": "Once daily", "refills_left": 3, "prescribed_by": "Dr. Michael Chen", "status": "Active", "next_dose": (NOW + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"), "tags": []},
        {"name": "Omeprazole", "dose": "40mg", "frequency": "Once daily", "refills_left": 1, "prescribed_by": "Dr. Sarah Johnson", "status": "Pending", "next_dose": (NOW + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"), "tags": []},
    ]
}

REFILL_REQUESTS = []
STOCK = {
    "Lisinopril": {"qty": 20, "price": 50000, "exp": "2026-12-31"},
    "Metformin": {"qty": 4, "price": 45000, "exp": "2025-08-30"},
    "Atorvastatin": {"qty": 50, "price": 75000, "exp": "2027-01-15"},
    "Omeprazole": {"qty": 15, "price": 40000, "exp": "2026-04-01"},
}

INV = InventoryManager(STOCK)
REFILLS = RefillService(REFILL_REQUESTS)


def top_unread(email):
    role = USERS[email]["role"]
    if role == "patient":
        n = PatientNotifier(email, MEDICATIONS.get(email, []), REFILL_REQUESTS)
        n.build_messages()
        return len(n.get_notifications())
    if role == "doctor":
        n = DoctorNotifier(REFILL_REQUESTS)
        n.build_messages()
        return len(n.get_notifications())
    if role == "pharmacy":
        n = PharmacyNotifier(STOCK, REFILL_REQUESTS)
        n.build_messages()
        return len(n.get_notifications())
    return 0


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PharmaFlow (Tkinter)")
        self.geometry("960x640")
        self.resizable(False, False)
        self.email = None
        self.container = ttk.Frame(self)
        self.container.pack(fill=tk.BOTH, expand=True)
        self.show_login()

    def show_login(self):
        for w in self.container.winfo_children():
            w.destroy()
        LoginFrame(self.container, self).pack(fill=tk.BOTH, expand=True)

    def show_dashboard(self):
        for w in self.container.winfo_children():
            w.destroy()
        role = USERS[self.email]["role"]
        if role == "patient":
            PatientDashboard(self.container, self).pack(fill=tk.BOTH, expand=True)
        elif role == "doctor":
            DoctorDashboard(self.container, self).pack(fill=tk.BOTH, expand=True)
        elif role == "pharmacy":
            PharmacyDashboard(self.container, self).pack(fill=tk.BOTH, expand=True)


class TopBar(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(padding=10)
        left = ttk.Frame(self)
        left.pack(side=tk.LEFT)
        ttk.Label(left, text="PharmaFlow", font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT)
        right = ttk.Frame(self)
        right.pack(side=tk.RIGHT)
        ttk.Label(right, text=USERS[app.email]["name"]).pack(side=tk.LEFT, padx=8)
        self.badge = ttk.Button(right, text=f"🔔 {top_unread(app.email)}", command=self.open_notifications)
        self.badge.pack(side=tk.LEFT)
        ttk.Button(right, text="↩", command=self.logout).pack(side=tk.LEFT, padx=6)

    def refresh_badge(self):
        self.badge.config(text=f"🔔 {top_unread(self.app.email)}")

    def logout(self):
        self.app.email = None
        self.app.show_login()

    def open_notifications(self):
        role = USERS[self.app.email]["role"]
        if role == "patient":
            n = PatientNotifier(self.app.email, MEDICATIONS.get(self.app.email, []), REFILL_REQUESTS)
            n.build_messages()
            notes = n.get_notifications()
        elif role == "doctor":
            n = DoctorNotifier(REFILL_REQUESTS)
            n.build_messages()
            notes = n.get_notifications()
        else:
            n = PharmacyNotifier(STOCK, REFILL_REQUESTS)
            n.build_messages()
            notes = n.get_notifications()
        win = tk.Toplevel(self)
        win.title("Notifications")
        win.geometry("520x420")
        listf = ttk.Frame(win, padding=10)
        listf.pack(fill=tk.BOTH, expand=True)
        for note in notes:
            row = ttk.Frame(listf)
            row.pack(fill=tk.X, pady=4)
            ttk.Label(row, text=note["title"], font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
            ttk.Label(row, text=note["desc"]).pack(anchor=tk.W)
            ttk.Label(row, text=note["time"], foreground="#666").pack(anchor=tk.W)


class LoginFrame(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        wrap = ttk.Frame(self, padding=20)
        wrap.pack(expand=True)
        ttk.Label(wrap, text="Sign In", font=("Segoe UI", 16, "bold")).pack(pady=10)
        self.email = ttk.Entry(wrap, width=40)
        self.email.pack(pady=6)
        self.email.insert(0, "patient@pharmaflow.com")
        self.password = ttk.Entry(wrap, show="*", width=40)
        self.password.pack(pady=6)
        ttk.Button(wrap, text="Login", command=self.login).pack(pady=10)

    def login(self):
        email = self.email.get().strip()
        password = self.password.get().strip()
        u = USERS.get(email)
        if not u or u.get("password") != password:
            messagebox.showerror("Login Failed", "Email atau password salah")
            return
        self.app.email = email
        self.app.show_dashboard()


class PatientDashboard(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        TopBar(self, app).pack(fill=tk.X)
        body = ttk.Frame(self, padding=10)
        body.pack(fill=tk.BOTH, expand=True)
        meds = MEDICATIONS.get(app.email, [])
        meds_view = []
        for m in meds:
            refills = m.get("refills_left") or 0
            try:
                nd = datetime.strptime(m.get("next_dose", "2099-01-01 00:00:00"), "%Y-%m-%d %H:%M:%S")
            except Exception:
                nd = datetime.now()
            now = datetime.now()
            delta_hours = (nd - now).total_seconds() / 3600.0
            if m.get("status") == "Stopped":
                status = "Stopped"; header_class = "muted"
            elif now > nd:
                status = "Overdue"; header_class = "red"
            elif delta_hours <= 4:
                status = "Due Soon"; header_class = "yellow"
            elif refills <= 1:
                status = "Pending"; header_class = "yellow"
            else:
                status = "Active"; header_class = "green"
            supply_text = "out of stock" if refills == 0 else ("low stock" if refills <= 1 else "in stock")
            meds_view.append({**m, "header_status": status, "supply_text": supply_text})
        summary = ttk.Frame(body)
        summary.pack(fill=tk.X)
        active_count = sum(1 for m in meds_view if m["header_status"] == "Active")
        pending_refills = sum(1 for r in REFILL_REQUESTS if r.get("email") == app.email and r.get("status") == "Pending")
        unread = top_unread(app.email)
        ttk.Label(summary, text=f"Active Medications: {active_count}").pack(side=tk.LEFT, padx=10)
        ttk.Label(summary, text=f"Pending Refills: {pending_refills}").pack(side=tk.LEFT, padx=10)
        ttk.Label(summary, text=f"Unread Messages: {unread}").pack(side=tk.LEFT, padx=10)
        grid = ttk.Frame(body)
        grid.pack(fill=tk.BOTH, expand=True, pady=8)
        for i, m in enumerate(meds_view):
            card = ttk.Frame(grid, relief=tk.GROOVE, padding=8)
            card.grid(row=i//2, column=i%2, sticky="nsew", padx=6, pady=6)
            ttk.Label(card, text=f"{m['name']} {m['dose']}", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W)
            ttk.Label(card, text=f"Status: {m['header_status']}").pack(anchor=tk.W)
            ttk.Label(card, text=f"Supply: {m['supply_text']}").pack(anchor=tk.W)
            ttk.Label(card, text=f"Next dose: {m['next_dose']}").pack(anchor=tk.W)
            btn = ttk.Button(card, text="Request Refill", command=lambda name=m['name']: self.req_refill(name))
            btn.pack(anchor=tk.W, pady=6)

    def req_refill(self, med_name):
        REFILLS.submit(self.app.email, med_name)
        messagebox.showinfo("Refill", "Permintaan refill dikirim ke dokter")
        self.app.show_dashboard()


class DoctorDashboard(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.top = TopBar(self, app)
        self.top.pack(fill=tk.X)
        body = ttk.Frame(self, padding=10)
        body.pack(fill=tk.BOTH, expand=True)
        patients = [e for e, v in USERS.items() if v.get("role") == "patient"]
        metrics = {
            "total_patients": len(patients),
            "pending_refills": len(REFILLS.list_pending()),
            "approved_today": REFILLS.approved_today_count(),
            "prescriptions": sum(len(MEDICATIONS.get(p, [])) for p in patients),
        }
        ttk.Label(body, text=f"Total Patients: {metrics['total_patients']}").pack(anchor=tk.W)
        ttk.Label(body, text=f"Pending Refills: {metrics['pending_refills']}").pack(anchor=tk.W)
        ttk.Label(body, text=f"Approved Today: {metrics['approved_today']}").pack(anchor=tk.W)
        ttk.Label(body, text=f"Prescriptions: {metrics['prescriptions']}").pack(anchor=tk.W)
        actions = ttk.Frame(body)
        actions.pack(fill=tk.X, pady=6)
        ttk.Button(actions, text="Approve All", command=self.approve_all).pack(side=tk.LEFT)
        ttk.Button(actions, text="Reject All", command=self.reject_all).pack(side=tk.LEFT, padx=6)
        table = ttk.Frame(body)
        table.pack(fill=tk.BOTH, expand=True, pady=8)
        for i, r in enumerate(REFILLS.list_pending()):
            row = ttk.Frame(table, padding=4)
            row.pack(fill=tk.X)
            ttk.Label(row, text=f"{r['email']} - {r['med']}").pack(side=tk.LEFT)
            ttk.Label(row, text=f"{r.get('status')}").pack(side=tk.LEFT, padx=8)
            ttk.Button(row, text="Approve", command=lambda idx=i: self.approve(idx)).pack(side=tk.LEFT, padx=4)
            ttk.Button(row, text="Reject", command=lambda idx=i: self.reject(idx)).pack(side=tk.LEFT, padx=4)

    def approve(self, idx):
        REFILLS.approve(idx)
        messagebox.showinfo("Refill", "Refill disetujui")
        self.app.show_dashboard()

    def reject(self, idx):
        REFILLS.reject(idx)
        messagebox.showinfo("Refill", "Refill ditolak")
        self.app.show_dashboard()

    def approve_all(self):
        REFILLS.approve_all()
        messagebox.showinfo("Refill", "Semua refill pending disetujui")
        self.app.show_dashboard()

    def reject_all(self):
        REFILLS.reject_all()
        messagebox.showinfo("Refill", "Semua refill pending ditolak")
        self.app.show_dashboard()


class PharmacyDashboard(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.top = TopBar(self, app)
        self.top.pack(fill=tk.X)
        body = ttk.Frame(self, padding=10)
        body.pack(fill=tk.BOTH, expand=True)
        to_process = [{"email": r["email"], "med": r["med"]} for r in REFILLS.list_approved()]
        metrics = {"orders": len(to_process), "low": INV.low_stock_count(), "expiring": INV.expiring_soon_count(), "total": INV.total_items()}
        ttk.Label(body, text=f"Orders in Queue: {metrics['orders']}").pack(anchor=tk.W)
        ttk.Label(body, text=f"Low Stock Items: {metrics['low']}").pack(anchor=tk.W)
        ttk.Label(body, text=f"Expiring Soon: {metrics['expiring']}").pack(anchor=tk.W)
        ttk.Label(body, text=f"Total Items: {metrics['total']}").pack(anchor=tk.W)
        ttk.Label(body, text="Order Preparation Queue", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, pady=6)
        for item in to_process:
            row = ttk.Frame(body, padding=4)
            row.pack(fill=tk.X)
            ttk.Label(row, text=f"{item['email']} - {item['med']}").pack(side=tk.LEFT)
            ttk.Button(row, text="Mark as Ready", command=lambda e=item['email'], m=item['med']: self.fulfill(e, m)).pack(side=tk.LEFT, padx=6)
        ttk.Button(body, text="Open Inventory", command=self.open_inventory).pack(pady=10)

    def fulfill(self, email, med):
        REFILLS.fulfill(email, med, INV)
        messagebox.showinfo("Order", "Order diproses")
        self.app.show_dashboard()

    def open_inventory(self):
        InventoryWindow(self, self.app)


class InventoryWindow(tk.Toplevel):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.title("Inventory Management")
        self.geometry("720x520")
        form = ttk.Frame(self, padding=8)
        form.pack(fill=tk.X)
        ttk.Label(form, text="Medication").grid(row=0, column=0, sticky="w")
        self.name = ttk.Entry(form); self.name.grid(row=0, column=1, sticky="ew")
        ttk.Label(form, text="Qty").grid(row=1, column=0, sticky="w")
        self.qty = ttk.Entry(form); self.qty.grid(row=1, column=1, sticky="ew")
        ttk.Label(form, text="Price").grid(row=2, column=0, sticky="w")
        self.price = ttk.Entry(form); self.price.grid(row=2, column=1, sticky="ew")
        ttk.Label(form, text="Expiry").grid(row=3, column=0, sticky="w")
        self.exp = ttk.Entry(form); self.exp.grid(row=3, column=1, sticky="ew")
        ttk.Button(form, text="Save", command=self.save).grid(row=4, column=1, sticky="e", pady=6)
        actions = ttk.Frame(self, padding=8)
        actions.pack(fill=tk.X)
        ttk.Button(actions, text="Auto Replenish Low Stock", command=self.auto_replenish).pack(side=tk.LEFT)
        ttk.Button(actions, text="Cleanup Expired Items", command=self.cleanup).pack(side=tk.LEFT, padx=6)
        self.table = ttk.Treeview(self, columns=("med","level","min","exp","status"), show="headings")
        self.table.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        for i, h in enumerate(["Medication","Stock Level","Min Stock","Expiry Date","Status"]):
            self.table.heading(i, text=h)
        self.refresh()

    def refresh(self):
        for i in self.table.get_children():
            self.table.delete(i)
        rows = InventoryManager(STOCK).rows_table()
        for r in rows:
            self.table.insert("", tk.END, values=(r["name"], r["level"], r["min"], r["exp"], r["status"]))

    def save(self):
        try:
            INV.update_item(self.name.get().strip(), int(self.qty.get() or 0), int(self.price.get() or 0), self.exp.get().strip())
            self.refresh()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def auto_replenish(self):
        INV.auto_replenish(100)
        self.refresh()

    def cleanup(self):
        INV.cleanup_expired()
        self.refresh()


if __name__ == "__main__":
    App().mainloop()
