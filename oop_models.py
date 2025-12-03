from abc import ABC, abstractmethod
from collections import deque
from datetime import datetime

class Notification: 
    def __init__(self, title: str, desc: str, time: str, type: str):  # [constructor]
        self.title = title
        self.desc = desc
        self.time = time
        self.type = type

class NotificationStack: 
    def __init__(self):
        self._stack = []
    def push(self, note: Notification):  # [method +]
        self._stack.append(note)
    def pop(self):  # [method -]
        return self._stack.pop() if self._stack else None
    def to_list(self): 
        return list(self._stack)

class OrderQueue:  # [queue]
    def __init__(self):
        self._queue = deque()
    def enqueue(self, item):  # [method +]
        self._queue.append(item)
    def dequeue(self):  # [method -]
        return self._queue.popleft() if self._queue else None
    def to_list(self):  
        return list(self._queue)

class UserBase(ABC):  # [abstraction mc]
    def __init__(self, email: str, name: str):
        self._email = email  # [encapsulation]
        self._name = name    # [encapsulation]
    def get_email(self):  # [getter]
        return self._email
    def set_email(self, email: str):  # [setter]
        self._email = email
    def get_name(self):  # [getter]
        return self._name
    def set_name(self, name: str):  # [setter]
        self._name = name

class PatientUser(UserBase):  # [inheritance]
    pass

class DoctorUser(UserBase):  # [inheritance]
    pass

class PharmacyUser(UserBase):  # [inheritance]
    pass

def days_left(date_str: str):  # [function]
    try:
        return (datetime.strptime(date_str, "%Y-%m-%d") - datetime.now()).days
    except Exception:
        return 9999

class Notifier(ABC):  # [abstraction mc] 
    def __init__(self):
        self._stack = NotificationStack()  # [composition]
    def get_unread_count(self):  # [method]
        return len(self._stack.to_list())
    def get_notifications(self):  # [od]
        return [vars(n) for n in self._stack.to_list()]
    def clear(self):  # [method]
        while self._stack.pop():
            pass
    @abstractmethod
    def build_messages(self):  # [polymorphism]
        ...

class PatientNotifier(Notifier):  # [inheritance]
    def __init__(self, patient_email: str, meds: list, refill_requests: list):
        super().__init__()  # [constructor]
        self._email = patient_email
        self._meds = meds
        self._requests = refill_requests
    def build_messages(self):  # [method][polymorphism]
        for r in self._requests:
            if r.get("email") == self._email and r.get("status") == "Pending":
                self._stack.push(Notification("Refill Pending", f"Your refill request for {r['med']} is pending", (r.get("created_at") or datetime.now()).strftime("%d/%m/%Y, %H.%M.%S"), "tip"))
            if r.get("email") == self._email and r.get("status") == "Approved":
                self._stack.push(Notification("Refill Approved", f"Your refill request for {r['med']} has been approved", (r.get("approved_at") or datetime.now()).strftime("%d/%m/%Y, %H.%M.%S"), "ok"))
        for m in self._meds:
            if m.get("refills_left", 0) <= 1:
                self._stack.push(Notification("Refill Reminder", f"{m['name']} is running low", datetime.now().strftime("%d/%m/%Y, %H.%M.%S"), "warn"))
            self._stack.push(Notification("Medication Reminder", f"Time to take your {m['name']} ({m['dose']})", m.get("next_dose"), "tip"))

class DoctorNotifier(Notifier):  # [inheritance]
    def __init__(self, refill_requests: list):
        super().__init__()  # [constructor]
        self._requests = refill_requests
    def build_messages(self):  # [method][polymorphism]
        for r in self._requests:
            if r.get("status") == "Pending":
                self._stack.push(Notification("New Refill Request", f"{r['email']} requested refill for {r['med']}", (r.get("created_at") or datetime.now()).strftime("%d/%m/%Y, %H.%M.%S"), "warn"))

