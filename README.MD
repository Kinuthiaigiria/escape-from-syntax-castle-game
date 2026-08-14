# 🏰 Escape from Syntax Castle

**Escape from Syntax Castle** is a browser-based, educational puzzle-RPG designed to teach the fundamentals of Python programming. Players take on the role of a wizard whose wand is broken. To escape the 10 rooms of the castle, they must cast "spells" using valid Python syntax.

Play the live version here: **[Insert Your Netlify Link Here]**

---

## 🔮 Features

* **10 Educational Levels:** Progress through a curated curriculum covering Lists, Dictionaries, Booleans, Sets, String Slicing, For Loops, While Loops, Try/Except blocks, OOP, and Functions.
* **Hybrid Visual UI:** Features a stylized "Cyber-Fantasy" split-screen interface. The bottom half is a retro CRT-styled web terminal, while the top half features a dynamic 2D progression map that animates as you solve puzzles.
* **Safe Code Evaluation:** Uses Python's `ast.literal_eval` and advanced regex string matching to securely and accurately evaluate player input.
* **Robust Feedback Engine:** Includes custom hints, syntax error trapping, and a "3-Strike" rule to prevent players from getting permanently stuck.
* **Fully Browser-Based:** Powered by **PyScript (Pyodide)**, the entire Python game engine runs natively in the browser via WebAssembly without requiring a backend server.

---

## 🛠️ Tech Stack

* **Core Engine:** Python 3 (Object-Oriented Architecture, `ast`, `re`)
* **Browser Runtime:** PyScript / Pyodide
* **Frontend:** HTML5, CSS3 (CRT scanline effects, flexbox), Vanilla JavaScript (DOM manipulation, CSS transitions)
* **Testing:** `pytest` (100% test coverage)

---

## 🚀 Running Locally

Because this game uses PyScript to run Python in the browser, you cannot simply double-click the `index.html` file (your browser's strict CORS policies will block it). You need to serve it over a local HTTP server.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/escape-from-syntax-castle.git
   cd escape-from-syntax-castle

```

2. **Start a local Python server:**
```bash
python -m http.server 8000

```


3. **Play the game:**
Open your web browser and navigate to `http://localhost:8000`.

---

## 🧪 Testing

The game engine is heavily tested to ensure routing integrity, strict regex matching, and safe AST evaluation. To run the test suite locally:

1. **Create a virtual environment and install pytest:**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install pytest

```


2. **Run the suite:**
```bash
pytest test_game.py -v

```



---

## 📁 Project Structure

```text
escape-from-syntax-castle/
│
├── index.html          # PyScript setup and DOM structure
├── style.css           # CRT terminal and 2D map styling
├── main.js             # Event listeners and CSS animations
├── main.py             # Main game loop and UI integration
├── models.py           # Core Player and Room classes
├── levels.py           # Level configurations and routing
├── utils.py            # ASCII art and helper functions
├── test_game.py        # Comprehensive pytest suite
└── README.md           # Project documentation

```

---

*Built with Python, PyScript, and a little bit of magic. ✨*

