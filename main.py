import tkinter as tk
from tkinter import messagebox, ttk


class CarambolaCounterApp:
    """Aplicacion simple para contar carambolas entre dos jugadores."""

    def __init__(self, root):
        self.root = root
        self.root.title("Contador de Carambolas")
        self.root.geometry("820x540")
        self.root.minsize(720, 480)

        self.scores = [0, 0]
        self.winner_index = None

        self.player_names = [tk.StringVar(value="Jugador 1"), tk.StringVar(value="Jugador 2")]
        self.score_limit = tk.IntVar(value=30)
        self.score_labels = []
        self.player_frames = []

        self._configure_style()
        self._build_layout()
        self._update_screen()

    def _configure_style(self):
        """Define colores y estilos inspirados en una mesa de billar."""
        self.colors = {
            "felt": "#0b5d4b",
            "felt_dark": "#064437",
            "wood": "#6b3f22",
            "gold": "#d8b45f",
            "cream": "#f6ead3",
            "white": "#ffffff",
            "danger": "#b83f3f",
            "success": "#2e8b57",
        }

        self.root.configure(bg=self.colors["felt_dark"])

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TEntry",
            fieldbackground=self.colors["cream"],
            foreground=self.colors["felt_dark"],
            padding=8,
            borderwidth=0,
        )
        style.configure(
            "TSpinbox",
            fieldbackground=self.colors["cream"],
            foreground=self.colors["felt_dark"],
            arrowsize=16,
            padding=6,
        )

    def _build_layout(self):
        header = tk.Frame(self.root, bg=self.colors["felt_dark"], padx=24, pady=18)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Contador de Carambolas",
            bg=self.colors["felt_dark"],
            fg=self.colors["cream"],
            font=("Helvetica Neue", 28, "bold"),
        ).pack(side="left")

        limit_box = tk.Frame(header, bg=self.colors["felt_dark"])
        limit_box.pack(side="right")

        tk.Label(
            limit_box,
            text="Limite",
            bg=self.colors["felt_dark"],
            fg=self.colors["gold"],
            font=("Helvetica Neue", 13, "bold"),
        ).pack(anchor="e")

        limit_spinbox = ttk.Spinbox(
            limit_box,
            from_=1,
            to=999,
            width=6,
            textvariable=self.score_limit,
            command=self._on_limit_change,
            font=("Helvetica Neue", 15, "bold"),
        )
        limit_spinbox.pack(anchor="e", pady=(4, 0))
        limit_spinbox.bind("<KeyRelease>", lambda event: self._on_limit_change())

        self.status_label = tk.Label(
            self.root,
            text="",
            bg=self.colors["felt"],
            fg=self.colors["cream"],
            font=("Helvetica Neue", 17, "bold"),
            padx=16,
            pady=12,
        )
        self.status_label.pack(fill="x", padx=24, pady=(0, 18))

        table = tk.Frame(self.root, bg=self.colors["felt"], padx=18, pady=18)
        table.pack(fill="both", expand=True, padx=24)
        table.columnconfigure(0, weight=1)
        table.columnconfigure(1, weight=1)
        table.rowconfigure(0, weight=1)

        for index in range(2):
            player_frame = self._create_player_panel(table, index)
            player_frame.grid(row=0, column=index, sticky="nsew", padx=10)
            self.player_frames.append(player_frame)

        footer = tk.Frame(self.root, bg=self.colors["felt_dark"], padx=24, pady=18)
        footer.pack(fill="x")

        self.reset_button = tk.Button(
            footer,
            text="Reiniciar partida",
            command=self.reset_game,
            bg=self.colors["wood"],
            fg=self.colors["cream"],
            activebackground=self.colors["gold"],
            activeforeground=self.colors["felt_dark"],
            relief="flat",
            padx=20,
            pady=12,
            font=("Helvetica Neue", 14, "bold"),
            cursor="hand2",
        )
        self.reset_button.pack(side="right")

    def _create_player_panel(self, parent, index):
        panel = tk.Frame(
            parent,
            bg=self.colors["cream"],
            highlightbackground=self.colors["wood"],
            highlightthickness=4,
            padx=18,
            pady=18,
        )

        name_entry = ttk.Entry(
            panel,
            textvariable=self.player_names[index],
            justify="center",
            font=("Helvetica Neue", 18, "bold"),
        )
        name_entry.pack(fill="x", pady=(0, 18))
        name_entry.bind("<KeyRelease>", lambda event: self._update_screen())

        score_label = tk.Label(
            panel,
            text="0",
            bg=self.colors["cream"],
            fg=self.colors["felt_dark"],
            font=("Helvetica Neue", 88, "bold"),
        )
        score_label.pack(expand=True)
        self.score_labels.append(score_label)

        button_row = tk.Frame(panel, bg=self.colors["cream"])
        button_row.pack(fill="x", pady=(18, 0))
        button_row.columnconfigure(0, weight=1)
        button_row.columnconfigure(1, weight=1)

        minus_button = self._make_score_button(
            button_row,
            text="-1",
            bg=self.colors["danger"],
            command=lambda: self.change_score(index, -1),
        )
        minus_button.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        plus_button = self._make_score_button(
            button_row,
            text="+1",
            bg=self.colors["success"],
            command=lambda: self.change_score(index, 1),
        )
        plus_button.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        return panel

    def _make_score_button(self, parent, text, bg, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=self.colors["white"],
            activebackground=self.colors["gold"],
            activeforeground=self.colors["felt_dark"],
            relief="flat",
            padx=16,
            pady=14,
            font=("Helvetica Neue", 18, "bold"),
            cursor="hand2",
        )

    def change_score(self, player_index, amount):
        if self.winner_index is not None:
            return

        # Evita puntajes negativos cuando se resta por error.
        self.scores[player_index] = max(0, self.scores[player_index] + amount)
        self._check_winner()
        self._update_screen()

    def _check_winner(self):
        limit = self._get_valid_limit()
        for index, score in enumerate(self.scores):
            if score >= limit:
                self.winner_index = index
                winner = self._player_name(index)
                messagebox.showinfo("Partida terminada", f"{winner} gano la partida.")
                break

    def _on_limit_change(self):
        if self.winner_index is None:
            self._check_winner()
        self._update_screen()

    def _get_valid_limit(self):
        try:
            limit = int(self.score_limit.get())
        except (tk.TclError, ValueError):
            limit = 1

        return max(1, limit)

    def _player_name(self, index):
        name = self.player_names[index].get().strip()
        return name or f"Jugador {index + 1}"

    def _update_screen(self):
        for index, label in enumerate(self.score_labels):
            label.config(text=str(self.scores[index]))

        # El mismo estado central controla mensaje, colores y resaltado.
        if self.winner_index is None:
            limit = self._get_valid_limit()
            leader_text = self._leader_text()
            self.status_label.config(
                text=f"Meta: {limit} carambolas  |  {leader_text}",
                bg=self.colors["felt"],
                fg=self.colors["cream"],
            )
            for panel in self.player_frames:
                panel.config(highlightbackground=self.colors["wood"])
        else:
            winner = self._player_name(self.winner_index)
            self.status_label.config(
                text=f"Ganador: {winner}",
                bg=self.colors["gold"],
                fg=self.colors["felt_dark"],
            )
            for index, panel in enumerate(self.player_frames):
                border_color = self.colors["gold"] if index == self.winner_index else self.colors["wood"]
                panel.config(highlightbackground=border_color)

    def _leader_text(self):
        if self.scores[0] == self.scores[1]:
            return "Partida empatada"

        leader_index = 0 if self.scores[0] > self.scores[1] else 1
        difference = abs(self.scores[0] - self.scores[1])
        return f"{self._player_name(leader_index)} lidera por {difference}"

    def reset_game(self):
        self.scores = [0, 0]
        self.winner_index = None
        self._update_screen()


def main():
    root = tk.Tk()
    root.app = CarambolaCounterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
