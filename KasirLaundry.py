import customtkinter as ctk
from tkinter import messagebox
import datetime
from collections import deque


# MODUL 5 & 6 DATA MODEL (OOP & ENCAPSULATION)

class OrderCucian:
    def __init__(self, id_order, nama, berat, layanan, is_member):
        self.__id = id_order
        self.__nama = nama
        self.__berat = float(berat)
        self.__layanan = layanan
        self.__is_member = is_member
        
        # MODUL 1 Variabel Waktu
        self.__waktu_masuk = datetime.datetime.now()
        self.__estimasi_keluar = self.hitung_estimasi()
        self.__total_harga = self.hitung_harga()
        self.__status = "Dicuci" # Status Awal

    # MODUL 4 Method Logic Estimasi
    def hitung_estimasi(self):
        durasi_jam = 48 # Reguler default 2 hari
        if "Express" in self.__layanan: durasi_jam = 24
        elif "Kilat" in self.__layanan: durasi_jam = 6
        
        # Hitung waktu selesai
        return self.__waktu_masuk + datetime.timedelta(hours=durasi_jam)

    # MODUL 2 & 4 Logic Harga & Diskon
    def hitung_harga(self):
        harga_per_kg = 6000
        if "Express" in self.__layanan: harga_per_kg = 9000
        elif "Kilat" in self.__layanan: harga_per_kg = 12000
        
        subtotal = self.__berat * harga_per_kg
        
        # Diskon Member 10%
        if self.__is_member:
            subtotal = subtotal * 0.9
            
        return subtotal

    # Setter update status
    def set_status(self, status_baru):
        self.__status = status_baru

    # Getter (Modul 6)
    def get_info_baris(self):
        member_tag = "[MEMBER]" if self.__is_member else ""
        return f"#{self.__id} | {self.__nama} {member_tag} | {self.__layanan} | Status: {self.__status}"

    def get_struk_text(self):
        return (f"=== NOTA LAUNDRY ===\n"
                f"ID Order  : {self.__id}\n"
                f"Tanggal   : {self.__waktu_masuk.strftime('%d/%m/%Y %H:%M')}\n"
                f"Pelanggan : {self.__nama}\n"
                f"Layanan   : {self.__layanan} ({self.__berat} Kg)\n"
                f"Status    : {self.__status}\n"
                f"Estimasi  : {self.__estimasi_keluar.strftime('%d/%m/%Y %H:%M')}\n"
                f"--------------------\n"
                f"TOTAL BAYAR: Rp {self.__total_harga:,.0f}\n"
                f"====================")
    
    def get_id(self): return self.__id

