# OOP_Bank_Application
Object-oriented banking system in Python featuring robust validation, custom exceptions, multi-currency accounts, and automated transaction auditing.

# Object-Oriented Banking System in Python

## Project Overview
A robust, object-oriented banking application implemented in pure Python. The system models core financial operations—such as customer management, multi-currency accounts, secure deposits, withdrawals, internal transfers, and daily interest calculations—while emphasizing **defensive programming, data validation, and transactional audit trails**.

## Architecture & Core Components
The application is structured around four main classes with a clear separation of concerns:
1. **`Bank`**: Manages customer registries, account creation, account lookup, and system-wide operations like money transfers and interest updates.
2. **`Customer`**: Handles client identities and unique ID generation.
3. **`Account`**: Encapsulates account states, balances, currency types, and individual transaction histories.
4. **`AccountTransaction`**: Immutably records every successful operation (timestamp, type, amount, and resulting balance).

## Robust Validation & Error Handling
To prevent data corruption and unsafe operations, the system implements a dedicated exception hierarchy and strict input validation:
* **Custom Exceptions:** `BankException`, `InvalidAmountException`, and `InsufficientFundsException` (providing detailed requested vs. available amounts).
* **Edge-Case Prevention:** Rejects invalid data types (such as `bool`, since `True == 1` in Python), non-finite numbers (`NaN`, `inf`), and negative or zero amounts.
* **Atomic-like Transfers:** Checks all conditions (currency matching, account existence, and sufficient funds) before modifying balances, ensuring failed operations leave accounts untouched.

## Key Features
* **Multi-Currency Support:** Ability to handle accounts in different currencies (e.g., USD, EUR) with strict currency mismatch validation during transfers.
* **Audit & History:** Generates a full chronological report of all operations performed on a given account.
* **Automated Daily Interest:** Simulates a scheduler running daily interest updates based on a configurable annual interest rate (`yearly_interest_rate`).

## Tech Stack & Concepts
* **Language:** Python
* **Concepts:** Object-Oriented Programming (OOP), Encapsulation, Custom Exceptions, Defensive Programming
* **Libraries:** `datetime`, `math`
