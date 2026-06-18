from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, balance=0):
        if type(self) is BaseAccount:
            raise TypeError("Không thể khởi tạo trực tiếp đối tượng từ lớp trừu tượng BaseAccount.")
        self.__balance = balance

    @property
    def balance(self):
        return self.__balance

    @balance.setter
    def balance(self, value):
        self.__balance = value

    @staticmethod
    def validate_account_number(account_number):
        if account_number.isdigit() and len(account_number) == 10:
            return True
        return False

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance + other.balance
        return NotImplemented

    def __lt__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance < other.balance
        return NotImplemented


class SavingAccount(BaseAccount):
    def __init__(self, interest_rate, balance=0):
        super().__init__(balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount < 0:
            print("Số tiền nạp phải lớn hơn 0")
            return
        self.balance = self.balance + amount

    def withdraw(self, amount):
        if amount < 0:
            print("Số tiền rút phải lớn hơn 0")
            return
        compare_amout_out = amount * 1.02
        if compare_amout_out > self.balance:
            print("Số dư không đủ! ")
            return
        self.balance = self.balance - compare_amout_out
        print(f"Phí phạt rút trước hạn (2%): {amount * 0.02:,} VND")

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, balance=0, credit_limit=20000000):
        super().__init__(balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount < 0:
            print("Số tiền nạp phải lớn hơn 0")
            return
        self.balance = self.balance + amount

    def withdraw(self, amount):
        if amount < 0:
            print("Số tiền rút phải lớn hơn 0")
            return
        if self.balance - amount < -self.credit_limit:
            print("Giao dịch thất bại! Vượt quá hạn mức thấu chi cho phép.")
            return
        self.balance = self.balance - amount
        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        return amount * 0.01


class HybridAccount(SavingAccount, DigitalPremiumMixin):
    def __init__(self, interest_rate, balance=0):
        super().__init__(interest_rate, balance)

    def deposit(self, amount):
        if amount < 0:
            print("Số tiền nạp phải lớn hơn 0")
            return
        super().deposit(amount)
        if amount >= 5000000:
            bonus = self.cashback_reward(amount)
            self.balance = self.balance + bonus
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({bonus:,} VND) vào tài khoản!")


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản...")
        if account.balance >= amount or (isinstance(account, CreditAccount) and account.balance - amount >= -account.credit_limit):
            account.withdraw(amount)
            return True
        return False


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang xử lý giao dịch an toàn...")
        if account.balance >= amount or (isinstance(account, CreditAccount) and account.balance - amount >= -account.credit_limit):
            account.withdraw(amount)
            return True
        return False


def process_payment(payment_gateway, account, amount):
    try:
        if not hasattr(payment_gateway, "execute_pay") or not callable(getattr(payment_gateway, "execute_pay")):
            raise AttributeError
        
        success = payment_gateway.execute_pay(account, amount)
        if success:
            print("Xác thực thanh toán bằng Duck Typing thành công!")
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,} VND.")
            print(f"Số dư mới: {account.balance:,} VND.")
        else:
            print("Thanh toán thất bại do số dư khả dụng (hoặc hạn mức) không đủ.")
    except AttributeError:
        print("Lỗi: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp (Thiếu execute_pay).")


inivator = [{
    "name_bank": "Vietcombank",
    "name": "Nguyen Tuan Viet",
    "number_bank": "2666666677",
    "infor_account": SavingAccount(interest_rate=0.06, balance=10000000)
}]


