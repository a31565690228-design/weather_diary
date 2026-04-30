import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.root.geometry("750x550")
        
        self.records = self.load_records()
        
        # === Поля ввода ===
        input_frame = tk.LabelFrame(root, text="Добавить запись", padx=5, pady=5)
        input_frame.pack(pady=10, fill=tk.X, padx=10)
        
        # Дата
        tk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.date_entry = tk.Entry(input_frame, width=12)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Температура
        tk.Label(input_frame, text="Температура (°C):").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.temp_entry = tk.Entry(input_frame, width=8)
        self.temp_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Описание
        tk.Label(input_frame, text="Описание:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.desc_entry = tk.Entry(input_frame, width=30)
        self.desc_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky="w")
        
        # Осадки (да/нет)
        tk.Label(input_frame, text="Осадки:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.precip_var = tk.StringVar(value="нет")
        tk.Radiobutton(input_frame, text="Да", variable=self.precip_var, value="да").grid(row=2, column=1, padx=5, sticky="w")
        tk.Radiobutton(input_frame, text="Нет", variable=self.precip_var, value="нет").grid(row=2, column=2, padx=5, sticky="w")
        
        # Кнопка добавления
        tk.Button(input_frame, text="Добавить запись", command=self.add_record, bg="lightgreen").grid(row=3, column=0, columnspan=4, pady=10)
        
        # === Фильтры ===
        filter_frame = tk.LabelFrame(root, text="Фильтрация", padx=5, pady=5)
        filter_frame.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(filter_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5)
        self.filter_date_entry = tk.Entry(filter_frame, width=12)
        self.filter_date_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(filter_frame, text="Температура выше (°C):").grid(row=0, column=2, padx=5)
        self.filter_temp_entry = tk.Entry(filter_frame, width=6)
        self.filter_temp_entry.grid(row=0, column=3, padx=5)
        
        tk.Button(filter_frame, text="Фильтровать", command=self.filter_records).grid(row=0, column=4, padx=5)
        tk.Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter).grid(row=0, column=5, padx=5)
        
        # === Таблица записей ===
        self.tree = ttk.Treeview(root, columns=("Дата", "Температура", "Описание", "Осадки"), show="headings")
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Температура", text="Температура")
        self.tree.heading("Описание", text="Описание")
        self.tree.heading("Осадки", text="Осадки")
        self.tree.column("Дата", width=100)
        self.tree.column("Температура", width=80)
        self.tree.column("Описание", width=300)
        self.tree.column("Осадки", width=80)
        self.tree.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # === Кнопка удаления ===
        btn_delete = tk.Button(root, text="Удалить выбранную запись", command=self.delete_record, bg="salmon")
        btn_delete.pack(pady=5)
        
        self.update_table()
    
    def load_records(self):
        try:
            with open("weather.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_records(self):
        with open("weather.json", "w", encoding="utf-8") as f:
            json.dump(self.records, f, ensure_ascii=False, indent=4)
    
    def add_record(self):
        date = self.date_entry.get().strip()
        temp = self.temp_entry.get().strip()
        desc = self.desc_entry.get().strip()
        precip = self.precip_var.get()
        
        # Валидация
        if not date or not temp or not desc:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
        
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except:
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД")
            return
        
        try:
            temp = float(temp)
        except:
            messagebox.showerror("Ошибка", "Температура должна быть числом")
            return
        
        self.records.append({
            "date": date,
            "temperature": temp,
            "description": desc,
            "precipitation": precip
        })
        self.save_records()
        self.update_table()
        # Очистка полей (дату оставляем текущую, температуру и описание стираем)
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precip_var.set("нет")
        messagebox.showinfo("Успех", "Запись добавлена")
    
    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления")
            return
        for item in selected:
            values = self.tree.item(item, "values")
            # Ищем запись по уникальному сочетанию (дата, температура, описание, осадки)
            for i, rec in enumerate(self.records):
                if (rec["date"] == values[0] and 
                    rec["temperature"] == float(values[1]) and 
                    rec["description"] == values[2] and 
                    rec["precipitation"] == values[3]):
                    self.records.pop(i)
                    break
        self.save_records()
        self.update_table()
    
    def filter_records(self):
        filter_date = self.filter_date_entry.get().strip()
        filter_temp_str = self.filter_temp_entry.get().strip()
        filter_temp = None
        if filter_temp_str:
            try:
                filter_temp = float(filter_temp_str)
            except:
                messagebox.showerror("Ошибка", "Температура фильтра должна быть числом")
                return
        
        self.tree.delete(*self.tree.get_children())
        for rec in self.records:
            if filter_date and rec["date"] != filter_date:
                continue
            if filter_temp is not None and rec["temperature"] <= filter_temp:
                continue
            self.tree.insert("", tk.END, values=(
                rec["date"],
                rec["temperature"],
                rec["description"],
                rec["precipitation"]
            ))
    
    def reset_filter(self):
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.update_table()
    
    def update_table(self):
        self.tree.delete(*self.tree.get_children())
        for rec in self.records:
            self.tree.insert("", tk.END, values=(
                rec["date"],
                rec["temperature"],
                rec["description"],
                rec["precipitation"]
            ))

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()
