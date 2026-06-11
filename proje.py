import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import datetime
import json
import os

ctk.set_appearance_mode("Dark")  
ctk.set_default_color_theme("blue")  

class ButceUygulamasi(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Butce Yonetim Sistemi v6.0")
        self.geometry("1100x700")

        self.dosya_adi = "butce_verileri.json"
        self.kayitlar = []
        self.verileri_yukle() 

        self.grafik_alani = None
        self.arayuzu_kur()
        self.tabloyu_guncelle() 

    def verileri_yukle(self): # YİĞİT SAYAR
        if os.path.exists(self.dosya_adi):
            with open(self.dosya_adi, "r", encoding="utf-8") as dosya:
                self.kayitlar = json.load(dosya)
        else:
            self.kayitlar = []

    def verileri_kaydet(self): # YİĞİT SAYAR
        with open(self.dosya_adi, "w", encoding="utf-8") as dosya:
            json.dump(self.kayitlar, dosya, indent=4)

    def arayuzu_kur(self):  # ORTAK KOD
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sol_panel = ctk.CTkFrame(self, width=280)
        self.sol_panel.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sol_panel, text="BUTCE PANELI", font=("Arial", 22, "bold")).pack(pady=30)

        self.secim_turu = ctk.CTkOptionMenu(self.sol_panel, values=["Gelir", "Gider"])
        self.secim_turu.pack(pady=10, padx=20, fill="x")

        self.secim_kategori = ctk.CTkComboBox(self.sol_panel, values=["Maas", "Market", "Kira", "Fatura", "Eglence", "Ulasim"])
        self.secim_kategori.set("Kategori Sec")
        self.secim_kategori.pack(pady=10, padx=20, fill="x")

        self.giris_tutar = ctk.CTkEntry(self.sol_panel, placeholder_text="Tutar (TL)")
        self.giris_tutar.pack(pady=10, padx=20, fill="x")

        ctk.CTkButton(self.sol_panel, text="Kaydet", command=self.yeni_kayit_ekle).pack(pady=20, padx=20, fill="x")

        self.hata_label = ctk.CTkLabel(self.sol_panel, text="", text_color="#f43f5e", wraplength=220, font=("Arial", 12))
        self.hata_label.pack(pady=(0, 10), padx=20)

        ctk.CTkLabel(self.sol_panel, text="ANALIZLER", font=("Arial", 14, "bold")).pack(pady=(30, 10))
        ctk.CTkButton(self.sol_panel, text="1. Anlik Analiz", command=self.anlik_grafik_ciz).pack(pady=5, padx=20, fill="x")
        ctk.CTkButton(self.sol_panel, text="2. Aylik Analiz", command=self.aylik_grafik_ciz).pack(pady=5, padx=20, fill="x")
        ctk.CTkButton(self.sol_panel, text="3. Yillik Analiz", command=self.yillik_grafik_ciz).pack(pady=5, padx=20, fill="x")

        self.sag_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.sag_panel.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        self.sekmeler = ctk.CTkTabview(self.sag_panel)
        self.sekmeler.pack(fill="both", expand=True)
        self.sekmeler.add("Islem Gecmisi")
        self.sekmeler.add("Grafikler")

        self.tablo_alani = ctk.CTkScrollableFrame(self.sekmeler.tab("Islem Gecmisi"))
        self.tablo_alani.pack(fill="both", expand=True, padx=10, pady=10)

        self.cizim_alani = ctk.CTkFrame(self.sekmeler.tab("Grafikler"))
        self.cizim_alani.pack(fill="both", expand=True, padx=10, pady=10)

    def tabloyu_guncelle(self):  # ORTAK KOD
        for yazi in self.tablo_alani.winfo_children():
            yazi.destroy()

        for sira, kayit in enumerate(self.kayitlar):
            satir = ctk.CTkFrame(self.tablo_alani)
            satir.pack(fill="x", pady=2)

            renk = "#10b981" if kayit["tur"] == "Gelir" else "#f43f5e"
            ctk.CTkLabel(satir, text=kayit["tarih"], width=120).pack(side="left")
            ctk.CTkLabel(satir, text=kayit["tur"], width=80, text_color=renk).pack(side="left")
            ctk.CTkLabel(satir, text=kayit["kategori"], width=150).pack(side="left")
            ctk.CTkLabel(satir, text=f"{kayit['miktar']} TL", width=100).pack(side="left")
            
            ctk.CTkButton(satir, text="Sil", width=60, fg_color="red", command=lambda i=sira: self.veriyi_sil(i)).pack(side="right", padx=10)

    def grafigi_temizle(self):  # ORTAK KOD
        if self.grafik_alani:
            self.grafik_alani.get_tk_widget().destroy()
        plt.close('all')

    def hata_goster(self, mesaj):  # YİĞİT SAYAR
        self.hata_label.configure(text=f"⚠️ {mesaj}")
        self.after(3000, lambda: self.hata_label.configure(text=""))

    def yeni_kayit_ekle(self):  # YİĞİT SAYAR
        try:
            alinan_tutar = float(self.giris_tutar.get())
            alinan_kategori = self.secim_kategori.get()
            alinan_tur = self.secim_turu.get()

            if alinan_kategori == "Kategori Sec" or alinan_kategori == "":
                self.hata_goster("Lütfen bir kategori seçin!")
                return

            if alinan_tutar <= 0:
                self.hata_goster("Tutar sıfırdan büyük olmalıdır!")
                return

            bugun = datetime.date.today().strftime("%Y-%m-%d")

            yeni_veri = {"tarih": bugun, "tur": alinan_tur, "kategori": alinan_kategori, "miktar": alinan_tutar}
            self.kayitlar.append(yeni_veri)
            self.verileri_kaydet()

            self.hata_label.configure(text="")
            self.giris_tutar.delete(0, 'end')
            self.tabloyu_guncelle()
            self.sekmeler.set("Islem Gecmisi")

        except ValueError:
            self.hata_goster("Tutar kısmına sadece sayı girin!")

    def veriyi_sil(self, sira_numarasi):  # YİĞİT SAYAR
        del self.kayitlar[sira_numarasi]
        self.verileri_kaydet()
        self.tabloyu_guncelle()
        self.grafigi_temizle()

    def aylik_grafik_ciz(self):  # HÜSEYİN EREN ALACA
        self.grafigi_temizle()
        self.sekmeler.set("Grafikler")

        tablo = pd.DataFrame(self.kayitlar)
        if tablo.empty: return

        tablo['tarih'] = pd.to_datetime(tablo['tarih'])
        en_guncel_yil = tablo['tarih'].dt.year.max()
        bu_yilin_verileri = tablo[tablo['tarih'].dt.year == en_guncel_yil]

        fig, ax = plt.subplots(figsize=(8, 5), facecolor='#0f172a')
        ax.set_facecolor('#0f172a')
        
        if not bu_yilin_verileri.empty:
            ozet_tablo = bu_yilin_verileri.pivot_table(index=bu_yilin_verileri['tarih'].dt.month, columns='kategori', values='miktar', aggfunc='sum').fillna(0)
            ozet_tablo.plot(kind='bar', ax=ax, width=0.8)
            
            for sutunlar in ax.containers:
                etiketler = [f"{v.get_height():.0f}" if v.get_height() > 0 else "" for v in sutunlar]
                ax.bar_label(sutunlar, labels=etiketler, color='white', padding=3)
            
            ax.set_title(f"Aylik Analiz (Yil: {en_guncel_yil})", color='w')
            ax.tick_params(colors='w', rotation=0)

        self.grafik_alani = FigureCanvasTkAgg(fig, master=self.cizim_alani)
        self.grafik_alani.draw()
        self.grafik_alani.get_tk_widget().pack(fill="both", expand=True)

    def yillik_grafik_ciz(self):  # YUSUF ALBAYRAK
        self.grafigi_temizle()
        self.sekmeler.set("Grafikler")

        tablo = pd.DataFrame(self.kayitlar)
        if tablo.empty: return

        tablo['tarih'] = pd.to_datetime(tablo['tarih'])
        farkli_yillar = tablo['tarih'].dt.year.unique() 

        fig, ax = plt.subplots(figsize=(8, 5), facecolor='#0f172a')
        ax.set_facecolor('#0f172a')
        
        if len(farkli_yillar) < 2:
            ax.text(0.5, 0.5, "Yillik analiz icin en az 2 farkli yilin verisi gereklidir.", color='red', ha='center', fontsize=12)
        else:
            ozet_tablo = tablo.pivot_table(index=tablo['tarih'].dt.year, columns='kategori', values='miktar', aggfunc='sum').fillna(0)
            ozet_tablo.plot(kind='bar', ax=ax, width=0.8)
            
            for sutunlar in ax.containers:
                etiketler = [f"{v.get_height():.0f}" if v.get_height() > 0 else "" for v in sutunlar]
                ax.bar_label(sutunlar, labels=etiketler, color='white', padding=3)
            
            ax.set_title("Yillar Arasi Butce Karsilastirmasi", color='w')
            ax.tick_params(colors='w', rotation=0)

        self.grafik_alani = FigureCanvasTkAgg(fig, master=self.cizim_alani)
        self.grafik_alani.draw()
        self.grafik_alani.get_tk_widget().pack(fill="both", expand=True)

    def anlik_grafik_ciz(self):  # YUSUF ALBAYRAK
        self.grafigi_temizle()
        self.sekmeler.set("Grafikler")

        tablo = pd.DataFrame(self.kayitlar)
        if tablo.empty: return
        
       
        tablo['tarih'] = pd.to_datetime(tablo['tarih'])
        en_guncel_yil = tablo['tarih'].dt.year.max()
        en_guncel_ay = tablo[tablo['tarih'].dt.year == en_guncel_yil]['tarih'].dt.month.max()
        
        
        son_ay_verileri = tablo[(tablo['tarih'].dt.year == en_guncel_yil) & (tablo['tarih'].dt.month == en_guncel_ay)]
        
        giderler = son_ay_verileri[son_ay_verileri["tur"] == "Gider"].groupby("kategori")["miktar"].sum()

        fig, ax = plt.subplots(figsize=(8, 5), facecolor='#0f172a')
        if not giderler.empty:
            ax.pie(giderler, labels=giderler.index, autopct='%1.1f%%', textprops={'color':"w"})
            ax.set_title(f"Anlik Gider Oranlari ({en_guncel_ay}/{en_guncel_yil})", color='w')
        else:
            ax.text(0.5, 0.5, "Bu ay icin gider kaydi bulunmuyor.", color='red', ha='center', fontsize=12)
            ax.axis('off')

        self.grafik_alani = FigureCanvasTkAgg(fig, master=self.cizim_alani)
        self.grafik_alani.draw()
        self.grafik_alani.get_tk_widget().pack(fill="both", expand=True)

if __name__ == "__main__":
    uygulama = ButceUygulamasi()
    uygulama.mainloop()     