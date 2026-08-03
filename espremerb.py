import os
import json
import queue
import threading
from pathlib import Path

import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
from markitdown import MarkItDown

CONFIG_PATH = Path(os.environ["APPDATA"]) / "EspremeRB" / "config.json"
ACCEPTED_EXT = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".html", ".htm", ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp",
    ".zip", ".txt", ".csv", ".json", ".xml",
}

# ── Press palette ──────────────────────────────────────────────────────
BG        = "#14150E"   # gabinete (fundo)
SURFACE   = "#1F2117"   # painéis
SURFACE2  = "#2A2C20"   # bisel / sulcos
BEZEL     = "#34362A"   # borda iluminada do bisel
LIME      = "#BEF441"
LIME_HI   = "#A6DB28"   # lábio/sombra do botão físico (lime mais escuro)
TEXT      = "#F1F3E4"
MUTED     = "#8C907A"
ERR       = "#FF6F61"

# Visor LCD (zona de drop como display retroiluminado)
LCD_BG    = "#0B1206"
LCD_LINE  = "#3A4A20"   # borda apagada do visor
LCD_TEXT  = "#CDEB8E"   # fósforo verde

DISPLAY = "Segoe UI Black"
BODY    = "Segoe UI"
SEMI    = "Segoe UI Semibold"
MONO    = "Cascadia Code"

WIN_H = 412   # altura fixa da janela (sem fila)

# Botão de prensa: quanto o topo "afunda" ao clicar.
PRESS_LIP = 5

ctk.set_appearance_mode("dark")
# Desliga o re-scaling automático de DPI da CustomTkinter. Esse mecanismo
# pisca as janelas para alpha=0.15 e restaura para 1.0; quando uma CTkToplevel
# nova ainda não está mapeada, a restauração falha e a janela fica "quase
# transparente". Desativar elimina o bug.
ctk.deactivate_automatic_dpi_awareness()


def default_output_dir():
    return str(Path(__file__).parent / "output")


def load_config():
    try:
        if CONFIG_PATH.exists():
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {"output_folder": default_output_dir()}


def save_config(cfg):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


def convert_worker(files, output_dir, q):
    md = MarkItDown()
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    for filepath in files:
        try:
            result = md.convert(str(filepath))
            out = Path(output_dir) / (Path(filepath).stem + ".md")
            out.write_text(result.text_content, encoding="utf-8")
            q.put(("ok", str(filepath), str(out)))
        except Exception as e:
            q.put(("err", str(filepath), str(e)))
    q.put(("done", None, None))


