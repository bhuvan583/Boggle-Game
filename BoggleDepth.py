import random
import tkinter as tk
from tkinter import messagebox
import os, csv

# ---------- Trie ----------
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end_of_word = True

    def search(self, prefix):
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

# ---------- Boggle board (only part you asked to change) ----------
class BoggleBoard:
    VOWELS = "AEIOU"
    MIN_VOWELS = 6            # <─ tweak this if you want more/fewer vowels

    def __init__(self, size=4):
        self.size = size
        self.board = self._generate_board()

    def _generate_board(self):
        total = self.size * self.size
        # randomly choose which positions will be vowels
        vowel_slots = set(random.sample(range(total), self.MIN_VOWELS))
        board = []
        for idx in range(total):
            if idx in vowel_slots:
                letter = random.choice(self.VOWELS)
            else:
                letter = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            if idx % self.size == 0:
                board.append([])
            board[-1].append(letter)
        return board

# ---------- DFS word search ----------
class WordSearchDFS:
    DIRS = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    def __init__(self, board, trie):
        self.board = board
        self.trie = trie
        self.n = len(board)
        self.vis = [[False]*self.n for _ in range(self.n)]
        self.valid = set()

    def _ok(self,x,y): return 0<=x<self.n and 0<=y<self.n and not self.vis[x][y]

    def _check(self,x,y,word,i):
        if i==len(word): return True
        if not self._ok(x,y) or self.board[x][y]!=word[i]: return False
        self.vis[x][y]=True
        for dx,dy in self.DIRS:
            if self._check(x+dx,y+dy,word,i+1):
                self.vis[x][y]=False; return True
        self.vis[x][y]=False; return False

    def is_word_formed(self,word):
        for r in range(self.n):
            for c in range(self.n):
                if self._check(r,c,word,0): return True
        return False

    def _enum(self,x,y,prefix):
        if not self._ok(x,y): return
        prefix += self.board[x][y]
        node = self.trie.search(prefix)
        if node is None: return
        if node.is_end_of_word and len(prefix) >= 3:
            self.valid.add(prefix)
        self.vis[x][y]=True
        for dx,dy in self.DIRS: self._enum(x+dx,y+dy,prefix)
        self.vis[x][y]=False

    def find_words(self):
        self.valid.clear()
        for r in range(self.n):
            for c in range(self.n):
                self._enum(r,c,"")
        return self.valid

# ---------- GUI ----------
class BoggleGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Boggle Game")

        self.board = BoggleBoard()
        self.trie = Trie()
        self._load_dictionary("dictionary")

        self.player_turn = True
        self.player_words = set()
        self.ai_words = set()

        self._build_board_ui()
        self._build_controls()

    # dictionary loader (unchanged)
    def _load_dictionary(self, folder):
        if not os.path.exists(folder):
            messagebox.showerror("Error", f"Dictionary folder '{folder}' not found!")
            return
        for fn in os.listdir(folder):
            if fn.lower().endswith(".csv"):
                with open(os.path.join(folder, fn), newline="") as f:
                    for row in csv.reader(f):
                        for w in row:
                            self.trie.insert(w.strip().upper())

    def _build_board_ui(self):
        self.buttons=[]
        for r in range(self.board.size):
            row=[]
            for c in range(self.board.size):
                b=tk.Button(self.root,text=self.board.board[r][c],
                            font=("Helvetica",18),width=4,height=2)
                b.grid(row=r,column=c,padx=5,pady=5)
                row.append(b)
            self.buttons.append(row)

    def _build_controls(self):
        f=tk.Frame(self.root); f.grid(row=self.board.size,column=0,columnspan=self.board.size)
        self.entry=tk.Entry(f,font=("Helvetica",14)); self.entry.pack(side=tk.LEFT,padx=10)
        tk.Button(f,text="Submit Word",font=("Helvetica",14),command=self._submit_word).pack(side=tk.LEFT,padx=10)
        tk.Button(f,text="Pass Turn",font=("Helvetica",14),command=self._pass_turn).pack(side=tk.LEFT,padx=10)
        tk.Button(f,text="Quit",font=("Helvetica",14),command=self._quit).pack(side=tk.LEFT,padx=10)

    def _submit_word(self):
        word=self.entry.get().strip().upper()
        self.entry.delete(0,tk.END)
        if len(word)<3:
            messagebox.showerror("Error","Words must be at least 3 letters long!"); return
        if not self.player_turn:
            messagebox.showerror("Error","It's not your turn!"); return
        if WordSearchDFS(self.board.board,self.trie).is_word_formed(word):
            if word in self.player_words:
                messagebox.showinfo("Info",f"'{word}' already played."); return
            self.player_words.add(word)
            messagebox.showinfo("Success",f"'{word}' accepted!")
            self.player_turn=False
            self._ai_turn()
        else:
            messagebox.showerror("Error",f"'{word}' is not valid on this board.")

    def _pass_turn(self):
        if not self.player_turn:
            messagebox.showerror("Error","It's not your turn!"); return
        messagebox.showinfo("Pass","You passed. AI will play.")
        self.player_turn=False
        self._ai_turn()

    def _ai_turn(self):
        ws=WordSearchDFS(self.board.board,self.trie)
        remaining=ws.find_words()-self.ai_words-self.player_words
        if remaining:
            word=max(remaining,key=len)
            self.ai_words.add(word)
            messagebox.showinfo("AI Turn",f"AI found: {word}")
        else:
            messagebox.showinfo("AI Turn","AI couldn't find any more words!")
        self.player_turn=True
        self._check_end()

    def _check_end(self):
        ws=WordSearchDFS(self.board.board,self.trie)
        if not (ws.find_words()-self.player_words-self.ai_words):
            self._show_results()

    def _score(self,words): return sum(len(w) for w in words)

    def _show_results(self):
        ps,as_=self._score(self.player_words),self._score(self.ai_words)
        result="It's a tie!" if ps==as_ else ("Player wins!" if ps>as_ else "AI wins!")
        messagebox.showinfo("Results",
            f"Player: {ps}\nAI: {as_}\n\n"
            f"Player words: {', '.join(self.player_words) or '-'}\n"
            f"AI words: {', '.join(self.ai_words) or '-'}\n\n{result}")

    def _quit(self):
        self._show_results()
        self.root.quit()

# ---------- main ----------
if __name__ == "__main__":
    root = tk.Tk()
    BoggleGameGUI(root)
    root.mainloop()


