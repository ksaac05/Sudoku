import streamlit as st
import streamlit.components.v1 as components
import random
import copy
import json

# --- Page Configuration ---
st.set_page_config(page_title="Streamlit Arcade", page_icon="🎮", layout="centered")

# --- Global Streamlit Styling ---
st.markdown("""
<style>
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 700;
        border-radius: 6px 6px 0 0;
        padding: 8px 14px;
    }
</style>
""", unsafe_allow_html=True)

# --- Sudoku Generation & Solver Logic ---
def is_valid(board, row, col, num):
    for i in range(9):
        if board[row][i] == num and i != col:
            return False
        if board[i][col] == num and i != row:
            return False
    start_row, start_col = 3 * (row // 3), 3 * (col // 3)
    for i in range(start_row, start_row + 3):
        for j in range(start_col, start_col + 3):
            if board[i][j] == num and (i != row or j != col):
                return False
    return True

def solve_sudoku(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                nums = list(range(1, 10))
                random.shuffle(nums)
                for num in nums:
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve_sudoku(board):
                            return True
                        board[row][col] = 0
                return False
    return True

def generate_puzzle(difficulty):
    board = [[0 for _ in range(9)] for _ in range(9)]
    solve_sudoku(board)
    solution = copy.deepcopy(board)

    removals = {"Easy": 30, "Medium": 42, "Hard": 54}[difficulty]
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    for r, c in cells[:removals]:
        board[r][c] = 0

    return board, solution

# --- Session State Initialization ---
def init_game(difficulty="Medium"):
    puzzle, solution = generate_puzzle(difficulty)
    st.session_state.initial_board = puzzle
    st.session_state.solution = solution
    st.session_state.game_id = random.randint(1, 1000000)
    st.session_state.action = "play"
    st.session_state.difficulty = difficulty

if "initial_board" not in st.session_state:
    init_game("Medium")

# --- Sidebar Controls (For Sudoku) ---
with st.sidebar:
    st.title("🧩 Sudoku Controls")
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)

    if st.button("New Sudoku Game", use_container_width=True, type="primary"):
        init_game(difficulty)
        st.rerun()

    if st.button("Reset Current Sudoku", use_container_width=True):
        st.session_state.game_id += 1
        st.session_state.action = "play"
        st.rerun()

    if st.button("Reveal Sudoku Solution", use_container_width=True):
        st.session_state.game_id += 1
        st.session_state.action = "solve"
        st.rerun()

    st.markdown("---")
    st.markdown("""
    **Arcade Controls:**
    - **Sudoku:** Click any cell; press `N` for Notes Mode.
    - **Solitaire:** Click stock to flip; drag & drop cards.
    - **Fortnite Pac-Man:** Arrows / WASD.
    - **Cookie Clicker:** Buy 14 buildings, unlock 2x milestone upgrades, use **1x/10x/100x** bulk buy, and Ascend for **Heavenly Chips**!
    - **Amazoom Shop:** Browse items and use promo codes `SAVE20` or `COZY50`.
    """)

st.title("🎮 Streamlit Game Arcade")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🧩 Sudoku",
    "🃏 Solitaire",
    "🚌 Fortnite",
    "🍪 Cookies",
    "🛒 Amazoom Shop"
])

