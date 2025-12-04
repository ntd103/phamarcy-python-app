"""Base table view với common table operations"""

import tkinter as tk
from tkinter import ttk
from .base_view import BaseView


class BaseTableView(BaseView):
    """Base class cho views có table/treeview"""

    def _create_treeview(self, parent, columns, column_configs, show_scrollbar=True):
        """
        Create treeview with scrollbar

        Args:
            parent: Parent widget
            columns: Tuple of column ids
            column_configs: List of (col_id, heading, width, anchor)
            show_scrollbar: Whether to show scrollbar

        Returns:
            Treeview widget
        """
        wrapper = tk.Frame(parent)
        wrapper.pack(fill="both", expand=True)

        tree = ttk.Treeview(wrapper, columns=columns, show="headings")

        for col_id, heading, width, anchor in column_configs:
            tree.heading(col_id, text=heading)
            tree.column(col_id, width=width, anchor=anchor)

        tree.pack(side="left", fill="both", expand=True)

        if show_scrollbar:
            scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_mousewheel(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")

        tree.bind("<MouseWheel>", _on_mousewheel)

        return tree

    def _clear_tree(self, tree):
        """Clear all items from treeview"""
        for item in tree.get_children():
            tree.delete(item)

    def _get_selected_item(self, tree):
        """Get selected item from treeview"""
        selection = tree.selection()
        if not selection:
            return None
        return tree.item(selection[0])

    def _get_selected_value(self, tree, index=0):
        """Get specific value from selected item"""
        item = self._get_selected_item(tree)
        if not item:
            return None
        values = item.get("values", [])
        if index is None:
            return values
        if not values or index >= len(values):
            return None
        return values[index]

    def _create_search_bar(self, parent, search_var, search_command, width=30):
        """Create standard search bar"""
        frame = tk.Frame(parent)
        frame.pack(fill="x", pady=(0, 6))

        ttk.Label(frame, text="Tìm kiếm:").pack(side="left")
        entry = ttk.Entry(frame, textvariable=search_var, width=width)
        entry.pack(side="left", padx=6)
        entry.bind("<Return>", lambda e: search_command())

        ttk.Button(frame, text="Tìm", command=search_command).pack(side="left")

        return frame

    def _create_action_buttons(self, parent, buttons):
        """
        Create action buttons

        Args:
            parent: Parent widget
            buttons: List of (text, command) tuples
        """
        frame = tk.Frame(parent)
        frame.pack(fill="x", pady=6)

        for text, command in buttons:
            ttk.Button(frame, text=text, command=command).pack(side="left", padx=4)

        return frame