def open_menu():
    try:
        choice = int(input("""
--- CHỌN LOẠI TÀI KHOẢN ---
1. Savings Account (Tài khoản Tiết kiệm)
2. Credit Account (Tài khoản Tín dụng)
3. Hybrid Account (Tài khoản Đa năng)
Chọn loại tài khoản (1-3): """))
        
        if choice not in [1, 2, 3]:
            print("Menu không tồn tại!")
            return
    except ValueError:
        print("Vui lòng nhập đúng dữ liệu")
        return

    stk_input = input("Nhập số tài khoản 10 chữ số: ").strip()
    if not BaseAccount.validate_account_number(stk_input):
        print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        return

    name_owner = input("Nhập tên chủ tài khoản: ").strip().title()

    match choice:
        case 1:
            new_rate = float(input("Nhập lãi suất năm (ví dụ 0.06): "))
            new_account = SavingAccount(interest_rate=new_rate, balance=0)
            print("Mở tài khoản tiết kiệm thành công! ")
        case 2:
            limit = int(input("Nhập hạn mức tín dụng (ví dụ 20000000): "))
            new_account = CreditAccount(balance=0, credit_limit=limit)
            print("Mở tài khoản tín dụng thành công! ")
        case 3:
            new_rate = float(input("Nhập lãi suất năm cho ví đa năng (ví dụ 0.05): "))
            new_account = HybridAccount(interest_rate=new_rate, balance=0)
            print("Mở tài khoản đa năng Hybrid thành công! ")

    account_infor = {
        "name_bank": BaseAccount.bank_name,
        "name": name_owner,
        "number_bank": stk_input,
        "infor_account": new_account,
    }
    inivator.append(account_infor)
    print(f"Chủ tài khoản: {name_owner}")


def show_list_bank(data):
    print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI & MRO ---")
    if not len(data):
        print("Hệ thống chưa có thông tin tài khoản.")
        return

    for index, idx in enumerate(data, 1):
        obj = idx['infor_account']
        print(f"{index}. Chủ TK: {idx['name']} | Số TK: {idx['number_bank']} | Ngân hàng: {idx['name_bank']}")
        print(f"   - Loại tài khoản: {obj.__class__.__name__}")
        print(f"   - Số dư: {obj.balance:,} VNĐ")

        if hasattr(obj, 'interest_rate'):
            print(f"   - Lãi suất: {obj.interest_rate * 100}%")
        if hasattr(obj, 'credit_limit'):
            print(f"   - Hạn mức tín dụng: {obj.credit_limit:,} VNĐ")
        
        mro_chain = [cls.__name__ for cls in obj.__class__.mro()]
        print(f"   - Thứ tự MRO kế thừa: {' -> '.join(mro_chain)}")
        print("-" * 50)


def add_or_out(data):
    try:
        choice = int(input("""
--- GIAO DỊCH NẠP / RÚT TIỀN (ĐA HÌNH) ---
1. Nạp tiền
2. Rút tiền
Chọn giao dịch (1-2): """))
        
        obj = data["infor_account"]
        match choice:
            case 1:
                add_money = int(input("Nhập số tiền nạp: "))
                old_balance = obj.balance
                obj.deposit(add_money)
                if obj.balance != old_balance:
                    print("Nạp tiền thành công!")
                    print(f"Số dư mới: {obj.balance:,} VND")
            case 2:
                out_money = int(input("Nhập số tiền rút: "))
                old_balance = obj.balance
                obj.withdraw(out_money)
                if obj.balance != old_balance:
                    print("Rút tiền thành công!")
                    print(f"Số tiền rút: {out_money:,} VND")
                    print(f"Số dư còn lại: {obj.balance:,} VND")

    except ValueError:
        print("Vui lòng nhập đúng kiểu dữ liệu!")


def apply_periodic_interest():
    print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
    if not inivator:
        print("Hệ thống chưa có tài khoản nào!")
        return
        
    show_list_bank(inivator)
    try:
        index = int(input("Chọn số thứ tự tài khoản áp dụng lãi suất: "))
        if index < 1 or index > len(inivator):
            print("Lựa chọn không hợp lệ!")
            return
    except ValueError:
        print("Vui lòng nhập chữ số!")
        return
        
    obj = inivator[index - 1]["infor_account"]
    if hasattr(obj, 'apply_interest'):
        print(f"Số dư trước tính lãi: {obj.balance:,} VND")
        print(f"Lãi suất năm: {obj.interest_rate * 100}%")
        tien_lai = obj.apply_interest()
        obj.balance = obj.balance + tien_lai
        print(f"Tiền lãi nhận được: +{tien_lai:,} VND")
        print(f"Số dư mới sau khi cộng lãi: {obj.balance:,} VND")
    else:
        print(f"Thất bại: Loại tài khoản {obj.__class__.__name__} không có chức năng tính lãi suất định kỳ!")


