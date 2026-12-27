"""CODE RACER - The Ultimate Programming Challenge.

A turn-based arcade racing + programming quiz game built with Streamlit.
Every button press advances the game by exactly one step, so there are no
background loops and no unsupported keyboard handling.

Run with:  streamlit run app.py
"""

import base64
import io
import math
import random
import struct
import wave
from html import escape

import streamlit as st

# --------------------------------------------------------------------------
# Game configuration
# --------------------------------------------------------------------------
LANES = 3
ROWS = 6                  # visible track rows; the car sits on the last one
MOVES_PER_LEVEL = 16
QUIZ_EVERY = 8            # a quiz checkpoint appears every N moves
MAX_LIVES = 3
NITRO_MOVES = 3
MAX_NITRO = 3

# obstacle = chance of each unsafe lane being blocked
# shift    = chance that the safe route changes lane (more weaving)
LEVELS = [
    {"name": "Rookie Road", "obstacle": 0.30, "coin": 0.35, "shift": 0.30,
     "speed": 80, "difficulty": 1},
    {"name": "Neon Streets", "obstacle": 0.42, "coin": 0.32, "shift": 0.40,
     "speed": 120, "difficulty": 1},
    {"name": "Cyber Highway", "obstacle": 0.55, "coin": 0.30, "shift": 0.50,
     "speed": 160, "difficulty": 2},
    {"name": "Quantum Tunnel", "obstacle": 0.68, "coin": 0.28, "shift": 0.60,
     "speed": 200, "difficulty": 2},
    {"name": "Champion Circuit", "obstacle": 0.80, "coin": 0.25, "shift": 0.70,
     "speed": 240, "difficulty": 3},
]
TOTAL_MOVES = MOVES_PER_LEVEL * len(LEVELS)

OBSTACLES = ["🚧", "🛢️", "🪨"]

# --------------------------------------------------------------------------
# Question bank: (language, difficulty, question, options, correct, why)
# The options are shuffled every time a question is shown.
# --------------------------------------------------------------------------
QUESTIONS = [
    # Python
    ("Python", 1, "What does len([1, 2, 3]) return?",
     ["3", "2", "6", "An error"], "3",
     "len() counts the items in the list."),
    ("Python", 1, "Which of these data types is immutable?",
     ["tuple", "list", "dict", "set"], "tuple",
     "A tuple cannot be changed after it is created."),
    ("Python", 1, "Which keyword defines a function?",
     ["def", "func", "function", "lambda def"], "def",
     "Functions are declared with def."),
    ("Python", 2, "What is the output of print(10 // 3)?",
     ["3", "3.33", "4", "1"], "3",
     "// is floor division."),
    ("Python", 2, "What does 'abc'[::-1] evaluate to?",
     ["'cba'", "'abc'", "'c'", "An error"], "'cba'",
     "A step of -1 walks the string backwards."),
    ("Python", 3, "What is printed?  def f(x, a=[]): a.append(x); return a  "
     "then f(1); print(f(2))",
     ["[1, 2]", "[2]", "[1]", "An error"], "[1, 2]",
     "A default list is created once and reused between calls."),
    ("Python", 3, "What is the average time to look up a key in a dict?",
     ["O(1)", "O(n)", "O(log n)", "O(n log n)"], "O(1)",
     "Dictionaries are hash tables."),
    # Java
    ("Java", 1, "Which method is the entry point of a classic Java program?",
     ["main", "start", "run", "init"], "main",
     "The JVM calls public static void main(String[] args)."),
    ("Java", 1, "Which keyword is used to inherit from a class?",
     ["extends", "implements", "inherits", "super"], "extends",
     "A class extends a class and implements an interface."),
    ("Java", 1, "What is the size of an int in Java?",
     ["32 bits", "16 bits", "64 bits", "Depends on the OS"], "32 bits",
     "Java fixes int at 32 bits on every platform."),
    ("Java", 2, "How should you compare the contents of two Strings?",
     ["a.equals(b)", "a == b", "a = b", "a.same(b)"], "a.equals(b)",
     "== compares references, equals() compares contents."),
    ("Java", 2, "Which collection does not allow duplicate elements?",
     ["HashSet", "ArrayList", "LinkedList", "Vector"], "HashSet",
     "A Set stores unique elements only."),
    ("Java", 3, "What does a 'final' method prevent?",
     ["Overriding", "Overloading", "Calling", "Inheriting it"], "Overriding",
     "Subclasses inherit a final method but cannot override it."),
    ("Java", 3, "Which of these is a checked exception?",
     ["IOException", "NullPointerException", "ArithmeticException",
      "ArrayIndexOutOfBoundsException"], "IOException",
     "The others are subclasses of RuntimeException."),
    # SQL
    ("SQL", 1, "Which statement retrieves data from a table?",
     ["SELECT", "GET", "FETCH TABLE", "OPEN"], "SELECT",
     "SELECT queries rows."),
    ("SQL", 1, "Which clause filters rows before grouping?",
     ["WHERE", "HAVING", "ORDER BY", "LIMIT"], "WHERE",
     "WHERE filters rows; HAVING filters groups."),
    ("SQL", 1, "What uniquely identifies each row in a table?",
     ["Primary key", "Foreign key", "View", "Trigger"], "Primary key",
     "A primary key is unique and not null."),
    ("SQL", 2, "Which join keeps every row from the left table?",
     ["LEFT JOIN", "INNER JOIN", "RIGHT JOIN", "CROSS JOIN"], "LEFT JOIN",
     "Unmatched right-side columns become NULL."),
    ("SQL", 2, "Which clause filters grouped results?",
     ["HAVING", "WHERE", "FILTER BY", "DISTINCT"], "HAVING",
     "HAVING is applied after GROUP BY."),
    ("SQL", 3, "What does COUNT(column) ignore?",
     ["NULL values", "Duplicates", "Zeros", "Empty strings"], "NULL values",
     "Only COUNT(*) counts rows regardless of NULLs."),
    ("SQL", 3, "Which command removes all rows but keeps the table?",
     ["TRUNCATE", "DROP", "ALTER", "REVOKE"], "TRUNCATE",
     "DROP removes the table structure as well."),
    # JavaScript
    ("JavaScript", 1, "Which keyword declares a constant?",
     ["const", "let", "var", "static"], "const",
     "A const binding cannot be reassigned."),
    ("JavaScript", 1, "Which operator checks value and type?",
     ["===", "==", "=", "!="], "===",
     "=== performs no type coercion."),
    ("JavaScript", 1, "Which method adds an item to the end of an array?",
     ["push()", "pop()", "shift()", "unshift()"], "push()",
     "push() appends and returns the new length."),
    ("JavaScript", 2, "What does typeof null return?",
     ["'object'", "'null'", "'undefined'", "'number'"], "'object'",
     "This is a long-standing quirk of the language."),
    ("JavaScript", 2, "What is the result of '5' + 2?",
     ["'52'", "7", "'7'", "NaN"], "'52'",
     "+ with a string concatenates."),
    ("JavaScript", 3, "What is a closure?",
     ["A function that remembers its outer scope", "A way to end a loop",
      "A private class", "A block that closes the browser"],
     "A function that remembers its outer scope",
     "Inner functions keep access to outer variables."),
    ("JavaScript", 3, "Which runs first after the current code finishes?",
     ["A resolved Promise callback", "A setTimeout(fn, 0) callback",
      "Both at the same time", "Neither runs"],
     "A resolved Promise callback",
     "Microtasks run before timer tasks."),
]


