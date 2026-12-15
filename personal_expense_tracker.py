import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os

FILE_NAME = "expenses.csv"

# 1. APPLICATION WINDOW
window = tk.Tk()
window.title("Personal Expense Tracker")
window.geometry("1000x850")
window.configure(bg="#0F172A")

# 2. LOAD SAVED DATA
if os.path.exists(FILE_NAME):
    try:
        df = pd.read_csv(FILE_NAME)
        if "Category" not in df.columns or "Amount" not in df.columns:
            df = pd.DataFrame(columns=["Category", "Amount"])
    except Exception:
        df = pd.DataFrame(columns=["Category", "Amount"])
else:
    df = pd.DataFrame(columns=["Category", "Amount"])

if not df.empty:
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)

df.index = np.arange(1, len(df) + 1)

# 3. FUNCTIONS
def update_table():
    """Refresh the expense table."""
    for item in expense_table.get_children():
        expense_table.delete(item)

    for index, row in df.iterrows():
        expense_table.insert(
            "", "end",
            values=(index, row["Category"], f"{row['Amount']:,.2f}")
        )


def update_total():
    """Update total expense label."""
    total = df["Amount"].sum()
    total_label.config(text=f"Total Expenses: ₹{total:,.2f}")


def add_expense():
    """Add a new expense."""
    global df

    category = category_entry.get().strip()
    amount_text = amount_entry.get().strip()

    if category == "" or amount_text == "":
        messagebox.showwarning(
            "Missing Information",
            "Please enter category and amount."
        )
        return

    try:
        amount = float(amount_text)
        if amount <= 0:
            messagebox.showwarning(
                "Invalid Amount",
                "Amount must be greater than zero."
            )
            return
    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter a valid number."
        )
        return

    new_row = pd.DataFrame({
        "Category": [category],
        "Amount": [amount]
    })
    df = pd.concat([df, new_row], ignore_index=True)
    df.index = np.arange(1, len(df) + 1)
    df.to_csv(FILE_NAME, index=False)

    update_table()
    update_total()
    category_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    messagebox.showinfo("Success", "Expense added successfully!")


def delete_expense():
    """Delete the selected expense."""
    global df

    selected = expense_table.selection()
    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select an expense to delete."
        )
        return

    item = expense_table.item(selected[0])
    expense_no = item["values"][0]

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this expense?"
    )
    if not confirm:
        return

    try:
        df = df.drop(int(expense_no))
    except KeyError:
        messagebox.showerror(
            "Error",
            "Unable to delete the selected expense."
        )
        return

    df.index = np.arange(1, len(df) + 1)
    df.to_csv(FILE_NAME, index=False)
    update_table()
    update_total()
    messagebox.showinfo("Deleted", "Expense deleted successfully!")


def show_analysis():
    """Display category-wise expense analysis."""
    analysis_text.delete("1.0", tk.END)

    if df.empty:
        analysis_text.insert(tk.END, "No expenses available for analysis.")
        return

    category_expenses = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    analysis_text.insert(tk.END, "CATEGORY-WISE EXPENSE ANALYSIS\n")
    analysis_text.insert(tk.END, "================================\n\n")

    for category, amount in category_expenses.items():
        analysis_text.insert(tk.END, f"{category}: ₹{amount:,.2f}\n")

    total = df["Amount"].sum()
    average = df["Amount"].mean()
    highest = category_expenses.index[0]
    highest_amount = category_expenses.iloc[0]

    analysis_text.insert(tk.END, f"\nTotal Expenses: ₹{total:,.2f}\n")
    analysis_text.insert(tk.END, f"Average Expense: ₹{average:,.2f}\n")
    analysis_text.insert(
        tk.END,
        f"Highest Spending Category: {highest} (₹{highest_amount:,.2f})\n"
    )


def show_chart():
    """Display a category-wise expense chart."""
    if df.empty:
        messagebox.showinfo(
            "No Data",
            "There are no expenses available to display."
        )
        return

    category_expenses = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    chart_window = tk.Toplevel(window)
    chart_window.title("Expense Analysis Chart")
    chart_window.geometry("800x550")

    fig, ax = plt.subplots(figsize=(8, 5))
    category_expenses.plot(kind="bar", ax=ax, color="#8FAAC0")
    ax.set_title(
        "Category-wise Expense Analysis",
        fontsize=14,
        fontweight="bold"
    )
    ax.set_xlabel("Category")
    ax.set_ylabel("Amount (₹)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=chart_window)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


# 4. TITLE
title_label = tk.Label(
    window,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 22, "bold"),
    bg="#0F172A",
    fg="#F8FAFC"
)
title_label.pack(pady=15)