def compare_and_merge_accounts():
    print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
    if len(inivator) < 2:
        print("Hệ thống cần ít nhất 2 tài khoản để tiến hành gộp hoặc so sánh.")
        return
        
    show_list_bank(inivator)
    try:
        idx_A = int(input("Chọn số thứ tự tài khoản gốc (A): ")) - 1
        idx_B = int(input("Chọn số thứ tự tài khoản đối ứng (B): ")) - 1
    except ValueError:
        print("Vui lòng nhập chữ số!")
        return
        
    if idx_A == idx_B or not (0 <= idx_A < len(inivator)) or not (0 <= idx_B < len(inivator)):
        print("Lựa chọn tài khoản không hợp lệ hoặc bị trùng nhau!")
        return
    
    obj_A = inivator[idx_A]["infor_account"]
    obj_B = inivator[idx_B]["infor_account"]
    
    print(f"\nTài khoản hiện tại (A): {inivator[idx_A]['name']} (Số dư: {obj_A.balance:,} VND)")
    print(f"Tài khoản đối ứng (B): {inivator[idx_B]['name']} (Số dư: {obj_B.balance:,} VND)")
    
    if obj_A < obj_B:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
    else:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN hoặc BẰNG số dư tài khoản B.")
        
    tong_so_tien = obj_A + obj_B
    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {tong_so_tien:,} VND.")


def pay_bill_intermediary():
    print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN (DUCK TYPING) ---")
    if not inivator:
        print("Hệ thống chưa có tài khoản nào để thanh toán!")
        return
        
    show_list_bank(inivator)
    try:
        idx_acc = int(input("Chọn số thứ tự tài khoản dùng để chi trả: ")) - 1
        if not (0 <= idx_acc < len(inivator)):
            print("Tài khoản không hợp lệ!")
            return
        
        print("\n1. Thanh toán qua VNPay")
        print("2. Thanh toán qua Viettel Money")
        print("3. Thử nghiệm bẫy Mock Gateway (Lớp lỗi thiếu execute_pay)")
        gate_choice = int(input("Chọn cổng thanh toán (1-3): "))
    except ValueError:
        print("Vui lòng nhập đúng định dạng chữ số!")
        return
    
    if gate_choice == 1:
        gateway = VNPayGateway()
    elif gate_choice == 2:
        gateway = ViettelMoneyGateway()
    elif gate_choice == 3:
        class FakeGateway: pass
        gateway = FakeGateway()
    else:
        print("Cổng thanh toán không hợp lệ.")
        return
        
    try:
        amount_bill = int(input("Nhập số tiền hóa đơn cần chi trả: "))
    except ValueError:
        print("Dữ liệu số tiền không đúng!")
        return
        
    process_payment(gateway, inivator[idx_acc]["infor_account"], amount_bill)


def main():
    while True:
        try:
            choice = int(input("""
===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====
1. Mở tài khoản mới (Chọn loại tài khoản)
2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)
3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)
4. Tích lũy / Áp dụng lãi suất định kỳ
5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)
6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)
7. Thoát chương trình
==============================================
Chọn chức năng (1-7): """))

            if choice < 1 or choice > 7:
                print("Menu không hợp lệ! Vui lòng chọn từ 1-7.")
                continue

        except ValueError:
            print("Mời bạn nhập đúng kiểu dữ liệu (chữ số)!")
            continue

        match choice:
            case 1:
                open_menu()
            case 2:
                show_list_bank(inivator)
            case 3:
                if not inivator:
                    print("Hệ thống chưa có tài khoản nào!")
                    continue
                show_list_bank(inivator)
                try:
                    index = int(input("Chọn số thứ tự tài khoản cần giao dịch: "))
                    if index < 1 or index > len(inivator):
                        print("Tài khoản không hợp lệ!")
                        continue
                    add_or_out(inivator[index - 1])
                except ValueError:
                    print("Vui lòng nhập số thứ tự bằng số!")
            case 4:
                apply_periodic_interest()
            case 5:
                compare_and_merge_accounts()
            case 6:
                pay_bill_intermediary()
            case 7:
                print("Cảm ơn bạn đã sử dụng Vietcombank Digibank Pro. Tạm biệt!")
                break


main()