# =========================================================
# [MODUL 8] GUI & MAIN LOGIC (CONTROLLER)
# =========================================================
class LaundryProApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Setup Window
        self.title("Sistem Manajemen Laundry Pro")
        self.geometry("1100x650")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # [FITUR TAMBAHAN] Konfirmasi Keluar
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # [MODUL 7] Data Structures
        self.antrian_cuci = deque()  # QUEUE (FIFO)
        self.rak_ambil = []          # STACK
        self.id_counter = 100

        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # === PANEL KIRI: INPUT ORDER ===
        self.panel_input = ctk.CTkFrame(self, width=300, corner_radius=0)
        self.panel_input.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.panel_input, text="INPUT ORDER", font=("Arial", 20, "bold")).pack(pady=(30, 20))

        self.input_nama = ctk.CTkEntry(self.panel_input, placeholder_text="Nama Pelanggan")
        self.input_nama.pack(fill="x", padx=20, pady=5)

        self.input_berat = ctk.CTkEntry(self.panel_input, placeholder_text="Berat (Kg)")
        self.input_berat.pack(fill="x", padx=20, pady=5)

        self.combo_layanan = ctk.CTkComboBox(self.panel_input, values=["Reguler (2 Hari) Rp6000/kg", "Express (1 Hari) Rp9000/kg", "Kilat (6 Jam) Rp12000/kg"])
        self.combo_layanan.pack(fill="x", padx=20, pady=10)

        self.chk_member = ctk.CTkCheckBox(self.panel_input, text="Member (Diskon 10%)")
        self.chk_member.pack(anchor="w", padx=20, pady=5)

        ctk.CTkButton(self.panel_input, text="SIMPAN ORDER (+)", height=40, fg_color="#2ecc71", hover_color="#27ae60",
                      command=self.aksi_tambah).pack(fill="x", padx=20, pady=20)

        # === PANEL TENGAH: DASHBOARD STATUS ===
        self.panel_dash = ctk.CTkFrame(self, fg_color="transparent")
        self.panel_dash.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.lbl_stats = ctk.CTkLabel(self.panel_dash, text="STATUS OPERASIONAL", font=("Arial", 24, "bold"))
        self.lbl_stats.pack(anchor="w")

        self.frame_lists = ctk.CTkFrame(self.panel_dash, fg_color="transparent")
        self.frame_lists.pack(fill="both", expand=True, pady=10)

        # --- KOLOM 1: SEDANG DICUCI (QUEUE) ---
        self.frame_queue = ctk.CTkFrame(self.frame_lists)
        self.frame_queue.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        ctk.CTkLabel(self.frame_queue, text="⏳ SEDANG DICUCI ", text_color="#f39c12", font=("Arial", 14, "bold")).pack(pady=10)
        self.txt_queue = ctk.CTkTextbox(self.frame_queue, state="disabled")
        self.txt_queue.pack(fill="both", expand=True, padx=5, pady=5)
        
        ctk.CTkButton(self.frame_queue, text="SELESAI CUCI (Next) ➤", fg_color="#e67e22", 
                      command=self.aksi_selesai_cuci).pack(fill="x", padx=5, pady=5)

        # --- KOLOM 2: SIAP AMBIL (STACK) ---
        self.frame_stack = ctk.CTkFrame(self.frame_lists)
        self.frame_stack.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        ctk.CTkLabel(self.frame_stack, text="✅ SIAP AMBIL ", text_color="#27ae60", font=("Arial", 14, "bold")).pack(pady=10)
        self.txt_stack = ctk.CTkTextbox(self.frame_stack, state="disabled")
        self.txt_stack.pack(fill="both", expand=True, padx=5, pady=5)

        ctk.CTkButton(self.frame_stack, text="🖨️ AMBIL & CETAK STRUK", fg_color="#2980b9", 
                      command=self.aksi_ambil_struk).pack(fill="x", padx=5, pady=5)

    # =========================================================
    # LOGIC FUNCTIONS (MODUL 2, 3, 4)
    # =========================================================
    def aksi_tambah(self):
        # [MODUL 2] Validasi Input
        if not self.input_nama.get() or not self.input_berat.get():
            messagebox.showwarning("Error", "Data tidak lengkap!")
            return
        
        try:
            berat = float(self.input_berat.get())
            # Validasi Berat Negatif
            if berat <= 0:
                messagebox.showerror("Error", "Berat tidak boleh nol atau negatif!")
                return
        except ValueError:
            messagebox.showerror("Error", "Berat harus angka!")
            return

        self.id_counter += 1
        
        # [MODUL 5] Buat Objek Order
        order_baru = OrderCucian(
            self.id_counter, 
            self.input_nama.get(), 
            berat, 
            self.combo_layanan.get(), 
            self.chk_member.get()
        )

        # [MODUL 7] Masukkan ke Queue (Antrian Cuci)
        self.antrian_cuci.append(order_baru)
        
        self.refresh_display()
        self.input_nama.delete(0, "end")
        self.input_berat.delete(0, "end")
        messagebox.showinfo("Sukses", f"Order #{self.id_counter} masuk antrian!")

    def aksi_selesai_cuci(self):
        if not self.antrian_cuci:
            messagebox.showinfo("Info", "Tidak ada cucian yang sedang diproses.")
            return

        order = self.antrian_cuci.popleft() # Keluar dari Queue (FIFO)
        order.set_status("Siap Ambil")      # Update Status
        self.rak_ambil.append(order)        # Masuk ke Stack (Rak)
        
        self.refresh_display()
        messagebox.showinfo("Update", f"Order #{order.get_id()} selesai dicuci!")

    def aksi_ambil_struk(self):
        if not self.rak_ambil:
            messagebox.showinfo("Info", "Rak pengambilan kosong.")
            return

        # [MODUL 7] Ambil dari Stack (LIFO)
        order_diambil = self.rak_ambil.pop() 
        order_diambil.set_status("Selesai/Diambil")
        
        self.refresh_display()
        self.tampilkan_struk(order_diambil)

    def tampilkan_struk(self, order):
        # [MODUL 8] Toplevel Window untuk Struk
        window_struk = ctk.CTkToplevel(self)
        window_struk.title("Cetak Struk")
        window_struk.geometry("400x450")
        window_struk.grab_set()

        ctk.CTkLabel(window_struk, text="PREVIEW STRUK", font=("Arial", 16, "bold")).pack(pady=10)
        
        text_area = ctk.CTkTextbox(window_struk, width=350, height=250)
        text_area.pack(pady=10)
        text_area.insert("0.0", order.get_struk_text())
        text_area.configure(state="disabled")

    
        ctk.CTkButton(window_struk, text="Tutup", fg_color="gray", command=window_struk.destroy).pack(pady=5)

    def refresh_display(self):
        # [MODUL 3] Perulangan update tampilan
        self.txt_queue.configure(state="normal")
        self.txt_queue.delete("0.0", "end")
        for order in self.antrian_cuci:
            self.txt_queue.insert("end", order.get_info_baris() + "\n\n")
        self.txt_queue.configure(state="disabled")

        self.txt_stack.configure(state="normal")
        self.txt_stack.delete("0.0", "end")
        for order in reversed(self.rak_ambil):
            self.txt_stack.insert("end", order.get_info_baris() + "\n\n")
        self.txt_stack.configure(state="disabled")

    # [FITUR BARU] Konfirmasi Keluar
    def on_closing(self):
        if messagebox.askokcancel("Keluar", "Yakin ingin keluar? Data antrian akan hilang (Reset)."):
            self.destroy()

if __name__ == "__main__":
    app = LaundryProApp()
    app.mainloop()