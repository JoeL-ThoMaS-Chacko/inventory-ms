import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

class Node:
    def __init__(self, id, item_name, quantity, date_added):
        self.id = id
        self.item_name = item_name
        self.quantity = quantity
        self.date_added = date_added
        self.left = None
        self.right = None

class BST:
    def __init__(self):
        self.root = None

    def insert(self, id, item_name, quantity, date_added):
        if not self.root:
            self.root = Node(id, item_name, quantity, date_added)
        else:
            self._insert_recursive(self.root, id, item_name, quantity, date_added)

    def _insert_recursive(self, node, id, item_name, quantity, date_added):
        if id < node.id:
            if node.left is None:
                node.left = Node(id, item_name, quantity, date_added)
            else:
                self._insert_recursive(node.left, id, item_name, quantity, date_added)
        else:
            if node.right is None:
                node.right = Node(id, item_name, quantity, date_added)
            else:
                self._insert_recursive(node.right, id, item_name, quantity, date_added)

    def delete(self, id):
        self.root = self._delete_recursive(self.root, id)

    def _delete_recursive(self, node, id):
        if not node:
            return None
        if id < node.id:
            node.left = self._delete_recursive(node.left, id)
        elif id > node.id:
            node.right = self._delete_recursive(node.right, id)
        else:
            if not node.left:
                return node.right
            elif not node.right:
                return node.left
            min_node = self._find_min(node.right)
            node.id = min_node.id
            node.item_name = min_node.item_name
            node.quantity = min_node.quantity
            node.date_added = min_node.date_added
            node.right = self._delete_recursive(node.right, min_node.id)
        return node

    def _find_min(self, node):
        current = node
        while current.left:
            current = current.left
        return current

    def inorder_traversal(self):
        items = []
        self._inorder_recursive(self.root, items)
        return items

    def _inorder_recursive(self, node, items):
        if node:
            self._inorder_recursive(node.left, items)
            items.append((node.id, node.item_name, node.quantity, node.date_added))
            self._inorder_recursive(node.right, items)

class InventoryManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Inventory Management System")
        self.root.geometry("800x600")
        
        # Initialize BST
        self.bst = BST()
        
        # Initialize database
        self.create_database()

        # Create main frames
        self.create_input_frame()
        self.create_tree_view()

    def create_database(self):
        self.conn = sqlite3.connect('inventory.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                date_added TIMESTAMP
            )
        ''')
        self.conn.commit()

    def create_input_frame(self):
        input_frame = ttk.LabelFrame(self.root, text="Add Item", padding="10")
        input_frame.pack(fill="x", padx=10, pady=5)

        # Item name
        ttk.Label(input_frame, text="Item Name:").grid(row=0, column=0, padx=5, pady=5)
        self.item_name = ttk.Entry(input_frame)
        self.item_name.grid(row=0, column=1, padx=5, pady=5)

        # Quantity
        ttk.Label(input_frame, text="Quantity:").grid(row=0, column=2, padx=5, pady=5)
        self.quantity = ttk.Entry(input_frame)
        self.quantity.grid(row=0, column=3, padx=5, pady=5)

        # Buttons
        ttk.Button(input_frame, text="Add Item", command=self.add_item).grid(row=0, column=4, padx=5, pady=5)
        ttk.Button(input_frame, text="Remove Selected", command=self.remove_item).grid(row=0, column=5, padx=5, pady=5)

    def create_tree_view(self):
        # Create Treeview
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Item Name", "Quantity", "Date Added"), show="headings")
        
        # Define headings
        self.tree.heading("ID", text="ID")
        self.tree.heading("Item Name", text="Item Name")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Date Added", text="Date Added")

        # Define columns
        self.tree.column("ID", width=50)
        self.tree.column("Item Name", width=200)
        self.tree.column("Quantity", width=100)
        self.tree.column("Date Added", width=150)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Pack elements
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Load initial data
        self.load_inventory()

    def add_item(self):
        name = self.item_name.get()
        try:
            quantity = int(self.quantity.get())
            if name and quantity > 0:
                self.cursor.execute(
                    "INSERT INTO inventory (item_name, quantity, date_added) VALUES (?, ?, ?)",
                    (name, quantity, datetime.now())
                )
                self.conn.commit()
                
                # Get the last inserted id
                last_id = self.cursor.lastrowid
                self.bst.insert(last_id, name, quantity, datetime.now())
                
                self.load_inventory()
                self.item_name.delete(0, tk.END)
                self.quantity.delete(0, tk.END)
            else:
                messagebox.showerror("Error", "Please enter valid item name and quantity")
        except ValueError:
            messagebox.showerror("Error", "Quantity must be a number")

    def remove_item(self):
        selected_item = self.tree.selection()
        if selected_item:
            item_id = self.tree.item(selected_item)['values'][0]
            self.cursor.execute("DELETE FROM inventory WHERE id=?", (item_id,))
            self.conn.commit()
            self.bst.delete(item_id)
            self.load_inventory()
        else:
            messagebox.showwarning("Warning", "Please select an item to remove")

    def load_inventory(self):
        # Clear the treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load data from database and rebuild BST
        self.bst = BST()
        self.cursor.execute("SELECT * FROM inventory")
        rows = self.cursor.fetchall()
        
        # Rebuild BST and update treeview
        for row in rows:
            self.bst.insert(row[0], row[1], row[2], row[3])
            self.tree.insert("", "end", values=row)

if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryManagementSystem(root)
    root.mainloop()