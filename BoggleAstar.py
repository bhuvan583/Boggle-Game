import random, tkinter as tk, csv, os, heapq
from tkinter import messagebox


# ---------- Trie ------------------------------------------------------------
class TrieNode:
    def __init__(self):
        self.children, self.is_end_of_word = {}, False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end_of_word = True

    def search(self, prefix: str):
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node


# ---------- Boggle board (updated) -----------------------------------------
class BoggleBoard:
    VOWELS = "AEIOU"
    MIN_VOWELS_PER_ROW = 1          # tweak if you want >1 vowel per row

    def __init__(self, size: int = 4):
        self.size = size
        self.board = self._generate_board()

    def _generate_board(self):
        board = []
        for _ in range(self.size):
            # choose positions in this row that will become vowels
            vowel_positions = random.sample(
                range(self.size), self.MIN_VOWELS_PER_ROW)
            row = []
            for c in range(self.size):
                if c in vowel_positions:
                    row.append(random.choice(self.VOWELS))
                else:
                    row.append(random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
            board.append(row)
        return board


# ---------- A* word search --------------------------------------------------
class WordSearchAStar:
    def __init__(self, board, trie: Trie):
        self.board, self.trie = board, trie
        self.size, self.valid_words = len(board), set()

    def _valid(self, x, y, vis):  # inside board and not visited
        return 0 <= x < self.size and 0 <= y < self.size and not vis[x][y]

    def _heuristic(self, prefix):   # simple length heuristic
        return len(prefix)

    # --- find all words -----------------------------------------------------
    def find_words(self):
        self.valid_words.clear()
        for x in range(self.size):
            for y in range(self.size):
                self._a_star_search(x, y)
        return self.valid_words

    def _a_star_search(self, sx, sy):
        vis = [[False]*self.size for _ in range(self.size)]
        pq = [(-self._heuristic(self.board[sx][sy]), sx, sy,
               self.board[sx][sy])]

        while pq:
            _, x, y, prefix = heapq.heappop(pq)
            if not self._valid(x, y, vis):
                continue
            vis[x][y] = True
            node = self.trie.search(prefix)
            if not node:
                continue
            if node.is_end_of_word and len(prefix) >= 3:
                self.valid_words.add(prefix)

            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy:
                        nx, ny = x+dx, y+dy
                        if self._valid(nx, ny, vis):
                            new_pref = prefix+self.board[nx][ny]
                            heapq.heappush(pq,
                                           (-self._heuristic(new_pref),
                                            nx, ny, new_pref))

    # --- check a single word ------------------------------------------------
    def is_word_formed(self, word: str) -> bool:
        for x in range(self.size):
            for y in range(self.size):
                if self._a_star_check_word(x, y, word):
                    return True
        return False

    def _a_star_check_word(self, sx, sy, word):
        if self.board[sx][sy] != word[0]:
            return False
        vis = [[False]*self.size for _ in range(self.size)]
        pq = [(0, sx, sy, 1)]          # (cost, x, y, next_index)

        while pq:
            _, x, y, idx = heapq.heappop(pq)
            if idx == len(word):
                return True
            if not self._valid(x, y, vis):
                continue
            vis[x][y] = True
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy:
                        nx, ny = x+dx, y+dy
                        if (self._valid(nx, ny, vis)
                                and self.board[nx][ny] == word[idx]):
                            heapq.heappush(pq, (idx, nx, ny, idx+1))
        return False


# ---------- GUI -------------------------------------------------------------
class BoggleGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Boggle Game")

        self.board = BoggleBoard()
        self.trie = Trie()
        self.load_dictionary_from_folder(
            r"C:\Users\pavit\OneDrive\Desktop\Python\Dictionary")

        # debug info on the console
        print("BOARD:")
        for r in self.board.board:
            print(" ".join(r))
        print("AI CAN SEE:", WordSearchAStar(self.board.board,
                                             self.trie).find_words())

        self.player_turn, self.player_words, self.ai_words = True, set(), set()
        self._build_board_ui()
        self._build_controls()

    # ---------- dictionary loader ------------------------------------------
    def load_dictionary_from_folder(self, folder_path):
        if not os.path.exists(folder_path):
            messagebox.showerror("Error",
                                 f"Dictionary folder '{folder_path}' not found!")
            return
        count = 0
        for fn in os.listdir(folder_path):
            if fn.lower().endswith(".csv"):
                with open(os.path.join(folder_path, fn),
                          newline="") as csv_file:
                    for row in csv.reader(csv_file):
                        for w in row:
                            w = w.strip().upper()
                            if w:
                                self.trie.insert(w)
                                count += 1
        print(f"Loaded {count} words.")

    # ---------- UI helpers --------------------------------------------------
    def _build_board_ui(self):
        self.buttons = []
        for i in range(self.board.size):
            row = []
            for j in range(self.board.size):
                b = tk.Button(self.root, text=self.board.board[i][j],
                              font=("Helvetica", 18), width=4, height=2)
                b.grid(row=i, column=j, padx=4, pady=4)
                row.append(b)
            self.buttons.append(row)

    def _build_controls(self):
        frm = tk.Frame(self.root)
        frm.grid(row=self.board.size, column=0, columnspan=self.board.size)
        self.word_entry = tk.Entry(frm, font=("Helvetica", 14), width=10)
        self.word_entry.pack(side="left", padx=6)

        tk.Button(frm, text="Submit", font=("Helvetica", 14),
                  command=self.submit_word).pack(side="left", padx=6)
        tk.Button(frm, text="Pass", font=("Helvetica", 14),
                  command=self.pass_turn).pack(side="left", padx=6)
        tk.Button(frm, text="Quit", font=("Helvetica", 14),
                  command=self.quit_game).pack(side="left", padx=6)

    # ---------- gameplay ----------------------------------------------------
    @staticmethod
    def _score(words):       # helper
        return sum(len(w) for w in words)

    def submit_word(self):
        word = self.word_entry.get().strip().upper()
        self.word_entry.delete(0, tk.END)
        if len(word) < 3:
            messagebox.showerror("Oops", "Word must be ≥ 3 letters.")
            return
        if not self.player_turn:
            messagebox.showerror("Wait", "It’s not your turn!")
            return

        search = WordSearchAStar(self.board.board, self.trie)
        if search.is_word_formed(word):
            self.player_words.add(word)
            messagebox.showinfo("Nice!", f"Added {word}")
            self.player_turn = False
            self.ai_turn()
        else:
            messagebox.showerror("Nope", f"{word} isn’t on the board.")

    def pass_turn(self):
        if not self.player_turn:
            messagebox.showerror("Wait", "It’s not your turn!")
            return
        self.player_turn = False
        self.ai_turn()

    def ai_turn(self):
        search = WordSearchAStar(self.board.board, self.trie)
        remain = search.find_words() - self.player_words - self.ai_words
        if remain:
            word = remain.pop()
            self.ai_words.add(word)
            messagebox.showinfo("AI", f"AI found {word}")
        else:
            messagebox.showinfo("AI", "AI can’t find anything else.")
        self.player_turn = True
        self._maybe_end_game()

    def _maybe_end_game(self):
        all_words = WordSearchAStar(self.board.board,
                                    self.trie).find_words()
        if not (all_words - self.player_words - self.ai_words):
            self.quit_game()

    def quit_game(self):
        ps, ai = self._score(self.player_words), self._score(self.ai_words)
        if ps > ai:
            result = "You win!"
        elif ai > ps:
            result = "AI wins!"
        else:
            result = "It’s a tie!"
        messagebox.showinfo("Game over",
                            f"Your score: {ps}\nAI score: {ai}\n\n{result}")
        self.root.quit()


# ---------- run -------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    BoggleGameGUI(root)
    root.mainloop()
