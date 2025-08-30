# app_gui.py

import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, ttk
import threading
from core_logic import processar_arquivos

class AppGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Organizador de Arquivos v1.0")
        self.geometry("700x500")

        # Variáveis de estado
        self.pasta_origem = tk.StringVar()
        self.pasta_destino = tk.StringVar()
        self.apenas_duplicatas = tk.BooleanVar()

        # --- Layout ---
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Seleção de Pastas
        origem_frame = self._criar_frame_selecao(main_frame, "Pasta de Origem:", self.pasta_origem)
        origem_frame.pack(fill="x", pady=5)
        
        destino_frame = self._criar_frame_selecao(main_frame, "Pasta de Destino:", self.pasta_destino)
        destino_frame.pack(fill="x", pady=5)

        # Opções
        opcoes_frame = ttk.LabelFrame(main_frame, text="Opções", padding="10")
        opcoes_frame.pack(fill="x", pady=10)
        
        check_duplicatas = ttk.Checkbutton(
            opcoes_frame,
            text="Apenas encontrar e mover duplicatas (não renomeia nem organiza o resto)",
            variable=self.apenas_duplicatas
        )
        check_duplicatas.pack(anchor="w")

        # Botão de Ação
        self.btn_iniciar = ttk.Button(main_frame, text="Iniciar Organização", command=self.iniciar_processo)
        self.btn_iniciar.pack(pady=10, ipady=5)

        # Área de Log
        log_frame = ttk.LabelFrame(main_frame, text="Log de Atividades", padding="10")
        log_frame.pack(fill="both", expand=True)
        
        self.log_area = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, state="disabled")
        self.log_area.pack(fill="both", expand=True)

    def _criar_frame_selecao(self, parent, label_text, var_pasta):
        frame = ttk.Frame(parent)
        label = ttk.Label(frame, text=label_text, width=15)
        label.pack(side="left")
        
        entry = ttk.Entry(frame, textvariable=var_pasta, state="readonly")
        entry.pack(side="left", fill="x", expand=True, padx=5)
        
        button = ttk.Button(frame, text="Selecionar...", command=lambda: self.selecionar_pasta(var_pasta, label_text))
        button.pack(side="left")
        return frame

    def selecionar_pasta(self, var_pasta, title):
        pasta = filedialog.askdirectory(title=f"Selecione a {title}")
        if pasta:
            var_pasta.set(pasta)

    def adicionar_log(self, mensagem):
        self.log_area.configure(state="normal")
        self.log_area.insert(tk.END, mensagem + "\n")
        self.log_area.configure(state="disabled")
        self.log_area.see(tk.END) # Auto-scroll
        self.update_idletasks()

    def iniciar_processo(self):
        origem = self.pasta_origem.get()
        destino = self.pasta_destino.get()

        if not origem or not destino:
            messagebox.showerror("Erro", "Por favor, selecione as pastas de origem e destino.")
            return
        
        if origem == destino:
            messagebox.showerror("Erro", "A pasta de origem e destino não podem ser a mesma.")
            return

        self.btn_iniciar.config(state="disabled", text="Processando...")
        self.log_area.configure(state="normal")
        self.log_area.delete('1.0', tk.END)
        self.log_area.configure(state="disabled")

        # Usamos uma thread para não travar a GUI durante o processamento
        thread = threading.Thread(
            target=processar_arquivos,
            args=(origem, destino, self.apenas_duplicatas.get(), self.adicionar_log),
            daemon=True
        )
        thread.start()
        self.monitorar_thread(thread)

    def monitorar_thread(self, thread):
        if thread.is_alive():
            self.after(100, lambda: self.monitorar_thread(thread))
        else:
            self.btn_iniciar.config(state="normal", text="Iniciar Organização")
            messagebox.showinfo("Concluído", "A operação foi finalizada! Verifique o log para detalhes.")

if __name__ == "__main__":
    app = AppGUI()
    app.mainloop()
