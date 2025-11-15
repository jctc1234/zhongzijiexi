import tkinter as tk
from tkinter import ttk
import requests
from bs4 import BeautifulSoup
from threading import Thread
import webbrowser

class MagnetLinkCrawler(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Magnet Link Crawler')
        self.geometry('800x600')

        self.create_widgets()

        self.data = []
        self.titles_seen = set()

    def create_widgets(self):
        self.url_entry = tk.Entry(self, width=50)
        self.url_entry.pack(pady=20)

        self.open_btn = tk.Button(self, text="Open URL", command=self.start_fetching_data)
        self.open_btn.pack()

        self.filter_size_var = tk.DoubleVar(value=0.0)  # Default filter is 0 GB
        self.filter_size_entry = tk.Entry(self, textvariable=self.filter_size_var)
        self.filter_size_entry.pack()

        self.update_btn = tk.Button(self, text="Update Filter", command=self.update_filter)
        self.update_btn.pack()

        self.sort_var = tk.BooleanVar(value=True)  # True for ascending, False for descending
        self.sort_btn = tk.Button(self, text="Sort Ascending", command=self.toggle_sort)
        self.sort_btn.pack()

        self.tree_frame = tk.Frame(self)
        self.tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree_scroll = tk.Scrollbar(self.tree_frame)
        self.tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Add an extra column for numbering
        self.tree = ttk.Treeview(self.tree_frame, columns=('Number', 'Title', 'Size', 'Link'), show='headings', yscrollcommand=self.tree_scroll.set)
        self.tree.column('Number', width=50, anchor='center')
        self.tree.column('Title', width=200)
        self.tree.column('Size', width=100)
        self.tree.column('Link', width=500)
        self.tree.heading('Number', text='#')
        self.tree.heading('Title', text='Title')
        self.tree.heading('Size', text='Size (GB)')
        self.tree.heading('Link', text='Magnet Link')
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree_scroll.config(command=self.tree.yview)
        # Bind double click event to open magnet link
        self.tree.bind("<Double-1>", self.open_magnet_link)
    def start_fetching_data(self):
        self.data.clear()
        self.titles_seen.clear()
        Thread(target=self.fetch_pages_data, args=(10,)).start()

    def fetch_pages_data(self, pages):
        base_url = self.url_entry.get().split('?')[0]  # Ensure starting from the base URL
        for page in range(1, pages + 1):
            url = f'{base_url}?p={page}'+self.url_entry.get().split('?')[1][3:]
            self.fetch_data(url)
        self.display_data()  # Ensure displaying after all pages are processed

    def fetch_data(self, url):
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')
        rows = soup.find_all('tr', class_='default')

        for row in rows:
            title = row.find('td').find_next_sibling('td').get_text(strip=True)
            title_prefix = title[:30]  # Get the first 30 characters of the title

            if title_prefix in self.titles_seen:
                continue  # Skip this entry if the prefix has been seen before

            magnet_link_element = row.find('a', href=lambda href: href and 'magnet:?' in href)
            magnet_link = magnet_link_element['href'] if magnet_link_element else None

            size = row.find('td', class_='text-center').find_next_sibling('td', class_='text-center').get_text(
                strip=True)

            if 'MB' in size:
                size_gb = round(float(size.replace('MB', '')) / 1024, 2)
            elif 'MiB' in size:
                size_gb = round(float(size.replace('MiB', '')) / 1024, 2)

            elif 'GB' in size:
                size_gb = float(size.replace('GB', ''))
            elif 'GiB' in size:
                size_gb = float(size.replace('GiB', ''))
            else:
                size_gb = 0

            if magnet_link:
                self.data.append((title, size_gb, magnet_link))
                self.titles_seen.add(title_prefix)  # Update the set of seen titles

        self.display_data()

    def display_data(self):
        self.tree.delete(*self.tree.get_children())  # Clear the old displayed data
        for index, item in enumerate(self.data, start=1):
            self.tree.insert('', tk.END, values=(index,) + item)

    def update_filter(self):
        self.display_data()

    def toggle_sort(self):
        self.sort_var.set(not self.sort_var.get())
        sort_order = "Ascending" if self.sort_var.get() else "Descending"
        self.sort_btn.config(text=f"Sort {sort_order}")
        self.sort_data()
        self.display_data()

    def sort_data(self):
        self.data.sort(key=lambda x: x[1], reverse=not self.sort_var.get())
    def open_magnet_link(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            item = self.tree.item(selected_item, "values")
            magnet_link = item[3]  # Magnet link is at index 3 in the values tuple
            if magnet_link:
                webbrowser.open(magnet_link)
if __name__ == '__main__':
    app = MagnetLinkCrawler()
    app.mainloop()