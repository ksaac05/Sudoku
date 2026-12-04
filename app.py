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
    **Sudoku Shortcuts:**
    - **Click a cell:** Highlight row/col & matching digits
    - **Keys `1`–`9`:** Enter number / pencil note
    - **Key `N`:** Toggle Notes Mode
    - **Arrow Keys:** Move selection
    """)

st.title("🎮 Streamlit Game Arcade")

tab1, tab2, tab3 = st.tabs(["🧩 Sudoku", "🃏 Solitaire", "🚌 Fortnite Pac-Man"])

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
      }
      .tableau-col {
        position: relative;
        min-height: 360px;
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
        cursor: pointer;
        position: relative;
        transition: transform 0.08s ease;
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
      }
      .card.selected {
        outline: 3px solid #facc15;
        transform: translateY(-4px);
        z-index: 50 !important;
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
          <button class="btn" style="background:#e2e8f0;" onclick="autoMoveToFoundations()">⚡ Auto-Send Aces/Safe</button>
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
        <div id="f0" class="slot" onclick="clickFoundation(0)">♠</div>
        <div id="f1" class="slot" onclick="clickFoundation(1)">♥</div>
        <div id="f2" class="slot" onclick="clickFoundation(2)">♣</div>
        <div id="f3" class="slot" onclick="clickFoundation(3)">♦</div>
      </div>

      <div id="tableau" class="tableau-row"></div>

    <script>
      const SUITS = ["♠", "♥", "♣", "♦"];
      const VALUES = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];

      let stock = [];
      let waste = [];
      let foundations = [[], [], [], []];
      let tableau = [[], [], [], [], [], [], []];
      let selected = null; // { source: 'waste' | 'tableau', col?: number, index?: number }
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
        selected = null;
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
        selected = null;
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

      function getSelectedCards() {
        if (!selected) return [];
        if (selected.source === "waste") {
          return waste.length > 0 ? [waste[waste.length - 1]] : [];
        }
        if (selected.source === "tableau") {
          return tableau[selected.col].slice(selected.index);
        }
        return [];
      }

      function removeSelectedCards() {
        if (!selected) return;
        if (selected.source === "waste") {
          waste.pop();
        } else if (selected.source === "tableau") {
          tableau[selected.col].splice(selected.index);
          const pile = tableau[selected.col];
          if (pile.length > 0 && !pile[pile.length - 1].faceUp) {
            pile[pile.length - 1].faceUp = true;
            score += 5;
          }
        }
        selected = null;
      }

      function clickFoundation(fIdx) {
        const cards = getSelectedCards();
        if (cards.length !== 1) {
          selected = null;
          render();
          return;
        }
        if (canMoveToFoundation(cards[0], fIdx)) {
          removeSelectedCards();
          foundations[fIdx].push(cards[0]);
          moves++;
          score += 10;
        } else {
          selected = null;
        }
        render();
      }

      function clickTableauCol(colIdx, cardIdx) {
        const pile = tableau[colIdx];

        // Clicking an empty tableau column
        if (pile.length === 0) {
          const cards = getSelectedCards();
          if (cards.length > 0 && canMoveToTableau(cards[0], colIdx)) {
            removeSelectedCards();
            tableau[colIdx].push(...cards);
            moves++;
          }
          selected = null;
          render();
          return;
        }

        const clickedCard = pile[cardIdx];
        if (!clickedCard.faceUp) return;

        // If something is already selected, try moving onto this column
        if (selected) {
          if (selected.source === "tableau" && selected.col === colIdx && selected.index === cardIdx) {
            // Double-click style: try sending top card directly to foundation
            if (cardIdx === pile.length - 1) {
              for (let f = 0; f < 4; f++) {
                if (canMoveToFoundation(clickedCard, f)) {
                  removeSelectedCards();
                  foundations[f].push(clickedCard);
                  moves++;
                  score += 10;
                  render();
                  return;
                }
              }
            }
            selected = null;
            render();
            return;
          }

          const cards = getSelectedCards();
          if (cards.length > 0 && canMoveToTableau(cards[0], colIdx)) {
            removeSelectedCards();
            tableau[colIdx].push(...cards);
            moves++;
            render();
            return;
          }
        }

        selected = { source: "tableau", col: colIdx, index: cardIdx };
        render();
      }

      function clickWaste() {
        if (waste.length === 0) return;
        const topCard = waste[waste.length - 1];
        if (selected && selected.source === "waste") {
          // Second click on waste card attempts auto-send to foundation
          for (let f = 0; f < 4; f++) {
            if (canMoveToFoundation(topCard, f)) {
              waste.pop();
              foundations[f].push(topCard);
              moves++;
              score += 10;
              selected = null;
              render();
              return;
            }
          }
          selected = null;
        } else {
          selected = { source: "waste" };
        }
        render();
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
        selected = null;
        render();
      }

      function renderCardEl(card, isSelected) {
        const div = document.createElement("div");
        if (!card.faceUp) {
          div.className = "card face-down";
          return div;
        }
        div.className = `card ${isRed(card.suit) ? "red" : "black"} ${isSelected ? "selected" : ""}`;
        div.innerHTML = `
          <div class="card-top"><span>${card.label}</span><span>${card.suit}</span></div>
          <div class="card-center">${card.suit}</div>
        `;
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
        wasteEl.onclick = clickWaste;
        if (waste.length > 0) {
          const top = waste[waste.length - 1];
          const isSel = selected && selected.source === "waste";
          const cEl = renderCardEl(top, isSel);
          cEl.style.position = "absolute";
          cEl.style.inset = "0";
          wasteEl.appendChild(cEl);
        }

        // Foundations
        for (let f = 0; f < 4; f++) {
          const fEl = document.getElementById(`f${f}`);
          fEl.innerHTML = SUITS[f];
          if (foundations[f].length > 0) {
            const top = foundations[f][foundations[f].length - 1];
            const cEl = renderCardEl(top, false);
            cEl.style.position = "absolute";
            cEl.style.inset = "0";
            fEl.innerHTML = "";
            fEl.appendChild(cEl);
          }
        }

        // Tableau
        const tabEl = document.getElementById("tableau");
        tabEl.innerHTML = "";
        for (let col = 0; col < 7; col++) {
          const colDiv = document.createElement("div");
          colDiv.className = "tableau-col";
          const pile = tableau[col];

          if (pile.length === 0) {
            const emptySlot = document.createElement("div");
            emptySlot.className = "slot";
            emptySlot.textContent = "K";
            emptySlot.onclick = () => clickTableauCol(col, 0);
            colDiv.appendChild(emptySlot);
          } else {
            pile.forEach((card, idx) => {
              const isSel = selected && selected.source === "tableau" && selected.col === col && idx >= selected.index;
              const cEl = renderCardEl(card, isSel);
              cEl.style.position = "absolute";
              cEl.style.top = `${idx * 24}px`;
              cEl.style.left = "0";
              cEl.style.zIndex = idx + 1;
              cEl.onclick = (e) => {
                e.stopPropagation();
                clickTableauCol(col, idx);
              };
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
      const TILE = 24; // 19x19 grid = 456x456

      // 1 = Storm Wall, 0 = Mini Shield Dot, 2 = Chug Jug Power Pellet, 3 = Empty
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
        bosses = BOSS_TEMPLATES.map(b => ({
          ...b,
          dx: 0,
          dy: -1
        }));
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
        // Horizontal wrap-around tunnel at row 10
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
          powerTimer = 45; // ~7 seconds of Chug Jug invincibility
          updateHud("🧪 CHUG JUG ACTIVE!");
        }

        // Check if all loot collected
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
            // Prevent immediate 180 reversal unless stuck
            if (d.dx === -b.dx && d.dy === -b.dy) return false;
            return canMove(b.x + d.dx, b.y + d.dy);
          });

          let chosen;
          if (validDirs.length === 0) {
            chosen = { dx: -b.dx, dy: -b.dy };
          } else {
            // Chase player when normal, flee when Chug Jug is active
            validDirs.sort((a, c) => {
              const distA = Math.hypot((b.x + a.dx) - player.x, (b.y + a.dy) - player.y);
              const distC = Math.hypot((b.x + c.dx) - player.x, (b.y + c.dy) - player.y);
              return powerTimer > 0 ? distC - distA : distA - distC;
            });
            // 70% smart pathing, 30% random patrol so bosses spread out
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

        // Draw Maze & Loot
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
              // Mini Shield potion dot
              ctx.fillStyle = "#38bdf8";
              ctx.beginPath();
              ctx.arc(px + TILE / 2, py + TILE / 2, 3.5, 0, Math.PI * 2);
              ctx.fill();
            } else if (tile === 2) {
              // Chug Jug Power Pellet
              ctx.font = "16px sans-serif";
              ctx.textAlign = "center";
              ctx.textBaseline = "middle";
              ctx.fillText("🧪", px + TILE / 2, py + TILE / 2 + 1);
            }
          }
        }

        // Draw Battle Bus (Player)
        ctx.font = "20px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("🚌", player.x * TILE + TILE / 2, player.y * TILE + TILE / 2 + 1);

        // Draw Fortnite Bosses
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

        // Overlay for Victory or Game Over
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
          // Bosses move slightly slower when Chug Jug is active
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
