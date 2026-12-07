from datetime import datetime
from math import isfinite


class BankException(Exception):
    pass

class InvalidAmountException(BankException):
    pass

class InsufficientFundsException(BankException):
    def __init__(self, message, amount_req, amount_avl):
        super().__init__(message)
        self.amount_req = amount_req
        self.amount_avl = amount_avl


def check_amount(amount):
    """Validate an amount and return it rounded to cents."""
    # bool is rejected because True == 1 in Python; NaN/inf would break the balance
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not isfinite(amount):
        raise InvalidAmountException(f"Invalid value {amount}")
    amount = round(amount, 2)
    if amount <= 0:
        raise InvalidAmountException(f"Invalid value {amount}")
    return amount


class AccountTransaction:
    """One record for every operation performed on an account."""

    def __init__(self, tx_type, amount, balance_after, description=""):
        self.timestamp = datetime.now()
        self.type = tx_type              # DEPOSIT, WITHDRAWAL, TRANSFER_IN, TRANSFER_OUT, INTEREST
        self.amount = amount             # always positive, the type tells the direction
        self.balance_after = balance_after
        self.description = description

    def __repr__(self):
        return (f"{self.timestamp:%Y-%m-%d %H:%M:%S} | {self.type:<12} | {self.amount:>10.2f} | "
                f"balance: {self.balance_after:>10.2f} | {self.description}")


class Customer:
    last_id = 0

    def __init__(self, first_name, last_name):
        self.first_name = first_name
        self.last_name = last_name
        Customer.last_id += 1
        self.id = Customer.last_id

    def __repr__(self):
        return f"C[{self.id}, {self.first_name}, {self.last_name}]"


class Account:
    last_id = 1000
    yearly_interest_rate = 0.02  # 2% per year

    def __init__(self, customer, currency='USD'):
        self.customer = customer
        self.currency = currency
        Account.last_id += 1
        self.id = Account.last_id
        self.__balance = 0
        self.transactions = []

    def get_balance(self):
        return self.__balance

    def _change(self, amount, tx_type, description):
        """The only place that changes the balance - it also records the transaction."""
        self.__balance = round(self.__balance + amount, 2)
        self.transactions.append(AccountTransaction(tx_type, abs(amount), self.__balance, description))

    def deposit(self, amount):
        self._change(check_amount(amount), "DEPOSIT", "Deposit")

    def withdraw(self, amount):
        amount = check_amount(amount)
        if amount > self.__balance:
            raise InsufficientFundsException(
                f"Insufficient funds requested/available {amount}/{self.__balance}", amount, self.__balance)
        self._change(-amount, "WITHDRAWAL", "Withdrawal")

    def add_daily_interest(self):
        interest = round(self.__balance * self.yearly_interest_rate / 365, 2)
        if interest > 0:
            self._change(interest, "INTEREST", f"Daily interest ({self.yearly_interest_rate * 100:.1f}% p.a.)")

    def get_transaction_report(self):
        lines = [f"=== Account {self.id} ({self.customer.last_name}), balance {self.__balance} {self.currency} ==="]
        return "\n".join(lines + [repr(t) for t in self.transactions])

    def __repr__(self):
        return f"A[{self.id}, {self.customer.last_name}, {self.__balance} {self.currency}]"


class Bank:
    def __init__(self, name):
        self.name = name
        self.cust_list = []
        self.acc_list = []

    def create_customer(self, first_name, last_name):
        customer = Customer(first_name, last_name)
        self.cust_list.append(customer)
        return customer

    def create_account(self, customer, currency='USD'):
        account = Account(customer, currency)
        self.acc_list.append(account)
        return account

    def find_account(self, account_id):
        for acc in self.acc_list:
            if acc.id == account_id:
                return acc
        raise BankException(f"Account {account_id} not found")

    def transfer_money(self, from_account_id, to_account_id, amount):
        if from_account_id == to_account_id:
            raise BankException("Cannot transfer to the same account")
        src = self.find_account(from_account_id)
        dst = self.find_account(to_account_id)
        if src.currency != dst.currency:
            raise BankException(f"Currency mismatch: {src.currency} -> {dst.currency}")
        amount = check_amount(amount)
        if amount > src.get_balance():  # check everything first, so a failed transfer changes nothing
            raise InsufficientFundsException(
                f"Insufficient funds requested/available {amount}/{src.get_balance()}", amount, src.get_balance())
        src._change(-amount, "TRANSFER_OUT", f"To account {dst.id}")
        dst._change(amount, "TRANSFER_IN", f"From account {src.id}")

    def run_daily_interest_updater(self):
        """Run once a day (e.g. from a scheduler)."""
        for acc in self.acc_list:
            acc.add_daily_interest()

    def __repr__(self):
        return f'{self.name} bank[\n{self.cust_list}\n{self.acc_list}]'


