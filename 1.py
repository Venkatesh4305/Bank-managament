import gradio as gr
import pickle
import os
import pathlib
import pandas as pd

class Account:
    def __init__(self, accNo=0, name='', acc_type='', deposit=0):
        self.accNo = accNo
        self.name = name
        self.type = acc_type
        self.deposit = deposit
    
    def __repr__(self):
        return f"Account({self.accNo}, {self.name}, {self.type}, {self.deposit})"

# File operations
def load_accounts():
    file = pathlib.Path("accounts.data")
    if file.exists():
        with open('accounts.data', 'rb') as infile:
            return pickle.load(infile)
    return []

def save_accounts(accounts):
    with open('accounts.data', 'wb') as outfile:
        pickle.dump(accounts, outfile)

# Account operations
def create_account(acc_no, name, acc_type, initial_deposit):
    try:
        acc_no = int(acc_no)
        initial_deposit = float(initial_deposit)
        
        if acc_type == "Saving" and initial_deposit < 500:
            return "❌ Minimum deposit for Saving account is 500", None
        if acc_type == "Current" and initial_deposit < 1000:
            return "❌ Minimum deposit for Current account is 1000", None
        
        accounts = load_accounts()
        
        # Check if account number already exists
        if any(acc.accNo == acc_no for acc in accounts):
            return "❌ Account number already exists!", None
        
        new_account = Account(acc_no, name, acc_type, initial_deposit)
        accounts.append(new_account)
        save_accounts(accounts)
        
        return f"✅ Account created successfully!\nAccount No: {acc_no}\nName: {name}\nType: {acc_type}\nBalance: {initial_deposit}", get_all_accounts_df()
    except ValueError:
        return "❌ Invalid input! Please enter valid numbers.", None
    except Exception as e:
        return f"❌ Error: {str(e)}", None

def deposit_amount(acc_no, amount):
    try:
        acc_no = int(acc_no)
        amount = float(amount)
        
        if amount <= 0:
            return "❌ Amount must be positive!", None
        
        accounts = load_accounts()
        found = False
        
        for acc in accounts:
            if acc.accNo == acc_no:
                acc.deposit += amount
                found = True
                save_accounts(accounts)
                return f"✅ Deposit successful!\nAccount No: {acc_no}\nDeposited: {amount}\nNew Balance: {acc.deposit}", get_all_accounts_df()
        
        if not found:
            return "❌ Account not found!", None
    except ValueError:
        return "❌ Invalid input! Please enter valid numbers.", None
    except Exception as e:
        return f"❌ Error: {str(e)}", None

def withdraw_amount(acc_no, amount):
    try:
        acc_no = int(acc_no)
        amount = float(amount)
        
        if amount <= 0:
            return "❌ Amount must be positive!", None
        
        accounts = load_accounts()
        found = False
        
        for acc in accounts:
            if acc.accNo == acc_no:
                if amount > acc.deposit:
                    return f"❌ Insufficient balance!\nCurrent Balance: {acc.deposit}\nRequested: {amount}", None
                acc.deposit -= amount
                found = True
                save_accounts(accounts)
                return f"✅ Withdrawal successful!\nAccount No: {acc_no}\nWithdrawn: {amount}\nNew Balance: {acc.deposit}", get_all_accounts_df()
        
        if not found:
            return "❌ Account not found!", None
    except ValueError:
        return "❌ Invalid input! Please enter valid numbers.", None
    except Exception as e:
        return f"❌ Error: {str(e)}", None

def check_balance(acc_no):
    try:
        acc_no = int(acc_no)
        accounts = load_accounts()
        
        for acc in accounts:
            if acc.accNo == acc_no:
                return f"💰 Balance Enquiry\n\nAccount No: {acc_no}\nAccount Holder: {acc.name}\nAccount Type: {acc.type}\nCurrent Balance: {acc.deposit}"
        
        return "❌ Account not found!"
    except ValueError:
        return "❌ Invalid account number!"
    except Exception as e:
        return f"❌ Error: {str(e)}"

def get_all_accounts_df():
    accounts = load_accounts()
    if not accounts:
        return pd.DataFrame(columns=["Account No", "Name", "Type", "Balance"])
    
    data = [[acc.accNo, acc.name, acc.type, acc.deposit] for acc in accounts]
    return pd.DataFrame(data, columns=["Account No", "Name", "Type", "Balance"])

def delete_account(acc_no):
    try:
        acc_no = int(acc_no)
        accounts = load_accounts()
        original_count = len(accounts)
        
        accounts = [acc for acc in accounts if acc.accNo != acc_no]
        
        if len(accounts) == original_count:
            return "❌ Account not found!", None
        
        save_accounts(accounts)
        return f"✅ Account {acc_no} deleted successfully!", get_all_accounts_df()
    except ValueError:
        return "❌ Invalid account number!", None
    except Exception as e:
        return f"❌ Error: {str(e)}", None

