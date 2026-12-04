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
    **Arcade Tips:**
    - **Sudoku:** Press `N` for Notes Mode.
    - **Solitaire:** Drag & drop cards/stacks with your mouse, or double-click a card to send it up.
    - **Fortnite Pac-Man:** Use Arrow keys or WASD.
    - **Cookie Clicker:** Watch for Golden Cookies!
    - **Football:** Pick a play, press `1`/`2`/`3` (or click a receiver) to throw, and steer with Arrows/WASD.
    """)

st.title("🎮 Streamlit Game Arcade")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🧩 Sudoku",
    "🃏 Solitaire",
    "🚌 Fortnite Pac-Man",
    "🍪 Cookie Clicker",
    "🏈 Madden Football"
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
# TAB 2: KLONDIKE SOLITAIRE (MOUSE DRAG & DROP)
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
      let dragPayload = null; // { source: 'waste' | 'tableau' | 'foundation', col?: number, index?: number, fIdx?: number }
      let moves = 0;
      let score = 0;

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
        if (stock.length > 0) {
          const card = stock.pop();
          card.faceUp = true;
          waste.push(card);
          moves++;
        } else if (waste.length > 0) {
          while (waste.length > 0) {
            const card = waste.pop();
            card.faceUp = false;
            stock.push(card);
          }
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

      function createCardElement(card, payload) {
        const div = document.createElement("div");
        if (!card.faceUp) {
          div.className = "card face-down";
          return div;
        }
        div.className = `card ${isRed(card.suit) ? "red" : "black"}`;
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
          stockEl.appendChild(back);
        } else {
          stockEl.textContent = "↻";
        }

        // Waste
        const wasteEl = document.getElementById("waste");
        wasteEl.innerHTML = "";
        if (waste.length > 0) {
          const top = waste[waste.length - 1];
          const cEl = createCardElement(top, { source: "waste" });
          cEl.style.position = "absolute";
          cEl.style.inset = "0";
          wasteEl.appendChild(cEl);
        }

        // Foundations (Drop Targets)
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

        // Tableau Columns (Drop Targets)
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
              const cEl = createCardElement(card, payload);
              cEl.style.position = "absolute";
              cEl.style.top = `${idx * 24}px`;
              cEl.style.left = "0";
              cEl.style.zIndex = idx + 1;
              colDiv.appendChild(cEl);
            });
          }
          tabEl.appendChild(colDiv);
        }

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
      .building-card {
        background: rgba(120, 53, 15, 0.65);
        border: 1px solid #d97706;
        border-radius: 8px;
        padding: 9px 12px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        cursor: pointer;
        transition: background 0.1s;
      }
      .building-card.locked {
        opacity: 0.48;
        cursor: not-allowed;
      }
      .building-card:not(.locked):hover {
        background: rgba(180, 83, 9, 0.85);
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
          <div class="section-title">🏭 Cookie Buildings</div>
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
        render();
      }

      function buyClickUpgrade(idx) {
        const upg = clickUpgrades[idx];
        if (!upg.bought && cookies >= upg.cost) {
          cookies -= upg.cost;
          upg.bought = true;
          clickPower *= upg.mult;
          render();
        }
      }

      function buyBuilding(idx) {
        const b = buildings[idx];
        const cost = getBuildingCost(b);
        if (cookies >= cost) {
          cookies -= cost;
          b.count++;
          render();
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
          render();
        };

        document.body.appendChild(gc);
        setTimeout(() => { if (gc.parentNode) gc.remove(); }, 6500);
      }

      function render() {
        const cps = getTotalCps();
        document.getElementById("cookieCount").textContent = `${formatNum(cookies)} Cookies`;
        document.getElementById("cpsDisplay").textContent = `per second: ${cps.toFixed(1)}  •  per click: ${formatNum(clickPower)}`;

        // Render Click Upgrades
        const upgEl = document.getElementById("clickUpgrades");
        upgEl.innerHTML = "";
        clickUpgrades.forEach((u, idx) => {
          if (u.bought) return;
          const btn = document.createElement("button");
          btn.className = "upgrade-btn";
          btn.disabled = cookies < u.cost;
          btn.innerHTML = `<span>${u.name} (${u.mult}x click)</span><span>🍪 ${formatNum(u.cost)}</span>`;
          btn.onclick = () => buyClickUpgrade(idx);
          upgEl.appendChild(btn);
        });
        if (upgEl.innerHTML === "") {
          upgEl.innerHTML = `<div style="font-size:12px;color:#fde68a;">All click upgrades maxed out!</div>`;
        }

        // Render Buildings
        const bList = document.getElementById("buildingsList");
        bList.innerHTML = "";
        buildings.forEach((b, idx) => {
          const cost = getBuildingCost(b);
          const card = document.createElement("div");
          card.className = `building-card ${cookies < cost ? "locked" : ""}`;
          card.innerHTML = `
            <div class="b-left">
              <div class="b-icon">${b.icon}</div>
              <div>
                <div class="b-name">${b.name}</div>
                <div class="b-cost">🍪 ${formatNum(cost)}  •  +${b.cps}/s</div>
              </div>
            </div>
            <div class="b-count">${b.count}</div>
          `;
          card.onclick = () => buyBuilding(idx);
          bList.appendChild(card);
        });
      }

      // Passive income tick (10 times per second)
      setInterval(() => {
        cookies += getTotalCps() / 10;
        render();
      }, 100);

      // Golden cookie spawner every 18 seconds
      setInterval(spawnGoldenCookie, 18000);

      render();
    </script>
    </body>
    </html>
    """
    components.html(cookie_clicker_html, height=620)