# ======================================================================
# DEMONSTRATION - runs only when this file is executed directly
# (python bank.py), not when it is imported from another file.
# ======================================================================
if __name__ == "__main__":

    # --- Step 1: set up the bank, customers and accounts -----------------
    bank = Bank('SGH')
    anne = bank.create_customer('Anne', 'Brown')
    john = bank.create_customer('John', 'Doe')
    a1 = bank.create_account(anne)           # Anne's USD account
    a2 = bank.create_account(john)           # John's USD account
    a3 = bank.create_account(john, 'EUR')    # John's EUR account (used to show a currency mismatch)

    # --- Step 2: valid operations ----------------------------------------
    # Each of them creates an AccountTransaction on the account(s) involved.
    a1.deposit(1000)                          # balance: 1000.00
    a1.withdraw(100.50)                       # balance:  899.50
    bank.transfer_money(a1.id, a2.id, 300)    # a1: 599.50, a2: 300.00
                                              # (a1 gets TRANSFER_OUT, a2 gets TRANSFER_IN)

    # --- Step 3: invalid operations --------------------------------------
    # Every one of them must raise an exception AND leave all balances untouched.
    # We catch BankException, which also catches all exceptions that inherit from it.

    # negative amount
    try:
        a1.deposit(-5)
    except BankException as e:
        print(f"Rejected deposit -5 -> {type(e).__name__}: {e}")

    # not a number
    try:
        a1.deposit("abc")
    except BankException as e:
        print(f"Rejected deposit 'abc' -> {type(e).__name__}: {e}")

    # NaN would corrupt the balance
    try:
        a1.deposit(float('nan'))
    except BankException as e:
        print(f"Rejected deposit NaN -> {type(e).__name__}: {e}")

    # True is a bool (== 1 in Python), not a real amount
    try:
        a1.deposit(True)
    except BankException as e:
        print(f"Rejected deposit True -> {type(e).__name__}: {e}")

    # withdrawing more than the balance
    try:
        a1.withdraw(10 ** 6)
    except BankException as e:
        print(f"Rejected withdraw too much -> {type(e).__name__}: {e}")

    # transfer to the same account
    try:
        bank.transfer_money(a1.id, a1.id, 10)
    except BankException as e:
        print(f"Rejected transfer to itself -> {type(e).__name__}: {e}")

    # transfer to an account that does not exist
    try:
        bank.transfer_money(a1.id, 9999, 10)
    except BankException as e:
        print(f"Rejected transfer to unknown account -> {type(e).__name__}: {e}")

    # transfer between accounts with different currencies
    try:
        bank.transfer_money(a1.id, a3.id, 10)
    except BankException as e:
        print(f"Rejected transfer USD -> EUR -> {type(e).__name__}: {e}")

    # transfer of more money than the source account has
    try:
        bank.transfer_money(a2.id, a1.id, 10 ** 6)
    except BankException as e:
        print(f"Rejected transfer too much -> {type(e).__name__}: {e}")

    # --- Step 4: daily interest ------------------------------------------
    # In a real system run_daily_interest_updater() would be started once a day
    # by a scheduler. Here we call it 3 times to simulate 3 days.
    for _ in range(3):
        bank.run_daily_interest_updater()

    # --- Step 5: full history of the accounts ----------------------------
    # Shows every operation with its type, exact date and time, amount and
    # the balance after it. Only successful operations are listed - the rejected
    # ones above did not create any transactions.
    print()
    print(a1.get_transaction_report())
    print(a2.get_transaction_report())
