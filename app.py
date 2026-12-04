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
    - **Cookie Clicker:** Click buildings on the right to automate!
    - **Vice City 3D (GTA):** `W/A/S/D` to move/drive, `Left/Right` arrows or mouse to look, `F` to enter/exit car, `Space` to sprint/nitro.
    """)

st.title("🎮 Streamlit Game Arcade")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🧩 Sudoku",
    "🃏 Solitaire",
    "🚌 Fortnite",
    "🍪 Cookies",
    "🌴 Vice City 3D (GTA)"
])

# ==============================================================================
# TAB 1: SUDOKU (ENHANCED VISUAL DESIGN, BOLDING & COLOR)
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
      /* Alternating 3x3 subgrid tint for crisp visual separation */
      .cell.box-alt {{
        background-color: #f1f5f9;
      }}
      /* Thick 3x3 subgrid borders */
      .cell:nth-child(3n) {{ border-right: 3px solid #1e293b; }}
      .cell:nth-child(9n) {{ border-right: none; }}
      .row-thick-bottom {{ border-bottom: 3px solid #1e293b !important; }}
      .row-last {{ border-bottom: none !important; }}

      /* Bold & Colorful Number Hierarchy */
      .cell.given {{
        font-weight: 900;
        color: #0f172a;
      }}
      .cell.user-val {{
        font-weight: 800;
        color: #2563eb;
      }}

      /* Row & Column Sightline of Selected Cell */
      .cell.sightline {{
        background-color: #dbeafe !important;
      }}
      /* All Matching Numbers Across Board */
      .cell.same-number {{
        background-color: #7dd3fc !important;
        color: #0c4a6e !important;
      }}
      /* Exact Clicked Cell */
      .cell.selected {{
        background-color: #fef08a !important;
        outline: 3px solid #f59e0b;
        outline-offset: -3px;
        z-index: 2;
      }}
      /* Rule Conflict */
      .cell.error {{
        background-color: #fecaca !important;
        color: #b91c1c !important;
        font-weight: 900 !important;
      }}

      /* 3x3 Pencil Mark Mini-Grid */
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

      /* Colorful Numpad */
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

            // Checkerboard tinting for the nine 3x3 subgrids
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

        // Rebuild numpad with remaining digit counts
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
# TAB 2: KLONDIKE SOLITAIRE (MOUSE DRAG & DROP + FLIP ANIMATION)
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
        min-height: 620px;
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
        min-height: 380px;
      }
      .card {
        width: 100%;
        aspect-ratio: 2.5 / 3.5;
        border-radius: 6px;
        background: #ffffff;
        border: 1px solid #94a3b8;
        box-shadow: 0 2px 4px rgba(0,0,0,0.35);
        padding: 4px 6px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        position: relative;
        transform-style: preserve-3d;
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
        font-size: 14px;
        font-weight: 800;
        line-height: 1;
        display: flex;
        justify-content: space-between;
      }
      .card-center {
        font-size: 24px;
        text-align: center;
        line-height: 1;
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

      function createCardElement(card, payload, animClass = "") {
        const div = document.createElement("div");
        if (!card.faceUp) {
          div.className = "card face-down";
          return div;
        }
        div.className = `card ${isRed(card.suit) ? "red" : "black"} ${animClass}`;
        div.innerHTML = `
          <div class="card-top"><span>${card.label}</span><span>${card.suit}</span></div>
          <div class="card-center">${card.suit}</div>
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
              cEl.style.top = `${idx * 24}px`;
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
    components.html(solitaire_html, height=640)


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
# TAB 4: COOKIE CLICKER
# ==============================================================================
with tab4:
    cookie_clicker_html = """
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
        padding: 14px;
        background: radial-gradient(circle at top left, #78350f, #451a03);
        color: #fef3c7;
        border-radius: 12px;
        position: relative;
        overflow: hidden;
        min-height: 620px;
      }
      .layout {
        display: grid;
        grid-template-columns: 1fr 1.15fr;
        gap: 16px;
        align-items: start;
      }
      .bakery-panel {
        background: rgba(0, 0, 0, 0.3);
        border: 2px solid #b45309;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
        display: flex;
        flex-direction: column;
        align-items: center;
      }
      .cookie-count {
        font-size: 30px;
        font-weight: 900;
        color: #ffffff;
        margin-bottom: 2px;
      }
      .cps-display {
        font-size: 14px;
        color: #fcd34d;
        font-weight: 700;
        margin-bottom: 18px;
      }
      .big-cookie {
        width: 175px;
        height: 175px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 35%, #d97706, #92400e);
        border: 6px solid #78350f;
        box-shadow: 0 10px 25px rgba(0,0,0,0.5), inset 0 4px 10px rgba(255,255,255,0.25);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 105px;
        cursor: pointer;
        transition: transform 0.06s ease;
        position: relative;
      }
      .big-cookie:hover { transform: scale(1.04); }
      .big-cookie:active { transform: scale(0.93); }

      .upgrades-box {
        margin-top: 18px;
        width: 100%;
        text-align: left;
      }
      .section-title {
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        color: #fbbf24;
        font-weight: 800;
        margin-bottom: 8px;
      }
      .upgrade-btn {
        width: 100%;
        background: #92400e;
        border: 1px solid #f59e0b;
        color: #ffffff;
        padding: 8px 10px;
        border-radius: 8px;
        margin-bottom: 6px;
        cursor: pointer;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 13px;
        font-weight: 700;
      }
      .upgrade-btn:disabled {
        opacity: 0.45;
        cursor: not-allowed;
        border-color: #78350f;
      }
      .upgrade-btn:not(:disabled):hover {
        background: #b45309;
      }

      .store-panel {
        background: rgba(0, 0, 0, 0.3);
        border: 2px solid #b45309;
        border-radius: 12px;
        padding: 14px;
      }
      .building-btn {
        width: 100%;
        background: rgba(120, 53, 15, 0.75);
        border: 1px solid #d97706;
        border-radius: 8px;
        padding: 9px 12px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        cursor: pointer;
        color: inherit;
        text-align: left;
        transition: background 0.1s, transform 0.06s;
      }
      .building-btn:disabled {
        opacity: 0.45;
        cursor: not-allowed;
      }
      .building-btn:not(:disabled):hover {
        background: rgba(180, 83, 9, 0.95);
      }
      .building-btn:not(:disabled):active {
        transform: scale(0.98);
      }
      .b-left {
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .b-icon { font-size: 26px; }
      .b-name { font-weight: 800; font-size: 15px; color: #ffffff; }
      .b-cost { font-size: 12px; color: #fde68a; font-weight: 700; }
      .b-count { font-size: 22px; font-weight: 900; color: #fcd34d; }

      .float-text {
        position: absolute;
        font-weight: 900;
        color: #ffffff;
        font-size: 18px;
        pointer-events: none;
        text-shadow: 0 2px 4px rgba(0,0,0,0.8);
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
        filter: drop-shadow(0 0 12px #facc15);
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

          <div class="upgrades-box">
            <div class="section-title">⚡ Click Power Upgrades</div>
            <div id="clickUpgrades"></div>
          </div>
        </div>

        <div class="store-panel">
          <div class="section-title">🏭 Cookie Buildings (Click to Buy)</div>
          <div id="buildingsList"></div>
        </div>
      </div>

    <script>
      let cookies = 0;
      let clickPower = 1;

      const clickUpgrades = [
        { id: 0, name: "Reinforced Index Finger", mult: 2, cost: 50, bought: false },
        { id: 1, name: "Titanium Rolling Pin", mult: 2, cost: 350, bought: false },
        { id: 2, name: "Chocolate Chip Laser", mult: 3, cost: 2500, bought: false },
        { id: 3, name: "Dark Matter Oven", mult: 4, cost: 18000, bought: false }
      ];

      const buildings = [
        { name: "Cursor", icon: "👆", baseCost: 15, cps: 0.2, count: 0 },
        { name: "Grandma", icon: "👵", baseCost: 100, cps: 1.5, count: 0 },
        { name: "Cookie Farm", icon: "🌾", baseCost: 600, cps: 8, count: 0 },
        { name: "Sugar Mine", icon: "⛏️", baseCost: 3000, cps: 35, count: 0 },
        { name: "Bakery Factory", icon: "🏭", baseCost: 15000, cps: 140, count: 0 },
        { name: "Quantum Oven", icon: "⚛️", baseCost: 75000, cps: 650, count: 0 }
      ];

      function formatNum(n) {
        if (n >= 1e6) return (n / 1e6).toFixed(2) + "M";
        if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
        return Math.floor(n).toLocaleString();
      }

      function getBuildingCost(b) {
        return Math.floor(b.baseCost * Math.pow(1.15, b.count));
      }

      function getTotalCps() {
        return buildings.reduce((sum, b) => sum + b.cps * b.count, 0);
      }

      function spawnFloatingText(x, y, text, color = "#ffffff") {
        const el = document.createElement("div");
        el.className = "float-text";
        el.style.left = `${x - 15}px`;
        el.style.top = `${y - 15}px`;
        el.style.color = color;
        el.textContent = text;
        document.body.appendChild(el);
        setTimeout(() => el.remove(), 850);
      }

      function clickCookie(e) {
        cookies += clickPower;
        spawnFloatingText(e.clientX, e.clientY, `+${formatNum(clickPower)}`);
        updateUI();
      }

      function buyClickUpgrade(idx) {
        const upg = clickUpgrades[idx];
        if (!upg.bought && cookies >= upg.cost) {
          cookies -= upg.cost;
          upg.bought = true;
          clickPower *= upg.mult;
          updateUI();
        }
      }

      function buyBuilding(idx) {
        const b = buildings[idx];
        const cost = getBuildingCost(b);
        if (cookies >= cost) {
          cookies -= cost;
          b.count++;
          updateUI();
        }
      }

      function spawnGoldenCookie() {
        const gc = document.createElement("div");
        gc.className = "golden-cookie";
        gc.textContent = "🌟";
        gc.title = "Click for Bonus Cookies!";
        gc.style.left = `${40 + Math.random() * 480}px`;
        gc.style.top = `${40 + Math.random() * 440}px`;

        gc.onclick = (e) => {
          const bonus = Math.max(25, Math.floor(getTotalCps() * 20 + clickPower * 15));
          cookies += bonus;
          spawnFloatingText(e.clientX, e.clientY, `🌟 GOLDEN +${formatNum(bonus)}!`, "#facc15");
          gc.remove();
          updateUI();
        };

        document.body.appendChild(gc);
        setTimeout(() => { if (gc.parentNode) gc.remove(); }, 6500);
      }

      function initStoreDOM() {
        const upgEl = document.getElementById("clickUpgrades");
        clickUpgrades.forEach((u, idx) => {
          const btn = document.createElement("button");
          btn.id = `upg_btn_${idx}`;
          btn.className = "upgrade-btn";
          btn.innerHTML = `<span>${u.name} (${u.mult}x click)</span><span>🍪 ${formatNum(u.cost)}</span>`;
          btn.onclick = () => buyClickUpgrade(idx);
          upgEl.appendChild(btn);
        });
        const maxedMsg = document.createElement("div");
        maxedMsg.id = "upg_maxed_msg";
        maxedMsg.style.cssText = "font-size:12px;color:#fde68a;display:none;";
        maxedMsg.textContent = "All click upgrades maxed out!";
        upgEl.appendChild(maxedMsg);

        const bList = document.getElementById("buildingsList");
        buildings.forEach((b, idx) => {
          const btn = document.createElement("button");
          btn.id = `b_btn_${idx}`;
          btn.className = "building-btn";
          btn.innerHTML = `
            <div class="b-left">
              <div class="b-icon">${b.icon}</div>
              <div>
                <div class="b-name">${b.name}</div>
                <div id="b_cost_${idx}" class="b-cost">🍪 ${formatNum(b.baseCost)} • +${b.cps}/s</div>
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
        document.getElementById("cookieCount").textContent = `${formatNum(cookies)} Cookies`;
        document.getElementById("cpsDisplay").textContent = `per second: ${cps.toFixed(1)}  •  per click: ${formatNum(clickPower)}`;

        let allBought = true;
        clickUpgrades.forEach((u, idx) => {
          const btn = document.getElementById(`upg_btn_${idx}`);
          if (u.bought) {
            btn.style.display = "none";
          } else {
            allBought = false;
            btn.disabled = cookies < u.cost;
          }
        });
        document.getElementById("upg_maxed_msg").style.display = allBought ? "block" : "none";

        buildings.forEach((b, idx) => {
          const cost = getBuildingCost(b);
          const btn = document.getElementById(`b_btn_${idx}`);
          btn.disabled = cookies < cost;
          document.getElementById(`b_cost_${idx}`).textContent = `🍪 ${formatNum(cost)} • +${b.cps}/s`;
          document.getElementById(`b_count_${idx}`).textContent = b.count;
        });
      }

      initStoreDOM();
      updateUI();

      setInterval(() => {
        cookies += getTotalCps() / 10;
        updateUI();
      }, 100);

      setInterval(spawnGoldenCookie, 18000);
    </script>
    </body>
    </html>
    """
    components.html(cookie_clicker_html, height=620)


# ==============================================================================
# TAB 5: VICE CITY 3D (FIRST-PERSON OPEN-WORLD GTA-STYLE GAME)
# ==============================================================================
with tab5:
    gta_fp_html = """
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
        background: linear-gradient(160deg, #1e1b4b, #090d16);
        color: #ffffff;
        display: flex;
        flex-direction: column;
        align-items: center;
        border-radius: 12px;
      }
      .hud-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        max-width: 640px;
        background: rgba(15, 23, 42, 0.9);
        border: 2px solid #ec4899;
        border-radius: 8px;
        padding: 8px 14px;
        margin-bottom: 10px;
        font-weight: 900;
        font-size: 14px;
        box-shadow: 0 0 15px rgba(236, 72, 153, 0.35);
      }
      .cash { color: #4ade80; font-size: 16px; }
      .wanted { color: #facc15; letter-spacing: 2px; font-size: 16px; }
      .health { color: #f43f5e; }
      .mode-pill {
        background: #ec4899;
        color: #ffffff;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 11px;
        text-transform: uppercase;
      }
      canvas {
        border: 3px solid #38bdf8;
        border-radius: 10px;
        background: #0f172a;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.75);
        cursor: crosshair;
      }
      .controls-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        max-width: 640px;
        margin-top: 10px;
        font-size: 12px;
        color: #cbd5e1;
      }
      .btn {
        background: linear-gradient(135deg, #ec4899, #8b5cf6);
        color: #ffffff;
        border: none;
        padding: 7px 14px;
        border-radius: 6px;
        font-weight: 800;
        cursor: pointer;
      }
      .btn:hover { filter: brightness(1.12); }
    </style>
    </head>
    <body>
      <div class="hud-bar">
        <span class="cash" id="cashHud">💵 $0</span>
        <span class="mode-pill" id="modeHud">🚶 ON FOOT</span>
        <span class="wanted" id="wantedHud">☆☆☆☆☆</span>
        <span class="health" id="hpHud">❤️ 100%</span>
      </div>

      <canvas id="view3d" width="640" height="360"></canvas>

      <div class="controls-footer">
        <button class="btn" onclick="resetCity()">🌴 Respawn in Vice City</button>
        <div>
          <b>W/S:</b> Forward/Back  •  <b>A/D:</b> Strafe  •  <b>◀/▶ or Mouse:</b> Look  •  <b>F:</b> Enter/Exit Car  •  <b>Space:</b> Sprint / Nitro
        </div>
      </div>

    <script>
      const canvas = document.getElementById("view3d");
      const ctx = canvas.getContext("2d");
      const W = canvas.width;
      const H = canvas.height;

      // 20x20 Open-World City Grid (0 = Asphalt Street, 1-4 = Neon Skyscrapers / Buildings)
      const CITY_MAP = [
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,0,0,2,2,0,0,0,0,3,3,0,0,0,0,0,1],
        [1,0,2,2,0,0,2,2,0,0,0,0,3,3,0,0,4,4,0,1],
        [1,0,2,2,0,0,0,0,0,0,0,0,0,0,0,0,4,4,0,1],
        [1,0,0,0,0,0,0,0,0,3,3,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,4,4,0,0,3,3,0,0,2,2,0,0,0,0,1],
        [1,2,2,0,0,4,4,0,0,0,0,0,0,2,2,0,0,3,3,1],
        [1,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,3,1],
        [1,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,1],
        [1,0,0,3,3,0,0,0,0,0,0,0,0,0,0,4,4,0,0,1],
        [1,0,0,3,3,0,0,0,0,0,0,0,0,0,0,4,4,0,0,1],
        [1,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,1],
        [1,4,4,0,0,0,2,2,0,0,0,0,3,3,0,0,0,2,2,1],
        [1,4,4,0,0,0,2,2,0,0,0,0,3,3,0,0,0,2,2,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,3,3,0,0,0,0,0,4,4,0,0,0,0,2,2,0,0,1],
        [1,0,3,3,0,0,2,2,0,4,4,0,0,3,3,2,2,0,0,1],
        [1,0,0,0,0,0,2,2,0,0,0,0,0,3,3,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
      ];

      const WALL_PALETTE = {
        1: { light: "#db2777", dark: "#9d174d" }, // Neon Magenta Perimeter
        2: { light: "#0284c7", dark: "#0369a1" }, // Ocean Blue Tower
        3: { light: "#7c3aed", dark: "#5b21b6" }, // Vice Purple Plaza
        4: { light: "#d97706", dark: "#b45309" }  // Sunset Gold Hotel
      };

      let player = { x: 9.5, y: 9.5, angle: 0, hp: 100, cash: 0, wanted: 0, inCar: false };
      let entities = []; // Cash stacks, Medkits, Sports Cars, Police Cruisers
      let keys = {};
      let bustedTimer = 0;
      let flashMsg = "";
      let flashTimer = 0;

      function showBanner(msg) {
        flashMsg = msg;
        flashTimer = 90;
      }

      function resetCity() {
        player = { x: 9.5, y: 9.5, angle: 0, hp: 100, cash: 0, wanted: 0, inCar: false };
        bustedTimer = 0;
        entities = [
          // Cash Stashes
          { type: "cash", x: 4.5, y: 3.5, active: true },
          { type: "cash", x: 14.5, y: 3.5, active: true },
          { type: "cash", x: 4.5, y: 14.5, active: true },
          { type: "cash", x: 15.5, y: 14.5, active: true },
          { type: "cash", x: 9.5, y: 1.5, active: true },
          { type: "cash", x: 9.5, y: 18.5, active: true },
          { type: "cash", x: 1.5, y: 10.5, active: true },
          { type: "cash", x: 18.5, y: 10.5, active: true },

          // Medkits
          { type: "medkit", x: 9.5, y: 6.5, active: true },
          { type: "medkit", x: 9.5, y: 13.5, active: true },

          // Drivable Sports Cars
          { type: "car", x: 11.5, y: 8.5, active: true },
          { type: "car", x: 5.5, y: 11.5, active: true },

          // Patrolling Police Cruisers
          { type: "cop", x: 2.5, y: 4.5, active: true, dir: 0 },
          { type: "cop", x: 17.5, y: 4.5, active: true, dir: Math.PI },
          { type: "cop", x: 16.5, y: 17.5, active: true, dir: -Math.PI / 2 }
        ];
        showBanner("WELCOME TO VICE CITY 3D! Collect $ & hijack a sports car (F)!");
        updateHud();
      }

      function updateHud() {
        document.getElementById("cashHud").textContent = `💵 $${player.cash.toLocaleString()}`;
        document.getElementById("hpHud").textContent = `❤️ ${Math.max(0, Math.round(player.hp))}%`;

        const modeEl = document.getElementById("modeHud");
        modeEl.textContent = player.inCar ? "🏎️ IN SPORTS CAR" : "🚶 ON FOOT";
        modeEl.style.background = player.inCar ? "#0284c7" : "#ec4899";

        const stars = "★".repeat(player.wanted) + "☆".repeat(5 - player.wanted);
        document.getElementById("wantedHud").textContent = stars;
      }

      function isWalkable(x, y) {
        const gx = Math.floor(x);
        const gy = Math.floor(y);
        if (gx < 0 || gx >= 20 || gy < 0 || gy >= 20) return false;
        return CITY_MAP[gy][gx] === 0;
      }

      function toggleCar() {
        if (bustedTimer > 0) return;
        if (player.inCar) {
          player.inCar = false;
          entities.push({ type: "car", x: player.x - Math.cos(player.angle) * 0.6, y: player.y - Math.sin(player.angle) * 0.6, active: true });
          showBanner("Exited Sports Car");
          updateHud();
          return;
        }

        // Check nearby parked car
        for (let ent of entities) {
          if (ent.type === "car" && ent.active) {
            if (Math.hypot(ent.x - player.x, ent.y - player.y) < 1.35) {
              ent.active = false;
              player.inCar = true;
              player.wanted = Math.min(5, player.wanted + 1);
              showBanner("🏎️ GRAND THEFT AUTO! +1 Wanted Star!");
              updateHud();
              return;
            }
          }
        }
        showBanner("Walk closer to a Sports Car (🏎️) and press F!");
      }

      function updateWorld() {
        if (bustedTimer > 0) {
          bustedTimer--;
          if (bustedTimer === 0) resetCity();
          return;
        }

        if (flashTimer > 0) flashTimer--;

        // Rotation (Arrow keys or Q/E)
        const turnSpeed = player.inCar ? 0.048 : 0.042;
        if (keys["ArrowLeft"] || keys["q"]) player.angle -= turnSpeed;
        if (keys["ArrowRight"] || keys["e"]) player.angle += turnSpeed;

        // Movement speed
        const isSprinting = keys[" "];
        let moveSpeed = player.inCar
          ? (isSprinting ? 0.115 : 0.075)
          : (isSprinting ? 0.068 : 0.045);

        let dx = 0;
        let dy = 0;
        if (keys["w"] || keys["ArrowUp"]) {
          dx += Math.cos(player.angle) * moveSpeed;
          dy += Math.sin(player.angle) * moveSpeed;
        }
        if (keys["s"] || keys["ArrowDown"]) {
          dx -= Math.cos(player.angle) * (moveSpeed * 0.7);
          dy -= Math.sin(player.angle) * (moveSpeed * 0.7);
        }
        if (!player.inCar) {
          if (keys["a"]) {
            dx += Math.cos(player.angle - Math.PI / 2) * (moveSpeed * 0.8);
            dy += Math.sin(player.angle - Math.PI / 2) * (moveSpeed * 0.8);
          }
          if (keys["d"]) {
            dx += Math.cos(player.angle + Math.PI / 2) * (moveSpeed * 0.8);
            dy += Math.sin(player.angle + Math.PI / 2) * (moveSpeed * 0.8);
          }
        } else {
          // Car steering with A/D while moving
          if (keys["a"]) player.angle -= 0.042;
          if (keys["d"]) player.angle += 0.042;
        }

        // Sliding wall collision
        const pad = 0.25;
        if (isWalkable(player.x + dx + Math.sign(dx) * pad, player.y)) player.x += dx;
        if (isWalkable(player.x, player.y + dy + Math.sign(dy) * pad)) player.y += dy;

        // Entity interactions & Police AI
        entities.forEach(ent => {
          if (!ent.active) return;
          const dist = Math.hypot(ent.x - player.x, ent.y - player.y);

          if (ent.type === "cash" && dist < 0.75) {
            player.cash += 250;
            player.wanted = Math.min(5, player.wanted + 1);
            // Respawn cash elsewhere
            let nx, ny;
            do {
              nx = Math.floor(Math.random() * 18) + 1.5;
              ny = Math.floor(Math.random() * 18) + 1.5;
            } while (!isWalkable(nx, ny));
            ent.x = nx;
            ent.y = ny;
            showBanner("💵 STASH COLLECTED (+$250) • WANTED LEVEL UP!");
            updateHud();
          }

          if (ent.type === "medkit" && dist < 0.75 && player.hp < 100) {
            player.hp = 100;
            ent.active = false;
            setTimeout(() => { ent.active = true; }, 12000);
            showBanner("❤️ HEALTH RESTORED TO 100%!");
            updateHud();
          }

          if (ent.type === "cop") {
            const copSpeed = player.wanted > 0 ? 0.025 + player.wanted * 0.006 : 0.02;
            if (player.wanted > 0) {
              // Pursue player
              const toPlayer = Math.atan2(player.y - ent.y, player.x - ent.x);
              const vx = Math.cos(toPlayer) * copSpeed;
              const vy = Math.sin(toPlayer) * copSpeed;
              if (isWalkable(ent.x + vx, ent.y)) ent.x += vx;
              else ent.y += (Math.random() > 0.5 ? 1 : -1) * copSpeed;
              if (isWalkable(ent.x, ent.y + vy)) ent.y += vy;
            } else {
              // Patrol street
              const vx = Math.cos(ent.dir) * copSpeed;
              const vy = Math.sin(ent.dir) * copSpeed;
              if (isWalkable(ent.x + vx, ent.y + vy)) {
                ent.x += vx;
                ent.y += vy;
              } else {
                ent.dir += Math.PI / 2;
              }
            }

            if (dist < 0.7 && player.wanted > 0) {
              player.hp -= 0.9;
              updateHud();
              if (player.hp <= 0) {
                bustedTimer = 140;
                showBanner("🚨 BUSTED! POLICE CONFISCATED YOUR CASH!");
              }
            }
          }
        });
      }

      function render3D() {
        // Sunset Vice City Sky Gradient
        const skyGrad = ctx.createLinearGradient(0, 0, 0, H / 2);
        skyGrad.addColorStop(0, "#1e1b4b");
        skyGrad.addColorStop(0.55, "#701a75");
        skyGrad.addColorStop(1, "#f97316");
        ctx.fillStyle = skyGrad;
        ctx.fillRect(0, 0, W, H / 2);

        // Retro Synthwave Sun on Horizon
        ctx.fillStyle = "#fde047";
        ctx.beginPath();
        ctx.arc(W * 0.72, H * 0.44, 34, 0, Math.PI * 2);
        ctx.fill();

        // Asphalt Street Floor
        const floorGrad = ctx.createLinearGradient(0, H / 2, 0, H);
        floorGrad.addColorStop(0, "#1e293b");
        floorGrad.addColorStop(1, "#090d16");
        ctx.fillStyle = floorGrad;
        ctx.fillRect(0, H / 2, W, H / 2);

        // Raycasting Walls (First-Person 3D Perspective)
        const FOV = Math.PI / 3;
        const NUM_RAYS = 160;
        const stripW = W / NUM_RAYS;
        const zBuffer = new Array(NUM_RAYS);

        for (let i = 0; i < NUM_RAYS; i++) {
          const rayAngle = (player.angle - FOV / 2) + (i / NUM_RAYS) * FOV;
          const sin = Math.sin(rayAngle);
          const cos = Math.cos(rayAngle);

          let dist = 0;
          let hitType = 0;
          let side = 0;

          while (dist < 22) {
            dist += 0.04;
            const rx = player.x + cos * dist;
            const ry = player.y + sin * dist;
            const gx = Math.floor(rx);
            const gy = Math.floor(ry);

            if (gx < 0 || gx >= 20 || gy < 0 || gy >= 20) {
              hitType = 1;
              break;
            }
            if (CITY_MAP[gy][gx] !== 0) {
              hitType = CITY_MAP[gy][gx];
              const hitX = rx - gx;
              const hitY = ry - gy;
              side = (Math.min(hitX, 1 - hitX) < Math.min(hitY, 1 - hitY)) ? 0 : 1;
              break;
            }
          }

          // Fix fish-eye distortion
          const perpDist = dist * Math.cos(rayAngle - player.angle);
          zBuffer[i] = perpDist;

          const wallH = Math.min(H * 1.5, H / Math.max(0.1, perpDist));
          const topY = (H - wallH) / 2;

          const pal = WALL_PALETTE[hitType] || WALL_PALETTE[1];
          ctx.fillStyle = side === 0 ? pal.light : pal.dark;
          ctx.fillRect(i * stripW, topY, stripW + 0.6, wallH);

          // Distance fog shading
          const fogAlpha = Math.min(0.75, perpDist / 22);
          ctx.fillStyle = `rgba(9, 13, 22, ${fogAlpha})`;
          ctx.fillRect(i * stripW, topY, stripW + 0.6, wallH);
        }

        // Render 3D Sprites (Cash, Medkits, Sports Cars, Police Cruisers) sorted far-to-near
        const visibleSprites = entities
          .filter(e => e.active)
          .map(e => {
            const dx = e.x - player.x;
            const dy = e.y - player.y;
            const dist = Math.hypot(dx, dy);
            let angleToSprite = Math.atan2(dy, dx) - player.angle;
            while (angleToSprite > Math.PI) angleToSprite -= 2 * Math.PI;
            while (angleToSprite < -Math.PI) angleToSprite += 2 * Math.PI;
            return { ...e, dist, angleToSprite };
          })
          .filter(s => Math.abs(s.angleToSprite) < FOV * 0.75 && s.dist > 0.25)
          .sort((a, b) => b.dist - a.dist);

        visibleSprites.forEach(s => {
          const screenX = (0.5 + s.angleToSprite / FOV) * W;
          const rayIdx = Math.floor(screenX / stripW);
          if (rayIdx >= 0 && rayIdx < NUM_RAYS && zBuffer[rayIdx] < s.dist) return;

          const spriteSize = Math.min(180, (H / s.dist) * 0.55);
          const screenY = H / 2 + (H / s.dist) * 0.18;

          ctx.font = `${Math.floor(spriteSize)}px sans-serif`;
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";

          const icon = s.type === "cash" ? "💵"
            : s.type === "medkit" ? "🧰"
            : s.type === "car" ? "🏎️"
            : "🚓";
          ctx.fillText(icon, screenX, screenY);
        });

        // First-Person Hands / Steering Wheel Cockpit Overlay
        if (player.inCar) {
          // Sports car dashboard & steering wheel
          ctx.fillStyle = "#0f172a";
          ctx.fillRect(0, H - 46, W, 46);
          ctx.strokeStyle = "#38bdf8";
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(0, H - 46);
          ctx.lineTo(W, H - 46);
          ctx.stroke();

          ctx.strokeStyle = "#ec4899";
          ctx.lineWidth = 8;
          ctx.beginPath();
          ctx.arc(W / 2, H - 10, 48, Math.PI, 0);
          ctx.stroke();
        } else {
          // Crosshair
          ctx.strokeStyle = "rgba(255,255,255,0.75)";
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(W / 2 - 8, H / 2);
          ctx.lineTo(W / 2 + 8, H / 2);
          ctx.moveTo(W / 2, H / 2 - 8);
          ctx.lineTo(W / 2, H / 2 + 8);
          ctx.stroke();
        }

        // Corner GPS Radar Minimap
        const mapSize = 100;
        const cellPx = mapSize / 20;
        const ox = 12;
        const oy = 12;

        ctx.fillStyle = "rgba(9, 13, 22, 0.82)";
        ctx.fillRect(ox - 2, oy - 2, mapSize + 4, mapSize + 4);
        ctx.strokeStyle = "#ec4899";
        ctx.lineWidth = 2;
        ctx.strokeRect(ox - 2, oy - 2, mapSize + 4, mapSize + 4);

        for (let r = 0; r < 20; r++) {
          for (let c = 0; c < 20; c++) {
            if (CITY_MAP[r][c] !== 0) {
              ctx.fillStyle = "#475569";
              ctx.fillRect(ox + c * cellPx, oy + r * cellPx, cellPx, cellPx);
            }
          }
        }

        entities.forEach(e => {
          if (!e.active) return;
          ctx.fillStyle = e.type === "cash" ? "#4ade80"
            : e.type === "car" ? "#38bdf8"
            : e.type === "cop" ? "#ef4444"
            : "#facc15";
          ctx.fillRect(ox + e.x * cellPx - 1.5, oy + e.y * cellPx - 1.5, 3, 3);
        });

        // Player arrow on Radar
        const px = ox + player.x * cellPx;
        const py = oy + player.y * cellPx;
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(px, py, 3, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "#fde047";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(px, py);
        ctx.lineTo(px + Math.cos(player.angle) * 8, py + Math.sin(player.angle) * 8);
        ctx.stroke();

        // Top Event Banner
        if (flashTimer > 0) {
          ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
          ctx.fillRect(130, 14, W - 145, 28);
          ctx.fillStyle = "#fde047";
          ctx.font = "bold 12px sans-serif";
          ctx.textAlign = "center";
          ctx.fillText(flashMsg, 130 + (W - 145) / 2, 32);
        }

        // Busted Overlay
        if (bustedTimer > 0) {
          ctx.fillStyle = "rgba(153, 27, 27, 0.78)";
          ctx.fillRect(0, 0, W, H);
          ctx.fillStyle = "#ffffff";
          ctx.font = "900 44px sans-serif";
          ctx.textAlign = "center";
          ctx.fillText("🚨 BUSTED 🚨", W / 2, H / 2 - 10);
          ctx.font = "bold 16px sans-serif";
          ctx.fillText("Respawning at Vice City Hospital...", W / 2, H / 2 + 28);
        }
      }

      // Mouse look when dragging or pointer-locked
      canvas.addEventListener("mousemove", (e) => {
        if (document.pointerLockElement === canvas || e.buttons === 1) {
          player.angle += e.movementX * 0.005;
        }
      });

      canvas.addEventListener("click", () => {
        if (canvas.requestPointerLock) {
          canvas.requestPointerLock();
        }
      });

      document.addEventListener("keydown", (e) => {
        if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(e.key)) {
          e.preventDefault();
        }
        const k = e.key.toLowerCase();
        keys[e.key] = true;
        keys[k] = true;
        if (k === "f") toggleCar();
      });

      document.addEventListener("keyup", (e) => {
        const k = e.key.toLowerCase();
        keys[e.key] = false;
        keys[k] = false;
      });

      resetCity();
      setInterval(() => {
        updateWorld();
        render3D();
      }, 20);
    </script>
    </body>
    </html>
    """
    components.html(gta_fp_html, height=470)
