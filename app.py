import random
import string
from datetime import datetime

import streamlit as st

<<<<<<< HEAD
from main1 import Bank

MAX_DEPOSIT = 10000

=======
>>>>>>> 64c5288 (new files added)
st.set_page_config(page_title="Bank", page_icon="🏦", layout="centered")

MAX_DEPOSIT = 10000

st.session_state.setdefault("accounts", [])
st.session_state.setdefault("current", None)
st.session_state.setdefault("msg", None)
st.session_state.setdefault("deposit_amt", 0)
st.session_state.setdefault("withdraw_amt", 0)


# ---------- helpers ----------
def new_account_no():
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%^&*()", k=2)
        )
        random.shuffle(chars)
        number = "".join(chars)
        if all(a["accountNo."] != number for a in st.session_state.accounts):
            return number


def find_user(account_no, pin):
    for a in st.session_state.accounts:
        if a["accountNo."] == account_no and a["pin"] == pin:
            return a
    return None


def current_user():
    for a in st.session_state.accounts:
        if a["accountNo."] == st.session_state.current:
            return a
    return None


def parse_pin(text):
    text = text.strip()
    return int(text) if text.isdigit() and len(text) == 4 else None


def set_amount(key, value):
    st.session_state[key] = value


def do_transaction(kind):
    user = current_user()
    amount = int(st.session_state[f"{kind}_amt"])
    if amount <= 0:
        st.session_state.msg = ("error", "Enter an amount greater than 0.")
    elif kind == "deposit" and amount > MAX_DEPOSIT:
        st.session_state.msg = ("error", f"Deposits are limited to ₹{MAX_DEPOSIT:,} at a time.")
    elif kind == "withdraw" and amount > user["balance"]:
        st.session_state.msg = ("error", "Insufficient funds.")
    else:
        user["balance"] += amount if kind == "deposit" else -amount
        user["history"].append(
            {
                "Time": datetime.now().strftime("%d %b %H:%M:%S"),
                "Type": kind.title(),
                "Amount": amount,
                "Balance": user["balance"],
            }
        )
        st.session_state.msg = ("success", f"{kind.title()} of ₹{amount:,} successful.")
        st.session_state[f"{kind}_amt"] = 0


def show_msg():
    if st.session_state.msg:
        level, text = st.session_state.msg
        getattr(st, level)(text)
        st.session_state.msg = None


# ---------- pages ----------
def page_create():
    st.subheader("Open an account")
    with st.form("create_form"):
        name = st.text_input("Full name")
        age = st.number_input("Age", 0, 120, 18)
        contact = st.text_input("Contact number")
        email = st.text_input("Email address")
        pin_text = st.text_input("4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Open account", type="primary")

    if not submitted:
        return
    pin = parse_pin(pin_text)
    if not name.strip():
        st.error("Enter your name.")
    elif age < 18:
        st.error("You must be 18 or older.")
    elif not contact.strip().isdigit():
        st.error("Contact number must contain digits only.")
    elif "@" not in email:
        st.error("Enter a valid email address.")
    elif pin is None:
        st.error("PIN must be exactly 4 digits.")
    else:
        acc = {
            "name": name.strip(),
            "age": int(age),
            "contact": int(contact),
            "email": email.strip(),
            "pin": pin,
            "accountNo.": new_account_no(),
            "balance": 0,
            "history": [],
        }
        st.session_state.accounts.append(acc)
        st.balloons()
        st.success("Account created! Use this account number to sign in:")
        st.code(acc["accountNo."], language=None)


def page_overview(user):
    c1, c2 = st.columns(2)
    c1.metric("Balance", f"₹{user['balance']:,}")
    c2.metric("Transactions", len(user["history"]))
    st.write("**Account details**")
    st.table(
        {
            "Name": user["name"],
            "Age": user["age"],
            "Contact": user["contact"],
            "Email": user["email"],
            "Account number": user["accountNo."],
        }.items()
    )


def page_money(user, kind):
    st.metric("Balance", f"₹{user['balance']:,}")
    key = f"{kind}_amt"
    cols = st.columns(4)
    for col, v in zip(cols, [500, 1000, 5000, 10000]):
        col.button(f"₹{v:,}", key=f"{kind}_{v}", on_click=set_amount, args=(key, v),
                   use_container_width=True)
    st.number_input("Amount (₹)", min_value=0, step=100, key=key)
    st.button(kind.title(), type="primary", on_click=do_transaction, args=(kind,))


def page_history(user):
    if not user["history"]:
        st.info("No transactions yet.")
        return
    st.line_chart([h["Balance"] for h in user["history"]], y_label="Balance (₹)")
    st.dataframe(user["history"][::-1], use_container_width=True, hide_index=True)


# ---------- layout ----------
st.title("🏦 Bank")
user = current_user()

with st.sidebar:
    st.header("Sign in")
    if user:
        st.write(f"Signed in as **{user['name']}**")
        if st.button("Sign out"):
            st.session_state.current = None
            st.rerun()
    else:
        with st.form("login_form"):
            acc_no = st.text_input("Account number")
            pin_text = st.text_input("PIN", type="password", max_chars=4)
            login = st.form_submit_button("Sign in", type="primary")
        if login:
            pin = parse_pin(pin_text)
            found = find_user(acc_no.strip(), pin) if pin is not None else None
            if found:
                st.session_state.current = found["accountNo."]
                st.rerun()
            else:
                st.error("Account number or PIN is incorrect.")

if user is None:
    page_create()
else:
    show_msg()
    tabs = st.tabs(["Overview", "Deposit", "Withdraw", "History"])
    with tabs[0]:
        page_overview(user)
    with tabs[1]:
        page_money(user, "deposit")
    with tabs[2]:
        page_money(user, "withdraw")
    with tabs[3]:
        page_history(user)
