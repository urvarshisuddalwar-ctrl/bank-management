import streamlit as st

from main1 import Bank

MAX_DEPOSIT = 10000

st.set_page_config(page_title="Bank", page_icon="🏦", layout="centered")

st.markdown(
    """
    <style>
      .block-container { max-width: 760px; padding-top: 2rem; }
      .balance-card {
        background: #14352f; color: #f3efe4; border-radius: 10px;
        padding: 1.25rem 1.5rem; margin-bottom: 1.25rem;
      }
      .balance-card .label { font-size: .85rem; opacity: .75; }
      .balance-card .amount { font-size: 2.4rem; font-weight: 700; line-height: 1.2; }
      .balance-card .meta { font-size: .9rem; opacity: .85; margin-top: .25rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "account_no" not in st.session_state:
    st.session_state.account_no = None
if "flash" not in st.session_state:
    st.session_state.flash = None


def parse_pin(text):
    text = text.strip()
    return int(text) if text.isdigit() and len(text) == 4 else None


def current_user():
    if st.session_state.account_no is None:
        return None
    for acc in Bank.data:
        if acc["accountNo."] == st.session_state.account_no:
            return acc
    st.session_state.account_no = None
    return None


def balance_card(user):
    st.markdown(
        f"""
        <div class="balance-card">
          <div class="label">Available balance</div>
          <div class="amount">₹{user['balance']:,}</div>
          <div class="meta">{user['name']} · Account {user['accountNo.']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_create():
    st.subheader("Open an account")
    with st.form("create_form"):
        name = st.text_input("Full name")
        age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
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
        st.error("You must be 18 or older to open an account.")
    elif not contact.strip().isdigit():
        st.error("Contact number must contain digits only.")
    elif "@" not in email:
        st.error("Enter a valid email address.")
    elif pin is None:
        st.error("PIN must be exactly 4 digits.")
    else:
        info = {
            "name": name.strip(),
            "age": int(age),
            "contact": int(contact),
            "email": email.strip(),
            "pin": pin,
            "accountNo.": Bank.new_account_no(),
            "balance": 0,
        }
        Bank.data.append(info)
        Bank.save()
        st.success("Account created. Save your account number — you need it to sign in.")
        st.code(info["accountNo."], language=None)


def page_deposit(user):
    st.subheader("Deposit money")
    balance_card(user)
    with st.form("deposit_form", clear_on_submit=True):
        amount = st.number_input(
            f"Amount (max ₹{MAX_DEPOSIT:,} per deposit)", min_value=0, step=100
        )
        submitted = st.form_submit_button("Deposit", type="primary")
    if submitted:
        if amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif amount > MAX_DEPOSIT:
            st.error(f"Deposits are limited to ₹{MAX_DEPOSIT:,} at a time.")
        else:
            user["balance"] += int(amount)
            Bank.save()
            st.session_state.flash = f"Deposited ₹{int(amount):,}."
            st.rerun()


def page_withdraw(user):
    st.subheader("Withdraw money")
    balance_card(user)
    with st.form("withdraw_form", clear_on_submit=True):
        amount = st.number_input("Amount", min_value=0, step=100)
        submitted = st.form_submit_button("Withdraw", type="primary")
    if submitted:
        if amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif amount > user["balance"]:
            st.error("Insufficient funds.")
        else:
            user["balance"] -= int(amount)
            Bank.save()
            st.session_state.flash = f"Withdrew ₹{int(amount):,}."
            st.rerun()


def page_details(user):
    st.subheader("Account details")
    balance_card(user)
    st.table(
        {
            "Name": user["name"],
            "Age": user["age"],
            "Contact": user["contact"],
            "Email": user["email"],
            "Account number": user["accountNo."],
        }.items()
    )


user = current_user()

st.title("🏦 Bank")

with st.sidebar:
    st.header("Sign in")
    if user:
        st.write(f"Signed in as **{user['name']}**")
        if st.button("Sign out"):
            st.session_state.account_no = None
            st.rerun()
    else:
        with st.form("login_form"):
            acc_no = st.text_input("Account number")
            pin_text = st.text_input("PIN", type="password", max_chars=4)
            login = st.form_submit_button("Sign in", type="primary")
        if login:
            pin = parse_pin(pin_text)
            found = Bank.find_user(acc_no.strip(), pin) if pin is not None else None
            if found:
                st.session_state.account_no = found["accountNo."]
                st.rerun()
            else:
                st.error("Account number or PIN is incorrect.")

if user is None:
    page_create()
else:
    if st.session_state.flash:
        st.success(st.session_state.flash)
        st.session_state.flash = None
    page = st.radio(
        "Menu",
        ["Deposit", "Withdraw", "Details"],
        horizontal=True,
        label_visibility="collapsed",
    )
    if page == "Deposit":
        page_deposit(user)
    elif page == "Withdraw":
        page_withdraw(user)
    else:
        page_details(user)