class App(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()
        self.title("EspremeRB")
        # Altura fixa (estilo Hamachi): janela não redimensiona.
        self.geometry(f"320x{WIN_H}")
        self.resizable(False, False)
        self.configure(bg=BG)

        self.cfg = load_config()
        self.files = []
        self.q = queue.Queue()
        self.converting = False

        self._build_ui()

    def f(self, size, family=BODY, weight="normal"):
        return ctk.CTkFont(family=family, size=size, weight=weight)

    def _build_ui(self):
        root = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        root.pack(fill="both", expand=True)

        PAD = 14

        # ── Faceplate do aparelho: logo + LED de status ───────────────
        head = ctk.CTkFrame(root, fg_color="transparent")
        head.pack(fill="x", padx=PAD, pady=(10, 2))

        ctk.CTkLabel(head, text="ESPREME", font=self.f(20, DISPLAY),
                     text_color=TEXT).pack(side="left")
        ctk.CTkLabel(head, text="RB", font=self.f(20, DISPLAY),
                     text_color=LIME).pack(side="left")

        status_pod = ctk.CTkFrame(head, fg_color="transparent")
        status_pod.pack(side="right")
        self.led = ctk.CTkLabel(status_pod, text="●", font=self.f(12, BODY),
                                text_color=LIME)
        self.led.pack(side="left", padx=(0, 4))
        self.dev_status = ctk.CTkLabel(status_pod, text="PRONTO",
                                       font=self.f(9, SEMI), text_color=MUTED)
        self.dev_status.pack(side="left")

        ctk.CTkLabel(
            root,
            text="Espreme documentos em Markdown — menos tokens, mais Claude.",
            font=self.f(10, BODY), text_color=MUTED, anchor="w",
            wraplength=292, justify="left",
        ).pack(fill="x", padx=PAD, pady=(0, 6))

        # ── Visor LCD (drop zone como display recessado) ──────────────
        bezel = ctk.CTkFrame(root, corner_radius=12, fg_color=SURFACE2,
                             border_width=1, border_color=BEZEL)
        bezel.pack(fill="x", padx=PAD, pady=(0, 6))

        self.drop_frame = ctk.CTkFrame(
            bezel, corner_radius=8, fg_color=LCD_BG,
            border_width=1, border_color=LCD_LINE, height=104,
        )
        self.drop_frame.pack(fill="both", padx=5, pady=5)
        self.drop_frame.pack_propagate(False)

        self.drop_hint = ctk.CTkLabel(
            self.drop_frame, text="pdf · docx · xlsx · png · zip …",
            font=self.f(8, MONO), text_color=LCD_LINE,
        )
        self.drop_hint.pack(side="bottom", pady=(0, 7))

        self.drop_icon = ctk.CTkLabel(
            self.drop_frame, text="⤓", font=self.f(24, DISPLAY),
            text_color=LIME,
        )
        self.drop_icon.pack(expand=True, pady=(10, 0))

        self.drop_label = ctk.CTkLabel(
            self.drop_frame,
            text="ARRASTE ARQUIVOS\nou clique para abrir",
            font=self.f(11, SEMI), text_color=LCD_TEXT, justify="center",
        )
        self.drop_label.pack(expand=True, pady=(0, 4))

        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind("<<Drop>>", self._on_drop)
        for w in (self.drop_frame, self.drop_icon, self.drop_label, self.drop_hint):
            w.bind("<Button-1>", lambda e: self._pick_files())
            w.bind("<Enter>", lambda e: self.drop_frame.configure(border_color=LIME))
            w.bind("<Leave>", lambda e: self.drop_frame.configure(border_color=LCD_LINE))

        # ── Local de salvamento ───────────────────────────────────────
        self.out_row = ctk.CTkFrame(root, fg_color="transparent")
        self.out_row.pack(fill="x", padx=PAD, pady=(0, 2))
        out_row = self.out_row

        ctk.CTkLabel(out_row, text="SALVAR ▸", font=self.f(9, SEMI),
                     text_color=MUTED).pack(side="left", padx=(2, 6))

        self.out_var = ctk.StringVar(value=self.cfg.get("output_folder", default_output_dir()))
        self.out_entry = ctk.CTkEntry(
            out_row, textvariable=self.out_var, font=self.f(11, MONO),
            height=28, fg_color=SURFACE2, border_width=0, text_color=TEXT,
        )
        self.out_entry.pack(side="left", fill="x", expand=True, padx=(0, 4))

        ctk.CTkButton(
            out_row, text="⋯", width=30, height=28,
            font=self.f(14, SEMI), fg_color=SURFACE2, hover_color=BEZEL,
            text_color=TEXT, command=self._pick_folder,
        ).pack(side="left", padx=(0, 3))
        ctk.CTkButton(
            out_row, text="↗", width=30, height=28,
            font=self.f(13, SEMI), fg_color=SURFACE2, hover_color=BEZEL,
            text_color=TEXT, command=self._open_output,
        ).pack(side="left")

        # ── Botão de prensa (assinatura): base = lábio, botão afunda ──
        self.press_base = ctk.CTkFrame(root, fg_color=LIME_HI, corner_radius=14,
                                       height=54)
        self.press_base.pack(fill="x", padx=PAD, pady=(8, 2))
        self.press_base.pack_propagate(False)

        self.convert_btn = ctk.CTkButton(
            self.press_base, text="⏻  ESPREMER", font=self.f(15, DISPLAY),
            corner_radius=12, fg_color=LIME, hover_color=LIME_HI,
            text_color=BG, command=self._start_convert,
        )
        self.convert_btn.pack(fill="both", expand=True, padx=0, pady=(0, PRESS_LIP))
        self.convert_btn.bind("<ButtonPress-1>", self._press_down)
        self.convert_btn.bind("<ButtonRelease-1>", self._press_up)

        self.clear_btn = ctk.CTkButton(
            root, text="limpar", font=self.f(10, SEMI),
            height=20, fg_color="transparent", hover_color=SURFACE,
            text_color=MUTED, command=self._clear,
        )
        self.clear_btn.pack(pady=(0, 2))

        # ── Progresso + log ───────────────────────────────────────────
        prog_row = ctk.CTkFrame(root, fg_color="transparent")
        prog_row.pack(fill="x", padx=PAD, pady=(0, 2))

        self.progress_bar = ctk.CTkProgressBar(
            prog_row, height=6, corner_radius=3,
            fg_color=SURFACE2, progress_color=LIME,
        )
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(
            prog_row, text="0 / 0", font=self.f(11, MONO),
            text_color=MUTED, width=44,
        )
        self.progress_label.pack(side="left")

        self.status_box = ctk.CTkTextbox(
            root, height=58, font=self.f(10, MONO),
            fg_color=SURFACE, text_color=TEXT, border_width=0, corner_radius=8,
        )
        self.status_box.pack(fill="x", padx=PAD, pady=(2, 10))
        self.status_box.configure(state="disabled")

    # ── feedback físico do botão ──────────────────────────────────────
    def _press_down(self, _event=None):
        if self.converting:
            return
        # botão desliza pra baixo: cobre o lábio no topo → parece afundado
        self.convert_btn.pack_configure(pady=(PRESS_LIP, 0))

    def _press_up(self, _event=None):
        if self.converting:
            return
        self.convert_btn.pack_configure(pady=(0, PRESS_LIP))

    # ── file handling ─────────────────────────────────────────────────
    def _on_drop(self, event):
        paths = self.tk.splitlist(event.data)
        self.files = [p.strip() for p in paths if Path(p.strip()).suffix.lower() in ACCEPTED_EXT]
        self._refresh_file_list()

    def _pick_files(self):
        from tkinter import filedialog
        ext_list = " ".join(f"*{e}" for e in sorted(ACCEPTED_EXT))
        paths = filedialog.askopenfilenames(
            title="Selecionar arquivos",
            filetypes=[("Formatos suportados", ext_list), ("Todos os arquivos", "*.*")],
        )
        if paths:
            self.files = list(paths)
        self._refresh_file_list()

    def _pick_folder(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Pasta de saída", initialdir=self.out_var.get())
        if folder:
            self.out_var.set(folder)
            self.cfg["output_folder"] = folder
            save_config(self.cfg)

    def _open_output(self):
        path = self.out_var.get().strip()
        Path(path).mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(path)
        except Exception as e:
            self._log(f"✗  Não abriu a pasta: {e}")

    def _refresh_file_list(self):
        n = len(self.files)
        if n == 1:
            self.drop_label.configure(text=f"{Path(self.files[0]).name}\nclique para trocar")
            self.convert_btn.configure(text="⏻  ESPREMER  1")
        elif n:
            self.drop_label.configure(text=f"{n} ARQUIVOS\nclique para adicionar")
            self.convert_btn.configure(text=f"⏻  ESPREMER  {n}")
        else:
            self.drop_label.configure(text="ARRASTE ARQUIVOS\nou clique para abrir")
            self.convert_btn.configure(text="⏻  ESPREMER")

    def _clear(self):
        self.files.clear()
        self._refresh_file_list()
        self._log_clear()
        self.progress_bar.set(0)
        self.progress_label.configure(text="0 / 0")

    # ── log ───────────────────────────────────────────────────────────
    def _log(self, text):
        self.status_box.configure(state="normal")
        self.status_box.insert("end", text + "\n")
        self.status_box.see("end")
        self.status_box.configure(state="disabled")

    def _log_clear(self):
        self.status_box.configure(state="normal")
        self.status_box.delete("1.0", "end")
        self.status_box.configure(state="disabled")

    # ── convert ───────────────────────────────────────────────────────
    def _start_convert(self):
        if self.converting:
            return
        if not self.files:
            self._log("⚠  Nenhum arquivo. Arraste um arquivo primeiro.")
            return
        out_dir = self.out_var.get().strip()
        if not out_dir:
            self._log("⚠  Escolha uma pasta de saída.")
            return

        self.cfg["output_folder"] = out_dir
        save_config(self.cfg)

        self.converting = True
        self.convert_btn.pack_configure(pady=(0, PRESS_LIP))
        self.convert_btn.configure(state="disabled", text="⏻  ESPREMENDO…", fg_color=LIME_HI)
        self.led.configure(text_color=ERR)
        self.dev_status.configure(text="ESPREMENDO", text_color=LIME)
        self._log_clear()
        self._log(f"Convertendo {len(self.files)} arquivo(s)…\n")

        self._total = len(self.files)
        self._done_count = 0
        self.progress_bar.set(0)
        self.progress_label.configure(text=f"0 / {self._total}")

        t = threading.Thread(target=convert_worker, args=(list(self.files), out_dir, self.q), daemon=True)
        t.start()
        self.after(100, self._poll_queue)

    def _poll_queue(self):
        try:
            while True:
                kind, src, info = self.q.get_nowait()
                if kind == "ok":
                    self._done_count += 1
                    self._log(f"✓  {Path(src).name}  →  {Path(info).name}")
                elif kind == "err":
                    self._done_count += 1
                    self._log(f"✗  {Path(src).name}  →  ERRO: {info}")
                if kind in ("ok", "err"):
                    self.progress_bar.set(self._done_count / self._total)
                    self.progress_label.configure(text=f"{self._done_count} / {self._total}")
                elif kind == "done":
                    self._log(f"\nConcluído: {self._done_count} / {self._total}")
                    self.converting = False
                    self.led.configure(text_color=LIME)
                    self.dev_status.configure(text="PRONTO", text_color=MUTED)
                    self.convert_btn.configure(
                        state="normal", fg_color=LIME,
                        text=f"⏻  ESPREMER  {len(self.files)}" if self.files else "⏻  ESPREMER",
                    )
                    self._show_done_popup()
                    return
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    def _show_done_popup(self):
        out_dir = self.out_var.get().strip()
        pop = ctk.CTkToplevel(self)
        pop.title("ESPREMIDO!")
        pop.resizable(False, False)
        pop.configure(fg_color=BG)
        # transient: popup fica sempre à frente da janela-mãe (corrige "atrás").
        pop.transient(self)

        # center before grab so geometry lands correctly
        self.update_idletasks()
        pw, ph = 320, 210
        x = self.winfo_x() + (self.winfo_width() - pw) // 2
        y = self.winfo_y() + (self.winfo_height() - ph) // 2
        pop.geometry(f"{pw}x{ph}+{x}+{y}")

        # garante opacidade total (defesa extra contra o bug de alpha da ctk)
        pop.attributes("-alpha", 1.0)
        self.attributes("-alpha", 1.0)

        def _raise():
            # topmost fica ligado enquanto o popup existir; só desliga no close_pop.
            # (antes soltava após 300ms e o popup podia cair atrás da janela-mãe)
            pop.deiconify()
            pop.lift()
            pop.attributes("-topmost", True)
            pop.focus_force()
            pop.grab_set()

        # delay deixa o popup mapear antes de elevar/grab — evita ghost/atrás.
        pop.after(50, _raise)

        def close_pop():
            try:
                pop.grab_release()
            except Exception:
                pass
            pop.destroy()
            self._clear()
            self.lift()
            self.focus_force()

        pop.protocol("WM_DELETE_WINDOW", close_pop)

        ctk.CTkLabel(
            pop, text="ESPREMIDO!", font=self.f(30, DISPLAY),
            text_color=LIME,
        ).pack(pady=(22, 4))

        ctk.CTkLabel(
            pop, text=f"{self._done_count} arquivo(s) convertido(s)",
            font=self.f(12, BODY), text_color=MUTED,
        ).pack(pady=(0, 14))

        ctk.CTkButton(
            pop, text="CONCLUIR", font=self.f(15, DISPLAY),
            height=44, corner_radius=10,
            fg_color=LIME, hover_color=LIME_HI, text_color=BG,
            command=close_pop,
        ).pack(fill="x", padx=32, pady=(0, 8))

        def open_and_close():
            Path(out_dir).mkdir(parents=True, exist_ok=True)
            try:
                os.startfile(out_dir)
            except Exception as e:
                self._log(f"✗  Não abriu a pasta: {e}")
            close_pop()

        ctk.CTkButton(
            pop, text="Abrir local do arquivo", font=self.f(11, SEMI),
            height=28, corner_radius=8,
            fg_color=SURFACE2, hover_color=BEZEL, text_color=TEXT,
            command=open_and_close,
        ).pack(fill="x", padx=32)


if __name__ == "__main__":
    app = App()
    app.mainloop()