subtitle_label = tk.Label(
    window,
    text="Track • Analyze • Manage Your Expenses",
    font=("Arial", 11),
    bg="#0F172A",
    fg="#94A3B8"
)
subtitle_label.pack()

# 5. INPUT FRAME
input_frame = tk.LabelFrame(
    window,
    text="Add New Expense",
    font=("Arial", 11, "bold"),
    bg="#1E293B",
    fg="#F8FAFC",
    padx=10,
    pady=10
)
input_frame.pack(fill="x", padx=20, pady=15)

tk.Label(
    input_frame, text="Category:", bg="#1E293B", fg="#F8FAFC"
).grid(row=0, column=0, padx=5, pady=5)

category_entry = tk.Entry(input_frame, width=20)
category_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Label(
    input_frame, text="Amount:", bg="#1E293B", fg="#F8FAFC"
).grid(row=0, column=2, padx=5, pady=5)

amount_entry = tk.Entry(input_frame, width=20)
amount_entry.grid(row=0, column=3, padx=5, pady=5)

add_button = tk.Button(
    input_frame,
    text="Add Expense",
    command=add_expense,
    bg="#4CAF50",
    fg="white",
    font=("Arial", 10, "bold")
)
add_button.grid(row=0, column=4, padx=10, pady=5)

# 6. EXPENSE TABLE
table_frame = tk.LabelFrame(
    window,
    text="Expense Records",
    font=("Arial", 11, "bold"),
    bg="#1E293B",
    fg="#F8FAFC",
    padx=10,
    pady=10
)
table_frame.pack(fill="both", expand=True, padx=20, pady=5)

columns = ("No", "Category", "Amount")
expense_table = ttk.Treeview(
    table_frame, columns=columns, show="headings"
)

expense_table.heading("No", text="No")
expense_table.heading("Category", text="Category")
expense_table.heading("Amount", text="Amount (₹)")

expense_table.column("No", width=80, anchor="center")
expense_table.column("Category", width=300, anchor="center")
expense_table.column("Amount", width=200, anchor="center")

table_scrollbar = ttk.Scrollbar(
    table_frame, orient="vertical", command=expense_table.yview
)
expense_table.configure(yscrollcommand=table_scrollbar.set)
expense_table.pack(side="left", fill="both", expand=True)
table_scrollbar.pack(side="right", fill="y")

# 7. TOTAL LABEL
total_label = tk.Label(
    window,
    text="Total Expenses: ₹0.00",
    font=("Arial", 16, "bold"),
    bg="#F4F6F8",
    fg="#1565C0"
)
total_label.pack(pady=10)

# 8. BUTTONS
button_frame = tk.Frame(window, bg="#F4F6F8")
button_frame.pack(pady=5)

analysis_button = tk.Button(
    button_frame,
    text="Show Analysis",
    command=show_analysis,
    bg="#1E293B",
    fg="#F8FAFC",
    font=("Arial", 10, "bold"),
    width=18
)
analysis_button.grid(row=0, column=0, padx=5)

chart_button = tk.Button(
    button_frame,
    text="Show Chart",
    command=show_chart,
    bg="#1E293B",
    fg="#F8FAFC",
    font=("Arial", 10, "bold"),
    width=18
)
chart_button.grid(row=0, column=1, padx=5)

delete_button = tk.Button(
    button_frame,
    text="Delete Expense",
    command=delete_expense,
    bg="#1E293B",
    fg="#F8FAFC",
    font=("Arial", 10, "bold"),
    width=18
)
delete_button.grid(row=0, column=2, padx=5)

# 9. ANALYSIS TEXT BOX
analysis_frame = tk.LabelFrame(
    window,
    text="Expense Analysis",
    font=("Arial", 11, "bold"),
    bg="#F4F6F8",
    padx=10,
    pady=10
)
analysis_frame.pack(fill="both", expand=True, padx=20, pady=10)

analysis_text = tk.Text(
    analysis_frame,
    height=10,
    width=80,
    font=("Arial", 11),
    wrap="word"
)
analysis_text.pack(side="left", fill="both", expand=True)

analysis_scrollbar = ttk.Scrollbar(
    analysis_frame,
    orient="vertical",
    command=analysis_text.yview
)
analysis_scrollbar.pack(side="right", fill="y")
analysis_text.configure(yscrollcommand=analysis_scrollbar.set)

# 10. INITIALIZE
update_table()
update_total()
window.mainloop()