# ==============================================================================
# TAB 5: MADDEN-STYLE FOOTBALL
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
        grid-template-columns: 1fr 1.4fr 1fr;
        align-items: center;
        width: 100%;
        max-width: 620px;
        background: linear-gradient(180deg, #1e293b, #0f172a);
        border: 2px solid #38bdf8;
        border-radius: 10px;
        padding: 8px 14px;
        margin-bottom: 10px;
        text-align: center;
      }
      .team-box {
        font-weight: 900;
        font-size: 16px;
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
          <div id="downDist" class="down-text">1st & 10 • OWN 25</div>
          <div id="clockBanner">4TH QTR • 1:30</div>
        </div>
        <div class="team-box">CPU (AWAY)<br><span id="awayScore" class="team-score">17</span></div>
      </div>

      <canvas id="field" width="600" height="320"></canvas>

      <div id="playbook" class="playbook">
        <button class="play-btn" onclick="snapBall('run')">🏃 HB Dive (Run)</button>
        <button class="play-btn" onclick="snapBall('slant')">⚡ Quick Slants</button>
        <button class="play-btn" onclick="snapBall('post')">🎯 Deep Post</button>
        <button class="play-btn" onclick="snapBall('hailmary')">🚀 Hail Mary</button>
        <button class="play-btn fg" onclick="kickFieldGoal()">🥅 Kick Field Goal</button>
      </div>

      <div class="controls-hint">
        <b>How to Play:</b> Pick a play to snap the ball • Press <b>1, 2, or 3</b> (or click a receiver) to throw • Use <b>Arrows / WASD</b> to juke & run!
      </div>

    <script>
      const canvas = document.getElementById("field");
      const ctx = canvas.getContext("2d");

      // Field spans 120 yards total: 10yd Left Endzone + 100yd Field + 10yd Right Endzone
      // 600px width => 5px per yard
      const PX_PER_YARD = 5;

      let homeScore = 14;
      let awayScore = 17;
      let clock = 90; // seconds left in 4th quarter
      let down = 1;
      let los = 25; // Line of scrimmage (0 to 100)
      let firstDownLine = 35;

      let phase = "preplay"; // 'preplay' | 'passing' | 'running' | 'result' | 'gameover'
      let currentPlay = "";
      let bannerMsg = "Pick a play to start your 2-minute drill!";
      let resultTimer = 0;

      let qb = { x: 20, y: 160 };
      let carrier = null;
      let ball = null; // { x, y, targetX, targetY, targetWrIdx, progress }
      let receivers = [];
      let defenders = [];
      let keys = {};

      function yardToPx(yd) {
        return (yd + 10) * PX_PER_YARD;
      }

      function pxToYard(px) {
        return (px / PX_PER_YARD) - 10;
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
        qb = { x: los - 4, y: 160 };
        carrier = null;
        ball = null;

        receivers = [
          { key: "1", label: "WR1", x: los, y: 55, vx: 0, vy: 0 },
          { key: "2", label: "TE2", x: los, y: 215, vx: 0, vy: 0 },
          { key: "3", label: "WR3", x: los, y: 275, vx: 0, vy: 0 }
        ];

        defenders = [
          { x: los + 5, y: 60, speed: 0.22 },
          { x: los + 6, y: 155, speed: 0.23 },
          { x: los + 5, y: 265, speed: 0.22 },
          { x: los + 14, y: 120, speed: 0.24 },
          { x: los + 16, y: 210, speed: 0.24 }
        ];
      }

      function snapBall(playType) {
        if (phase !== "preplay") return;
        currentPlay = playType;
        setupFormation();

        if (playType === "run") {
          phase = "running";
          carrier = { x: los - 5, y: 175, speed: 0.34 };
          bannerMsg = "RUN! Use Arrow keys / WASD to break through!";
        } else {
          phase = "passing";
          bannerMsg = "IN THE POCKET! Press 1, 2, or 3 (or click a WR) to pass!";
        }
        updateScoreboard();
      }

      function throwToReceiver(idx) {
        if (phase !== "passing" || ball !== null) return;
        const wr = receivers[idx];
        if (!wr) return;
        // Lead the receiver slightly downfield
        ball = {
          startX: qb.x,
          startY: qb.y,
          x: qb.x,
          y: qb.y,
          targetWrIdx: idx,
          progress: 0
        };
        bannerMsg = `Pass thrown to ${wr.label}!`;
      }

      function kickFieldGoal() {
        if (phase !== "preplay") return;
        const kickDist = Math.round(100 - los + 17);
        const makeProb = Math.max(0.15, Math.min(0.95, 1.15 - kickDist * 0.014));
        clock = Math.max(0, clock - 5);

        if (Math.random() < makeProb) {
          homeScore += 3;
          endPlayResult(`🙌 IT'S GOOD! ${kickDist}-yard Field Goal! (+3 PTS)`, true);
        } else {
          endPlayResult(`❌ NO GOOD! Missed ${kickDist}-yard Field Goal!`, true);
        }
      }

      function endPlayResult(msg, resetDrive = false) {
        phase = "result";
        bannerMsg = msg;
        resultTimer = 110; // frames (~1.8s)

        if (clock <= 0 && !resetDrive) {
          phase = "gameover";
          bannerMsg = homeScore > awayScore
            ? "🏆 FINAL: YOU WIN THE GAME!"
            : homeScore === awayScore
              ? "🤝 FINAL: OVERTIME TIE GAME!"
              : "💀 FINAL: TIME EXPIRED — CPU WINS!";
        } else if (resetDrive) {
          down = 1;
          los = 25;
          firstDownLine = 35;
        }
        updateScoreboard();
      }

      function resolveTackle(tackleX) {
        const newLos = Math.max(1, Math.min(100, tackleX));
        const gained = Math.round(newLos - los);

        if (newLos >= 100) {
          homeScore += 7;
          endPlayResult("🎉 TOUCHDOWN!! (+7 PTS)", true);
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
            endPlayResult("🔄 TURNOVER ON DOWNS! New drive at Own 25.", true);
          } else {
            endPlayResult(`Tackled after ${gained >= 0 ? "+" + gained : gained} yds`);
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
              bannerMsg = "Select your next play!";
            }
            updateScoreboard();
          }
          return;
        }

        if (phase !== "passing" && phase !== "running") return;

        // Tick game clock
        clock = Math.max(0, clock - 0.035);
        updateScoreboard();

        // Move receivers along their routes
        if (phase === "passing") {
          receivers.forEach((wr, i) => {
            if (currentPlay === "slant") {
              wr.x += 0.28;
              if (wr.x > los + 4) wr.y += (i === 0 ? 1.1 : -0.9);
            } else if (currentPlay === "post") {
              wr.x += 0.32;
              if (wr.x > los + 12) wr.y += (i === 0 ? 0.8 : -0.7);
            } else {
              // Hail Mary straight streak
              wr.x += 0.35;
            }
            wr.x = Math.min(104, wr.x);
            wr.y = Math.max(20, Math.min(300, wr.y));
          });

          // QB pocket movement
          if (keys["ArrowUp"] || keys["w"]) qb.y = Math.max(20, qb.y - 1.8);
          if (keys["ArrowDown"] || keys["s"]) qb.y = Math.min(300, qb.y + 1.8);
          if (keys["ArrowLeft"] || keys["a"]) qb.x = Math.max(1, qb.x - 0.22);
          if (keys["ArrowRight"] || keys["d"]) {
            // Scramble past line of scrimmage
            qb.x += 0.25;
            if (qb.x > los && !ball) {
              phase = "running";
              carrier = { x: qb.x, y: qb.y, speed: 0.32 };
              bannerMsg = "QB SCRAMBLE!";
            }
          }
        }

        // Ball flight in air
        if (ball) {
          const targetWr = receivers[ball.targetWrIdx];
          ball.progress += 0.055;
          ball.x = ball.startX + (targetWr.x - ball.startX) * ball.progress;
          ball.y = ball.startY + (targetWr.y - ball.startY) * ball.progress;

          if (ball.progress >= 1) {
            // Check if defender is right on top of receiver for interception/inc
            const closestDef = defenders.reduce((minD, d) => {
              const dist = Math.hypot((d.x - targetWr.x) * PX_PER_YARD, d.y - targetWr.y);
              return Math.min(minD, dist);
            }, 999);

            if (closestDef < 11 && Math.random() < 0.35) {
              endPlayResult("😱 INTERCEPTED! New drive at Own 25.", true);
              return;
            } else if (closestDef < 14 && Math.random() < 0.35) {
              down++;
              ball = null;
              if (down > 4) endPlayResult("🔄 INCOMPLETE — TURNOVER ON DOWNS!", true);
              else endPlayResult("❌ INCOMPLETE PASS!");
              return;
            } else {
              // Caught!
              phase = "running";
              carrier = { x: targetWr.x, y: targetWr.y, speed: 0.35 };
              ball = null;
              bannerMsg = `CAUGHT BY ${targetWr.label}! Run for the End Zone!`;
            }
          }
        }

        // Ball carrier movement
        if (phase === "running" && carrier) {
          if (keys["ArrowRight"] || keys["d"]) carrier.x += carrier.speed;
          else carrier.x += carrier.speed * 0.45; // Auto-run forward slowly even without holding right
          if (keys["ArrowLeft"] || keys["a"]) carrier.x -= carrier.speed * 0.7;
          if (keys["ArrowUp"] || keys["w"]) carrier.y = Math.max(16, carrier.y - 2.3);
          if (keys["ArrowDown"] || keys["s"]) carrier.y = Math.min(304, carrier.y + 2.3);

          if (carrier.x >= 100) {
            homeScore += 7;
            endPlayResult("🎉 TOUCHDOWN!! (+7 PTS)", true);
            return;
          }
        }

        // Defenders AI pursuit
        defenders.forEach((d, idx) => {
          let targetX, targetY;
          if (phase === "passing") {
            if (idx < 3) {
              // Cover receivers
              targetX = receivers[idx].x + 1.5;
              targetY = receivers[idx].y;
            } else {
              // Blitz QB
              targetX = qb.x;
              targetY = qb.y;
            }
          } else if (phase === "running" && carrier) {
            targetX = carrier.x;
            targetY = carrier.y;
          }

          const dx = (targetX - d.x) * PX_PER_YARD;
          const dy = targetY - d.y;
          const dist = Math.hypot(dx, dy);
          if (dist > 1) {
            d.x += ((dx / dist) * d.speed * 4.5) / PX_PER_YARD;
            d.y += (dy / dist) * d.speed * 4.5;
          }

          // Check Sack
          if (phase === "passing" && !ball) {
            const qbDist = Math.hypot((d.x - qb.x) * PX_PER_YARD, d.y - qb.y);
            if (qbDist < 12) {
              resolveTackle(qb.x);
            }
          }

          // Check Tackle on Ball Carrier
          if (phase === "running" && carrier) {
            const cDist = Math.hypot((d.x - carrier.x) * PX_PER_YARD, d.y - carrier.y);
            if (cDist < 12) {
              resolveTackle(carrier.x);
            }
          }
        });
      }

      function drawField() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Grass stripes
        for (let yd = 0; yd < 100; yd += 10) {
          ctx.fillStyle = (yd / 10) % 2 === 0 ? "#16a34a" : "#15803d";
          ctx.fillRect(yardToPx(yd), 0, 10 * PX_PER_YARD, canvas.height);
        }

        // End Zones
        ctx.fillStyle = "#1e3a8a";
        ctx.fillRect(0, 0, 10 * PX_PER_YARD, canvas.height);
        ctx.fillStyle = "#991b1b";
        ctx.fillRect(yardToPx(100), 0, 10 * PX_PER_YARD, canvas.height);

        // Yard lines & numbers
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

        // Line of Scrimmage (Blue) & First Down Line (Yellow)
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

        // Draw Receivers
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

        // Draw QB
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

        // Draw Ball Carrier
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

        // Draw Defenders (Red)
        defenders.forEach(d => {
          const dx = yardToPx(d.x);
          ctx.fillStyle = "#ef4444";
          ctx.beginPath();
          ctx.arc(dx, d.y, 9, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 1.5;
          ctx.stroke();
        });

        // Draw Football in flight
        if (ball) {
          ctx.font = "16px sans-serif";
          ctx.fillText("🏈", yardToPx(ball.x), ball.y);
        }

        // Top Banner Overlay
        ctx.fillStyle = "rgba(15, 23, 42, 0.78)";
        ctx.fillRect(110, 24, 380, 26);
        ctx.fillStyle = "#facc15";
        ctx.font = "bold 13px sans-serif";
        ctx.fillText(bannerMsg, canvas.width / 2, 41);

        // Game Over Restart Button Overlay
        if (phase === "gameover") {
          ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
          ctx.fillRect(0, 0, canvas.width, canvas.height);
          ctx.fillStyle = "#facc15";
          ctx.font = "900 26px sans-serif";
          ctx.fillText(bannerMsg, canvas.width / 2, canvas.height / 2 - 12);
          ctx.fillStyle = "#ffffff";
          ctx.font = "bold 15px sans-serif";
          ctx.fillText(`Final Score: Home ${homeScore} - Away ${awayScore}  •  Click Field to Play Again`, canvas.width / 2, canvas.height / 2 + 22);
        }
      }

      canvas.addEventListener("click", (e) => {
        if (phase === "gameover") {
          homeScore = 14;
          awayScore = 17;
          clock = 90;
          down = 1;
          los = 25;
          firstDownLine = 35;
          phase = "preplay";
          setupFormation();
          bannerMsg = "New 4th Quarter Comeback! Pick a play!";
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