# --------------------------------------------------------------------------
# State helpers
# --------------------------------------------------------------------------
def init_state():
    """Create the values that survive restarts (only on the first run)."""
    if "status" in st.session_state:
        return
    st.session_state.best = 0
    st.session_state.turn = 0
    st.session_state.muted = False
    st.session_state.status = "home"
    reset_run()
    st.session_state.status = "home"


def reset_run():
    """Start a brand new race. Best score and mute setting are kept."""
    s = st.session_state
    s.status = "playing"
    s.paused_from = "playing"
    s.lane = 1
    s.last_dir = 0            # last steering direction, used for animation
    s.safe_lane = 1
    s.track = [[None] * LANES for _ in range(ROWS)]
    s.score = 0
    s.coins = 0
    s.lives = MAX_LIVES
    s.distance = 0
    s.nitro = 0               # stored charges
    s.boost = 0               # nitro moves remaining
    s.quiz = None
    s.feedback = None
    s.used_questions = []
    s.correct_answers = 0
    s.answered = 0
    s.new_best = False
    s.celebrated = False
    s.message = ("info", "Engines ready. Watch the road and pick your lane!")
    s.sound = None
    s.sound_id = 0


def current_level():
    """Return the level number, from 1 to len(LEVELS)."""
    return min(st.session_state.distance // MOVES_PER_LEVEL, len(LEVELS) - 1) + 1


def play(sound):
    st.session_state.sound = sound
    st.session_state.sound_id += 1


def add_score(points):
    s = st.session_state
    s.score += points
    if s.score > s.best:
        s.best = s.score
        s.new_best = True


def spawn_row(cfg):
    """Create a new row. One 'safe lane' is always left free, and it moves by
    at most one lane per row, so a route through the traffic always exists."""
    s = st.session_state
    if random.random() < cfg["shift"]:
        choices = [l for l in (s.safe_lane - 1, s.safe_lane + 1)
                   if 0 <= l < LANES]
        s.safe_lane = random.choice(choices)

    row = [None] * LANES
    for lane in range(LANES):
        if lane != s.safe_lane and random.random() < cfg["obstacle"]:
            row[lane] = random.choice(OBSTACLES)
        elif random.random() < cfg["coin"]:
            row[lane] = "coin"
    return row


def pick_question(level):
    """Choose an unused question matching the level's difficulty."""
    s = st.session_state
    difficulty = LEVELS[level - 1]["difficulty"]
    unused = [i for i in range(len(QUESTIONS)) if i not in s.used_questions]
    if not unused:
        s.used_questions = []
        unused = list(range(len(QUESTIONS)))
    matching = [i for i in unused if QUESTIONS[i][1] == difficulty]
    index = random.choice(matching or unused)
    s.used_questions.append(index)
    options = list(QUESTIONS[index][3])
    random.shuffle(options)
    return {"index": index, "options": options}


# --------------------------------------------------------------------------
# Button callbacks. Each receives the turn number it was drawn with; if the
# game has moved on, the click is stale and is ignored.
# --------------------------------------------------------------------------
def claim_turn(token):
    if token != st.session_state.turn:
        return False
    st.session_state.turn += 1
    st.session_state.sound = None
    return True


def start_game(token):
    if claim_turn(token):
        reset_run()


def go_home(token):
    if claim_turn(token):
        st.session_state.status = "home"


def pause_game(token):
    s = st.session_state
    if claim_turn(token) and s.status in ("playing", "levelup", "quiz", "feedback"):
        s.paused_from = s.status
        s.status = "paused"


def resume_game(token):
    s = st.session_state
    if claim_turn(token) and s.status == "paused":
        s.status = s.paused_from


def use_nitro(token):
    s = st.session_state
    if not claim_turn(token) or s.status != "playing":
        return
    if s.nitro > 0 and s.boost == 0:
        s.nitro -= 1
        s.boost = NITRO_MOVES
        s.message = ("boost", f"NITRO! {NITRO_MOVES} moves of shield and "
                              "double points.")
        play("nitro")


def move(token, direction):
    """Steer (-1, 0 or +1) and advance the road by one row."""
    s = st.session_state
    if not claim_turn(token) or s.status != "playing":
        return

    level = current_level()
    cfg = LEVELS[level - 1]
    old_lane = s.lane
    s.lane = max(0, min(LANES - 1, s.lane + direction))
    s.last_dir = s.lane - old_lane

    s.track = [spawn_row(cfg)] + s.track[:-1]
    s.distance += 1
    boosted = s.boost > 0
    multiplier = 2 if boosted else 1
    add_score(10 * level * multiplier)

    item = s.track[-1][s.lane]
    s.message = ("info", "Clean driving. Keep going!")
    if item == "coin":
        s.coins += 1
        add_score(50 * multiplier)
        s.track[-1][s.lane] = None
        s.message = ("good", f"Coin collected! +{50 * multiplier}")
        play("coin")
    elif item in OBSTACLES:
        if boosted:
            s.track[-1][s.lane] = None
            add_score(25)
            s.message = ("boost", "Nitro shield smashed the obstacle! +25")
            play("nitro")
        else:
            s.lives -= 1
            s.track[-1][s.lane] = "crash"
            s.message = ("bad", "CRASH! You lost a life.")
            play("crash")

    if boosted:
        s.boost -= 1

    if s.lives <= 0:
        s.status = "gameover"
        play("crash")
    elif s.distance >= TOTAL_MOVES:
        add_score(500 * s.lives)
        s.status = "victory"
        play("win")
    else:
        if current_level() > level:
            kind, text = s.message
            if kind != "bad":
                kind = "boost"
                play("win")
            s.message = (kind, f"{text} LEVEL {current_level()}: "
                               f"{LEVELS[current_level() - 1]['name']}!")
        if s.distance % QUIZ_EVERY == 0:
            s.quiz = pick_question(current_level())
            s.status = "quiz"
        if current_level() > level:
            s.status = "levelup"   # celebrate first, then any quiz


def continue_level(token):
    s = st.session_state
    if not claim_turn(token) or s.status != "levelup":
        return
    s.status = "quiz" if s.quiz else "playing"


def answer_quiz(token, choice):
    s = st.session_state
    if not claim_turn(token) or s.status != "quiz":
        return
    _, _, _, _, correct, why = QUESTIONS[s.quiz["index"]]
    s.answered += 1
    if choice == correct:
        s.correct_answers += 1
        bonus = 200 * current_level()
        add_score(bonus)
        s.nitro = min(MAX_NITRO, s.nitro + 1)
        s.feedback = ("good", f"Correct! +{bonus} points and nitro unlocked. "
                              f"{why}")
        play("coin")
    else:
        s.lives -= 1
        s.feedback = ("bad", f"Wrong. The answer is {correct}. {why} "
                             "You lost a life.")
        play("crash")
    s.status = "feedback"


def continue_race(token):
    s = st.session_state
    if not claim_turn(token) or s.status != "feedback":
        return
    s.status = "gameover" if s.lives <= 0 else "playing"
    s.message = s.feedback
    s.quiz = None


# --------------------------------------------------------------------------
# Sound (generated with the standard library, no audio files needed)
# --------------------------------------------------------------------------
TONES = {
    "coin": [(988, 0.07), (1319, 0.12)],
    "crash": [(180, 0.12), (110, 0.22)],
    "nitro": [(440, 0.06), (660, 0.06), (880, 0.12)],
    "win": [(523, 0.10), (659, 0.10), (784, 0.10), (1047, 0.22)],
}


def make_wav(name, variant):
    """Build a short WAV clip. `variant` adds a few silent samples so that two
    identical effects in a row are treated as new audio and both play."""
    rate = 22050
    frames = bytearray()
    for freq, seconds in TONES[name]:
        count = int(rate * seconds)
        for i in range(count):
            fade = 1 - i / count
            value = int(9000 * fade * math.sin(2 * math.pi * freq * i / rate))
            frames += struct.pack("<h", value)
    frames += b"\x00\x00" * (variant % 50)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(bytes(frames))
    return buffer.getvalue()


# --------------------------------------------------------------------------
# Artwork: small original SVG drawings, embedded in CSS (no image files)
# --------------------------------------------------------------------------
def svg_url(body, view="0 0 64 64"):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">{body}</svg>'
    data = base64.b64encode(svg.encode()).decode()
    return f'url("data:image/svg+xml;base64,{data}")'


def car_svg(body, trim, flame=False):
    fire = ('<path d="M24 88 L28 106 L32 94 L36 106 L40 88 Z" fill="#ff8a00"/>'
            '<path d="M28 88 L32 100 L36 88 Z" fill="#ffe066"/>') if flame else ""
    wheels = "".join(
        f'<rect x="{x}" y="{y}" width="11" height="20" rx="4" fill="#05050c" '
        f'stroke="{trim}" stroke-width="2"/>'
        for x in (5, 48) for y in (16, 62))
    return svg_url(
        f'{fire}{wheels}'
        f'<path d="M32 3 C45 6 49 20 49 34 L51 80 Q51 89 42 89 L22 89 '
        f'Q13 89 13 80 L15 34 C15 20 19 6 32 3 Z" fill="{body}" '
        f'stroke="{trim}" stroke-width="2"/>'
        '<path d="M21 36 Q32 29 43 36 L40 51 L24 51 Z" fill="#071333"/>'
        '<path d="M24 66 L40 66 L42 75 L22 75 Z" fill="#071333"/>'
        f'<rect x="29" y="7" width="6" height="22" rx="3" fill="{trim}"/>'
        f'<rect x="14" y="83" width="36" height="6" rx="3" fill="{trim}"/>'
        '<circle cx="22" cy="17" r="3" fill="#fff7b0"/>'
        '<circle cx="42" cy="17" r="3" fill="#fff7b0"/>', "0 0 64 108")


SPRITES = {
    "car": car_svg("#1668ff", "#00e5ff"),
    "boost": car_svg("#ff5a00", "#ffe066", flame=True),
    "barrier": svg_url(
        '<path d="M12 40 L12 58 M52 40 L52 58" stroke="#c9cde8" '
        'stroke-width="6" stroke-linecap="round"/>'
        '<rect x="4" y="18" width="56" height="24" rx="4" fill="#ffcc00"/>'
        '<path d="M10 42 L26 18 H36 L20 42 Z M34 42 L50 18 H60 L44 42 Z" '
        'fill="#171717"/><circle cx="12" cy="13" r="6" fill="#ff3b5c"/>'
        '<circle cx="52" cy="13" r="6" fill="#ff3b5c"/>'),
    "drum": svg_url(
        '<rect x="14" y="8" width="36" height="50" rx="7" fill="#d9264a"/>'
        '<path d="M14 21 H50 M14 45 H50" stroke="#ff8ca1" stroke-width="4"/>'
        '<ellipse cx="32" cy="10" rx="18" ry="6" fill="#ff5c78"/>'
        '<path d="M32 24 C40 34 40 40 32 41 C24 40 24 34 32 24 Z" '
        'fill="#14060a"/>'),
    "rock": svg_url(
        '<path d="M8 50 L14 27 L27 12 L44 15 L56 32 L58 51 L40 58 L20 57 Z" '
        'fill="#8b90ad" stroke="#d6d9ee" stroke-width="2"/>'
        '<path d="M27 12 L32 31 L14 27 M32 31 L56 32 M32 31 L40 58" '
        'stroke="#565a75" stroke-width="3" fill="none"/>'),
    "crash": svg_url(
        '<path d="M32 2 L39 20 L58 10 L49 28 L63 36 L46 40 L52 60 L35 48 '
        'L22 62 L22 45 L2 46 L17 33 L6 15 L25 21 Z" fill="#ff3b5c"/>'
        '<path d="M32 16 L37 28 L48 27 L40 36 L43 47 L32 40 L22 47 L25 35 '
        'L16 27 L28 28 Z" fill="#ffd21f"/>'),
}
OBSTACLE_SPRITES = dict(zip(OBSTACLES, ["barrier", "drum", "rock"]))

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
CSS = """
<style>
:root {--cyan:#00e5ff; --pink:#ff2bd6; --gold:#ffd21f; --green:#39ff88;
  --red:#ff3b5c; --panel:rgba(18,18,45,.92); --line:#3b2d85; --muted:#9aa1d0;}
.stApp {color:#e8ecff; background:
  linear-gradient(rgba(0,229,255,.05) 1px, transparent 1px) 0 0/100% 34px,
  linear-gradient(90deg, rgba(255,43,214,.05) 1px, transparent 1px) 0 0/34px 100%,
  radial-gradient(circle at top, #231458 0%, #070714 62%);
  font-family:"Segoe UI", system-ui, sans-serif;}
header[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:720px; padding-top:3rem; padding-bottom:2rem;}
.stApp p, .stApp label {color:#e8ecff;}
.st-key-audio {position:absolute; width:1px; height:1px; overflow:hidden;
  opacity:0;}

.stButton button {background:linear-gradient(180deg,#1d1d4a,#10102a);
  border:2px solid var(--cyan); border-radius:12px; min-height:3rem;
  box-shadow:0 0 10px rgba(0,229,255,.3);
  transition:transform .12s, box-shadow .12s;}
.stButton button p {color:#e8ecff; font-weight:700; letter-spacing:.5px;}
.stButton button:hover {border-color:var(--pink); transform:translateY(-2px);
  box-shadow:0 0 18px rgba(255,43,214,.65);}
.stButton button:active {transform:scale(.96);}
.stButton button:disabled {opacity:.35; box-shadow:none; transform:none;}
.stButton button[kind="primary"] {border-color:var(--pink);
  background:linear-gradient(90deg,#7a1fd1,#d11fa8);}

.st-key-controls [data-testid="stHorizontalBlock"]
  {flex-wrap:nowrap; gap:.4rem;}
.st-key-controls [data-testid="stColumn"] {min-width:0; flex:1 1 0;}

.title {text-align:center; font-size:clamp(2.1rem,9vw,3.8rem); font-weight:900;
  font-style:italic; letter-spacing:3px; line-height:1.15; color:#fff;
  text-shadow:0 0 10px var(--cyan), 0 0 30px var(--pink); margin:0;}
.subtitle {text-align:center; color:#ff8be8; letter-spacing:3px;
  text-transform:uppercase; font-size:.8rem; margin-bottom:1rem;}
.card {background:var(--panel); border:1px solid var(--line);
  border-radius:14px; padding:1rem 1.1rem; margin-bottom:.8rem;}
.card h4 {margin:0 0 .5rem 0; padding:0; color:var(--cyan); font-size:.95rem;
  letter-spacing:2px; text-transform:uppercase;}
.center {text-align:center;}
.grid {display:grid; gap:.5rem; margin-bottom:.8rem;
  grid-template-columns:repeat(3,1fr);}
.two {display:grid; gap:.8rem; grid-template-columns:repeat(2,1fr);}
.tile {background:var(--panel); border:1px solid var(--line);
  border-radius:12px; text-align:center; padding:.4rem .2rem;
  border-bottom:3px solid var(--accent, var(--cyan));}
.tile small {display:block; color:var(--muted); font-size:.64rem;
  letter-spacing:1.5px; text-transform:uppercase;}
.tile b {color:var(--accent, var(--cyan)); font-size:1.05rem;
  font-variant-numeric:tabular-nums;}
.progress-label {display:flex; justify-content:space-between; font-size:.75rem;
  color:var(--muted); margin-bottom:.2rem;}
.bar {height:9px; background:#20204a; border-radius:6px; overflow:hidden;
  margin-bottom:.55rem;}
.bar div {height:100%; background:linear-gradient(90deg,var(--cyan),var(--pink));
  box-shadow:0 0 10px var(--pink);}

.msg {border-radius:10px; padding:.45rem .8rem; margin-bottom:.55rem;
  text-align:center; font-weight:700; border:1px solid;}
.info {border-color:var(--line); background:#12122b;}
.good {border-color:var(--green); background:#0d3322;}
.bad {border-color:var(--red); background:#3d0d1a;}
.boost {border-color:#ffb300; background:#3a2a05;}

.road {max-width:420px; margin:0 auto .7rem auto;}
.track {display:grid; grid-template-columns:repeat(3,1fr); overflow:hidden;
  background:#17171f; border-radius:14px; border-left:7px solid var(--pink);
  border-right:7px solid var(--cyan);
  box-shadow:-6px 0 22px rgba(255,43,214,.35), 6px 0 22px rgba(0,229,255,.35);}
.cell {height:clamp(42px,7.4vh,62px); display:flex; align-items:center;
  justify-content:center; position:relative;}
.cell:not(:nth-child(3n))::after {content:""; position:absolute; right:-2px;
  top:18%; height:64%; width:4px; border-radius:2px; background:#f4f4ff;
  opacity:.55;}
.cell.mine {background:rgba(0,229,255,.08);}
.lanes {display:grid; grid-template-columns:repeat(3,1fr); text-align:center;
  font-size:.65rem; letter-spacing:2px; color:var(--muted); margin-top:.25rem;}
.lanes .on {color:var(--cyan); font-weight:800;}
.spr {width:82%; height:88%; background:center/contain no-repeat;}
.spr.player {height:112%; z-index:2;
  filter:drop-shadow(0 0 9px var(--cyan));}
.spr.player.boosted {filter:drop-shadow(0 0 12px #ffb300);}
.coin {width:30px; height:30px; border-radius:50%; display:flex;
  align-items:center; justify-content:center; color:#7a5600; font-weight:900;
  background:radial-gradient(circle at 35% 30%,#fff6b8,#ffd21f 55%,#c98d00);
  border:2px solid #fff0a0; box-shadow:0 0 12px var(--gold);}

.hero {position:relative; height:120px; border-radius:16px; overflow:hidden;
  margin-bottom:.8rem; border:1px solid var(--line);
  background:linear-gradient(#1b1145,#0b0b18);}
.hero .stripe {position:absolute; left:0; right:0; top:58px; height:5px;
  background:repeating-linear-gradient(90deg,#fff 0 34px,transparent 34px 62px);
  opacity:.6; animation:stripe .5s linear infinite;}
.hero .ride {position:absolute; width:52px; height:88px; top:-12px; left:42%;
  background-position:center; background-size:contain;
  background-repeat:no-repeat; transform:rotate(90deg);
  filter:drop-shadow(0 0 12px var(--cyan));}
.hero .r2 {top:40px; left:14%; filter:drop-shadow(0 0 12px #ffb300);}
.badge {display:inline-block; border:1px solid var(--pink); color:#ff8be8;
  border-radius:20px; padding:.1rem .8rem; font-size:.75rem;
  letter-spacing:2px; text-transform:uppercase;}
.question {font-size:1.12rem; font-weight:700; margin:.6rem 0 0 0;
  overflow-wrap:anywhere;}
.result {text-align:center; border-radius:16px; border:2px solid;
  padding:1rem; margin-bottom:.8rem; animation:pop .45s ease-out;}
.result .icon {font-size:2.8rem; line-height:1.2;}
.result h3 {margin:0; padding:0; letter-spacing:3px; color:#fff;}
.pop {animation:pop .5s ease-out;}
.trophy {font-size:4.5rem; text-align:center; line-height:1.2;
  animation:float 2s ease-in-out infinite;}

@keyframes stripe {to {background-position:-62px 0;}}
@keyframes pop {0% {transform:scale(.7); opacity:0;} 70% {transform:scale(1.04);}
  100% {transform:scale(1); opacity:1;}}
@keyframes float {50% {transform:translateY(-8px);}}
/* Each animation has an A and B copy: switching names replays it every move */
@keyframes dropA {from {transform:translateY(-70%);}}
@keyframes dropB {from {transform:translateY(-70%);}}
@keyframes leftA {from {transform:translateX(120%) rotate(-14deg);}}
@keyframes leftB {from {transform:translateX(120%) rotate(-14deg);}}
@keyframes rightA {from {transform:translateX(-120%) rotate(14deg);}}
@keyframes rightB {from {transform:translateX(-120%) rotate(14deg);}}
@keyframes hitA {20%,60% {transform:translateX(-9px);
  background-color:#5c0f22;} 40%,80% {transform:translateX(9px);}}
@keyframes hitB {20%,60% {transform:translateX(-9px);
  background-color:#5c0f22;} 40%,80% {transform:translateX(9px);}}

@media (max-width:480px) {
  .two {grid-template-columns:1fr;}
  .tile b {font-size:.95rem;}
  .block-container {padding-left:.7rem; padding-right:.7rem;}
}
@media (prefers-reduced-motion:reduce) {* {animation:none !important;}}
</style>
"""
CSS += "<style>" + "".join(
    f".s-{name} {{background-image:{url};}}" for name, url in SPRITES.items()
) + "</style>"


# --------------------------------------------------------------------------
# HTML rendering helpers
# --------------------------------------------------------------------------
def html(content):
    st.markdown(content, unsafe_allow_html=True)


def tiles(items):
    """Draw a three-column grid of (label, value, colour) tiles."""
    cells = "".join(
        f'<div class="tile" style="--accent:{colour}"><small>{label}</small>'
        f'<b>{value}</b></div>' for label, value, colour in items)
    html(f'<div class="grid">{cells}</div>')


def heading(title, subtitle):
    html(f'<div class="title">{title}</div>'
         f'<div class="subtitle">{subtitle}</div>')


def render_hud():
    s = st.session_state
    level = current_level()
    nitro = f"{s.boost} moves" if s.boost else f"{s.nitro} ready"
    speed = LEVELS[level - 1]["speed"] + (80 if s.boost else 0)
    hearts = "❤️" * max(s.lives, 0) + "🖤" * (MAX_LIVES - max(s.lives, 0))
    tiles([
        ("⭐ Score", s.score, "var(--cyan)"),
        ("🪙 Coins", s.coins, "var(--gold)"),
        ("Lives", hearts, "var(--red)"),
        ("🏁 Level", f"{level} / {len(LEVELS)}", "var(--pink)"),
        ("⚡ Speed", f"{speed} km/h", "var(--green)"),
        ("🔥 Nitro", nitro, "#ffb300"),
    ])
    percent = 100 * s.distance / TOTAL_MOVES
    html(f'<div class="progress-label"><span>{LEVELS[level - 1]["name"]}</span>'
         f'<span>{s.distance} / {TOTAL_MOVES} moves</span></div>'
         f'<div class="bar"><div style="width:{percent:.0f}%"></div></div>')


def render_track():
    s = st.session_state
    phase = "AB"[s.distance % 2]
    crashed = s.track[-1][s.lane] == "crash"
    steer = {-1: "left", 1: "right"}.get(s.last_dir)
    cells = []
    for r, row in enumerate(s.track):
        for lane, item in enumerate(row):
            content = ""
            drop = f"animation:drop{phase} .25s ease-out" if s.distance else ""
            if r == ROWS - 1 and lane == s.lane:
                slide = (f"animation:{steer}{phase} .3s ease-out"
                         if steer else "")
                if crashed:
                    content = '<div class="spr player s-crash"></div>'
                else:
                    look = "s-boost boosted" if s.boost else "s-car"
                    content = (f'<div class="spr player {look}" '
                               f'style="{slide}"></div>')
            elif item == "coin":
                content = f'<div class="coin" style="{drop}">★</div>'
            elif item in OBSTACLES:
                content = (f'<div class="spr s-{OBSTACLE_SPRITES[item]}" '
                           f'style="{drop}"></div>')
            mine = " mine" if lane == s.lane else ""
            cells.append(f'<div class="cell{mine}">{content}</div>')
    shake = f"animation:hit{phase} .5s" if crashed else ""
    labels = "".join(
        f'<span class="{"on" if i == s.lane else ""}">{name}</span>'
        for i, name in enumerate(["LEFT", "MIDDLE", "RIGHT"]))
    html(f'<div class="road"><div class="track" style="{shake}">'
         f'{"".join(cells)}</div><div class="lanes">{labels}</div></div>')


def message(kind, text):
    html(f'<div class="msg {kind}">{text}</div>')


def button(label, name, callback, *args, **kwargs):
    """A button whose key includes the turn number, so a second click on an
    out-of-date button cannot trigger another action."""
    token = st.session_state.turn
    st.button(label, key=f"{name}_{token}", on_click=callback,
              args=(token, *args), width="stretch", **kwargs)


def pause_restart():
    a, b = st.columns(2)
    with a:
        button("⏸ Pause", "pause", pause_game)
    with b:
        button("🔄 Restart", "restart", start_game)


# --------------------------------------------------------------------------
# Screens
# --------------------------------------------------------------------------
def home_screen():
    heading("CODE RACER", "The Ultimate Programming Challenge")
    html('<div class="hero"><div class="stripe"></div>'
         '<div class="ride s-car"></div><div class="ride r2 s-boost"></div></div>')
    button("🏁 START RACE", "start", start_game, type="primary")
    tiles([
        ("🏆 Best score", st.session_state.best, "var(--gold)"),
        ("Levels", len(LEVELS), "var(--pink)"),
        ("Questions", len(QUESTIONS), "var(--cyan)"),
    ])
    html('<div class="two">'
         '<div class="card"><h4>🎮 Drive</h4>Press <b>Left</b>, <b>Drive</b> or '
         '<b>Right</b>. Each press moves the road one step. Dodge barriers, '
         'oil drums and rocks. Grab gold coins.</div>'
         f'<div class="card"><h4>🧠 Code</h4>Every {QUIZ_EVERY} moves, answer a '
         'Python, Java, SQL or JavaScript question. Right: bonus points and '
         'nitro. Wrong: lose a life.</div>'
         f'<div class="card"><h4>🔥 Nitro</h4>{NITRO_MOVES} moves of shield and '
         f'double points. Store up to {MAX_NITRO} charges.</div>'
         f'<div class="card"><h4>🏆 Win</h4>You have {MAX_LIVES} lives. Clear '
         f'{len(LEVELS)} levels of {MOVES_PER_LEVEL} moves to be champion.'
         '</div></div>')


def playing_screen():
    s = st.session_state
    render_hud()
    message(*s.message)
    render_track()
    with st.container(key="controls"):
        left, drive, right = st.columns(3)
        with left:
            button("◀ Left", "left", move, -1, disabled=s.lane == 0)
        with drive:
            button("▲ Drive", "drive", move, 0, type="primary")
        with right:
            button("Right ▶", "right", move, 1, disabled=s.lane == LANES - 1)
    button(f"🔥 Activate Nitro ({s.nitro})", "nitro", use_nitro,
           disabled=s.nitro == 0 or s.boost > 0)
    pause_restart()


def level_screen():
    s = st.session_state
    level = current_level()
    done = level - 1
    heading(f"LEVEL {done} COMPLETE", LEVELS[done - 1]["name"])
    html('<div class="trophy">🏁</div>')
    tiles([
        ("⭐ Score", s.score, "var(--cyan)"),
        ("🪙 Coins", s.coins, "var(--gold)"),
        ("Lives left", s.lives, "var(--red)"),
    ])
    if s.message[0] == "bad":
        message("bad", "You crashed on the finish line and lost a life.")
    html(f'<div class="card center pop"><h4>Next: Level {level}</h4>'
         f'<b>{LEVELS[level - 1]["name"]}</b><br>'
         f'{LEVELS[level - 1]["speed"]} km/h · heavier traffic</div>')
    button("Continue ▶", "next", continue_level, type="primary")
    pause_restart()


def quiz_screen():
    s = st.session_state
    render_hud()
    language, _, question, _, _, _ = QUESTIONS[s.quiz["index"]]
    html(f'<div class="card pop"><span class="badge">🧠 {language} checkpoint'
         f'</span><div class="question">{escape(question)}</div></div>')
    if s.status == "quiz":
        message(*s.message)
        for i, option in enumerate(s.quiz["options"]):
            button(option, f"option{i}", answer_quiz, option)
    else:
        kind, text = s.feedback
        icon, title = (("✅", "CORRECT!") if kind == "good"
                       else ("❌", "WRONG ANSWER"))
        html(f'<div class="result {kind}"><div class="icon">{icon}</div>'
             f'<h3>{title}</h3>{escape(text)}</div>')
        label = "See results" if s.lives <= 0 else "Continue race ▶"
        button(label, "continue", continue_race, type="primary")
    pause_restart()


def paused_screen():
    render_hud()
    html('<div class="card center pop"><h4>⏸ Paused</h4>'
         'The road is hidden until you resume.</div>')
    button("▶ Resume", "resume", resume_game, type="primary")
    button("🔄 Restart", "restart", start_game)
    button("🏠 Home", "home", go_home)


def end_screen(won):
    s = st.session_state
    if won:
        heading("CHAMPION!", "You conquered every level")
        html('<div class="trophy">🏆</div>')
        if not s.celebrated:
            st.balloons()
            s.celebrated = True
    else:
        heading("GAME OVER", f"You reached level {current_level()}")
        html('<div class="trophy">💥</div>')
    if s.new_best:
        message("boost", "🌟 NEW BEST SCORE!")
    accuracy = (f"{100 * s.correct_answers / s.answered:.0f}%"
                if s.answered else "–")
    tiles([
        ("Final score", s.score, "var(--cyan)"),
        ("Best score", s.best, "var(--gold)"),
        ("Coins", s.coins, "var(--gold)"),
        ("Distance", f"{s.distance} / {TOTAL_MOVES}", "var(--pink)"),
        ("Quiz", f"{s.correct_answers} / {s.answered}", "var(--green)"),
        ("Accuracy", accuracy, "var(--green)"),
    ])
    button("🔄 Play again", "again", start_game, type="primary")
    button("🏠 Home", "home", go_home)


def main():
    st.set_page_config(page_title="Code Racer", page_icon="🏎️",
                       layout="centered")
    init_state()
    html(CSS)
    s = st.session_state

    st.toggle("🔇 Mute sound", key="muted")

    screens = {
        "home": home_screen,
        "playing": playing_screen,
        "levelup": level_screen,
        "quiz": quiz_screen,
        "feedback": quiz_screen,
        "paused": paused_screen,
        "gameover": lambda: end_screen(False),
        "victory": lambda: end_screen(True),
    }
    screens[s.status]()

    # Each effect is played once: it is cleared as soon as it has been sent.
    if s.sound and not s.muted:
        with st.container(key="audio"):
            st.audio(make_wav(s.sound, s.sound_id), format="audio/wav",
                     autoplay=True)
    s.sound = None


if __name__ == "__main__":
    main()
