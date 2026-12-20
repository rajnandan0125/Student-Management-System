
import tkinter as tk
from tkinter import messagebox

def login():
    username = username_entry.get()
    password = password_entry.get()

    if username == "admin" and password == "admin123":
        messagebox.showinfo("Success", "Login Successful!")
        root.destroy()

        import gui
    else:
        messagebox.showerror("Login Failed", "Invalid username or password.")

root = tk.Tk()
root.title("Admin Login")
root.geometry("400x300")
root.configure(bg="#F3F6FC")
root.resizable(False, False)

tk.Label(
    root,
    text="STUDENT MANAGEMENT SYSTEM",
    font=("Arial", 16, "bold"),
    bg="#F3F6FC",
    fg="#172554"
).pack(pady=25)

tk.Label(root, text="Username", bg="#F3F6FC").pack()
username_entry = tk.Entry(root, width=30)
username_entry.pack(pady=5)

tk.Label(root, text="Password", bg="#F3F6FC").pack()
password_entry = tk.Entry(root, width=30, show="*")
password_entry.pack(pady=5)

tk.Button(
    root,
    text="LOGIN",
    command=login,
    bg="#2563EB",
    fg="white",
    width=20
).pack(pady=20)

root.mainloop()
