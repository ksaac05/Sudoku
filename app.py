import streamlit as st
import streamlit.components.v1 as components
import random
import copy
import json

# --- Page Configuration ---
st.set_page_config(page_title="Streamlit Sudoku", page_icon="🧩", layout="centered")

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

# --- Sidebar Controls ---
with st.sidebar:
    st.title("🧩 Sudoku Controls")
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)

    if st.button("New Game", use_container_width=True, type="primary"):
        init_game(difficulty)
        st.rerun()

    if st.button("Reset Current Board", use_container_width=True):
        st.session_state.game_id += 1
        st.session_state.action = "play"
        st.rerun()

    if st.button("Reveal Solution", use_container_width=True):
        st.session_state.game_id += 1
        st.session_state.action = "solve"
        st.rerun()

    st.markdown("---")
    st.markdown("""
    **Controls & Shortcuts:**
    - **Click a cell** to select it.
    - **Click a number** to highlight all matching numbers and their rows/columns.
    - **Keys `1`–`9`:** Enter a number or toggle a pencil note.
    - **Key `N`:** Toggle **Notes Mode** on/off.
    - **`Backspace` / `Delete`:** Clear cell.
    - **Arrow Keys:** Navigate the grid.
    """)

st.title("Sudoku")

# --- Interactive HTML/CSS/JS Board Component ---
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
  .btn:hover {{
    background: #f1f5f9;
  }}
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
  /* Thick 3x3 subgrid borders */
  .cell:nth-child(3n) {{ border-right: 2.5px solid #1e293b; }}
  .cell:nth-child(9n) {{ border-right: none; }}
  .row-thick-bottom {{ border-bottom: 2.5px solid #1e293b !important; }}
  .row-last {{ border-bottom: none !important; }}

  /* Text styling for given vs user numbers */
  .cell.given {{
    font-weight: 700;
    color: #0f172a;
  }}
  .cell.user-val {{
    font-weight: 600;
    color: #2563eb;
  }}

  /* Highlighting states (Ordered by visual priority) */
  .cell.sightline {{
    background-color: #e0f2fe; /* Soft blue for rows & columns of matching numbers */
  }}
  .cell.same-number {{
    background-color: #93c5fd !important; /* Stronger blue for matching digits */
  }}
  .cell.selected {{
    outline: 3px solid #2563eb;
    outline-offset: -3px;
    z-index: 2;
  }}
  .cell.error {{
    background-color: #fee2e2 !important;
    color: #dc2626 !important;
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
    color: #64748b;
    font-weight: 600;
  }}
  .note-num.highlight-note {{
    color: #1d4ed8;
    font-weight: 800;
    background: #bfdbfe;
    border-radius: 2px;
  }}

  /* On-screen Numpad */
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
  .num-btn:hover {{
    background: #e2e8f0;
  }}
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

  // State
  let board = initialBoard.map(row => [...row]);
  let notes = Array.from({{ length: 9 }}, () => Array.from({{ length: 9 }}, () => new Set()));
  let selectedCell = null; // {{ r, c }}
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
      // Can only add pencil notes to empty cells
      if (board[r][c] !== 0) {{
        board[r][c] = 0;
      }}
      if (notes[r][c].has(num)) {{
        notes[r][c].delete(num);
      }} else {{
        notes[r][c].add(num);
      }}
    }} else {{
      // Toggle off if pressing the same number, otherwise place number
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

  // Automatically remove matching pencil marks in same row, col, and 3x3 box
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

  // Find all cells violating Sudoku rules (same row, col, or 3x3 box)
  function getConflicts() {{
    const conflictSet = new Set();
    for (let r = 0; r < 9; r++) {{
      for (let c = 0; c < 9; c++) {{
        const val = board[r][c];
        if (val === 0) continue;

        // Check row & column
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

        // Check 3x3 box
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

    // Determine all rows & columns intersected by any instance of `highlightedNum`
    const highlightRows = new Set();
    const highlightCols = new Set();
    if (highlightedNum !== null) {{
      for (let r = 0; r < 9; r++) {{
        for (let c = 0; c < 9; c++) {{
          if (board[r][c] === highlightedNum) {{
            highlightRows.add(r);
            highlightCols.add(c);
          }}
        }}
      }}
    }}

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

        if (isGiven) {{
          cell.classList.add("given");
        }} else if (val !== 0) {{
          cell.classList.add("user-val");
        }}

        // Apply row/col sightline highlights for all matching numbers
        if (highlightedNum !== null && (highlightRows.has(r) || highlightCols.has(c))) {{
          cell.classList.add("sightline");
        }}

        // Highlight all matching numbers themselves
        if (highlightedNum !== null && val === highlightedNum) {{
          cell.classList.add("same-number");
        }}

        // Highlight selected cell border
        if (selectedCell && selectedCell.r === r && selectedCell.c === c) {{
          cell.classList.add("selected");
        }}

        // Highlight errors in red
        if (conflicts.has(`${{r}},${{c}}`)) {{
          cell.classList.add("error");
        }}

        // Render main digit OR 3x3 pencil notes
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
              if (highlightedNum === n) {{
                noteSpan.classList.add("highlight-note");
              }}
            }}
            notesGrid.appendChild(noteSpan);
          }}
          cell.appendChild(notesGrid);
        }}

        cell.onclick = () => {{
          selectedCell = {{ r, c }};
          if (board[r][c] !== 0) {{
            highlightedNum = board[r][c];
          }} else {{
            highlightedNum = null;
          }}
          render();
        }};

        boardEl.appendChild(cell);
      }}
    }}

    // Status message
    if (conflicts.size > 0) {{
      statusEl.textContent = "⚠️ Duplicate number detected in a row, column, or 3×3 box!";
      statusEl.className = "status-banner status-error";
    }} else if (isComplete) {{
      statusEl.textContent = "🎉 Puzzle Solved! Great job!";
      statusEl.className = "status-banner status-win";
    }} else {{
      statusEl.textContent = highlightedNum
        ? `Highlighting all ${{highlightedNum}}s and their rows/columns`
        : "Click any number to highlight matching digits & sightlines";
      statusEl.className = "status-banner";
    }}
  }}

  // Build on-screen numpad
  const numpadEl = document.getElementById("numpad");
  for (let n = 1; n <= 9; n++) {{
    const btn = document.createElement("button");
    btn.className = "num-btn";
    btn.textContent = n;
    btn.onclick = () => inputNumber(n);
    numpadEl.appendChild(btn);
  }}

  // Keyboard support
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