class PharmacyNotifier(Notifier):  # [inheritance]
    def __init__(self, stock: dict, refill_requests: list):
        super().__init__()  # [constructor]
        self._stock = stock
        self._requests = refill_requests
    def build_messages(self):  # [method][polymorphism]
        for name, s in self._stock.items():
            if s.get("qty", 0) < 10:
                self._stack.push(Notification("Low Stock", f"{name} stock is low ({s['qty']})", datetime.now().strftime("%d/%m/%Y, %H.%M.%S"), "warn"))
            if days_left(s.get("exp", "2099-01-01")) <= 180:
                self._stack.push(Notification("Expiring Soon", f"{name} expires in {days_left(s['exp'])} days", datetime.now().strftime("%d/%m/%Y, %H.%M.%S"), "tip"))
        q = OrderQueue()
        for r in self._requests:
            if r.get("status") == "Approved":
                q.enqueue(r)
                self._stack.push(Notification("New Order", f"Prepare {r['med']} for {r['email']}", (r.get("approved_at") or datetime.now()).strftime("%d/%m/%Y, %H.%M.%S"), "ok"))
        return q

class InventoryManager:  
    def __init__(self, stock: dict):
        self._stock = stock  # [encapsulation]
    def update_item(self, name: str, qty: int, price: int, exp: str): 
        self._stock[name] = {"qty": qty, "price": price, "exp": exp}
    def low_stock_count(self, threshold: int = 10) -> int: 
        return sum(1 for s in self._stock.values() if s.get("qty", 0) < threshold)
    def expiring_soon_count(self, days: int = 180) -> int: 
        return sum(1 for s in self._stock.values() if days_left(s.get("exp", "2099-01-01")) <= days)
    def total_items(self) -> int: 
        return len(self._stock)
    def rows_table(self): 
        rows = []
        for name, s in self._stock.items():
            status = "in stock"
            if s.get("qty", 0) < 10:
                status = "low stock"
            if days_left(s.get("exp", "2099-01-01")) <= 180:
                status = "expiring soon"
            rows.append({
                "name": name,
                "level": s.get("qty", 0),
                "min": 100,
                "exp": datetime.strptime(s.get("exp", "2099-01-01"), "%Y-%m-%d").strftime("%d/%m/%Y"),
                "status": status,
            })
        return rows
    def auto_replenish(self, min_stock: int = 100):  
        for name, s in self._stock.items():
            if s.get("qty", 0) < min_stock:
                s["qty"] = min_stock
    def cleanup_expired(self): 
        expired = []
        for name, s in self._stock.items():
            try:
                if datetime.strptime(s.get("exp", "2099-01-01"), "%Y-%m-%d") < datetime.now():
                    expired.append(name)
            except Exception:
                pass
        for name in expired:
            del self._stock[name]

class RefillService:  # [class]
    def __init__(self, requests: list):
        self._requests = requests  # [encapsulation]
    def submit(self, email: str, med: str):  # [method]
        self._requests.append({"email": email, "med": med, "status": "Pending", "created_at": datetime.now()})
    def approve(self, index: int):  # [method]
        if 0 <= index < len(self._requests):
            self._requests[index]["status"] = "Approved"
            self._requests[index]["approved_at"] = datetime.now()
    def reject(self, index: int):  # [method]
        if 0 <= index < len(self._requests):
            self._requests[index]["status"] = "Rejected"
    def approve_all(self):  # [method]
        now = datetime.now()
        for r in self._requests:
            if r.get("status") == "Pending":
                r["status"] = "Approved"
                r["approved_at"] = now
    def reject_all(self):  # [method]
        for r in self._requests:
            if r.get("status") == "Pending":
                r["status"] = "Rejected"
    def list_approved(self):  # [method]
        return [r for r in self._requests if r.get("status") == "Approved"]
    def list_pending(self):  # [method]
        return [r for r in self._requests if r.get("status") == "Pending"]
    def approved_today_count(self):  # [method]
        today = datetime.now().date()
        return sum(1 for r in self._requests if r.get("status") == "Approved" and (r.get("approved_at") or datetime.min).date() == today)
    def fulfill(self, email: str, med: str, inv: InventoryManager): 
        for r in self._requests:
            if r.get("email") == email and r.get("med") == med and r.get("status") == "Approved":
                s = inv._stock.get(med)
                if s and s.get("qty", 0) > 0:
                    s["qty"] -= 1
                    r["status"] = "Fulfilled"
                else:
                    r["status"] = "Out of Stock"
                break