def modify_account(acc_no, new_name, new_type, new_balance):
    try:
        acc_no = int(acc_no)
        new_balance = float(new_balance)
        
        accounts = load_accounts()
        found = False
        
        for acc in accounts:
            if acc.accNo == acc_no:
                acc.name = new_name
                acc.type = new_type
                acc.deposit = new_balance
                found = True
                save_accounts(accounts)
                return f"✅ Account modified successfully!\nAccount No: {acc_no}\nNew Name: {new_name}\nNew Type: {new_type}\nNew Balance: {new_balance}", get_all_accounts_df()
        
        if not found:
            return "❌ Account not found!", None
    except ValueError:
        return "❌ Invalid input! Please enter valid numbers.", None
    except Exception as e:
        return f"❌ Error: {str(e)}", None

# Create Gradio interface
with gr.Blocks(title="Bank Management System", theme=gr.themes.Soft()) as app:
    gr.Markdown(
        """
        # 🏦 Bank Management System
        ### Complete banking solution with account management
        """
    )
    
    with gr.Tabs():
        # Create Account Tab
        with gr.Tab("➕ Create Account"):
            with gr.Row():
                with gr.Column():
                    create_acc_no = gr.Textbox(label="Account Number", placeholder="Enter unique account number")
                    create_name = gr.Textbox(label="Account Holder Name", placeholder="Enter full name")
                    create_type = gr.Radio(["Saving", "Current"], label="Account Type", value="Saving")
                    create_deposit = gr.Number(label="Initial Deposit", value=500)
                    create_btn = gr.Button("Create Account", variant="primary")
                with gr.Column():
                    create_output = gr.Textbox(label="Status", lines=6)
            create_table = gr.Dataframe(label="All Accounts", interactive=False)
            create_btn.click(create_account, 
                           inputs=[create_acc_no, create_name, create_type, create_deposit],
                           outputs=[create_output, create_table])
        
        # Deposit Tab
        with gr.Tab("💵 Deposit Money"):
            with gr.Row():
                with gr.Column():
                    deposit_acc_no = gr.Textbox(label="Account Number")
                    deposit_amount_input = gr.Number(label="Amount to Deposit", value=0)
                    deposit_btn = gr.Button("Deposit", variant="primary")
                with gr.Column():
                    deposit_output = gr.Textbox(label="Status", lines=6)
            deposit_table = gr.Dataframe(label="All Accounts", interactive=False)
            deposit_btn.click(deposit_amount,
                            inputs=[deposit_acc_no, deposit_amount_input],
                            outputs=[deposit_output, deposit_table])
        
        # Withdraw Tab
        with gr.Tab("💸 Withdraw Money"):
            with gr.Row():
                with gr.Column():
                    withdraw_acc_no = gr.Textbox(label="Account Number")
                    withdraw_amount_input = gr.Number(label="Amount to Withdraw", value=0)
                    withdraw_btn = gr.Button("Withdraw", variant="primary")
                with gr.Column():
                    withdraw_output = gr.Textbox(label="Status", lines=6)
            withdraw_table = gr.Dataframe(label="All Accounts", interactive=False)
            withdraw_btn.click(withdraw_amount,
                             inputs=[withdraw_acc_no, withdraw_amount_input],
                             outputs=[withdraw_output, withdraw_table])
        
        # Balance Enquiry Tab
        with gr.Tab("💰 Balance Enquiry"):
            with gr.Row():
                with gr.Column():
                    balance_acc_no = gr.Textbox(label="Account Number")
                    balance_btn = gr.Button("Check Balance", variant="primary")
                with gr.Column():
                    balance_output = gr.Textbox(label="Balance Details", lines=8)
            balance_btn.click(check_balance,
                            inputs=[balance_acc_no],
                            outputs=[balance_output])
        
        # View All Accounts Tab
        with gr.Tab("📋 All Accounts"):
            refresh_btn = gr.Button("🔄 Refresh List", variant="secondary")
            all_accounts_table = gr.Dataframe(label="All Accounts", interactive=False)
            refresh_btn.click(lambda: get_all_accounts_df(), outputs=[all_accounts_table])
            app.load(get_all_accounts_df, outputs=[all_accounts_table])
        
        # Modify Account Tab
        with gr.Tab("✏️ Modify Account"):
            with gr.Row():
                with gr.Column():
                    modify_acc_no = gr.Textbox(label="Account Number")
                    modify_name = gr.Textbox(label="New Name")
                    modify_type = gr.Radio(["Saving", "Current"], label="New Account Type", value="Saving")
                    modify_balance = gr.Number(label="New Balance", value=0)
                    modify_btn = gr.Button("Modify Account", variant="primary")
                with gr.Column():
                    modify_output = gr.Textbox(label="Status", lines=6)
            modify_table = gr.Dataframe(label="All Accounts", interactive=False)
            modify_btn.click(modify_account,
                           inputs=[modify_acc_no, modify_name, modify_type, modify_balance],
                           outputs=[modify_output, modify_table])
        
        # Delete Account Tab
        with gr.Tab("🗑️ Delete Account"):
            with gr.Row():
                with gr.Column():
                    delete_acc_no = gr.Textbox(label="Account Number")
                    delete_btn = gr.Button("Delete Account", variant="stop")
                with gr.Column():
                    delete_output = gr.Textbox(label="Status", lines=6)
            delete_table = gr.Dataframe(label="All Accounts", interactive=False)
            delete_btn.click(delete_account,
                           inputs=[delete_acc_no],
                           outputs=[delete_output, delete_table])

if __name__ == "__main__":
    app.launch()