# ==============================================================================
# TAB 1: SUDOKU
# ==============================================================================
with tab1:
    initial_json = json.dumps(st.session_state.initial_board)
    solution_json = json.dumps(st.session_state.solution)
    action_mode = st.session_state.get("action", "play")
    game_id = st.session_state.game_id
    diff_label = st.session_state.get("difficulty", "Medium")

    sudoku_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      * {{
        box-sizing: border-box;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        user-select: none;
      }}
      body {{
        margin: 0;
        padding: 14px;
        display: flex;
        flex-direction: column;
        align-items: center;
        background: linear-gradient(145deg, #0f172a, #1e293b);
        border-radius: 14px;
        color: #f8fafc;
      }}
      .top-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        max-width: 470px;
        margin-bottom: 10px;
      }}
      .badge {{
        background: linear-gradient(135deg, #6366f1, #3b82f6);
        color: #ffffff;
        font-weight: 900;
        font-size: 12px;
        padding: 5px 12px;
        border-radius: 999px;
        letter-spacing: 0.6px;
        text-transform: uppercase;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.4);
      }}
      .toolbar {{
        display: flex;
        gap: 8px;
      }}
      .btn {{
        padding: 7px 12px;
        border: 1px solid #475569;
        border-radius: 8px;
        background: #1e293b;
        color: #f8fafc;
        font-weight: 800;
        font-size: 13px;
        cursor: pointer;
        transition: all 0.15s ease;
      }}
      .btn:hover {{
        background: #334155;
        border-color: #94a3b8;
      }}
      .btn.active {{
        background: linear-gradient(135deg, #f59e0b, #d97706);
        color: #0f172a;
        border-color: #fbbf24;
        box-shadow: 0 0 12px rgba(245, 158, 11, 0.5);
      }}
      .status-banner {{
        font-size: 14px;
        font-weight: 800;
        min-height: 24px;
        margin-bottom: 10px;
        text-align: center;
        color: #cbd5e1;
      }}
      .status-error {{
        color: #fca5a5;
        background: rgba(220, 38, 38, 0.25);
        padding: 4px 12px;
        border-radius: 6px;
        border: 1px solid #ef4444;
      }}
      .status-win {{
        color: #86efac;
        background: rgba(22, 163, 74, 0.25);
        padding: 4px 14px;
        border-radius: 6px;
        border: 1px solid #22c55e;
        font-size: 15px;
      }}

      .board {{
        display: grid;
        grid-template-columns: repeat(9, 1fr);
        width: 100%;
        max-width: 470px;
        aspect-ratio: 1 / 1;
        border: 4px solid #38bdf8;
        border-radius: 8px;
        overflow: hidden;
        background: #ffffff;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
      }}
      .cell {{
        position: relative;
        border-right: 1px solid #cbd5e1;
        border-bottom: 1px solid #cbd5e1;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        cursor: pointer;
        background-color: #ffffff;
        transition: background-color 0.08s ease;
      }}
      .cell.box-alt {{ background-color: #f1f5f9; }}
      .cell:nth-child(3n) {{ border-right: 3px solid #1e293b; }}
      .cell:nth-child(9n) {{ border-right: none; }}
      .row-thick-bottom {{ border-bottom: 3px solid #1e293b !important; }}
      .row-last {{ border-bottom: none !important; }}

      .cell.given {{ font-weight: 900; color: #0f172a; }}
      .cell.user-val {{ font-weight: 800; color: #2563eb; }}

      .cell.sightline {{ background-color: #dbeafe !important; }}
      .cell.same-number {{
        background-color: #7dd3fc !important;
        color: #0c4a6e !important;
      }}
      .cell.selected {{
        background-color: #fef08a !important;
        outline: 3px solid #f59e0b;
        outline-offset: -3px;
        z-index: 2;
      }}
      .cell.error {{
        background-color: #fecaca !important;
        color: #b91c1c !important;
        font-weight: 900 !important;
      }}

      .notes-grid {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        grid-template-rows: repeat(3, 1fr);
        width: 100%;
        height: 100%;
        padding: 2px;
        pointer-events: none;
      }}
      .note-num {{
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 10px;
        line-height: 1;
        color: #475569;
        font-weight: 800;
      }}
      .note-num.highlight-note {{
        color: #ffffff;
        font-weight: 900;
        background: #0284c7;
        border-radius: 3px;
      }}

      .numpad {{
        display: grid;
        grid-template-columns: repeat(9, 1fr);
        gap: 6px;
        width: 100%;
        max-width: 470px;
        margin-top: 14px;
      }}
      .num-btn {{
        padding: 8px 0;
        font-size: 19px;
        font-weight: 900;
        background: linear-gradient(180deg, #334155, #1e293b);
        border: 1.5px solid #475569;
        border-radius: 8px;
        cursor: pointer;
        color: #f8fafc;
        display: flex;
        flex-direction: column;
        align-items: center;
        transition: transform 0.06s, border-color 0.12s;
      }}
      .num-btn:hover {{
        border-color: #38bdf8;
        transform: translateY(-2px);
      }}
      .num-btn.completed-digit {{
        background: linear-gradient(180deg, #166534, #14532d);
        border-color: #22c55e;
        color: #86efac;
      }}
      .rem-count {{
        font-size: 9px;
        font-weight: 700;
        color: #94a3b8;
        margin-top: 1px;
      }}
    </style>
    </head>
    <body>
      <div class="top-header">
        <span class="badge">⚡ {diff_label} Mode</span>
        <div class="toolbar">
          <button id="notesBtn" class="btn" onclick="toggleNotesMode()">✏️ Notes: OFF (N)</button>
          <button class="btn" onclick="clearSelected()">⌫ Erase</button>
          <button class="btn" onclick="clearHighlight()">Clear</button>
        </div>
      </div>

      <div id="status" class="status-banner"></div>
      <div id="board" class="board"></div>
      <div id="numpad" class="numpad"></div>

    <script>
      const gameId = {game_id};
      const initialBoard = {initial_json};
      const solutionBoard = {solution_json};
      const actionMode = "{action_mode}";

      let board = initialBoard.map(row => [...row]);
      let notes = Array.from({{ length: 9 }}, () => Array.from({{ length: 9 }}, () => new Set()));
      let selectedCell = null;
      let highlightedNum = null;
      let notesMode = false;

      if (actionMode === "solve") {{
        board = solutionBoard.map(row => [...row]);
      }}

      function toggleNotesMode() {{
        notesMode = !notesMode;
        const btn = document.getElementById("notesBtn");
        btn.textContent = notesMode ? "✏️ Notes: ON (N)" : "✏️ Notes: OFF (N)";
        btn.classList.toggle("active", notesMode);
      }}

      function clearHighlight() {{
        highlightedNum = null;
        selectedCell = null;
        render();
      }}

      function clearSelected() {{
        if (!selectedCell) return;
        const {{ r, c }} = selectedCell;
        if (initialBoard[r][c] !== 0) return;
        board[r][c] = 0;
        notes[r][c].clear();
        highlightedNum = null;
        render();
      }}

      function inputNumber(num) {{
        if (!selectedCell) return;
        const {{ r, c }} = selectedCell;
        if (initialBoard[r][c] !== 0) return;

        if (notesMode) {{
          if (board[r][c] !== 0) board[r][c] = 0;
          if (notes[r][c].has(num)) notes[r][c].delete(num);
          else notes[r][c].add(num);
        }} else {{
          if (board[r][c] === num) {{
            board[r][c] = 0;
            highlightedNum = null;
          }} else {{
            board[r][c] = num;
            notes[r][c].clear();
            highlightedNum = num;
            cleanRelatedNotes(r, c, num);
          }}
        }}
        render();
      }}

      function cleanRelatedNotes(row, col, num) {{
        for (let i = 0; i < 9; i++) {{
          notes[row][i].delete(num);
          notes[i][col].delete(num);
        }}
        const sr = Math.floor(row / 3) * 3;
        const sc = Math.floor(col / 3) * 3;
        for (let r = sr; r < sr + 3; r++) {{
          for (let c = sc; c < sc + 3; c++) {{
            notes[r][c].delete(num);
          }}
        }}
      }}

      function getConflicts() {{
        const conflictSet = new Set();
        for (let r = 0; r < 9; r++) {{
          for (let c = 0; c < 9; c++) {{
            const val = board[r][c];
            if (val === 0) continue;

            for (let i = 0; i < 9; i++) {{
              if (i !== c && board[r][i] === val) {{
                conflictSet.add(`${{r}},${{c}}`);
                conflictSet.add(`${{r}},${{i}}`);
              }}
              if (i !== r && board[i][c] === val) {{
                conflictSet.add(`${{r}},${{c}}`);
                conflictSet.add(`${{i}},${{c}}`);
              }}
            }}

            const sr = Math.floor(r / 3) * 3;
            const sc = Math.floor(c / 3) * 3;
            for (let br = sr; br < sr + 3; br++) {{
              for (let bc = sc; bc < sc + 3; bc++) {{
                if ((br !== r || bc !== c) && board[br][bc] === val) {{
                  conflictSet.add(`${{r}},${{c}}`);
                  conflictSet.add(`${{br}},${{bc}}`);
                }}
              }}
            }}
          }}
        }}
        return conflictSet;
      }}

      function render() {{
        const boardEl = document.getElementById("board");
        const statusEl = document.getElementById("status");
        boardEl.innerHTML = "";

        const conflicts = getConflicts();
        let isComplete = true;
        const digitCounts = Array(10).fill(0);

        for (let r = 0; r < 9; r++) {{
          for (let c = 0; c < 9; c++) {{
            const cell = document.createElement("div");
            cell.className = "cell";

            const boxIdx = Math.floor(r / 3) * 3 + Math.floor(c / 3);
            if (boxIdx % 2 === 1) cell.classList.add("box-alt");

            if (r === 2 || r === 5) cell.classList.add("row-thick-bottom");
            if (r === 8) cell.classList.add("row-last");

            const val = board[r][c];
            if (val >= 1 && val <= 9) digitCounts[val]++;
            const isGiven = initialBoard[r][c] !== 0;

            if (val === 0) isComplete = false;

            if (isGiven) cell.classList.add("given");
            else if (val !== 0) cell.classList.add("user-val");

            if (selectedCell && (selectedCell.r === r || selectedCell.c === c)) {{
              cell.classList.add("sightline");
            }}

            if (highlightedNum !== null && val === highlightedNum) {{
              cell.classList.add("same-number");
            }}

            if (selectedCell && selectedCell.r === r && selectedCell.c === c) {{
              cell.classList.add("selected");
            }}

            if (conflicts.has(`${{r}},${{c}}`)) {{
              cell.classList.add("error");
            }}

            if (val !== 0) {{
              cell.textContent = val;
            }} else if (notes[r][c].size > 0) {{
              const notesGrid = document.createElement("div");
              notesGrid.className = "notes-grid";
              for (let n = 1; n <= 9; n++) {{
                const noteSpan = document.createElement("div");
                noteSpan.className = "note-num";
                if (notes[r][c].has(n)) {{
                  noteSpan.textContent = n;
                  if (highlightedNum === n) noteSpan.classList.add("highlight-note");
                }}
                notesGrid.appendChild(noteSpan);
              }}
              cell.appendChild(notesGrid);
            }}

            cell.onclick = () => {{
              selectedCell = {{ r, c }};
              highlightedNum = board[r][c] !== 0 ? board[r][c] : null;
              render();
            }};

            boardEl.appendChild(cell);
          }}
        }}

        const numpadEl = document.getElementById("numpad");
        numpadEl.innerHTML = "";
        for (let n = 1; n <= 9; n++) {{
          const rem = Math.max(0, 9 - digitCounts[n]);
          const btn = document.createElement("button");
          btn.className = `num-btn ${{rem === 0 ? "completed-digit" : ""}}`;
          btn.innerHTML = `<span>${{n}}</span><span class="rem-count">${{rem === 0 ? "✓" : rem + " left"}}</span>`;
          btn.onclick = () => inputNumber(n);
          numpadEl.appendChild(btn);
        }}

        if (conflicts.size > 0) {{
          statusEl.textContent = "⚠️ CONFLICT DETECTED! Duplicate digit in row, column, or 3×3 box.";
          statusEl.className = "status-banner status-error";
        }} else if (isComplete) {{
          statusEl.textContent = "🏆 PUZZLE SOLVED! Flawless victory!";
          statusEl.className = "status-banner status-win";
        }} else {{
          statusEl.innerHTML = highlightedNum
            ? `Highlighting all <b style="color:#38bdf8;">${{highlightedNum}}s</b> & selected row/column`
            : "Select any box to highlight its <b>row, column & matching numbers</b>";
          statusEl.className = "status-banner";
        }}
      }}

      document.addEventListener("keydown", (e) => {{
        if (e.key >= "1" && e.key <= "9") {{
          inputNumber(parseInt(e.key, 10));
        }} else if (e.key === "Backspace" || e.key === "Delete" || e.key === "0") {{
          clearSelected();
        }} else if (e.key.toLowerCase() === "n") {{
          toggleNotesMode();
        }} else if (selectedCell) {{
          let {{ r, c }} = selectedCell;
          if (e.key === "ArrowUp") r = (r + 8) % 9;
          if (e.key === "ArrowDown") r = (r + 1) % 9;
          if (e.key === "ArrowLeft") c = (c + 8) % 9;
          if (e.key === "ArrowRight") c = (c + 1) % 9;
          if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.key)) {{
            e.preventDefault();
            selectedCell = {{ r, c }};
            highlightedNum = board[r][c] !== 0 ? board[r][c] : highlightedNum;
            render();
          }}
        }}
      }});

      render();
    </script>
    </body>
    </html>
    """
    components.html(sudoku_html, height=640)


# ==============================================================================
# TAB 2: KLONDIKE SOLITAIRE
# ==============================================================================
with tab2:
    solitaire_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      * {
        box-sizing: border-box;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        user-select: none;
      }
      body {
        margin: 0;
        padding: 12px;
        background: #14532d;
        border-radius: 12px;
        color: #ffffff;
        min-height: 640px;
      }
      .header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 14px;
      }
      .btn {
        background: #facc15;
        color: #1e293b;
        border: none;
        padding: 8px 14px;
        border-radius: 6px;
        font-weight: 700;
        cursor: pointer;
        font-size: 13px;
      }
      .btn:hover { background: #fde047; }
      .stats {
        font-size: 14px;
        font-weight: 600;
        display: flex;
        gap: 16px;
      }
      .top-row {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 8px;
        margin-bottom: 20px;
        perspective: 900px;
      }
      .tableau-row {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 8px;
        align-items: start;
      }
      .slot {
        width: 100%;
        aspect-ratio: 2.5 / 3.5;
        border: 2px dashed rgba(255, 255, 255, 0.35);
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        color: rgba(255, 255, 255, 0.45);
        cursor: pointer;
        position: relative;
        transition: border-color 0.12s, background-color 0.12s;
      }
      .slot.drag-over, .tableau-col.drag-over {
        border-color: #facc15;
        background-color: rgba(250, 204, 21, 0.18);
        border-radius: 6px;
      }
      .tableau-col {
        position: relative;
        min-height: 400px;
      }
      .card {
        width: 100%;
        aspect-ratio: 2.5 / 3.5;
        border-radius: 6px;
        background: #ffffff;
        border: 1px solid #94a3b8;
        box-shadow: 0 2px 4px rgba(0,0,0,0.35);
        padding: 3px 5px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        position: relative;
        transform-style: preserve-3d;
        overflow: hidden;
      }
      .card[draggable="true"] { cursor: grab; }
      .card[draggable="true"]:active { cursor: grabbing; }
      .card.red { color: #dc2626; }
      .card.black { color: #0f172a; }
      .card.face-down {
        background: repeating-linear-gradient(
          45deg,
          #1d4ed8,
          #1d4ed8 6px,
          #1e40af 6px,
          #1e40af 12px
        );
        border: 2px solid #ffffff;
        cursor: default;
      }
      .card.dragging { opacity: 0.45; }

      @keyframes flipFromDeck {
        0% {
          transform: translateX(-115%) rotateY(180deg) scale(1.06);
          box-shadow: 0 10px 18px rgba(0,0,0,0.45);
        }
        50% {
          transform: translateX(-55%) rotateY(90deg) scale(1.08);
        }
        100% {
          transform: translateX(0%) rotateY(0deg) scale(1);
          box-shadow: 0 2px 4px rgba(0,0,0,0.35);
        }
      }
      .card.flip-in {
        animation: flipFromDeck 0.34s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        z-index: 30;
      }

      @keyframes flipInPlace {
        0% { transform: rotateY(90deg) scale(1.04); }
        100% { transform: rotateY(0deg) scale(1); }
      }
      .card.flip-reveal {
        animation: flipInPlace 0.28s ease-out forwards;
      }

      .card-top {
        font-size: 13px;
        font-weight: 900;
        line-height: 1;
        display: flex;
        justify-content: space-between;
        z-index: 2;
      }

      .pip-field {
        position: relative;
        width: 100%;
        flex: 1;
        margin: 2px 0;
      }
      .pip {
        position: absolute;
        transform: translate(-50%, -50%);
        font-size: 12px;
        line-height: 1;
      }
      .pip.ace { font-size: 28px; }
      .pip.inverted {
        transform: translate(-50%, -50%) rotate(180deg);
      }
      .court-box {
        position: absolute;
        inset: 2px 6px;
        border: 1.5px solid currentColor;
        border-radius: 4px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-weight: 900;
        font-size: 18px;
        background: rgba(0,0,0,0.03);
      }

      .win-banner {
        text-align: center;
        background: #facc15;
        color: #0f172a;
        padding: 10px;
        border-radius: 8px;
        font-weight: 800;
        margin-bottom: 12px;
        display: none;
      }
    </style>
    </head>
    <body>
      <div class="header">
        <div>
          <button class="btn" onclick="newGame()">🃏 Deal New Game</button>
          <button class="btn" style="background:#e2e8f0;" onclick="autoMoveToFoundations()">⚡ Auto-Send Safe Cards</button>
        </div>
        <div class="stats">
          <span id="moves">Moves: 0</span>
          <span id="score">Score: 0</span>
        </div>
      </div>

      <div id="winBanner" class="win-banner">🎉 VICTORY! You cleared all four foundations!</div>

      <div class="top-row">
        <div id="stock" class="slot" onclick="drawStock()">↻</div>
        <div id="waste" class="slot"></div>
        <div></div>
        <div id="f0" class="slot" data-fidx="0">♠</div>
        <div id="f1" class="slot" data-fidx="1">♥</div>
        <div id="f2" class="slot" data-fidx="2">♣</div>
        <div id="f3" class="slot" data-fidx="3">♦</div>
      </div>

      <div id="tableau" class="tableau-row"></div>

    <script>
      const SUITS = ["♠", "♥", "♣", "♦"];
      const VALUES = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];

      const PIP_COORDS = {
        1: [[50, 50]],
        2: [[50, 20], [50, 80]],
        3: [[50, 18], [50, 50], [50, 82]],
        4: [[30, 20], [70, 20], [30, 80], [70, 80]],
        5: [[30, 20], [70, 20], [50, 50], [30, 80], [70, 80]],
        6: [[30, 20], [70, 20], [30, 50], [70, 50], [30, 80], [70, 80]],
        7: [[30, 20], [70, 20], [50, 35], [30, 50], [70, 50], [30, 80], [70, 80]],
        8: [[30, 20], [70, 20], [50, 35], [30, 50], [70, 50], [50, 65], [30, 80], [70, 80]],
        9: [[30, 16], [70, 16], [30, 39], [70, 39], [50, 50], [30, 61], [70, 61], [30, 84], [70, 84]],
        10: [[30, 16], [70, 16], [50, 28], [30, 39], [70, 39], [30, 61], [70, 61], [50, 72], [30, 84], [70, 84]]
      };

      let stock = [];
      let waste = [];
      let foundations = [[], [], [], []];
      let tableau = [[], [], [], [], [], [], []];
      let dragPayload = null;
      let moves = 0;
      let score = 0;
      let justFlippedWaste = false;
      let justFlippedCol = -1;

      function isRed(suit) {
        return suit === "♥" || suit === "♦";
      }

      function createDeck() {
        const deck = [];
        for (let s = 0; s < 4; s++) {
          for (let v = 0; v < 13; v++) {
            deck.push({ suit: SUITS[s], suitIdx: s, rank: v + 1, label: VALUES[v], faceUp: false });
          }
        }
        for (let i = deck.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [deck[i], deck[j]] = [deck[j], deck[i]];
        }
        return deck;
      }

      function newGame() {
        const deck = createDeck();
        stock = [];
        waste = [];
        foundations = [[], [], [], []];
        tableau = [[], [], [], [], [], [], []];
        dragPayload = null;
        moves = 0;
        score = 0;
        justFlippedWaste = false;
        justFlippedCol = -1;
        document.getElementById("winBanner").style.display = "none";

        for (let col = 0; col < 7; col++) {
          for (let row = 0; row <= col; row++) {
            const card = deck.pop();
            if (row === col) card.faceUp = true;
            tableau[col].push(card);
          }
        }
        stock = deck;
        render();
      }

      function drawStock() {
        dragPayload = null;
        justFlippedCol = -1;
        if (stock.length > 0) {
          const card = stock.pop();
          card.faceUp = true;
          waste.push(card);
          justFlippedWaste = true;
          moves++;
        } else if (waste.length > 0) {
          while (waste.length > 0) {
            const card = waste.pop();
            card.faceUp = false;
            stock.push(card);
          }
          justFlippedWaste = false;
          moves++;
        }
        render();
      }

      function canMoveToFoundation(card, fIdx) {
        const pile = foundations[fIdx];
        if (pile.length === 0) return card.rank === 1;
        const top = pile[pile.length - 1];
        return top.suit === card.suit && card.rank === top.rank + 1;
      }

      function canMoveToTableau(card, colIdx) {
        const pile = tableau[colIdx];
        if (pile.length === 0) return card.rank === 13;
        const top = pile[pile.length - 1];
        return top.faceUp && isRed(top.suit) !== isRed(card.suit) && card.rank === top.rank - 1;
      }

      function getDraggedCards(payload) {
        if (!payload) return [];
        if (payload.source === "waste") {
          return waste.length > 0 ? [waste[waste.length - 1]] : [];
        }
        if (payload.source === "foundation") {
          const fPile = foundations[payload.fIdx];
          return fPile.length > 0 ? [fPile[fPile.length - 1]] : [];
        }
        if (payload.source === "tableau") {
          return tableau[payload.col].slice(payload.index);
        }
        return [];
      }

      function removeDraggedCards(payload) {
        if (!payload) return;
        justFlippedWaste = false;
        justFlippedCol = -1;
        if (payload.source === "waste") {
          waste.pop();
        } else if (payload.source === "foundation") {
          foundations[payload.fIdx].pop();
          score = Math.max(0, score - 10);
        } else if (payload.source === "tableau") {
          tableau[payload.col].splice(payload.index);
          const pile = tableau[payload.col];
          if (pile.length > 0 && !pile[pile.length - 1].faceUp) {
            pile[pile.length - 1].faceUp = true;
            justFlippedCol = payload.col;
            score += 5;
          }
        }
      }

      function handleDropOnFoundation(fIdx) {
        if (!dragPayload) return;
        const cards = getDraggedCards(dragPayload);
        if (cards.length !== 1) return;
        if (canMoveToFoundation(cards[0], fIdx)) {
          removeDraggedCards(dragPayload);
          foundations[fIdx].push(cards[0]);
          moves++;
          score += 10;
        }
        dragPayload = null;
        render();
      }

      function handleDropOnTableau(colIdx) {
        if (!dragPayload) return;
        if (dragPayload.source === "tableau" && dragPayload.col === colIdx) {
          dragPayload = null;
          render();
          return;
        }
        const cards = getDraggedCards(dragPayload);
        if (cards.length > 0 && canMoveToTableau(cards[0], colIdx)) {
          removeDraggedCards(dragPayload);
          tableau[colIdx].push(...cards);
          moves++;
        }
        dragPayload = null;
        render();
      }

      function tryQuickSendToFoundation(sourcePayload) {
        const cards = getDraggedCards(sourcePayload);
        if (cards.length !== 1) return;
        for (let f = 0; f < 4; f++) {
          if (canMoveToFoundation(cards[0], f)) {
            removeDraggedCards(sourcePayload);
            foundations[f].push(cards[0]);
            moves++;
            score += 10;
            render();
            return;
          }
        }
      }

      function autoMoveToFoundations() {
        let moved = true;
        justFlippedWaste = false;
        justFlippedCol = -1;
        while (moved) {
          moved = false;
          if (waste.length > 0) {
            const c = waste[waste.length - 1];
            for (let f = 0; f < 4; f++) {
              if (canMoveToFoundation(c, f)) {
                waste.pop();
                foundations[f].push(c);
                moves++;
                score += 10;
                moved = true;
                break;
              }
            }
          }
          for (let col = 0; col < 7; col++) {
            const pile = tableau[col];
            if (pile.length > 0) {
              const c = pile[pile.length - 1];
              for (let f = 0; f < 4; f++) {
                if (canMoveToFoundation(c, f)) {
                  pile.pop();
                  foundations[f].push(c);
                  if (pile.length > 0 && !pile[pile.length - 1].faceUp) {
                    pile[pile.length - 1].faceUp = true;
                    score += 5;
                  }
                  moves++;
                  score += 10;
                  moved = true;
                  break;
                }
              }
            }
          }
        }
        render();
      }

      function buildPipHTML(card) {
        if (card.rank <= 10) {
          const coords = PIP_COORDS[card.rank];
          const pips = coords.map(([x, y]) => {
            const isAce = card.rank === 1 ? "ace" : "";
            const isBottom = y > 55 ? "inverted" : "";
            return `<span class="pip ${isAce} ${isBottom}" style="left:${x}%;top:${y}%;">${card.suit}</span>`;
          }).join("");
          return `<div class="pip-field">${pips}</div>`;
        } else {
          const crown = card.rank === 13 ? "♛" : card.rank === 12 ? "♕" : "⚔️";
          return `
            <div class="pip-field">
              <div class="court-box">
                <div style="font-size:14px;">${crown}</div>
                <div>${card.label}${card.suit}</div>
              </div>
            </div>
          `;
        }
      }

      function createCardElement(card, payload, animClass = "") {
        const div = document.createElement("div");
        if (!card.faceUp) {
          div.className = "card face-down";
          return div;
        }
        div.className = `card ${isRed(card.suit) ? "red" : "black"} ${animClass}`;
        div.innerHTML = `
          <div class="card-top"><span>${card.label}</span><span>${card.suit}</span></div>
          ${buildPipHTML(card)}
        `;

        if (payload) {
          div.setAttribute("draggable", "true");
          div.ondragstart = (e) => {
            dragPayload = payload;
            e.dataTransfer.effectAllowed = "move";
            e.dataTransfer.setData("text/plain", JSON.stringify(payload));
            setTimeout(() => div.classList.add("dragging"), 0);
          };
          div.ondragend = () => {
            div.classList.remove("dragging");
            document.querySelectorAll(".drag-over").forEach(el => el.classList.remove("drag-over"));
          };
          div.ondblclick = (e) => {
            e.stopPropagation();
            tryQuickSendToFoundation(payload);
          };
        }
        return div;
      }

      function render() {
        document.getElementById("moves").textContent = `Moves: ${moves}`;
        document.getElementById("score").textContent = `Score: ${score}`;

        const stockEl = document.getElementById("stock");
        stockEl.innerHTML = "";
        if (stock.length > 0) {
          const back = document.createElement("div");
          back.className = "card face-down";
          back.style.position = "absolute";
          back.style.inset = "0";
          back.style.cursor = "pointer";
          stockEl.appendChild(back);
        } else {
          stockEl.textContent = "↻";
        }

        const wasteEl = document.getElementById("waste");
        wasteEl.innerHTML = "";
        if (waste.length > 1) {
          const under = waste[waste.length - 2];
          const underEl = createCardElement(under, null);
          underEl.style.position = "absolute";
          underEl.style.inset = "0";
          wasteEl.appendChild(underEl);
        }
        if (waste.length > 0) {
          const top = waste[waste.length - 1];
          const anim = justFlippedWaste ? "flip-in" : "";
          const cEl = createCardElement(top, { source: "waste" }, anim);
          cEl.style.position = "absolute";
          cEl.style.inset = "0";
          wasteEl.appendChild(cEl);
          justFlippedWaste = false;
        }

        for (let f = 0; f < 4; f++) {
          const fEl = document.getElementById(`f${f}`);
          fEl.innerHTML = SUITS[f];
          fEl.ondragover = (e) => {
            e.preventDefault();
            fEl.classList.add("drag-over");
          };
          fEl.ondragleave = () => fEl.classList.remove("drag-over");
          fEl.ondrop = (e) => {
            e.preventDefault();
            fEl.classList.remove("drag-over");
            handleDropOnFoundation(f);
          };

          if (foundations[f].length > 0) {
            const top = foundations[f][foundations[f].length - 1];
            const cEl = createCardElement(top, { source: "foundation", fIdx: f });
            cEl.style.position = "absolute";
            cEl.style.inset = "0";
            fEl.innerHTML = "";
            fEl.appendChild(cEl);
          }
        }

        const tabEl = document.getElementById("tableau");
        tabEl.innerHTML = "";
        for (let col = 0; col < 7; col++) {
          const colDiv = document.createElement("div");
          colDiv.className = "tableau-col";
          colDiv.ondragover = (e) => {
            e.preventDefault();
            colDiv.classList.add("drag-over");
          };
          colDiv.ondragleave = () => colDiv.classList.remove("drag-over");
          colDiv.ondrop = (e) => {
            e.preventDefault();
            colDiv.classList.remove("drag-over");
            handleDropOnTableau(col);
          };

          const pile = tableau[col];
          if (pile.length === 0) {
            const emptySlot = document.createElement("div");
            emptySlot.className = "slot";
            emptySlot.textContent = "K";
            colDiv.appendChild(emptySlot);
          } else {
            pile.forEach((card, idx) => {
              const payload = card.faceUp ? { source: "tableau", col: col, index: idx } : null;
              const isNewReveal = (justFlippedCol === col && idx === pile.length - 1);
              const cEl = createCardElement(card, payload, isNewReveal ? "flip-reveal" : "");
              cEl.style.position = "absolute";
              cEl.style.top = `${idx * 25}px`;
              cEl.style.left = "0";
              cEl.style.zIndex = idx + 1;
              colDiv.appendChild(cEl);
            });
          }
          tabEl.appendChild(colDiv);
        }
        justFlippedCol = -1;

        const totalFoundation = foundations.reduce((acc, p) => acc + p.length, 0);
        if (totalFoundation === 52) {
          document.getElementById("winBanner").style.display = "block";
        }
      }

      newGame();
    </script>
    </body>
    </html>
    """
    components.html(solitaire_html, height=650)


# ==============================================================================
# TAB 3: FORTNITE PAC-MAN (BATTLE BUS ROYALE)
# ==============================================================================
with tab3:
    fortnite_pacman_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      * {
        box-sizing: border-box;
        font-family: "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        user-select: none;
      }
      body {
        margin: 0;
        padding: 12px;
        background: radial-gradient(circle at top, #3b0764, #0f172a);
        color: #ffffff;
        display: flex;
        flex-direction: column;
        align-items: center;
        border-radius: 12px;
      }
      .hud {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        max-width: 480px;
        background: rgba(15, 23, 42, 0.85);
        border: 2px solid #a855f7;
        border-radius: 8px;
        padding: 8px 14px;
        margin-bottom: 10px;
        font-weight: 800;
        font-size: 14px;
      }
      .hud span.vbucks { color: #38bdf8; }
      .hud span.shield { color: #4ade80; }
      .hud span.storm { color: #f472b6; }
      canvas {
        border: 3px solid #a855f7;
        border-radius: 8px;
        background: #090d16;
        box-shadow: 0 0 25px rgba(168, 85, 247, 0.45);
      }
      .controls-bar {
        display: flex;
        gap: 10px;
        margin-top: 10px;
        align-items: center;
      }
      .btn {
        background: linear-gradient(135deg, #facc15, #f59e0b);
        color: #0f172a;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        font-weight: 900;
        cursor: pointer;
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }
      .btn:hover { filter: brightness(1.1); }
      .legend {
        font-size: 12px;
        color: #cbd5e1;
        margin-top: 8px;
        text-align: center;
      }
      .dpad {
        display: grid;
        grid-template-columns: repeat(3, 44px);
        gap: 4px;
        margin-top: 8px;
      }
      .dpad button {
        height: 38px;
        background: #1e293b;
        color: #f8fafc;
        border: 1px solid #64748b;
        border-radius: 6px;
        font-size: 16px;
        font-weight: bold;
        cursor: pointer;
      }
      .dpad button:active { background: #a855f7; }
    </style>
    </head>
    <body>
      <div class="hud">
        <span class="vbucks" id="scoreHud">💎 V-BUCKS: 0</span>
        <span class="storm" id="statusHud">🚌 DROP IN!</span>
        <span class="shield" id="livesHud">🛡️ SHIELDS: 3</span>
      </div>

      <canvas id="gameCanvas" width="456" height="456"></canvas>

      <div class="controls-bar">
        <button class="btn" onclick="resetGame()">🔄 New Drop</button>
        <div class="dpad">
          <div></div><button onclick="setDir(0, -1)">▲</button><div></div>
          <button onclick="setDir(-1, 0)">◀</button><button onclick="setDir(0, 1)">▼</button><button onclick="setDir(1, 0)">▶</button>
        </div>
      </div>

      <div class="legend">
        <b>🚌 Battle Bus</b> (You)  |  <b>🔹 Mini Shield</b> (+10)  |  <b>🧪 Chug Jug</b> (Eliminate Bosses!)  |  <b>👑 Midas / 🐱 Meowscles / 🍌 Peely / 🐟 Fishstick</b>
      </div>

    <script>
      const canvas = document.getElementById("gameCanvas");
      const ctx = canvas.getContext("2d");
      const TILE = 24;

      const INITIAL_MAP = [
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,2,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,2,1],
        [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
        [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,0,1],
        [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
        [1,1,1,1,0,1,1,1,3,1,3,1,1,1,0,1,1,1,1],
        [3,3,3,1,0,1,3,3,3,3,3,3,3,1,0,1,3,3,3],
        [1,1,1,1,0,1,3,1,1,3,1,1,3,1,0,1,1,1,1],
        [3,3,3,3,0,3,3,1,3,3,3,1,3,3,0,3,3,3,3],
        [1,1,1,1,0,1,3,1,1,1,1,1,3,1,0,1,1,1,1],
        [3,3,3,1,0,1,3,3,3,3,3,3,3,1,0,1,3,3,3],
        [1,1,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,1,1],
        [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
        [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
        [1,2,0,1,0,0,0,0,0,3,0,0,0,0,0,1,0,2,1],
        [1,1,0,1,0,1,0,1,1,1,1,1,0,1,0,1,0,1,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
      ];

      let map = [];
      let score = 0;
      let lives = 3;
      let powerTimer = 0;
      let gameOver = false;
      let victory = false;
      let tickCount = 0;

      let player = { x: 9, y: 16, dx: 0, dy: 0, nextDx: 0, nextDy: 0 };

      const BOSS_TEMPLATES = [
        { name: "Midas", emoji: "👑", color: "#facc15", x: 9, y: 8 },
        { name: "Meowscles", emoji: "🐱", color: "#f97316", x: 8, y: 10 },
        { name: "Peely", emoji: "🍌", color: "#eab308", x: 9, y: 10 },
        { name: "Fishstick", emoji: "🐟", color: "#38bdf8", x: 10, y: 10 }
      ];
      let bosses = [];

      function resetPositions() {
        player = { x: 9, y: 16, dx: 0, dy: 0, nextDx: 0, nextDy: 0 };
        bosses = BOSS_TEMPLATES.map(b => ({ ...b, dx: 0, dy: -1 }));
        powerTimer = 0;
      }

      function resetGame() {
        map = INITIAL_MAP.map(row => [...row]);
        score = 0;
        lives = 3;
        gameOver = false;
        victory = false;
        resetPositions();
        updateHud("🚌 USE ARROWS / WASD");
      }

      function updateHud(msg) {
        document.getElementById("scoreHud").textContent = `💎 V-BUCKS: ${score}`;
        document.getElementById("livesHud").textContent = `🛡️ SHIELDS: ${lives}`;
        if (msg) document.getElementById("statusHud").textContent = msg;
      }

      function setDir(dx, dy) {
        player.nextDx = dx;
        player.nextDy = dy;
      }

      function canMove(x, y) {
        if (y === 10 && (x < 0 || x >= 19)) return true;
        if (x < 0 || x >= 19 || y < 0 || y >= 19) return false;
        return map[y][x] !== 1;
      }

      function wrapX(x) {
        if (x < 0) return 18;
        if (x >= 19) return 0;
        return x;
      }

      function movePlayer() {
        if (canMove(player.x + player.nextDx, player.y + player.nextDy)) {
          player.dx = player.nextDx;
          player.dy = player.nextDy;
        }
        if (canMove(player.x + player.dx, player.y + player.dy)) {
          player.x = wrapX(player.x + player.dx);
          player.y += player.dy;
        }

        const tile = map[player.y][player.x];
        if (tile === 0) {
          map[player.y][player.x] = 3;
          score += 10;
        } else if (tile === 2) {
          map[player.y][player.x] = 3;
          score += 50;
          powerTimer = 45;
          updateHud("🧪 CHUG JUG ACTIVE!");
        }

        let remaining = 0;
        for (let r = 0; r < 19; r++) {
          for (let c = 0; c < 19; c++) {
            if (map[r][c] === 0 || map[r][c] === 2) remaining++;
          }
        }
        if (remaining === 0) {
          victory = true;
          updateHud("🏆 #1 VICTORY ROYALE!");
        }
      }

      function moveBosses() {
        const dirs = [
          { dx: 1, dy: 0 },
          { dx: -1, dy: 0 },
          { dx: 0, dy: 1 },
          { dx: 0, dy: -1 }
        ];

        bosses.forEach(b => {
          const validDirs = dirs.filter(d => {
            if (d.dx === -b.dx && d.dy === -b.dy) return false;
            return canMove(b.x + d.dx, b.y + d.dy);
          });

          let chosen;
          if (validDirs.length === 0) {
            chosen = { dx: -b.dx, dy: -b.dy };
          } else {
            validDirs.sort((a, c) => {
              const distA = Math.hypot((b.x + a.dx) - player.x, (b.y + a.dy) - player.y);
              const distC = Math.hypot((b.x + c.dx) - player.x, (b.y + c.dy) - player.y);
              return powerTimer > 0 ? distC - distA : distA - distC;
            });
            chosen = Math.random() < 0.7 ? validDirs[0] : validDirs[Math.floor(Math.random() * validDirs.length)];
          }

          if (canMove(b.x + chosen.dx, b.y + chosen.dy)) {
            b.dx = chosen.dx;
            b.dy = chosen.dy;
            b.x = wrapX(b.x + b.dx);
            b.y += b.dy;
          }
        });
      }

      function checkCollisions() {
        bosses.forEach(b => {
          if (b.x === player.x && b.y === player.y) {
            if (powerTimer > 0) {
              score += 200;
              b.x = 9;
              b.y = 10;
              updateHud(`💥 ELIMINATED ${b.name.toUpperCase()}! +200`);
            } else {
              lives--;
              if (lives <= 0) {
                gameOver = true;
                updateHud("⛈️ ELIMINATED BY THE STORM!");
              } else {
                resetPositions();
                updateHud("💔 SHIELD BROKEN! REDEPLOYING...");
              }
            }
          }
        });
      }

      function draw() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        for (let r = 0; r < 19; r++) {
          for (let c = 0; c < 19; c++) {
            const tile = map[r][c];
            const px = c * TILE;
            const py = r * TILE;

            if (tile === 1) {
              ctx.fillStyle = "#4c1d95";
              ctx.fillRect(px + 1, py + 1, TILE - 2, TILE - 2);
              ctx.strokeStyle = "#a855f7";
              ctx.lineWidth = 1.5;
              ctx.strokeRect(px + 2, py + 2, TILE - 4, TILE - 4);
            } else if (tile === 0) {
              ctx.fillStyle = "#38bdf8";
              ctx.beginPath();
              ctx.arc(px + TILE / 2, py + TILE / 2, 3.5, 0, Math.PI * 2);
              ctx.fill();
            } else if (tile === 2) {
              ctx.font = "16px sans-serif";
              ctx.textAlign = "center";
              ctx.textBaseline = "middle";
              ctx.fillText("🧪", px + TILE / 2, py + TILE / 2 + 1);
            }
          }
        }

        ctx.font = "20px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("🚌", player.x * TILE + TILE / 2, player.y * TILE + TILE / 2 + 1);

        bosses.forEach(b => {
          const bx = b.x * TILE + TILE / 2;
          const by = b.y * TILE + TILE / 2;

          ctx.beginPath();
          ctx.arc(bx, by, 10, 0, Math.PI * 2);
          ctx.fillStyle = powerTimer > 0 ? "#2563eb" : b.color;
          ctx.fill();

          ctx.font = "15px sans-serif";
          ctx.fillText(powerTimer > 0 ? "😱" : b.emoji, bx, by + 1);
        });

        if (gameOver || victory) {
          ctx.fillStyle = "rgba(9, 13, 22, 0.82)";
          ctx.fillRect(0, 0, canvas.width, canvas.height);

          ctx.fillStyle = victory ? "#facc15" : "#f43f5e";
          ctx.font = "900 28px sans-serif";
          ctx.textAlign = "center";
          ctx.fillText(victory ? "🏆 #1 VICTORY ROYALE!" : "⛈️ STORM ELIMINATION", canvas.width / 2, canvas.height / 2 - 15);

          ctx.fillStyle = "#ffffff";
          ctx.font = "700 16px sans-serif";
          ctx.fillText(`Final V-Bucks: ${score}  •  Click 'New Drop' to play again`, canvas.width / 2, canvas.height / 2 + 22);
        }
      }

      document.addEventListener("keydown", (e) => {
        if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(e.key)) {
          e.preventDefault();
        }
        if (e.key === "ArrowUp" || e.key.toLowerCase() === "w") setDir(0, -1);
        if (e.key === "ArrowDown" || e.key.toLowerCase() === "s") setDir(0, 1);
        if (e.key === "ArrowLeft" || e.key.toLowerCase() === "a") setDir(-1, 0);
        if (e.key === "ArrowRight" || e.key.toLowerCase() === "d") setDir(1, 0);
      });

      function gameLoop() {
        if (!gameOver && !victory) {
          tickCount++;
          movePlayer();
          checkCollisions();
          if (powerTimer === 0 || tickCount % 2 === 0) {
            moveBosses();
            checkCollisions();
          }
          if (powerTimer > 0) {
            powerTimer--;
            if (powerTimer === 0) updateHud("⛈️ STORM CLOSING IN!");
          }
          updateHud();
        }
        draw();
      }

      resetGame();
      setInterval(gameLoop, 165);
    </script>
    </body>
    </html>
    """
    components.html(fortnite_pacman_html, height=620)


# ==============================================================================
# TAB 4: COOKIE CLICKER (EXPANDED LONG-TERM EMPIRE + BLUE THEME)
# ==============================================================================
with tab4:
    cookie_clicker_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&family=Nunito:wght@600;700;800;900&display=swap" rel="stylesheet">
    <style>
      * {
        box-sizing: border-box;
        font-family: 'Nunito', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        user-select: none;
      }
      body {
        margin: 0;
        padding: 14px;
        background: radial-gradient(circle at top left, #1e40af, #0f172a 75%);
        color: #f0f9ff;
        border-radius: 14px;
        position: relative;
        overflow: hidden;
        height: 670px;
      }
      .layout {
        display: grid;
        grid-template-columns: 1fr 1.25fr;
        gap: 14px;
        height: 100%;
      }
      .bakery-panel {
        background: rgba(15, 23, 42, 0.65);
        border: 2px solid #38bdf8;
        border-radius: 12px;
        padding: 14px;
        text-align: center;
        display: flex;
        flex-direction: column;
        align-items: center;
        overflow-y: auto;
        box-shadow: 0 8px 24px rgba(2, 132, 199, 0.25);
      }
      .cookie-count {
        font-family: 'Fredoka', sans-serif;
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 2px;
        font-variant-numeric: tabular-nums;
        text-shadow: 0 2px 10px rgba(56, 189, 248, 0.45);
      }
      .cps-display {
        font-size: 13px;
        color: #7dd3fc;
        font-weight: 800;
        margin-bottom: 12px;
        font-variant-numeric: tabular-nums;
      }
      .big-cookie {
        width: 155px;
        height: 155px;
        min-height: 155px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 35%, #d97706, #92400e);
        border: 5px solid #38bdf8;
        box-shadow: 0 0 28px rgba(56, 189, 248, 0.45), inset 0 4px 12px rgba(255,255,255,0.28);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 94px;
        cursor: pointer;
        transition: transform 0.06s ease;
        position: relative;
      }
      .big-cookie:hover { transform: scale(1.04); }
      .big-cookie:active { transform: scale(0.93); }

      /* Prestige / Ascension Box */
      .prestige-box {
        margin-top: 12px;
        width: 100%;
        background: linear-gradient(135deg, rgba(30, 58, 138, 0.8), rgba(29, 78, 216, 0.6));
        border: 1.5px solid #60a5fa;
        border-radius: 8px;
        padding: 8px 10px;
        text-align: left;
      }
      .prestige-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 12px;
        font-weight: 800;
        color: #bae6fd;
      }
      .ascend-btn {
        background: linear-gradient(135deg, #38bdf8, #0284c7);
        color: #082f49;
        border: none;
        padding: 5px 10px;
        border-radius: 6px;
        font-weight: 900;
        font-size: 11px;
        cursor: pointer;
      }
      .ascend-btn:disabled {
        opacity: 0.45;
        cursor: not-allowed;
      }

      /* Upgrades Section */
      .upgrades-box {
        margin-top: 12px;
        width: 100%;
        text-align: left;
        flex: 1;
        display: flex;
        flex-direction: column;
      }
      .section-title {
        font-family: 'Fredoka', sans-serif;
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        color: #38bdf8;
        font-weight: 700;
        margin-bottom: 6px;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }
      .upgrades-scroll {
        overflow-y: auto;
        max-height: 220px;
        padding-right: 4px;
      }
      .upgrade-btn {
        width: 100%;
        background: rgba(30, 58, 138, 0.75);
        border: 1px solid #38bdf8;
        color: #ffffff;
        padding: 7px 10px;
        border-radius: 8px;
        margin-bottom: 6px;
        cursor: pointer;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 12px;
        font-weight: 800;
        transition: background 0.1s;
      }
      .upgrade-btn:disabled {
        opacity: 0.42;
        cursor: not-allowed;
        border-color: #1e3a8a;
      }
      .upgrade-btn:not(:disabled):hover {
        background: #2563eb;
      }
      .u-tag {
        font-size: 10px;
        background: #0284c7;
        color: #e0f2fe;
        padding: 1px 5px;
        border-radius: 4px;
        margin-right: 5px;
      }

      /* Right Store Panel */
      .store-panel {
        background: rgba(15, 23, 42, 0.65);
        border: 2px solid #38bdf8;
        border-radius: 12px;
        padding: 12px;
        display: flex;
        flex-direction: column;
        height: 100%;
        overflow: hidden;
        box-shadow: 0 8px 24px rgba(2, 132, 199, 0.25);
      }
      .bulk-bar {
        display: flex;
        gap: 4px;
      }
      .bulk-btn {
        background: #1e3a8a;
        border: 1px solid #38bdf8;
        color: #bae6fd;
        font-size: 11px;
        font-weight: 900;
        padding: 2px 8px;
        border-radius: 5px;
        cursor: pointer;
      }
      .bulk-btn.active {
        background: #38bdf8;
        color: #082f49;
      }
      .buildings-scroll {
        overflow-y: auto;
        flex: 1;
        padding-right: 4px;
        margin-top: 4px;
      }
      .building-btn {
        width: 100%;
        background: rgba(30, 58, 138, 0.65);
        border: 1px solid #0284c7;
        border-radius: 8px;
        padding: 8px 11px;
        margin-bottom: 7px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        cursor: pointer;
        color: inherit;
        text-align: left;
        transition: background 0.1s, transform 0.06s;
      }
      .building-btn:disabled {
        opacity: 0.42;
        cursor: not-allowed;
      }
      .building-btn:not(:disabled):hover {
        background: rgba(37, 99, 235, 0.85);
        border-color: #7dd3fc;
      }
      .building-btn:not(:disabled):active {
        transform: scale(0.985);
      }
      .b-left {
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .b-icon { font-size: 25px; }
      .b-name {
        font-weight: 900;
        font-size: 14px;
        color: #ffffff;
      }
      .b-mult {
        font-size: 10px;
        background: #0369a1;
        color: #7dd3fc;
        padding: 1px 5px;
        border-radius: 4px;
        margin-left: 4px;
      }
      .b-cost {
        font-size: 12px;
        color: #bae6fd;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
      }
      .b-count {
        font-family: 'Fredoka', sans-serif;
        font-size: 21px;
        font-weight: 700;
        color: #38bdf8;
        font-variant-numeric: tabular-nums;
      }

      /* Custom Scrollbar */
      ::-webkit-scrollbar { width: 6px; }
      ::-webkit-scrollbar-track { background: rgba(15, 23, 42, 0.4); border-radius: 4px; }
      ::-webkit-scrollbar-thumb { background: #0284c7; border-radius: 4px; }

      .float-text {
        position: absolute;
        font-family: 'Fredoka', sans-serif;
        font-weight: 700;
        color: #ffffff;
        font-size: 18px;
        pointer-events: none;
        text-shadow: 0 2px 6px rgba(0,0,0,0.9);
        animation: floatUp 0.85s ease-out forwards;
        z-index: 100;
      }
      @keyframes floatUp {
        0% { opacity: 1; transform: translateY(0) scale(1); }
        100% { opacity: 0; transform: translateY(-55px) scale(1.2); }
      }

      .golden-cookie {
        position: absolute;
        font-size: 42px;
        cursor: pointer;
        filter: drop-shadow(0 0 14px #38bdf8);
        animation: pulseGold 0.8s infinite alternate;
        z-index: 200;
      }
      @keyframes pulseGold {
        from { transform: scale(0.95) rotate(-8deg); }
        to { transform: scale(1.15) rotate(8deg); }
      }
    </style>
    </head>
    <body>
      <div class="layout">
        <div class="bakery-panel">
          <div id="cookieCount" class="cookie-count">0 Cookies</div>
          <div id="cpsDisplay" class="cps-display">per second: 0.0  •  per click: 1</div>

          <div id="bigCookie" class="big-cookie" onclick="clickCookie(event)">🍪</div>

          <div class="prestige-box">
            <div class="prestige-row">
              <span id="chipsInfo">✨ Heavenly Chips: 0 (+0% CPS)</span>
              <button id="ascendBtn" class="ascend-btn" onclick="ascendPrestige()" disabled>Ascend (+0)</button>
            </div>
            <div id="lifetimeInfo" style="font-size:10px;color:#93c5fd;margin-top:3px;">Lifetime baked: 0 (1M needed to Ascend)</div>
          </div>

          <div class="upgrades-box">
            <div class="section-title">
              <span>⚡ Research & Upgrades</span>
              <span id="upgCounter" style="font-size:11px;color:#bae6fd;">0 / 0</span>
            </div>
            <div id="upgradesScroll" class="upgrades-scroll"></div>
          </div>
        </div>

        <div class="store-panel">
          <div class="section-title">
            <span>🏭 Cookie Empire</span>
            <div class="bulk-bar">
              <button id="bulk1" class="bulk-btn active" onclick="setBuyQty(1)">1x</button>
              <button id="bulk10" class="bulk-btn" onclick="setBuyQty(10)">10x</button>
              <button id="bulk100" class="bulk-btn" onclick="setBuyQty(100)">100x</button>
            </div>
          </div>
          <div id="buildingsList" class="buildings-scroll"></div>
        </div>
      </div>

    <script>
      let cookies = 0;
      let lifetimeCookies = 0;
      let heavenlyChips = 0;
      let baseClickPower = 1;
      let clickCpsPct = 0; // % of CPS added to every click
      let globalCpsMult = 1;
      let buyQty = 1;

      const buildings = [
        { id: 0, name: "Cursor", icon: "👆", baseCost: 15, cps: 0.2, count: 0, mult: 1 },
        { id: 1, name: "Grandma", icon: "👵", baseCost: 100, cps: 1.5, count: 0, mult: 1 },
        { id: 2, name: "Cookie Farm", icon: "🌾", baseCost: 600, cps: 8, count: 0, mult: 1 },
        { id: 3, name: "Sugar Mine", icon: "⛏️", baseCost: 3000, cps: 35, count: 0, mult: 1 },
        { id: 4, name: "Bakery Factory", icon: "🏭", baseCost: 15000, cps: 140, count: 0, mult: 1 },
        { id: 5, name: "Quantum Oven", icon: "⚛️", baseCost: 75000, cps: 650, count: 0, mult: 1 },
        { id: 6, name: "Wizard Tower", icon: "🧙", baseCost: 380000, cps: 2800, count: 0, mult: 1 },
        { id: 7, name: "Alchemy Lab", icon: "⚗️", baseCost: 1900000, cps: 12500, count: 0, mult: 1 },
        { id: 8, name: "Cookie Portal", icon: "🌀", baseCost: 11000000, cps: 58000, count: 0, mult: 1 },
        { id: 9, name: "Time Machine", icon: "⏳", baseCost: 65000000, cps: 275000, count: 0, mult: 1 },
        { id: 10, name: "Antimatter Condenser", icon: "🌌", baseCost: 420000000, cps: 1350000, count: 0, mult: 1 },
        { id: 11, name: "Prism Harvester", icon: "💎", baseCost: 2800000000, cps: 6800000, count: 0, mult: 1 },
        { id: 12, name: "Chancemaker", icon: "🍀", baseCost: 19000000000, cps: 34000000, count: 0, mult: 1 },
        { id: 13, name: "Fractal Bakery", icon: "♾️", baseCost: 140000000000, cps: 185000000, count: 0, mult: 1 }
      ];

      // Rich Upgrade Catalog: Click Multipliers, Synergy Clicks, Global Milk Multipliers, and Building Doublers
      const upgrades = [
        // Click Power Upgrades
        { id: "c1", tag: "CLICK", name: "Reinforced Index Finger (2x Click)", cost: 50, req: () => true, apply: () => { baseClickPower *= 2; }, bought: false },
        { id: "c2", tag: "CLICK", name: "Titanium Rolling Pin (2x Click)", cost: 350, req: () => true, apply: () => { baseClickPower *= 2; }, bought: false },
        { id: "c3", tag: "CLICK", name: "Chocolate Chip Laser (3x Click)", cost: 2500, req: () => true, apply: () => { baseClickPower *= 3; }, bought: false },
        { id: "c4", tag: "CLICK", name: "Dark Matter Oven Mitt (4x Click)", cost: 18000, req: () => true, apply: () => { baseClickPower *= 4; }, bought: false },
        { id: "c5", tag: "SYNERGY", name: "Plastic Mouse (+2% of CPS per Click)", cost: 75000, req: () => lifetimeCookies >= 15000, apply: () => { clickCpsPct += 0.02; }, bought: false },
        { id: "c6", tag: "SYNERGY", name: "Diamond Mouse (+4% of CPS per Click)", cost: 1500000, req: () => lifetimeCookies >= 300000, apply: () => { clickCpsPct += 0.04; }, bought: false },
        { id: "c7", tag: "SYNERGY", name: "Cosmic Cursor Core (+8% of CPS per Click)", cost: 45000000, req: () => lifetimeCookies >= 10000000, apply: () => { clickCpsPct += 0.08; }, bought: false },
        { id: "c8", tag: "SYNERGY", name: "Omniverse Click Singularity (+15% CPS/Click)", cost: 2500000000, req: () => lifetimeCookies >= 500000000, apply: () => { clickCpsPct += 0.15; }, bought: false },

        // Global CPS Milk & Frosting Upgrades
        { id: "g1", tag: "GLOBAL", name: "Blueberry Milk (+15% All CPS)", cost: 5000, req: () => lifetimeCookies >= 1000, apply: () => { globalCpsMult *= 1.15; }, bought: false },
        { id: "g2", tag: "GLOBAL", name: "Sapphire Sugar Glaze (+25% All CPS)", cost: 120000, req: () => lifetimeCookies >= 25000, apply: () => { globalCpsMult *= 1.25; }, bought: false },
        { id: "g3", tag: "GLOBAL", name: "Cobalt Caramel Drizzle (+35% All CPS)", cost: 4500000, req: () => lifetimeCookies >= 900000, apply: () => { globalCpsMult *= 1.35; }, bought: false },
        { id: "g4", tag: "GLOBAL", name: "Nebula Frosting (+50% All CPS)", cost: 180000000, req: () => lifetimeCookies >= 40000000, apply: () => { globalCpsMult *= 1.50; }, bought: false },
        { id: "g5", tag: "GLOBAL", name: "Starlight Ambrosia (2x All CPS)", cost: 12000000000, req: () => lifetimeCookies >= 2500000000, apply: () => { globalCpsMult *= 2.0; }, bought: false }
      ];

      // Dynamically generate 2x milestone upgrades (at 10, 25, and 50 owned) for all 14 buildings
      buildings.forEach((b) => {
        const milestones = [
          { count: 10, multCost: 12, label: "Tier I" },
          { count: 25, multCost: 85, label: "Tier II" },
          { count: 50, multCost: 750, label: "Tier III" }
        ];
        milestones.forEach((m, mIdx) => {
          upgrades.push({
            id: `b_${b.id}_${mIdx}`,
            tag: "2X BOOST",
            name: `${b.icon} ${b.name} ${m.label} (2x Output)`,
            cost: Math.floor(b.baseCost * m.multCost),
            req: () => b.count >= m.count,
            apply: () => { b.mult *= 2; },
            bought: false
          });
        });
      });

      // Sort upgrades by cost so cheaper ones appear at the top
      upgrades.sort((a, b) => a.cost - b.cost);

      function formatNum(n) {
        if (n >= 1e15) return (n / 1e15).toFixed(2) + " Qa";
        if (n >= 1e12) return (n / 1e12).toFixed(2) + " T";
        if (n >= 1e9) return (n / 1e9).toFixed(2) + " B";
        if (n >= 1e6) return (n / 1e6).toFixed(2) + " M";
        if (n >= 1e3) return (n / 1e3).toFixed(1) + " K";
        return Math.floor(n).toLocaleString();
      }

      // Geometric series cost for buying `qty` buildings at once
      function getBulkCost(b, qty) {
        const r = 1.15;
        const firstPrice = b.baseCost * Math.pow(r, b.count);
        if (qty === 1) return Math.floor(firstPrice);
        return Math.floor(firstPrice * (Math.pow(r, qty) - 1) / (r - 1));
      }

      function getTotalCps() {
        const rawCps = buildings.reduce((sum, b) => sum + b.cps * b.count * b.mult, 0);
        const prestigeMult = 1 + heavenlyChips * 0.05;
        return rawCps * globalCpsMult * prestigeMult;
      }

      function getClickPower() {
        return baseClickPower + getTotalCps() * clickCpsPct;
      }

      function setBuyQty(q) {
        buyQty = q;
        [1, 10, 100].forEach(n => {
          document.getElementById(`bulk${n}`).classList.toggle("active", n === q);
        });
        updateUI();
      }

      function spawnFloatingText(x, y, text, color = "#ffffff") {
        const el = document.createElement("div");
        el.className = "float-text";
        el.style.left = `${x - 20}px`;
        el.style.top = `${y - 15}px`;
        el.style.color = color;
        el.textContent = text;
        document.body.appendChild(el);
        setTimeout(() => el.remove(), 850);
      }

      function clickCookie(e) {
        const gain = getClickPower();
        cookies += gain;
        lifetimeCookies += gain;
        spawnFloatingText(e.clientX, e.clientY, `+${formatNum(gain)}`, "#7dd3fc");
        updateUI();
      }

      function buyUpgrade(id) {
        const upg = upgrades.find(u => u.id === id);
        if (upg && !upg.bought && cookies >= upg.cost) {
          cookies -= upg.cost;
          upg.bought = true;
          upg.apply();
          updateUI();
        }
      }

      function buyBuilding(idx) {
        const b = buildings[idx];
        const cost = getBulkCost(b, buyQty);
        if (cookies >= cost) {
          cookies -= cost;
          b.count += buyQty;
          updateUI();
        }
      }

      function ascendPrestige() {
        const potentialChips = Math.floor(Math.sqrt(lifetimeCookies / 1000000));
        const newChips = potentialChips - heavenlyChips;
        if (newChips <= 0) return;

        heavenlyChips = potentialChips;
        cookies = 0;
        baseClickPower = 1;
        clickCpsPct = 0;
        globalCpsMult = 1;

        buildings.forEach(b => {
          b.count = 0;
          b.mult = 1;
        });
        upgrades.forEach(u => {
          u.bought = false;
        });

        spawnFloatingText(220, 260, `✨ ASCENDED! +${newChips} Heavenly Chips!`, "#38bdf8");
        updateUI();
      }

      function spawnGoldenCookie() {
        const gc = document.createElement("div");
        gc.className = "golden-cookie";
        gc.textContent = "💎";
        gc.title = "Click for Diamond Cookie Frenzy!";
        gc.style.left = `${40 + Math.random() * 500}px`;
        gc.style.top = `${40 + Math.random() * 480}px`;

        gc.onclick = (e) => {
          const bonus = Math.max(50, Math.floor(getTotalCps() * 30 + getClickPower() * 25));
          cookies += bonus;
          lifetimeCookies += bonus;
          spawnFloatingText(e.clientX, e.clientY, `💎 DIAMOND +${formatNum(bonus)}!`, "#38bdf8");
          gc.remove();
          updateUI();
        };

        document.body.appendChild(gc);
        setTimeout(() => { if (gc.parentNode) gc.remove(); }, 7000);
      }

      // Build static DOM elements ONCE so clicks never get interrupted
      function initStoreDOM() {
        const upgContainer = document.getElementById("upgradesScroll");
        upgrades.forEach((u) => {
          const btn = document.createElement("button");
          btn.id = `upg_btn_${u.id}`;
          btn.className = "upgrade-btn";
          btn.innerHTML = `<span><span class="u-tag">${u.tag}</span>${u.name}</span><span>🍪 ${formatNum(u.cost)}</span>`;
          btn.onclick = () => buyUpgrade(u.id);
          upgContainer.appendChild(btn);
        });

        const bList = document.getElementById("buildingsList");
        buildings.forEach((b, idx) => {
          const btn = document.createElement("button");
          btn.id = `b_btn_${idx}`;
          btn.className = "building-btn";
          btn.innerHTML = `
            <div class="b-left">
              <div class="b-icon">${b.icon}</div>
              <div>
                <div class="b-name">${b.name}<span id="b_mult_${idx}" class="b-mult" style="display:none;">2x</span></div>
                <div id="b_cost_${idx}" class="b-cost">🍪 ${formatNum(b.baseCost)} • +${formatNum(b.cps)}/s</div>
              </div>
            </div>
            <div id="b_count_${idx}" class="b-count">0</div>
          `;
          btn.onclick = () => buyBuilding(idx);
          bList.appendChild(btn);
        });
      }

      function updateUI() {
        const cps = getTotalCps();
        const clickVal = getClickPower();
        document.getElementById("cookieCount").textContent = `${formatNum(cookies)} Cookies`;
        document.getElementById("cpsDisplay").textContent = `per second: ${formatNum(cps)}  •  per click: ${formatNum(clickVal)}`;

        // Update Prestige box
        const potentialChips = Math.floor(Math.sqrt(lifetimeCookies / 1000000));
        const claimable = Math.max(0, potentialChips - heavenlyChips);
        document.getElementById("chipsInfo").textContent = `✨ Heavenly Chips: ${heavenlyChips} (+${heavenlyChips * 5}% CPS)`;
        document.getElementById("lifetimeInfo").textContent = `Lifetime baked: ${formatNum(lifetimeCookies)} (1M+ to Ascend)`;
        const ascendBtn = document.getElementById("ascendBtn");
        ascendBtn.textContent = `Ascend (+${claimable})`;
        ascendBtn.disabled = claimable <= 0;

        // Update Upgrades visibility & affordability
        let boughtCount = 0;
        upgrades.forEach((u) => {
          const btn = document.getElementById(`upg_btn_${u.id}`);
          if (u.bought) {
            boughtCount++;
            btn.style.display = "none";
          } else if (!u.req()) {
            btn.style.display = "none";
          } else {
            btn.style.display = "flex";
            btn.disabled = cookies < u.cost;
          }
        });
        document.getElementById("upgCounter").textContent = `${boughtCount} / ${upgrades.length} Unlocked`;

        // Update Buildings
        const prestigeMult = 1 + heavenlyChips * 0.05;
        buildings.forEach((b, idx) => {
          const cost = getBulkCost(b, buyQty);
          const eachCps = b.cps * b.mult * globalCpsMult * prestigeMult;
          const btn = document.getElementById(`b_btn_${idx}`);
          btn.disabled = cookies < cost;

          const multEl = document.getElementById(`b_mult_${idx}`);
          if (b.mult > 1) {
            multEl.style.display = "inline-block";
            multEl.textContent = `${b.mult}x`;
          } else {
            multEl.style.display = "none";
          }

          document.getElementById(`b_cost_${idx}`).textContent =
            `🍪 ${formatNum(cost)} (${buyQty}x) • +${eachCps >= 10 ? formatNum(eachCps) : eachCps.toFixed(1)}/s ea`;
          document.getElementById(`b_count_${idx}`).textContent = b.count;
        });
      }

      initStoreDOM();
      updateUI();

      setInterval(() => {
        const earned = getTotalCps() / 10;
        cookies += earned;
        lifetimeCookies += earned;
        updateUI();
      }, 100);

      setInterval(spawnGoldenCookie, 16000);
    </script>
    </body>
    </html>
    """
    components.html(cookie_clicker_html, height=680)


# ==============================================================================
# TAB 5: AMAZOOM SHOPPING SIMULATOR (WITH PICTURES + COMFORT & COZY ITEMS)
# ==============================================================================
with tab5:
    amazoom_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      * {
        box-sizing: border-box;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      }
      body {
        margin: 0;
        padding: 0;
        background: #eaeded;
        color: #0f1111;
        border-radius: 10px;
        overflow: hidden;
      }
      .navbar {
        background: #131921;
        color: #ffffff;
        padding: 10px 14px;
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .brand {
        font-size: 20px;
        font-weight: 900;
        letter-spacing: -0.5px;
        color: #ffffff;
        white-space: nowrap;
      }
      .brand span { color: #ff9900; }
      .sandbox-tag {
        background: #232f3e;
        color: #febd69;
        font-size: 10px;
        font-weight: 800;
        padding: 2px 6px;
        border-radius: 4px;
        border: 1px solid #ff9900;
        white-space: nowrap;
      }
      .search-bar {
        flex: 1;
        display: flex;
      }
      .search-bar input {
        width: 100%;
        padding: 8px 12px;
        border: none;
        border-radius: 6px 0 0 6px;
        font-size: 13px;
        outline: none;
      }
      .search-btn {
        background: #febd69;
        border: none;
        padding: 0 14px;
        border-radius: 0 6px 6px 0;
        font-weight: 800;
        cursor: pointer;
      }
      .cart-pill {
        background: #232f3e;
        border: 1px solid #ff9900;
        color: #ffffff;
        padding: 6px 12px;
        border-radius: 6px;
        font-weight: 800;
        font-size: 13px;
        white-space: nowrap;
      }

      .subnav {
        background: #232f3e;
        color: #ffffff;
        padding: 7px 12px;
        display: flex;
        gap: 6px;
        overflow-x: auto;
        align-items: center;
      }
      .cat-btn {
        background: transparent;
        border: 1px solid transparent;
        color: #ffffff;
        font-size: 12px;
        font-weight: 700;
        padding: 4px 9px;
        border-radius: 4px;
        cursor: pointer;
        white-space: nowrap;
      }
      .cat-btn:hover { border-color: #ffffff; }
      .cat-btn.active {
        background: #ff9900;
        color: #0f1111;
      }

      .main-grid {
        display: grid;
        grid-template-columns: 1.65fr 1fr;
        gap: 12px;
        padding: 12px;
        height: 580px;
      }
      .catalog-pane {
        overflow-y: auto;
        padding-right: 4px;
      }
      .filter-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #ffffff;
        padding: 7px 12px;
        border-radius: 6px;
        margin-bottom: 10px;
        font-size: 12px;
        font-weight: 700;
        border: 1px solid #d5d9d9;
      }
      .filter-bar select {
        padding: 4px 8px;
        border-radius: 4px;
        border: 1px solid #adb1b8;
        font-size: 12px;
        font-weight: 600;
      }
      .products-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
      }
      .product-card {
        background: #ffffff;
        border: 1px solid #d5d9d9;
        border-radius: 8px;
        padding: 10px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        transition: box-shadow 0.12s, transform 0.1s;
      }
      .product-card:hover {
        box-shadow: 0 4px 14px rgba(0,0,0,0.14);
        transform: translateY(-1px);
      }
      .p-img-wrap {
        width: 100%;
        height: 112px;
        background: #f8fafc;
        border-radius: 6px;
        overflow: hidden;
        margin-bottom: 7px;
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 1px solid #e2e8f0;
      }
      .p-img-wrap img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
      }
      .p-badge-overlay {
        position: absolute;
        top: 6px;
        left: 6px;
        background: rgba(19, 25, 33, 0.82);
        color: #febd69;
        font-size: 10px;
        font-weight: 800;
        padding: 2px 6px;
        border-radius: 4px;
      }
      .p-cat {
        font-size: 10px;
        font-weight: 800;
        color: #565959;
        text-transform: uppercase;
      }
      .p-title {
        font-size: 13px;
        font-weight: 700;
        color: #0f1111;
        margin: 2px 0 4px 0;
        line-height: 1.25;
      }
      .p-rating {
        font-size: 11px;
        color: #ffa41c;
        font-weight: 700;
      }
      .p-rating span { color: #007185; }
      .p-price {
        font-size: 18px;
        font-weight: 900;
        color: #0f1111;
        margin: 4px 0;
      }
      .prime-badge {
        font-size: 11px;
        font-weight: 900;
        color: #00a8e1;
        margin-bottom: 6px;
      }
      .prime-badge span { color: #565959; font-weight: 500; }
      .add-cart-btn {
        width: 100%;
        background: #ffd814;
        border: 1px solid #fcd200;
        border-radius: 999px;
        padding: 6px 10px;
        font-size: 12px;
        font-weight: 800;
        cursor: pointer;
        color: #0f1111;
      }
      .add-cart-btn:hover { background: #f7ca00; }

      .cart-pane {
        background: #ffffff;
        border: 1px solid #d5d9d9;
        border-radius: 8px;
        padding: 12px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
        overflow: hidden;
      }
      .cart-header {
        font-size: 16px;
        font-weight: 900;
        border-bottom: 1px solid #e7e7e7;
        padding-bottom: 6px;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }
      .clear-cart-link {
        font-size: 11px;
        color: #007185;
        cursor: pointer;
        font-weight: 700;
      }
      .cart-items-list {
        flex: 1;
        overflow-y: auto;
        margin: 8px 0;
      }
      .cart-item {
        display: flex;
        align-items: center;
        gap: 8px;
        border-bottom: 1px solid #f0f2f2;
        padding: 6px 0;
        font-size: 12px;
      }
      .ci-thumb {
        width: 38px;
        height: 38px;
        border-radius: 4px;
        object-fit: cover;
        border: 1px solid #e2e8f0;
        flex-shrink: 0;
      }
      .ci-info {
        flex: 1;
        min-width: 0;
      }
      .ci-name {
        font-weight: 700;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .ci-price { color: #b12704; font-weight: 800; }
      .qty-controls {
        display: flex;
        align-items: center;
        gap: 4px;
      }
      .qty-btn {
        width: 22px;
        height: 22px;
        border: 1px solid #d5d9d9;
        background: #f0f2f2;
        border-radius: 4px;
        font-weight: 900;
        cursor: pointer;
      }
      .promo-row {
        display: flex;
        gap: 4px;
        margin-bottom: 8px;
      }
      .promo-row input {
        flex: 1;
        padding: 5px 8px;
        font-size: 11px;
        border: 1px solid #adb1b8;
        border-radius: 4px;
      }
      .promo-btn {
        background: #e7e9ec;
        border: 1px solid #adb1b8;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        padding: 0 8px;
        cursor: pointer;
      }
      .summary-box {
        border-top: 1px solid #e7e7e7;
        padding-top: 8px;
        font-size: 12px;
      }
      .sum-line {
        display: flex;
        justify-content: space-between;
        margin-bottom: 3px;
      }
      .sum-total {
        font-size: 16px;
        font-weight: 900;
        color: #b12704;
        margin-top: 4px;
      }
      .checkout-btn {
        width: 100%;
        background: #ffa41c;
        border: 1px solid #ff8f00;
        border-radius: 8px;
        padding: 9px;
        font-weight: 900;
        font-size: 13px;
        cursor: pointer;
        margin-top: 8px;
      }
      .checkout-btn:hover { background: #fa8900; }
      .order-toast {
        background: #dcfce7;
        border: 1px solid #16a34a;
        color: #14532d;
        padding: 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 800;
        margin-top: 6px;
        display: none;
        text-align: center;
      }
    </style>
    </head>
    <body>
      <div class="navbar">
        <div class="brand">ama<span>zoom</span></div>
        <span class="sandbox-tag">PRETEND SHOP</span>
        <div class="search-bar">
          <input id="searchInput" type="text" placeholder="Search pillows, blankets, hoodies, laptops, snacks..." oninput="renderCatalog()" />
          <button class="search-btn" onclick="renderCatalog()">🔍</button>
        </div>
        <div class="cart-pill" id="navCartCount">🛒 0 items</div>
      </div>

      <div class="subnav" id="categoryBar"></div>

      <div class="main-grid">
        <div class="catalog-pane">
          <div class="filter-bar">
            <span id="resultCount">Showing items</span>
            <div>
              Sort by:
              <select id="sortSelect" onchange="renderCatalog()">
                <option value="featured">Featured</option>
                <option value="low">Price: Low to High</option>
                <option value="high">Price: High to Low</option>
                <option value="rating">Top Customer Rated</option>
              </select>
            </div>
          </div>
          <div class="products-grid" id="productsGrid"></div>
        </div>

        <div class="cart-pane">
          <div class="cart-header">
            <span>🛒 Shopping Cart</span>
            <span class="clear-cart-link" onclick="clearCart()">Empty Cart</span>
          </div>

          <div class="cart-items-list" id="cartList"></div>

          <div>
            <div class="promo-row">
              <input id="promoInput" type="text" placeholder="Code: SAVE20 or COZY50" />
              <button class="promo-btn" onclick="applyPromo()">Apply</button>
            </div>
            <div id="promoStatus" style="font-size:11px;color:#16a34a;font-weight:700;margin-bottom:4px;"></div>

            <div class="summary-box">
              <div class="sum-line"><span>Items (<span id="sumQty">0</span>):</span><span id="sumSub">$0.00</span></div>
              <div class="sum-line"><span>Promo Discount:</span><span id="sumDisc" style="color:#16a34a;">-$0.00</span></div>
              <div class="sum-line"><span>Pretend Shipping:</span><span style="color:#007185;font-weight:700;">FREE</span></div>
              <div class="sum-line sum-total"><span>Cart Total:</span><span id="sumTotal">$0.00</span></div>
            </div>

            <button class="checkout-btn" onclick="placeSandboxOrder()">✨ Complete Pretend Checkout</button>
            <div id="orderToast" class="order-toast"></div>
          </div>
        </div>
      </div>

    <script>
      const PHOTOS = {
        pillow: "https://images.unsplash.com/photo-1584100936595-c0654b55a2e2?auto=format&fit=crop&w=400&q=80",
        blanket: "https://images.unsplash.com/photo-1580301762395-21ce84d00bc6?auto=format&fit=crop&w=400&q=80",
        bedding: "https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?auto=format&fit=crop&w=400&q=80",
        robe: "https://images.unsplash.com/photo-1616627561839-074385245ff6?auto=format&fit=crop&w=400&q=80",
        slippers: "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=400&q=80",
        candle: "https://images.unsplash.com/photo-1602874801007-bd458bb1b8b6?auto=format&fit=crop&w=400&q=80",
        mug: "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=400&q=80",
        sofa: "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?auto=format&fit=crop&w=400&q=80",
        laptop: "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=400&q=80",
        headphones: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=400&q=80",
        monitor: "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?auto=format&fit=crop&w=400&q=80",
        phone: "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=400&q=80",
        watch: "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=400&q=80",
        camera: "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=400&q=80",
        speaker: "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=400&q=80",
        console: "https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?auto=format&fit=crop&w=400&q=80",
        keyboard: "https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=400&q=80",
        chair: "https://images.unsplash.com/photo-1598550476439-6847785fcea6?auto=format&fit=crop&w=400&q=80",
        coffee: "https://images.unsplash.com/photo-1517668808822-9ebb02f2a0e6?auto=format&fit=crop&w=400&q=80",
        kitchen: "https://images.unsplash.com/photo-1556910103-1c02745aae4d?auto=format&fit=crop&w=400&q=80",
        fitness: "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=400&q=80",
        tent: "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=400&q=80",
        basketball: "https://images.unsplash.com/photo-1519861531473-9200262188bf?auto=format&fit=crop&w=400&q=80",
        bike: "https://images.unsplash.com/photo-1532298229144-0ec0c57515c7?auto=format&fit=crop&w=400&q=80",
        hoodie: "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=400&q=80",
        backpack: "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=400&q=80",
        guitar: "https://images.unsplash.com/photo-1510915361894-db8b60106cb1?auto=format&fit=crop&w=400&q=80",
        books: "https://images.unsplash.com/photo-1512820790803-83ca734da794?auto=format&fit=crop&w=400&q=80",
        snacks: "https://images.unsplash.com/photo-1621939514649-280e2ee25f60?auto=format&fit=crop&w=400&q=80",
        chocolate: "https://images.unsplash.com/photo-1549007994-cb92caebd54b?auto=format&fit=crop&w=400&q=80"
      };

      const CATALOG = [
        { id: 101, name: "CloudPlush Cooling Shredded Memory Foam Pillows (2-Pack)", cat: "Comfort & Cozy", price: 54.99, rating: 4.9, reviews: 28400, img: PHOTOS.pillow, emoji: "🛏️", badge: "BEST SELLER" },
        { id: 102, name: "15-lb Chunky Knit Weighted Blanket (Queen Size)", cat: "Comfort & Cozy", price: 89.99, rating: 4.9, reviews: 19200, img: PHOTOS.blanket, emoji: "🧶", badge: "COZY PICK" },
        { id: 103, name: "Sherpa Fleece Oversized Wearable Blanket Hoodie", cat: "Comfort & Cozy", price: 39.99, rating: 4.8, reviews: 41200, img: PHOTOS.hoodie, emoji: "🧥", badge: "TOP RATED" },
        { id: 104, name: "Heated Electric Micro-Plush Throw Blanket with Auto-Off", cat: "Comfort & Cozy", price: 64.50, rating: 4.7, reviews: 14300, img: PHOTOS.blanket, emoji: "🔥" },
        { id: 105, name: "Ergonomic Backrest Reading & Bed Rest Pillow with Arms", cat: "Comfort & Cozy", price: 46.99, rating: 4.8, reviews: 11800, img: PHOTOS.pillow, emoji: "🛋️" },
        { id: 106, name: "3-Inch Gel-Infused Memory Foam Mattress Topper", cat: "Comfort & Cozy", price: 119.00, rating: 4.8, reviews: 22900, img: PHOTOS.bedding, emoji: "☁️" },
        { id: 107, name: "Luxury Hotel Waffle-Weave Spa Bathrobe", cat: "Comfort & Cozy", price: 58.00, rating: 4.8, reviews: 9450, img: PHOTOS.robe, emoji: "👘" },
        { id: 108, name: "Memory Foam Fuzzy Fleece House Slippers", cat: "Comfort & Cozy", price: 24.99, rating: 4.7, reviews: 33100, img: PHOTOS.slippers, emoji: "🥿" },
        { id: 109, name: "4-Piece 100% Bamboo Cooling Bed Sheet Set", cat: "Comfort & Cozy", price: 69.99, rating: 4.8, reviews: 17600, img: PHOTOS.bedding, emoji: "🛌" },
        { id: 110, name: "Aromatherapy Lavender & Vanilla Soy Candle Trio", cat: "Comfort & Cozy", price: 28.99, rating: 4.8, reviews: 8740, img: PHOTOS.candle, emoji: "🕯️" },
        { id: 111, name: "Ultra-Soft Velvet Corduroy Throw Pillow Covers (Set of 4)", cat: "Comfort & Cozy", price: 22.99, rating: 4.7, reviews: 15200, img: PHOTOS.pillow, emoji: "🧸" },
        { id: 112, name: "Full-Body U-Shaped Maternity & Side Sleeper Pillow", cat: "Comfort & Cozy", price: 52.00, rating: 4.7, reviews: 26800, img: PHOTOS.pillow, emoji: "🌙" },
        { id: 113, name: "Ultrasonic Essential Oil Cool Mist Diffuser", cat: "Comfort & Cozy", price: 32.99, rating: 4.7, reviews: 19400, img: PHOTOS.candle, emoji: "🌿" },
        { id: 114, name: "Giant Bean Bag Lounger Chair with Memory Foam Fill", cat: "Comfort & Cozy", price: 149.00, rating: 4.8, reviews: 6320, img: PHOTOS.sofa, emoji: "🛋️" },
        { id: 115, name: "Temperature-Control Smart Heated Ceramic Mug", cat: "Comfort & Cozy", price: 79.99, rating: 4.6, reviews: 5190, img: PHOTOS.mug, emoji: "☕" },
        { id: 116, name: "Cashmere-Feel Cozy Lounge Pajama Set", cat: "Comfort & Cozy", price: 44.99, rating: 4.8, reviews: 10400, img: PHOTOS.robe, emoji: "🧦" },

        { id: 1, name: "UltraBook Pro 16-Inch M-Series Laptop", cat: "Electronics", price: 1899.99, rating: 4.9, reviews: 4210, img: PHOTOS.laptop, emoji: "💻", badge: "PRO PICK" },
        { id: 2, name: "Noise-Canceling Studio Wireless Headphones", cat: "Electronics", price: 279.00, rating: 4.8, reviews: 8930, img: PHOTOS.headphones, emoji: "🎧" },
        { id: 3, name: "4K OLED Curved Ultrawide 34-Inch Monitor", cat: "Electronics", price: 749.99, rating: 4.7, reviews: 1520, img: PHOTOS.monitor, emoji: "🖥️" },
        { id: 4, name: "Pro Smartphone Titanium 512GB Unlocked", cat: "Electronics", price: 1099.00, rating: 4.8, reviews: 6400, img: PHOTOS.phone, emoji: "📱" },
        { id: 6, name: "Smart Fitness & Sleep Tracker Watch Ultra", cat: "Electronics", price: 329.00, rating: 4.7, reviews: 3110, img: PHOTOS.watch, emoji: "⌚" },
        { id: 7, name: "Mirrorless 4K Vlogging Camera Kit", cat: "Electronics", price: 849.00, rating: 4.8, reviews: 740, img: PHOTOS.camera, emoji: "📷" },
        { id: 8, name: "Portable Waterproof 360 Bluetooth Speaker", cat: "Electronics", price: 89.99, rating: 4.7, reviews: 12400, img: PHOTOS.speaker, emoji: "🔊" },
        { id: 11, name: "2TB NVMe High-Speed Portable SSD", cat: "Electronics", price: 169.99, rating: 4.9, reviews: 2190, img: PHOTOS.laptop, emoji: "💾" },
        { id: 12, name: "Ambient Sunset Projection Lamp", cat: "Electronics", price: 24.99, rating: 4.6, reviews: 9410, img: PHOTOS.candle, emoji: "💡" },

        { id: 13, name: "Next-Gen 8K Home Gaming Console", cat: "Gaming", price: 499.99, rating: 4.9, reviews: 18500, img: PHOTOS.console, emoji: "🎮", badge: "HOT" },
        { id: 15, name: "Wireless Hall-Effect Pro Controller", cat: "Gaming", price: 149.99, rating: 4.7, reviews: 2340, img: PHOTOS.console, emoji: "🕹️" },
        { id: 16, name: "Hot-Swappable RGB Mechanical Keyboard", cat: "Gaming", price: 119.00, rating: 4.8, reviews: 4120, img: PHOTOS.keyboard, emoji: "⌨️" },
        { id: 19, name: "Ergonomic Lumbar Reclining Gaming Chair", cat: "Gaming", price: 289.00, rating: 4.6, reviews: 6700, img: PHOTOS.chair, emoji: "🪑" },
        { id: 20, name: "Studio USB Podcast & Streaming Mic", cat: "Gaming", price: 99.00, rating: 4.8, reviews: 8100, img: PHOTOS.headphones, emoji: "🎙️" },
        { id: 21, name: "Handheld PC Gaming Console 1TB", cat: "Gaming", price: 649.00, rating: 4.8, reviews: 2940, img: PHOTOS.console, emoji: "👾" },

        { id: 23, name: "Barista Espresso & Cappuccino Machine", cat: "Home & Kitchen", price: 599.00, rating: 4.8, reviews: 7450, img: PHOTOS.coffee, emoji: "☕" },
        { id: 24, name: "Dual-Basket Digital Air Fryer 8-Quart", cat: "Home & Kitchen", price: 129.99, rating: 4.8, reviews: 21300, img: PHOTOS.kitchen, emoji: "🍟" },
        { id: 26, name: "Enameled Cast Iron Dutch Oven 6-Quart", cat: "Home & Kitchen", price: 79.99, rating: 4.9, reviews: 14200, img: PHOTOS.kitchen, emoji: "🍲" },
        { id: 28, name: "Artisan 5-Quart Stand Mixer", cat: "Home & Kitchen", price: 349.99, rating: 4.9, reviews: 16400, img: PHOTOS.kitchen, emoji: "🧁" },
        { id: 30, name: "Japanese Damascus 8-Inch Chef Knife", cat: "Home & Kitchen", price: 115.00, rating: 4.9, reviews: 3200, img: PHOTOS.kitchen, emoji: "🔪" },
        { id: 32, name: "Electric Gooseneck Pour-Over Kettle", cat: "Home & Kitchen", price: 64.99, rating: 4.8, reviews: 5890, img: PHOTOS.coffee, emoji: "🫖" },

        { id: 34, name: "Adjustable Dumbbells Pair (5 to 52.5 lbs)", cat: "Sports & Outdoors", price: 349.00, rating: 4.8, reviews: 9120, img: PHOTOS.fitness, emoji: "🏋️" },
        { id: 36, name: "4-Person Waterproof Instant Camping Tent", cat: "Sports & Outdoors", price: 139.00, rating: 4.6, reviews: 7850, img: PHOTOS.tent, emoji: "⛺" },
        { id: 38, name: "Official Leather Indoor/Outdoor Basketball", cat: "Sports & Outdoors", price: 69.99, rating: 4.8, reviews: 5120, img: PHOTOS.basketball, emoji: "🏀" },
        { id: 40, name: "750W Fat-Tire Folding Electric Bike", cat: "Sports & Outdoors", price: 999.00, rating: 4.6, reviews: 1450, img: PHOTOS.bike, emoji: "🚲" },
        { id: 43, name: "Extra-Thick Cushioned Non-Slip Yoga Mat", cat: "Sports & Outdoors", price: 29.99, rating: 4.7, reviews: 22100, img: PHOTOS.fitness, emoji: "🧘" },

        { id: 45, name: "Retro High-Top Leather Sneakers", cat: "Fashion", price: 135.00, rating: 4.8, reviews: 6900, img: PHOTOS.slippers, emoji: "👟" },
        { id: 47, name: "Heavyweight Fleece Pullover Hoodie", cat: "Fashion", price: 54.99, rating: 4.8, reviews: 14900, img: PHOTOS.hoodie, emoji: "🧥" },
        { id: 48, name: "Water-Resistant Laptop Travel Backpack", cat: "Fashion", price: 49.99, rating: 4.8, reviews: 27400, img: PHOTOS.backpack, emoji: "🎒" },
        { id: 55, name: "Acoustic-Electric Cutaway Guitar Bundle", cat: "Books & Media", price: 219.99, rating: 4.7, reviews: 4520, img: PHOTOS.guitar, emoji: "🎸" },
        { id: 57, name: "Hardcover Fantasy & Sci-Fi Collector Box Set", cat: "Books & Media", price: 68.00, rating: 4.9, reviews: 12400, img: PHOTOS.books, emoji: "📚" },
        { id: 61, name: "Movie Night Gourmet Popcorn & Snack Variety Box", cat: "Grocery & Snacks", price: 29.99, rating: 4.7, reviews: 24500, img: PHOTOS.snacks, emoji: "🍿" },
        { id: 63, name: "Artisan Belgian Milk Chocolate Truffles Box", cat: "Grocery & Snacks", price: 34.99, rating: 4.8, reviews: 8920, img: PHOTOS.chocolate, emoji: "🍫" }
      ];

      const CATEGORIES = [
        "All",
        "Comfort & Cozy",
        "Electronics",
        "Gaming",
        "Home & Kitchen",
        "Sports & Outdoors",
        "Fashion",
        "Books & Media",
        "Grocery & Snacks"
      ];

      let activeCategory = "All";
      let cart = {};
      let discountPct = 0;
      let flatDiscount = 0;

      function fallbackSvg(emoji) {
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="300" height="180" viewBox="0 0 300 180">
          <rect width="300" height="180" fill="#f1f5f9"/>
          <text x="150" y="95" font-size="64" text-anchor="middle" dominant-baseline="middle">${emoji}</text>
        </svg>`;
        return "data:image/svg+xml;charset=UTF-8," + encodeURIComponent(svg);
      }

      function initCategories() {
        const bar = document.getElementById("categoryBar");
        bar.innerHTML = "";
        CATEGORIES.forEach(cat => {
          const btn = document.createElement("button");
          btn.className = `cat-btn ${cat === activeCategory ? "active" : ""}`;
          btn.textContent = cat === "Comfort & Cozy" ? "🛋️ Comfort & Cozy" : cat;
          btn.onclick = () => {
            activeCategory = cat;
            document.querySelectorAll(".cat-btn").forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            renderCatalog();
          };
          bar.appendChild(btn);
        });
      }

      function renderCatalog() {
        const query = document.getElementById("searchInput").value.trim().toLowerCase();
        const sortMode = document.getElementById("sortSelect").value;

        let filtered = CATALOG.filter(item => {
          const matchesCat = activeCategory === "All" || item.cat === activeCategory;
          const matchesQuery = item.name.toLowerCase().includes(query) || item.cat.toLowerCase().includes(query);
          return matchesCat && matchesQuery;
        });

        if (sortMode === "low") filtered.sort((a, b) => a.price - b.price);
        else if (sortMode === "high") filtered.sort((a, b) => b.price - a.price);
        else if (sortMode === "rating") filtered.sort((a, b) => b.rating - a.rating);

        document.getElementById("resultCount").textContent = `Showing ${filtered.length} of ${CATALOG.length} items`;

        const grid = document.getElementById("productsGrid");
        grid.innerHTML = "";

        filtered.forEach(item => {
          const card = document.createElement("div");
          card.className = "product-card";
          const inCartQty = cart[item.id] || 0;
          const fb = fallbackSvg(item.emoji);
          const badgeHtml = item.badge ? `<span class="p-badge-overlay">${item.badge}</span>` : "";

          card.innerHTML = `
            <div>
              <div class="p-img-wrap">
                ${badgeHtml}
                <img src="${item.img}" alt="${item.name}" loading="lazy" onerror="this.onerror=null;this.src='${fb}';" />
              </div>
              <div class="p-cat">${item.cat}</div>
              <div class="p-title">${item.name}</div>
              <div class="p-rating">★★★★★ ${item.rating} <span>(${item.reviews.toLocaleString()})</span></div>
            </div>
            <div>
              <div class="p-price">$${item.price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</div>
              <div class="prime-badge">✓prime <span>FREE Pretend Delivery</span></div>
              <button class="add-cart-btn" onclick="addToCart(${item.id})">
                ${inCartQty > 0 ? `Add Another (${inCartQty} in cart)` : "Add to Cart"}
              </button>
            </div>
          `;
          grid.appendChild(card);
        });
      }

      function addToCart(id) {
        cart[id] = (cart[id] || 0) + 1;
        document.getElementById("orderToast").style.display = "none";
        renderCatalog();
        renderCart();
      }

      function changeQty(id, delta) {
        if (!cart[id]) return;
        cart[id] += delta;
        if (cart[id] <= 0) delete cart[id];
        renderCatalog();
        renderCart();
      }

      function clearCart() {
        cart = {};
        discountPct = 0;
        flatDiscount = 0;
        document.getElementById("promoStatus").textContent = "";
        document.getElementById("orderToast").style.display = "none";
        renderCatalog();
        renderCart();
      }

      function applyPromo() {
        const code = document.getElementById("promoInput").value.trim().toUpperCase();
        const status = document.getElementById("promoStatus");
        if (code === "SAVE20") {
          discountPct = 0.20;
          flatDiscount = 0;
          status.textContent = "✅ SAVE20 applied: 20% off your cart!";
          status.style.color = "#16a34a";
        } else if (code === "COZY50") {
          discountPct = 0;
          flatDiscount = 50;
          status.textContent = "✅ COZY50 applied: $50.00 off!";
          status.style.color = "#16a34a";
        } else {
          status.textContent = "Try codes: SAVE20 or COZY50";
          status.style.color = "#b12704";
        }
        renderCart();
      }

      function renderCart() {
        const list = document.getElementById("cartList");
        list.innerHTML = "";

        const ids = Object.keys(cart).map(Number);
        let totalQty = 0;
        let subtotal = 0;

        if (ids.length === 0) {
          list.innerHTML = `<div style="text-align:center;color:#565959;margin-top:45px;font-size:13px;">Your Amazoom Cart is empty.<br>Click <b>Add to Cart</b> on any item!</div>`;
        } else {
          ids.forEach(id => {
            const item = CATALOG.find(p => p.id === id);
            const qty = cart[id];
            const lineTotal = item.price * qty;
            totalQty += qty;
            subtotal += lineTotal;
            const fb = fallbackSvg(item.emoji);

            const row = document.createElement("div");
            row.className = "cart-item";
            row.innerHTML = `
              <img class="ci-thumb" src="${item.img}" alt="${item.name}" onerror="this.onerror=null;this.src='${fb}';" />
              <div class="ci-info">
                <div class="ci-name">${item.name}</div>
                <div class="ci-price">$${lineTotal.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</div>
              </div>
              <div class="qty-controls">
                <button class="qty-btn" onclick="changeQty(${id}, -1)">-</button>
                <span style="font-weight:800;min-width:16px;text-align:center;">${qty}</span>
                <button class="qty-btn" onclick="changeQty(${id}, 1)">+</button>
              </div>
            `;
            list.appendChild(row);
          });
        }

        const discAmount = Math.min(subtotal, subtotal * discountPct + (subtotal > 0 ? flatDiscount : 0));
        const finalTotal = Math.max(0, subtotal - discAmount);

        document.getElementById("navCartCount").textContent = `🛒 ${totalQty} item${totalQty === 1 ? "" : "s"}`;
        document.getElementById("sumQty").textContent = totalQty;
        document.getElementById("sumSub").textContent = `$${subtotal.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
        document.getElementById("sumDisc").textContent = `-$${discAmount.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
        document.getElementById("sumTotal").textContent = `$${finalTotal.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
      }

      function placeSandboxOrder() {
        const ids = Object.keys(cart);
        const toast = document.getElementById("orderToast");
        if (ids.length === 0) {
          toast.style.display = "block";
          toast.style.background = "#fef3c7";
          toast.style.borderColor = "#f59e0b";
          toast.style.color = "#92400e";
          toast.textContent = "Add at least one item to your cart first!";
          return;
        }
        const totalStr = document.getElementById("sumTotal").textContent;
        const orderNum = Math.floor(100000 + Math.random() * 900000);
        cart = {};
        renderCatalog();
        renderCart();
        toast.style.display = "block";
        toast.style.background = "#dcfce7";
        toast.style.borderColor = "#16a34a";
        toast.style.color = "#14532d";
        toast.textContent = `🎉 Pretend Order #AMZ-${orderNum} placed for ${totalStr}! ($0.00 charged — sandbox mode)`;
      }

      initCategories();
      renderCatalog();
      renderCart();
    </script>
    </body>
    </html>
    """
    components.html(amazoom_html, height=660)
