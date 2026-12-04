import streamlit as st
import streamlit.components.v1 as components
import random
import copy
import json

# --- Page Configuration ---
st.set_page_config(page_title="Streamlit Arcade", page_icon="🎮", layout="centered")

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
    - **Sudoku:** `N` toggles Notes Mode.
    - **Solitaire:** Click stock to flip; drag & drop cards.
    - **Fortnite Pac-Man:** Arrows / WASD.
    - **Cookie Clicker:** Click buildings on the right to automate!
    - **Madden:** `1`/`2`/`3` or click open WRs; Arrows/WASD to juke.
    - **8-Ball Pool:** Click & drag back from the cue ball to aim and shoot.
    - **Trivia:** Pick a category and beat the 15s timer!
    """)

st.title("🎮 Streamlit Game Arcade")

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🧩 Sudoku",
    "🃏 Solitaire",
    "🚌 Fortnite",
    "🍪 Cookies",
    "🏈 Madden",
    "🎱 8-Ball Pool",
    "🧠 Trivia"
])

# ==============================================================================
# TAB 1: SUDOKU
# ==============================================================================
with tab1:
    initial_json = json.dumps(st.session_state.initial_board)
    solution_json = json.dumps(st.session_state.solution)
    action_mode = st.session_state.get("action", "play")
    game_id = st.session_state.game_id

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
        padding: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        background: transparent;
      }}
      .toolbar {{
        display: flex;
        gap: 10px;
        margin-bottom: 12px;
        width: 100%;
        max-width: 460px;
        justify-content: space-between;
        align-items: center;
      }}
      .btn {{
        padding: 8px 14px;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        background: #ffffff;
        color: #1e293b;
        font-weight: 600;
        font-size: 14px;
        cursor: pointer;
        transition: all 0.15s ease;
      }}
      .btn:hover {{ background: #f1f5f9; }}
      .btn.active {{
        background: #2563eb;
        color: #ffffff;
        border-color: #2563eb;
      }}
      .status-banner {{
        font-size: 14px;
        font-weight: 600;
        min-height: 22px;
        margin-bottom: 8px;
        text-align: center;
      }}
      .status-error {{ color: #dc2626; }}
      .status-win {{ color: #16a34a; font-size: 16px; }}

      .board {{
        display: grid;
        grid-template-columns: repeat(9, 1fr);
        width: 100%;
        max-width: 460px;
        aspect-ratio: 1 / 1;
        border: 3px solid #1e293b;
        background: #ffffff;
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
      .cell:nth-child(3n) {{ border-right: 2.5px solid #1e293b; }}
      .cell:nth-child(9n) {{ border-right: none; }}
      .row-thick-bottom {{ border-bottom: 2.5px solid #1e293b !important; }}
      .row-last {{ border-bottom: none !important; }}

      .cell.given {{ font-weight: 700; color: #0f172a; }}
      .cell.user-val {{ font-weight: 600; color: #2563eb; }}

      .cell.sightline {{ background-color: #e0f2fe; }}
      .cell.same-number {{ background-color: #93c5fd !important; }}
      .cell.selected {{
        outline: 3px solid #2563eb;
        outline-offset: -3px;
        z-index: 2;
      }}
      .cell.error {{
        background-color: #fee2e2 !important;
        color: #dc2626 !important;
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
        color: #64748b;
        font-weight: 600;
      }}
      .note-num.highlight-note {{
        color: #1d4ed8;
        font-weight: 800;
        background: #bfdbfe;
        border-radius: 2px;
      }}

      .numpad {{
        display: grid;
        grid-template-columns: repeat(9, 1fr);
        gap: 6px;
        width: 100%;
        max-width: 460px;
        margin-top: 12px;
      }}
      .num-btn {{
        padding: 10px 0;
        font-size: 18px;
        font-weight: 700;
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        cursor: pointer;
        color: #1e293b;
      }}
      .num-btn:hover {{ background: #e2e8f0; }}
    </style>
    </head>
    <body>
      <div class="toolbar">
        <button id="notesBtn" class="btn" onclick="toggleNotesMode()">✏️ Notes: OFF (N)</button>
        <button class="btn" onclick="clearSelected()">⌫ Erase</button>
        <button class="btn" onclick="clearHighlight()">Clear Highlight</button>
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

        for (let r = 0; r < 9; r++) {{
          for (let c = 0; c < 9; c++) {{
            const cell = document.createElement("div");
            cell.className = "cell";

            if (r === 2 || r === 5) cell.classList.add("row-thick-bottom");
            if (r === 8) cell.classList.add("row-last");

            const val = board[r][c];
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

        if (conflicts.size > 0) {{
          statusEl.textContent = "⚠️ Duplicate number detected in a row, column, or 3×3 box!";
          statusEl.className = "status-banner status-error";
        }} else if (isComplete) {{
          statusEl.textContent = "🎉 Puzzle Solved! Great job!";
          statusEl.className = "status-banner status-win";
        }} else {{
          statusEl.textContent = highlightedNum
            ? `Highlighting all ${{highlightedNum}}s and selected row/column`
            : "Click any cell to highlight its row/column & matching numbers";
          statusEl.className = "status-banner";
        }}
      }}

      const numpadEl = document.getElementById("numpad");
      for (let n = 1; n <= 9; n++) {{
        const btn = document.createElement("button");
        btn.className = "num-btn";
        btn.textContent = n;
        btn.onclick = () => inputNumber(n);
        numpadEl.appendChild(btn);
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
    components.html(sudoku_html, height=620)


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
      .card[draggable="true"] {
        cursor: grab;
      }
      .card[draggable="true"]:active {
        cursor: grabbing;
      }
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
      .card.dragging {
        opacity: 0.45;
      }

      /* 3D Card Flip Animation when drawn from Stock */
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

      /* Flip animation for newly revealed tableau cards */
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

        // Stock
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

        // Waste (show underlying card if available so flip looks natural)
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

        // Foundations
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

        // Tableau Columns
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
# TAB 4: COOKIE CLICKER (FIXED BUILDING CLICKS)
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

      // Build static DOM elements ONCE so click listeners are never destroyed mid-click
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

      // Update numbers and disabled states in-place without replacing buttons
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
# TAB 5: MADDEN-STYLE FOOTBALL (ALL-MADDEN DIFFICULTY)
# ==============================================================================
with tab5:
    madden_html = """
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
        background: #0f172a;
        color: #ffffff;
        display: flex;
        flex-direction: column;
        align-items: center;
        border-radius: 12px;
      }
      .scoreboard {
        display: grid;
        grid-template-columns: 1fr 1.5fr 1fr;
        align-items: center;
        width: 100%;
        max-width: 620px;
        background: linear-gradient(180deg, #1e293b, #0f172a);
        border: 2px solid #ef4444;
        border-radius: 10px;
        padding: 8px 14px;
        margin-bottom: 10px;
        text-align: center;
      }
      .team-box {
        font-weight: 900;
        font-size: 15px;
      }
      .team-score {
        font-size: 24px;
        color: #facc15;
      }
      .situation {
        font-size: 13px;
        font-weight: 800;
        color: #e2e8f0;
      }
      .situation .down-text {
        color: #38bdf8;
        font-size: 15px;
      }
      .difficulty-badge {
        display: inline-block;
        background: #dc2626;
        color: #ffffff;
        font-size: 10px;
        padding: 2px 6px;
        border-radius: 4px;
        letter-spacing: 0.5px;
        margin-bottom: 2px;
      }
      canvas {
        border: 3px solid #ffffff;
        border-radius: 8px;
        background: #15803d;
        box-shadow: 0 6px 20px rgba(0,0,0,0.6);
        cursor: crosshair;
      }
      .playbook {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        justify-content: center;
        margin-top: 10px;
        width: 100%;
        max-width: 620px;
      }
      .play-btn {
        background: #1d4ed8;
        color: #ffffff;
        border: 1px solid #60a5fa;
        padding: 8px 12px;
        border-radius: 6px;
        font-weight: 800;
        font-size: 13px;
        cursor: pointer;
        transition: transform 0.06s, background 0.12s;
      }
      .play-btn:hover:not(:disabled) {
        background: #2563eb;
        transform: translateY(-2px);
      }
      .play-btn:disabled {
        opacity: 0.4;
        cursor: not-allowed;
      }
      .play-btn.fg {
        background: #b45309;
        border-color: #fbbf24;
      }
      .controls-hint {
        font-size: 12px;
        color: #94a3b8;
        margin-top: 8px;
        text-align: center;
      }
    </style>
    </head>
    <body>
      <div class="scoreboard">
        <div class="team-box">YOU (HOME)<br><span id="homeScore" class="team-score">14</span></div>
        <div class="situation">
          <div class="difficulty-badge">ALL-MADDEN MODE</div>
          <div id="downDist" class="down-text">1st & 10 • OWN 20</div>
          <div id="clockBanner">4TH QTR • 1:15</div>
        </div>
        <div class="team-box">CPU (AWAY)<br><span id="awayScore" class="team-score">21</span></div>
      </div>

      <canvas id="field" width="600" height="320"></canvas>

      <div id="playbook" class="playbook">
        <button class="play-btn" onclick="snapBall('run')">🏃 HB Dive</button>
        <button class="play-btn" onclick="snapBall('slant')">⚡ Quick Slants</button>
        <button class="play-btn" onclick="snapBall('post')">🎯 Deep Post</button>
        <button class="play-btn" onclick="snapBall('hailmary')">🚀 Hail Mary</button>
        <button class="play-btn fg" onclick="kickFieldGoal()">🥅 Kick Field Goal</button>
      </div>

      <div class="controls-hint">
        <b>All-Madden Rules:</b> 7 fast defenders, tight coverage & pass rush! Throw to open windows (<b>1, 2, 3</b> or click WR) before the sack!
      </div>

    <script>
      const canvas = document.getElementById("field");
      const ctx = canvas.getContext("2d");
      const PX_PER_YARD = 5;

      let homeScore = 14;
      let awayScore = 21;
      let clock = 75;
      let down = 1;
      let los = 20;
      let firstDownLine = 30;

      let phase = "preplay";
      let currentPlay = "";
      let bannerMsg = "Down by 7! Lead a 4th-quarter touchdown drive!";
      let resultTimer = 0;

      let qb = { x: 15, y: 160 };
      let carrier = null;
      let ball = null;
      let receivers = [];
      let defenders = [];
      let keys = {};

      function yardToPx(yd) {
        return (yd + 10) * PX_PER_YARD;
      }

      function formatYardLine(yd) {
        const rounded = Math.round(yd);
        if (rounded === 50) return "50 YD LINE";
        if (rounded < 50) return `OWN ${Math.max(1, rounded)}`;
        return `OPP ${Math.max(1, 100 - rounded)}`;
      }

      function ordinal(d) {
        return ["1st", "2nd", "3rd", "4th"][d - 1] || "4th";
      }

      function updateScoreboard() {
        document.getElementById("homeScore").textContent = homeScore;
        document.getElementById("awayScore").textContent = awayScore;
        const toGo = Math.max(1, Math.round(firstDownLine - los));
        const goalText = firstDownLine >= 100 ? "GOAL" : toGo;
        document.getElementById("downDist").textContent = `${ordinal(down)} & ${goalText} • ${formatYardLine(los)}`;

        const mins = Math.floor(clock / 60);
        const secs = String(Math.floor(clock % 60)).padStart(2, "0");
        document.getElementById("clockBanner").textContent = `4TH QTR • ${mins}:${secs}`;

        const btns = document.querySelectorAll(".play-btn");
        btns.forEach(b => b.disabled = (phase !== "preplay"));
      }

      function setupFormation() {
        qb = { x: los - 4.5, y: 160 };
        carrier = null;
        ball = null;

        receivers = [
          { key: "1", label: "WR1", x: los, y: 50 },
          { key: "2", label: "TE2", x: los, y: 205 },
          { key: "3", label: "WR3", x: los, y: 275 }
        ];

        // 7 All-Madden Defenders: 3 tight man corners, 2 blitzing linebackers, 2 deep safeties
        defenders = [
          { role: "cb", wrIdx: 0, x: los + 2.5, y: 52, speed: 0.31 },
          { role: "cb", wrIdx: 1, x: los + 2.5, y: 205, speed: 0.31 },
          { role: "cb", wrIdx: 2, x: los + 2.5, y: 273, speed: 0.31 },
          { role: "blitz", x: los + 2, y: 130, speed: 0.25 },
          { role: "blitz", x: los + 2, y: 190, speed: 0.25 },
          { role: "safety", x: los + 13, y: 95, speed: 0.33 },
          { role: "safety", x: los + 14, y: 230, speed: 0.33 }
        ];
      }

      function snapBall(playType) {
        if (phase !== "preplay") return;
        currentPlay = playType;
        setupFormation();

        if (playType === "run") {
          phase = "running";
          carrier = { x: los - 4.5, y: 170, speed: 0.35 };
          bannerMsg = "HIT THE HOLE! Use Arrows / WASD to dodge tacklers!";
        } else {
          phase = "passing";
          bannerMsg = "BLITZ INCOMING! Press 1, 2, or 3 quickly!";
        }
        updateScoreboard();
      }

      function throwToReceiver(idx) {
        if (phase !== "passing" || ball !== null) return;
        const wr = receivers[idx];
        if (!wr) return;
        ball = {
          startX: qb.x,
          startY: qb.y,
          x: qb.x,
          y: qb.y,
          targetWrIdx: idx,
          progress: 0
        };
        bannerMsg = `Bullet pass to ${wr.label}!`;
      }

      function kickFieldGoal() {
        if (phase !== "preplay") return;
        const kickDist = Math.round(100 - los + 17);
        const makeProb = Math.max(0.10, Math.min(0.92, 1.08 - kickDist * 0.015));
        clock = Math.max(0, clock - 5);

        if (Math.random() < makeProb) {
          homeScore += 3;
          endPlayResult(`🙌 GOOD! ${kickDist}-yd FG (+3). CPU kicks back to Own 20.`, true);
        } else {
          awayScore += 3;
          endPlayResult(`❌ MISSED ${kickDist}-yd FG! CPU adds 3 pts!`, true);
        }
      }

      function endPlayResult(msg, resetDrive = false, cpuScored = false) {
        phase = "result";
        if (cpuScored) {
          awayScore += 7;
          msg += " CPU scores TD on turnover!";
        }
        bannerMsg = msg;
        resultTimer = 115;

        if (clock <= 0 && !resetDrive) {
          phase = "gameover";
          bannerMsg = homeScore > awayScore
            ? "🏆 FINAL: INCREDIBLE ALL-MADDEN VICTORY!"
            : homeScore === awayScore
              ? "🤝 FINAL: TIED AT THE BUZZER!"
              : "💀 FINAL: ALL-MADDEN CPU WINS!";
        } else if (resetDrive) {
          down = 1;
          los = 20;
          firstDownLine = 30;
        }
        updateScoreboard();
      }

      function resolveTackle(tackleX) {
        const newLos = Math.max(1, Math.min(100, tackleX));
        const gained = Math.round(newLos - los);

        if (newLos >= 100) {
          homeScore += 7;
          endPlayResult("🎉 TOUCHDOWN!! (+7 PTS) New drive at Own 20!", true);
          return;
        }

        los = newLos;
        if (los >= firstDownLine) {
          down = 1;
          firstDownLine = Math.min(100, los + 10);
          endPlayResult(`✅ FIRST DOWN! (+${gained} yds)`);
        } else {
          down++;
          if (down > 4) {
            endPlayResult("🔄 TURNOVER ON DOWNS!", true, Math.random() < 0.55);
          } else {
            endPlayResult(`Tackled for ${gained >= 0 ? "+" + gained : gained} yds`);
          }
        }
      }

      function updateSimulation() {
        if (phase === "result") {
          resultTimer--;
          if (resultTimer <= 0) {
            if (clock <= 0) {
              phase = "gameover";
            } else {
              phase = "preplay";
              setupFormation();
              bannerMsg = "Call your next play!";
            }
            updateScoreboard();
          }
          return;
        }

        if (phase !== "passing" && phase !== "running") return;

        clock = Math.max(0, clock - 0.04);
        updateScoreboard();

        if (phase === "passing") {
          receivers.forEach((wr, i) => {
            if (currentPlay === "slant") {
              wr.x += 0.30;
              if (wr.x > los + 3) wr.y += (i === 0 ? 1.35 : -1.15);
            } else if (currentPlay === "post") {
              wr.x += 0.34;
              if (wr.x > los + 10) wr.y += (i === 0 ? 1.0 : -0.9);
            } else {
              wr.x += 0.37;
            }
            wr.x = Math.min(104, wr.x);
            wr.y = Math.max(18, Math.min(302, wr.y));
          });

          if (keys["ArrowUp"] || keys["w"]) qb.y = Math.max(20, qb.y - 2.0);
          if (keys["ArrowDown"] || keys["s"]) qb.y = Math.min(300, qb.y + 2.0);
          if (keys["ArrowLeft"] || keys["a"]) qb.x = Math.max(1, qb.x - 0.22);
          if (keys["ArrowRight"] || keys["d"]) {
            qb.x += 0.25;
            if (qb.x > los && !ball) {
              phase = "running";
              carrier = { x: qb.x, y: qb.y, speed: 0.33 };
              bannerMsg = "QB SCRAMBLE!";
            }
          }
        }

        if (ball) {
          const targetWr = receivers[ball.targetWrIdx];
          ball.progress += 0.06;
          ball.x = ball.startX + (targetWr.x - ball.startX) * ball.progress;
          ball.y = ball.startY + (targetWr.y - ball.startY) * ball.progress;

          if (ball.progress >= 1) {
            const closestDef = defenders.reduce((minD, d) => {
              const dist = Math.hypot((d.x - targetWr.x) * PX_PER_YARD, d.y - targetWr.y);
              return Math.min(minD, dist);
            }, 999);

            // Stricter All-Madden coverage checks
            if (closestDef < 14 && Math.random() < 0.45) {
              endPlayResult("😱 PICKED OFF! Interception!", true, Math.random() < 0.6);
              return;
            } else if (closestDef < 19 && Math.random() < 0.55) {
              down++;
              ball = null;
              if (down > 4) endPlayResult("🔄 SWATTED AWAY — TURNOVER ON DOWNS!", true, Math.random() < 0.5);
              else endPlayResult("✋ PASS BROKEN UP BY DEFENDER!");
              return;
            } else {
              phase = "running";
              carrier = { x: targetWr.x, y: targetWr.y, speed: 0.36 };
              ball = null;
              bannerMsg = `CAUGHT BY ${targetWr.label}! Juke the safeties!`;
            }
          }
        }

        if (phase === "running" && carrier) {
          if (keys["ArrowRight"] || keys["d"]) carrier.x += carrier.speed;
          else carrier.x += carrier.speed * 0.4;
          if (keys["ArrowLeft"] || keys["a"]) carrier.x -= carrier.speed * 0.75;
          if (keys["ArrowUp"] || keys["w"]) carrier.y = Math.max(14, carrier.y - 2.6);
          if (keys["ArrowDown"] || keys["s"]) carrier.y = Math.min(306, carrier.y + 2.6);

          if (carrier.x >= 100) {
            homeScore += 7;
            endPlayResult("🎉 TOUCHDOWN!! (+7 PTS) New drive at Own 20!", true);
            return;
          }
        }

        // All-Madden Defender Pursuit & Coverage AI
        defenders.forEach((d) => {
          let targetX, targetY;
          if (phase === "passing") {
            if (d.role === "cb") {
              targetX = receivers[d.wrIdx].x + 0.8;
              targetY = receivers[d.wrIdx].y;
            } else if (d.role === "blitz") {
              targetX = qb.x;
              targetY = qb.y;
            } else {
              // Deep safeties read the deepest receiver
              const deepestWr = receivers.reduce((best, wr) => wr.x > best.x ? wr : best, receivers[0]);
              targetX = Math.max(los + 12, deepestWr.x + 2);
              targetY = (d.y < 160) ? Math.min(150, deepestWr.y) : Math.max(170, deepestWr.y);
            }
          } else if (phase === "running" && carrier) {
            // Lead pursuit angle ahead of the ball carrier
            targetX = carrier.x + 1.5;
            targetY = carrier.y;
          }

          const dx = (targetX - d.x) * PX_PER_YARD;
          const dy = targetY - d.y;
          const dist = Math.hypot(dx, dy);
          if (dist > 1) {
            d.x += ((dx / dist) * d.speed * 4.6) / PX_PER_YARD;
            d.y += (dy / dist) * d.speed * 4.6;
          }

          if (phase === "passing" && !ball) {
            const qbDist = Math.hypot((d.x - qb.x) * PX_PER_YARD, d.y - qb.y);
            if (qbDist < 12) resolveTackle(qb.x);
          }

          if (phase === "running" && carrier) {
            const cDist = Math.hypot((d.x - carrier.x) * PX_PER_YARD, d.y - carrier.y);
            if (cDist < 12) resolveTackle(carrier.x);
          }
        });
      }

      function drawField() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        for (let yd = 0; yd < 100; yd += 10) {
          ctx.fillStyle = (yd / 10) % 2 === 0 ? "#16a34a" : "#15803d";
          ctx.fillRect(yardToPx(yd), 0, 10 * PX_PER_YARD, canvas.height);
        }

        ctx.fillStyle = "#1e3a8a";
        ctx.fillRect(0, 0, 10 * PX_PER_YARD, canvas.height);
        ctx.fillStyle = "#991b1b";
        ctx.fillRect(yardToPx(100), 0, 10 * PX_PER_YARD, canvas.height);

        ctx.strokeStyle = "rgba(255,255,255,0.6)";
        ctx.lineWidth = 1.5;
        ctx.fillStyle = "rgba(255,255,255,0.75)";
        ctx.font = "bold 11px sans-serif";
        ctx.textAlign = "center";

        for (let yd = 0; yd <= 100; yd += 10) {
          const x = yardToPx(yd);
          ctx.beginPath();
          ctx.moveTo(x, 0);
          ctx.lineTo(x, canvas.height);
          ctx.stroke();

          if (yd > 0 && yd < 100) {
            const label = yd <= 50 ? yd : 100 - yd;
            ctx.fillText(label, x, 16);
            ctx.fillText(label, x, canvas.height - 8);
          }
        }

        ctx.strokeStyle = "#38bdf8";
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(yardToPx(los), 0);
        ctx.lineTo(yardToPx(los), canvas.height);
        ctx.stroke();

        if (firstDownLine < 100) {
          ctx.strokeStyle = "#facc15";
          ctx.lineWidth = 2.5;
          ctx.beginPath();
          ctx.moveTo(yardToPx(firstDownLine), 0);
          ctx.lineTo(yardToPx(firstDownLine), canvas.height);
          ctx.stroke();
        }

        if (phase === "preplay" || phase === "passing") {
          receivers.forEach(wr => {
            const rx = yardToPx(wr.x);
            ctx.fillStyle = "#3b82f6";
            ctx.beginPath();
            ctx.arc(rx, wr.y, 9, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#ffffff";
            ctx.lineWidth = 2;
            ctx.stroke();

            ctx.fillStyle = "#ffffff";
            ctx.font = "bold 10px sans-serif";
            ctx.fillText(wr.key, rx, wr.y + 3.5);
          });
        }

        if (phase === "preplay" || phase === "passing") {
          const qx = yardToPx(qb.x);
          ctx.fillStyle = "#facc15";
          ctx.beginPath();
          ctx.arc(qx, qb.y, 10, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#0f172a";
          ctx.lineWidth = 2;
          ctx.stroke();
          ctx.fillStyle = "#0f172a";
          ctx.font = "bold 9px sans-serif";
          ctx.fillText("QB", qx, qb.y + 3);
        }

        if (phase === "running" && carrier) {
          const cx = yardToPx(carrier.x);
          ctx.fillStyle = "#facc15";
          ctx.beginPath();
          ctx.arc(cx, carrier.y, 10, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 2.5;
          ctx.stroke();
          ctx.fillText("🏈", cx, carrier.y + 3);
        }

        defenders.forEach(d => {
          const dx = yardToPx(d.x);
          ctx.fillStyle = d.role === "blitz" ? "#991b1b" : "#ef4444";
          ctx.beginPath();
          ctx.arc(dx, d.y, 9, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 1.5;
          ctx.stroke();
        });

        if (ball) {
          ctx.font = "16px sans-serif";
          ctx.fillText("🏈", yardToPx(ball.x), ball.y);
        }

        ctx.fillStyle = "rgba(15, 23, 42, 0.82)";
        ctx.fillRect(100, 24, 400, 26);
        ctx.fillStyle = "#facc15";
        ctx.font = "bold 13px sans-serif";
        ctx.fillText(bannerMsg, canvas.width / 2, 41);

        if (phase === "gameover") {
          ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
          ctx.fillRect(0, 0, canvas.width, canvas.height);
          ctx.fillStyle = "#facc15";
          ctx.font = "900 24px sans-serif";
          ctx.fillText(bannerMsg, canvas.width / 2, canvas.height / 2 - 12);
          ctx.fillStyle = "#ffffff";
          ctx.font = "bold 15px sans-serif";
          ctx.fillText(`Final Score: Home ${homeScore} - Away ${awayScore}  •  Click Field to Rematch`, canvas.width / 2, canvas.height / 2 + 22);
        }
      }

      canvas.addEventListener("click", (e) => {
        if (phase === "gameover") {
          homeScore = 14;
          awayScore = 21;
          clock = 75;
          down = 1;
          los = 20;
          firstDownLine = 30;
          phase = "preplay";
          setupFormation();
          bannerMsg = "New All-Madden Comeback! Pick a play!";
          updateScoreboard();
          return;
        }
        if (phase === "passing" && !ball) {
          const rect = canvas.getBoundingClientRect();
          const clickX = e.clientX - rect.left;
          const clickY = e.clientY - rect.top;
          let bestIdx = 0;
          let bestDist = 9999;
          receivers.forEach((wr, idx) => {
            const d = Math.hypot(yardToPx(wr.x) - clickX, wr.y - clickY);
            if (d < bestDist) {
              bestDist = d;
              bestIdx = idx;
            }
          });
          throwToReceiver(bestIdx);
        }
      });

      document.addEventListener("keydown", (e) => {
        if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(e.key)) {
          e.preventDefault();
        }
        keys[e.key] = true;
        if (phase === "passing" && !ball) {
          if (e.key === "1") throwToReceiver(0);
          if (e.key === "2") throwToReceiver(1);
          if (e.key === "3") throwToReceiver(2);
        }
      });

      document.addEventListener("keyup", (e) => {
        keys[e.key] = false;
      });

      setupFormation();
      updateScoreboard();
      setInterval(() => {
        updateSimulation();
        drawField();
      }, 25);
    </script>
    </body>
    </html>
    """
    components.html(madden_html, height=520)


# ==============================================================================
# TAB 6: 8-BALL POOL VS. AI
# ==============================================================================
with tab6:
    pool_html = """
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
        background: #0f172a;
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
        max-width: 620px;
        background: #1e293b;
        border: 2px solid #22c55e;
        border-radius: 8px;
        padding: 8px 14px;
        margin-bottom: 10px;
        font-size: 13px;
        font-weight: 800;
      }
      .turn-badge {
        background: #22c55e;
        color: #052e16;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 900;
      }
      .turn-badge.ai {
        background: #f59e0b;
        color: #451a03;
      }
      canvas {
        border: 12px solid #78350f;
        border-radius: 14px;
        background: #15803d;
        box-shadow: 0 8px 25px rgba(0,0,0,0.65);
        cursor: crosshair;
      }
      .footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        max-width: 620px;
        margin-top: 10px;
      }
      .btn {
        background: #facc15;
        color: #0f172a;
        border: none;
        padding: 7px 14px;
        border-radius: 6px;
        font-weight: 800;
        cursor: pointer;
      }
      .btn:hover { background: #fde047; }
      .hint {
        font-size: 12px;
        color: #94a3b8;
      }
    </style>
    </head>
    <body>
      <div class="hud">
        <span id="playerGroup">YOU: Open Table</span>
        <span id="turnBadge" class="turn-badge">YOUR TURN</span>
        <span id="aiGroup">AI: Open Table</span>
      </div>

      <canvas id="poolCanvas" width="600" height="320"></canvas>

      <div class="footer">
        <button class="btn" onclick="rackBalls()">🎱 New Rack</button>
        <div id="statusMsg" class="hint">Click & drag back from the white cue ball to aim and shoot!</div>
      </div>

    <script>
      const canvas = document.getElementById("poolCanvas");
      const ctx = canvas.getContext("2d");

      const W = canvas.width;
      const H = canvas.height;
      const BALL_R = 10;
      const POCKET_R = 18;
      const FRICTION = 0.985;

      const POCKETS = [
        { x: 14, y: 14 },
        { x: W / 2, y: 10 },
        { x: W - 14, y: 14 },
        { x: 14, y: H - 14 },
        { x: W / 2, y: H - 10 },
        { x: W - 14, y: H - 14 }
      ];

      const BALL_COLORS = {
        0: "#ffffff",
        1: "#eab308", 2: "#2563eb", 3: "#dc2626", 4: "#7c3aed",
        5: "#f97316", 6: "#16a34a", 7: "#991b1b", 8: "#0f172a",
        9: "#eab308", 10: "#2563eb", 11: "#dc2626", 12: "#7c3aed",
        13: "#f97316", 14: "#16a34a", 15: "#991b1b"
      };

      let balls = [];
      let turn = "player"; // 'player' | 'ai'
      let playerType = null; // 'solid' | 'stripe' | null
      let aiType = null;
      let isAiming = false;
      let dragStart = null;
      let dragCurr = null;
      let turnInProgress = false;
      let pocketedThisTurn = [];
      let gameOver = false;

      function rackBalls() {
        balls = [];
        turn = "player";
        playerType = null;
        aiType = null;
        turnInProgress = false;
        gameOver = false;
        pocketedThisTurn = [];

        // Cue ball
        balls.push({ num: 0, x: 150, y: H / 2, vx: 0, vy: 0, pocketed: false });

        // Standard 8-ball triangle rack
        const order = [1, 9, 2, 10, 8, 3, 11, 4, 12, 5, 13, 6, 14, 7, 15];
        let idx = 0;
        const startX = 430;
        const startY = H / 2;
        const rowSpacing = BALL_R * 1.78;
        const colSpacing = BALL_R * 2.05;

        for (let col = 0; col < 5; col++) {
          for (let row = 0; row <= col; row++) {
            const bx = startX + col * rowSpacing;
            const by = startY - (col * colSpacing) / 2 + row * colSpacing;
            balls.push({
              num: order[idx++],
              x: bx,
              y: by,
              vx: 0,
              vy: 0,
              pocketed: false
            });
          }
        }
        updateHud("Click & drag back from the cue ball to break!");
      }

      function getBallGroup(num) {
        if (num >= 1 && num <= 7) return "solid";
        if (num >= 9 && num <= 15) return "stripe";
        return "eight";
      }

      function updateHud(msg) {
        document.getElementById("playerGroup").textContent =
          `YOU: ${playerType ? (playerType === "solid" ? "Solids (1–7)" : "Stripes (9–15)") : "Open Table"}`;
        document.getElementById("aiGroup").textContent =
          `AI: ${aiType ? (aiType === "solid" ? "Solids (1–7)" : "Stripes (9–15)") : "Open Table"}`;

        const badge = document.getElementById("turnBadge");
        badge.textContent = turn === "player" ? "YOUR TURN" : "AI THINKING...";
        badge.className = turn === "player" ? "turn-badge" : "turn-badge ai";

        if (msg) document.getElementById("statusMsg").textContent = msg;
      }

      function areBallsMoving() {
        return balls.some(b => !b.pocketed && (Math.abs(b.vx) > 0.05 || Math.abs(b.vy) > 0.05));
      }

      function updatePhysics() {
        if (gameOver) return;

        // Move & Cushion bounce
        balls.forEach(b => {
          if (b.pocketed) return;
          b.x += b.vx;
          b.y += b.vy;
          b.vx *= FRICTION;
          b.vy *= FRICTION;

          if (Math.abs(b.vx) < 0.04) b.vx = 0;
          if (Math.abs(b.vy) < 0.04) b.vy = 0;

          if (b.x - BALL_R < 12) { b.x = 12 + BALL_R; b.vx *= -0.88; }
          if (b.x + BALL_R > W - 12) { b.x = W - 12 - BALL_R; b.vx *= -0.88; }
          if (b.y - BALL_R < 12) { b.y = 12 + BALL_R; b.vy *= -0.88; }
          if (b.y + BALL_R > H - 12) { b.y = H - 12 - BALL_R; b.vy *= -0.88; }

          // Check Pockets
          POCKETS.forEach(p => {
            if (Math.hypot(b.x - p.x, b.y - p.y) < POCKET_R) {
              b.pocketed = true;
              b.vx = 0;
              b.vy = 0;
              pocketedThisTurn.push(b.num);
            }
          });
        });

        // Elastic Ball-to-Ball Collisions
        for (let i = 0; i < balls.length; i++) {
          for (let j = i + 1; j < balls.length; j++) {
            const b1 = balls[i];
            const b2 = balls[j];
            if (b1.pocketed || b2.pocketed) continue;

            const dx = b2.x - b1.x;
            const dy = b2.y - b1.y;
            const dist = Math.hypot(dx, dy);

            if (dist < BALL_R * 2 && dist > 0) {
              const nx = dx / dist;
              const ny = dy / dist;
              const overlap = BALL_R * 2 - dist;
              b1.x -= nx * overlap * 0.5;
              b1.y -= ny * overlap * 0.5;
              b2.x += nx * overlap * 0.5;
              b2.y += ny * overlap * 0.5;

              const kx = b1.vx - b2.vx;
              const ky = b1.vy - b2.vy;
              const p = nx * kx + ny * ky;
              if (p > 0) {
                b1.vx -= p * nx;
                b1.vy -= p * ny;
                b2.vx += p * nx;
                b2.vy += p * ny;
              }
            }
          }
        }

        // End of shot resolution
        if (turnInProgress && !areBallsMoving()) {
          turnInProgress = false;
          resolveTurn();
        }
      }

      function resolveTurn() {
        const cueBall = balls[0];
        const scratched = pocketedThisTurn.includes(0);
        const eightPocketed = pocketedThisTurn.includes(8);

        if (scratched) {
          cueBall.pocketed = false;
          cueBall.x = 150;
          cueBall.y = H / 2;
        }

        const activeGroup = turn === "player" ? playerType : aiType;
        const remainingOwn = balls.filter(b => !b.pocketed && getBallGroup(b.num) === activeGroup).length;

        if (eightPocketed) {
          gameOver = true;
          if (!scratched && activeGroup && remainingOwn === 0) {
            updateHud(turn === "player" ? "🏆 YOU SANK THE 8-BALL! YOU WIN!" : "🤖 AI SANK THE 8-BALL! AI WINS!");
          } else {
            updateHud(turn === "player" ? "💀 EARLY 8-BALL / SCRATCH! AI WINS!" : "🏆 AI SCRATCHED ON 8-BALL! YOU WIN!");
          }
          return;
        }

        // Assign Solids/Stripes on first legal pocket
        const objectBalls = pocketedThisTurn.filter(n => n !== 0 && n !== 8);
        if (!playerType && objectBalls.length > 0 && !scratched) {
          const firstGroup = getBallGroup(objectBalls[0]);
          if (turn === "player") {
            playerType = firstGroup;
            aiType = firstGroup === "solid" ? "stripe" : "solid";
          } else {
            aiType = firstGroup;
            playerType = firstGroup === "solid" ? "stripe" : "solid";
          }
        }

        const myGroup = turn === "player" ? playerType : aiType;
        const madeOwnBall = !scratched && objectBalls.some(n => !myGroup || getBallGroup(n) === myGroup);

        pocketedThisTurn = [];

        if (madeOwnBall) {
          updateHud(turn === "player" ? "Nice shot! Shoot again." : "AI pocketed a ball and shoots again...");
          if (turn === "ai") setTimeout(takeAiShot, 900);
        } else {
          turn = turn === "player" ? "ai" : "player";
          updateHud(turn === "player" ? "Your turn! Drag back from the cue ball." : "AI is lining up a shot...");
          if (turn === "ai") setTimeout(takeAiShot, 900);
        }
      }

      function takeAiShot() {
        if (gameOver || turn !== "ai") return;
        const cue = balls[0];

        // Choose valid target balls for AI
        let targets = balls.filter(b => !b.pocketed && b.num !== 0 && b.num !== 8 && (!aiType || getBallGroup(b.num) === aiType));
        if (targets.length === 0) {
          targets = balls.filter(b => !b.pocketed && b.num === 8);
        }
        if (targets.length === 0) return;

        // Pick best ball-to-pocket alignment
        let bestShot = null;
        let bestScore = -9999;

        targets.forEach(t => {
          POCKETS.forEach(p => {
            const toPocketX = p.x - t.x;
            const toPocketY = p.y - t.y;
            const distToPocket = Math.hypot(toPocketX, toPocketY);
            const dirX = toPocketX / distToPocket;
            const dirY = toPocketY / distToPocket;

            // Ghost ball position behind target ball
            const ghostX = t.x - dirX * (BALL_R * 2);
            const ghostY = t.y - dirY * (BALL_R * 2);

            const cueToGhostX = ghostX - cue.x;
            const cueToGhostY = ghostY - cue.y;
            const distCueToGhost = Math.hypot(cueToGhostX, cueToGhostY);

            const dot = (cueToGhostX / distCueToGhost) * dirX + (cueToGhostY / distCueToGhost) * dirY;
            const score = dot * 200 - distToPocket * 0.4 - distCueToGhost * 0.2;

            if (score > bestScore) {
              bestScore = score;
              bestShot = { ghostX, ghostY };
            }
          });
        });

        let angle = Math.atan2(bestShot.ghostY - cue.y, bestShot.ghostX - cue.x);
        // Slight human-like variance so AI is competitive but beatable
        angle += (Math.random() - 0.5) * 0.09;
        const power = 11.5;

        cue.vx = Math.cos(angle) * power;
        cue.vy = Math.sin(angle) * power;
        turnInProgress = true;
      }

      function drawTable() {
        ctx.clearRect(0, 0, W, H);

        // Felt markings
        ctx.strokeStyle = "rgba(255,255,255,0.2)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(150, 12);
        ctx.lineTo(150, H - 12);
        ctx.stroke();

        // Pockets
        POCKETS.forEach(p => {
          ctx.fillStyle = "#090d16";
          ctx.beginPath();
          ctx.arc(p.x, p.y, POCKET_R, 0, Math.PI * 2);
          ctx.fill();
        });

        // Aiming Guideline & Cue Stick
        const cue = balls[0];
        if (isAiming && dragCurr && turn === "player" && !turnInProgress && !gameOver) {
          const dx = cue.x - dragCurr.x;
          const dy = cue.y - dragCurr.y;
          const pullDist = Math.min(130, Math.hypot(dx, dy));
          const angle = Math.atan2(dy, dx);

          // Dotted aim path
          ctx.save();
          ctx.setLineDash([5, 5]);
          ctx.strokeStyle = "rgba(255,255,255,0.75)";
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(cue.x, cue.y);
          ctx.lineTo(cue.x + Math.cos(angle) * 180, cue.y + Math.sin(angle) * 180);
          ctx.stroke();
          ctx.restore();

          // Cue stick
          const stickOffset = 18 + pullDist * 0.5;
          ctx.strokeStyle = "#fde047";
          ctx.lineWidth = 5;
          ctx.beginPath();
          ctx.moveTo(cue.x - Math.cos(angle) * stickOffset, cue.y - Math.sin(angle) * stickOffset);
          ctx.lineTo(cue.x - Math.cos(angle) * (stickOffset + 120), cue.y - Math.sin(angle) * (stickOffset + 120));
          ctx.stroke();
        }

        // Balls
        balls.forEach(b => {
          if (b.pocketed) return;
          ctx.fillStyle = BALL_COLORS[b.num];
          ctx.beginPath();
          ctx.arc(b.x, b.y, BALL_R, 0, Math.PI * 2);
          ctx.fill();

          if (b.num >= 9) {
            ctx.fillStyle = "#ffffff";
            ctx.fillRect(b.x - BALL_R + 2, b.y - 4, (BALL_R - 2) * 2, 8);
          }

          if (b.num !== 0) {
            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.arc(b.x, b.y, 4.5, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#0f172a";
            ctx.font = "bold 7px sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(b.num, b.x, b.y + 0.5);
          }
        });
      }

      canvas.addEventListener("mousedown", (e) => {
        if (turn !== "player" || turnInProgress || gameOver) return;
        const rect = canvas.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const my = e.clientY - rect.top;
        const cue = balls[0];
        if (Math.hypot(mx - cue.x, my - cue.y) < 35) {
          isAiming = true;
          dragStart = { x: cue.x, y: cue.y };
          dragCurr = { x: mx, y: my };
        }
      });

      window.addEventListener("mousemove", (e) => {
        if (!isAiming) return;
        const rect = canvas.getBoundingClientRect();
        dragCurr = { x: e.clientX - rect.left, y: e.clientY - rect.top };
      });

      window.addEventListener("mouseup", () => {
        if (!isAiming) return;
        isAiming = false;
        const cue = balls[0];
        const dx = cue.x - dragCurr.x;
        const dy = cue.y - dragCurr.y;
        const pullDist = Math.min(130, Math.hypot(dx, dy));

        if (pullDist > 8) {
          const angle = Math.atan2(dy, dx);
          const power = (pullDist / 130) * 15;
          cue.vx = Math.cos(angle) * power;
          cue.vy = Math.sin(angle) * power;
          turnInProgress = true;
        }
      });

      rackBalls();
      setInterval(() => {
        updatePhysics();
        drawTable();
      }, 16);
    </script>
    </body>
    </html>
    """
    components.html(pool_html, height=460)


# ==============================================================================
# TAB 7: TRIVIA CHALLENGE (MULTI-CATEGORY)
# ==============================================================================
with tab7:
    trivia_html = """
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
        padding: 16px;
        background: linear-gradient(135deg, #1e1b4b, #312e81);
        color: #ffffff;
        border-radius: 12px;
        min-height: 540px;
      }
      .top-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 14px;
        background: rgba(15, 23, 42, 0.65);
        padding: 10px 14px;
        border-radius: 8px;
        border: 1px solid #6366f1;
      }
      select {
        background: #312e81;
        color: #ffffff;
        border: 1px solid #818cf8;
        padding: 6px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 13px;
        cursor: pointer;
      }
      .stats {
        display: flex;
        gap: 14px;
        font-weight: 800;
        font-size: 14px;
      }
      .timer-bar-bg {
        width: 100%;
        height: 8px;
        background: rgba(255,255,255,0.15);
        border-radius: 999px;
        overflow: hidden;
        margin-bottom: 16px;
      }
      .timer-bar-fill {
        height: 100%;
        width: 100%;
        background: #22c55e;
        transition: width 0.1s linear, background-color 0.2s;
      }
      .question-card {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(165, 180, 252, 0.35);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
      }
      .cat-pill {
        display: inline-block;
        background: #4f46e5;
        color: #e0e7ff;
        font-size: 11px;
        font-weight: 800;
        padding: 3px 10px;
        border-radius: 999px;
        text-transform: uppercase;
        margin-bottom: 10px;
      }
      .q-text {
        font-size: 20px;
        font-weight: 800;
        line-height: 1.35;
      }
      .options-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
      }
      .opt-btn {
        background: rgba(30, 27, 75, 0.85);
        border: 2px solid #6366f1;
        color: #ffffff;
        padding: 14px 16px;
        border-radius: 10px;
        font-size: 15px;
        font-weight: 700;
        text-align: left;
        cursor: pointer;
        transition: transform 0.08s, background 0.15s;
      }
      .opt-btn:hover:not(:disabled) {
        background: #4338ca;
        transform: translateY(-2px);
      }
      .opt-btn.correct {
        background: #16a34a !important;
        border-color: #4ade80 !important;
      }
      .opt-btn.wrong {
        background: #dc2626 !important;
        border-color: #f87171 !important;
      }
      .feedback-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 16px;
        min-height: 40px;
      }
      .next-btn {
        background: #facc15;
        color: #0f172a;
        border: none;
        padding: 10px 20px;
        border-radius: 8px;
        font-weight: 900;
        cursor: pointer;
        font-size: 14px;
      }
    </style>
    </head>
    <body>
      <div class="top-bar">
        <div>
          <label style="font-size:12px;color:#c7d2fe;font-weight:700;">Category: </label>
          <select id="categorySelect" onchange="startQuiz()">
            <option value="All">🎲 All Categories</option>
            <option value="Sports">🏈 Sports</option>
            <option value="Science">🔬 Science & Nature</option>
            <option value="Geography">🌍 Geography</option>
            <option value="Gaming & Pop Culture">🎮 Gaming & Pop Culture</option>
            <option value="General Knowledge">📚 General Knowledge</option>
          </select>
        </div>
        <div class="stats">
          <span style="color:#facc15;" id="scoreText">Score: 0</span>
          <span style="color:#38bdf8;" id="streakText">🔥 Streak: 0</span>
        </div>
      </div>

      <div class="timer-bar-bg">
        <div id="timerFill" class="timer-bar-fill"></div>
      </div>

      <div id="quizContainer">
        <div class="question-card">
          <div id="qCategory" class="cat-pill">CATEGORY</div>
          <div id="qText" class="q-text">Loading question...</div>
        </div>

        <div id="optionsGrid" class="options-grid"></div>

        <div class="feedback-row">
          <div id="feedbackText" style="font-weight:800;font-size:15px;"></div>
          <button id="nextBtn" class="next-btn" style="display:none;" onclick="nextQuestion()">Next Question ➔</button>
        </div>
      </div>

    <script>
      const QUESTIONS = [
        // Sports
        { cat: "Sports", q: "Which NFL quarterback holds the career record for most touchdown passes?", opts: ["Peyton Manning", "Tom Brady", "Drew Brees", "Brett Favre"], ans: 1 },
        { cat: "Sports", q: "How many players are on the ice per team during standard 5-on-5 NHL play (including the goalie)?", opts: ["5", "6", "7", "8"], ans: 1 },
        { cat: "Sports", q: "In professional golf, what is a score of three strokes under par on a single hole called?", opts: ["Eagle", "Albatross", "Condor", "Bogey"], ans: 1 },
        { cat: "Sports", q: "Which NBA franchise has won the most league championships?", opts: ["Los Angeles Lakers", "Boston Celtics", "Chicago Bulls", "Golden State Warriors"], ans: 1 },
        { cat: "Sports", q: "In regulation billiards (8-Ball), what number is the solid green ball?", opts: ["4", "6", "7", "14"], ans: 1 },

        // Science
        { cat: "Science", q: "What is the chemical symbol for Gold?", opts: ["Gd", "Go", "Au", "Ag"], ans: 2 },
        { cat: "Science", q: "Which planet in our solar system has the shortest day (fastest rotation)?", opts: ["Mercury", "Mars", "Jupiter", "Saturn"], ans: 2 },
        { cat: "Science", q: "What part of the human cell generates most of its chemical energy (ATP)?", opts: ["Ribosome", "Nucleus", "Mitochondria", "Golgi apparatus"], ans: 2 },
        { cat: "Science", q: "At sea level, at what temperature in Fahrenheit does pure water boil?", opts: ["180°F", "200°F", "212°F", "232°F"], ans: 2 },
        { cat: "Science", q: "Which gas makes up roughly 78% of Earth's atmosphere?", opts: ["Oxygen", "Nitrogen", "Carbon Dioxide", "Argon"], ans: 1 },

        // Geography
        { cat: "Geography", q: "Which U.S. state is known as the 'Land of 10,000 Lakes'?", opts: ["Wisconsin", "Michigan", "Minnesota", "Maine"], ans: 2 },
        { cat: "Geography", q: "What is the longest river in the world?", opts: ["Amazon River", "Nile River", "Yangtze River", "Mississippi River"], ans: 1 },
        { cat: "Geography", q: "Which country has the largest total land area on Earth?", opts: ["Canada", "China", "United States", "Russia"], ans: 3 },
        { cat: "Geography", q: "What is the capital city of Australia?", opts: ["Sydney", "Melbourne", "Canberra", "Perth"], ans: 2 },
        { cat: "Geography", q: "Which mountain range separates Europe and Asia?", opts: ["The Alps", "The Urals", "The Carpathians", "The Pyrenees"], ans: 1 },

        // Gaming & Pop Culture
        { cat: "Gaming & Pop Culture", q: "In Fortnite, what is the name of the flying vehicle players drop from at the start of a match?", opts: ["Storm Skiff", "Battle Bus", "Victory Jet", "Slurp Glider"], ans: 1 },
        { cat: "Gaming & Pop Culture", q: "What is the best-selling video game of all time?", opts: ["Tetris", "Grand Theft Auto V", "Minecraft", "Wii Sports"], ans: 2 },
        { cat: "Gaming & Pop Culture", q: "Which fictional metal is Captain America's shield made of?", opts: ["Adamantium", "Vibranium", "Mithril", "Beskar"], ans: 1 },
        { cat: "Gaming & Pop Culture", q: "In Pac-Man, what color is the ghost named Blinky?", opts: ["Pink", "Cyan", "Orange", "Red"], ans: 3 },
        { cat: "Gaming & Pop Culture", q: "Who directed the 1993 blockbuster film 'Jurassic Park'?", opts: ["James Cameron", "George Lucas", "Steven Spielberg", "Ridley Scott"], ans: 2 },

        // General Knowledge
        { cat: "General Knowledge", q: "How many squares are on a standard chessboard?", opts: ["48", "64", "72", "81"], ans: 1 },
        { cat: "General Knowledge", q: "Which artist painted the 'Mona Lisa'?", opts: ["Michelangelo", "Vincent van Gogh", "Leonardo da Vinci", "Pablo Picasso"], ans: 2 },
        { cat: "General Knowledge", q: "In what year did the Apollo 11 mission first land humans on the Moon?", opts: ["1967", "1969", "1971", "1973"], ans: 1 },
        { cat: "General Knowledge", q: "What is the hardest natural substance on Earth?", opts: ["Quartz", "Titanium", "Diamond", "Obsidian"], ans: 2 },
        { cat: "General Knowledge", q: "How many cards are in a standard deck of playing cards (excluding Jokers)?", opts: ["48", "50", "52", "54"], ans: 2 }
      ];

      let pool = [];
      let currentIdx = 0;
      let score = 0;
      let streak = 0;
      let answered = false;
      let timeLeft = 15.0;
      let timerInterval = null;

      function shuffle(arr) {
        const copy = [...arr];
        for (let i = copy.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [copy[i], copy[j]] = [copy[j], copy[i]];
        }
        return copy;
      }

      function startQuiz() {
        const selectedCat = document.getElementById("categorySelect").value;
        const filtered = selectedCat === "All"
          ? QUESTIONS
          : QUESTIONS.filter(q => q.cat === selectedCat);
        pool = shuffle(filtered);
        currentIdx = 0;
        score = 0;
        streak = 0;
        updateStats();
        loadQuestion();
      }

      function updateStats() {
        document.getElementById("scoreText").textContent = `Score: ${score}`;
        document.getElementById("streakText").textContent = `🔥 Streak: ${streak}`;
      }

      function loadQuestion() {
        clearInterval(timerInterval);
        answered = false;
        timeLeft = 15.0;
        document.getElementById("feedbackText").textContent = "";
        document.getElementById("nextBtn").style.display = "none";

        if (currentIdx >= pool.length) {
          document.getElementById("qCategory").textContent = "ROUND COMPLETE";
          document.getElementById("qText").textContent = `🎉 You finished the category with ${score} points!`;
          document.getElementById("optionsGrid").innerHTML = "";
          document.getElementById("nextBtn").style.display = "inline-block";
          document.getElementById("nextBtn").textContent = "🔄 Play Again";
          document.getElementById("nextBtn").onclick = startQuiz;
          return;
        }

        document.getElementById("nextBtn").textContent = "Next Question ➔";
        document.getElementById("nextBtn").onclick = nextQuestion;

        const qObj = pool[currentIdx];
        document.getElementById("qCategory").textContent = `${qObj.cat} • Question ${currentIdx + 1} of ${pool.length}`;
        document.getElementById("qText").textContent = qObj.q;

        const grid = document.getElementById("optionsGrid");
        grid.innerHTML = "";
        qObj.opts.forEach((opt, i) => {
          const btn = document.createElement("button");
          btn.className = "opt-btn";
          btn.textContent = `${["A", "B", "C", "D"][i]}. ${opt}`;
          btn.onclick = () => selectAnswer(i);
          grid.appendChild(btn);
        });

        timerInterval = setInterval(() => {
          timeLeft -= 0.1;
          const pct = Math.max(0, (timeLeft / 15.0) * 100);
          const fill = document.getElementById("timerFill");
          fill.style.width = `${pct}%`;
          fill.style.backgroundColor = pct > 50 ? "#22c55e" : pct > 25 ? "#facc15" : "#ef4444";

          if (timeLeft <= 0) {
            clearInterval(timerInterval);
            handleTimeout();
          }
        }, 100);
      }

      function handleTimeout() {
        if (answered) return;
        answered = true;
        streak = 0;
        updateStats();
        const qObj = pool[currentIdx];
        const btns = document.querySelectorAll(".opt-btn");
        btns.forEach((b, i) => {
          b.disabled = true;
          if (i === qObj.ans) b.classList.add("correct");
        });
        document.getElementById("feedbackText").textContent = "⏰ Time's up!";
        document.getElementById("feedbackText").style.color = "#f87171";
        document.getElementById("nextBtn").style.display = "inline-block";
      }

      function selectAnswer(chosenIdx) {
        if (answered) return;
        answered = true;
        clearInterval(timerInterval);

        const qObj = pool[currentIdx];
        const btns = document.querySelectorAll(".opt-btn");
        btns.forEach((b, i) => {
          b.disabled = true;
          if (i === qObj.ans) b.classList.add("correct");
          else if (i === chosenIdx) b.classList.add("wrong");
        });

        const fb = document.getElementById("feedbackText");
        if (chosenIdx === qObj.ans) {
          streak++;
          const speedBonus = Math.round(timeLeft * 10);
          const pts = 100 + speedBonus + (streak > 1 ? streak * 25 : 0);
          score += pts;
          fb.textContent = `✅ Correct! +${pts} pts`;
          fb.style.color = "#4ade80";
        } else {
          streak = 0;
          fb.textContent = `❌ Incorrect! Answer: ${qObj.opts[qObj.ans]}`;
          fb.style.color = "#f87171";
        }

        updateStats();
        document.getElementById("nextBtn").style.display = "inline-block";
      }

      function nextQuestion() {
        currentIdx++;
        loadQuestion();
      }

      startQuiz();
    </script>
    </body>
    </html>
    """
    components.html(trivia_html, height=540)
