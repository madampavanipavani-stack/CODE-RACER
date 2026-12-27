# 🏎️ CODE RACER – The Ultimate Programming Challenge

## Project overview

CODE RACER is a turn-based arcade racing game combined with a programming quiz.
The player steers a car across three lanes, dodges obstacles, collects coins
and answers coding questions to earn nitro. It is a single Python/Streamlit
application with no database, paid API or media files.

## Features

- Neon racing interface with custom SVG car and obstacle artwork
- Three clearly marked lanes with steering, road and collision animations
- Indicators for score, coins, lives, level, speed, nitro and progress
- 28 multiple-choice questions on Python, Java, SQL and JavaScript
- Five levels with denser traffic, more weaving and harder questions
- Nitro reward: 3 moves of shield and double points
- Home, pause, level-complete, game-over and champion screens
- Session best score, generated sound effects and a mute switch
- Responsive layout for laptops and phones

## Technologies used

| Technology | Purpose |
|---|---|
| Python 3.11+ | Game logic |
| Streamlit 1.50+ | Web interface and session state |
| HTML, CSS, SVG | Styling, artwork and animation |
| `wave` (standard library) | Sound effect generation |

## Project structure

```
code-racer/
├── app.py             # the complete game
├── requirements.txt   # dependencies
└── README.md          # documentation
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the address shown in the terminal (normally http://localhost:8501).

## How to play

| Action | Effect |
|---|---|
| Left / Drive / Right | Steer (or stay) and advance the road one step |
| Activate Nitro | Use a charge earned from a correct answer |
| Pause / Resume | Freeze the race; the road is hidden while paused |
| Restart | Start a new race without refreshing the browser |
| Mute sound | Turn sound effects off |

| Event | Result |
|---|---|
| Each move | `10 × level` points |
| Coin | 50 points |
| Crash | Lose 1 of 3 lives |
| Correct answer (every 8 moves) | `200 × level` points and 1 nitro (maximum 3) |
| Wrong answer | Lose 1 life |
| Nitro | 3 moves: double move and coin points, +25 per obstacle smashed |
| Finishing all 80 moves | 500 points per remaining life |

## Upload to GitHub

1. Create a new, empty repository on https://github.com named `code-racer`.
2. In the project folder, run (replace `YOUR-USERNAME`):

```bash
git init
git add app.py requirements.txt README.md
git commit -m "Add Code Racer game"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/code-racer.git
git push -u origin main
```

## Deploy on Streamlit Community Cloud

1. Sign in at https://share.streamlit.io with your GitHub account.
2. Choose **Create app** and select the `code-racer` repository.
3. Set the branch to `main` and the main file to `app.py`.
4. In **Advanced settings**, choose Python 3.12.
5. Select **Deploy**.

No secrets or environment variables are needed. Later pushes to `main` update
the deployed app.

## Design notes (useful for a viva)

**Turn-based design.** Streamlit reruns the script after each interaction, so
each button callback advances the game by one step instead of using a blocking
loop.

**State machine.** `st.session_state.status` moves through
`home → playing ⇄ levelup / quiz → feedback → playing → gameover / victory`,
with `paused` reachable from any in-race state.

**No accidental double actions.** Button keys contain a turn number and each
callback checks it, so clicks on out-of-date buttons are ignored.

**Fair obstacles.** One "safe lane" is never blocked and shifts by at most one
lane per row, so a route always exists. A player who plans badly can still get
boxed in.

**Animations.** CSS only. Alternating animation names make each effect replay
after a rerun.

## Manual test checklist

| Test | Expected result |
|---|---|
| Press Left in the left lane | Button is disabled |
| Press a driving button once | Road advances exactly one row |
| Drive into a coin | Coins +1, score rises |
| Drive into an obstacle without nitro | Track shakes and one life is lost |
| Answer correctly / wrongly | Green / red result card |
| Pause during a race or quiz, then Resume | Same state returns |
| Reach move 16 | "Level 1 complete" screen, then a quiz |
| Lose all lives, then Play again | Fresh race, best score kept |
| Open on a phone | Lanes and controls fit the screen width |

## Limitations

- The best score resets when the page is refreshed or the session ends.
- Speed is a level theme; there is no real-time timer.
- Some browsers, especially on phones, may block autoplaying sound.
- Controls are on-screen buttons; keyboard driving is not supported.

## Possible extensions

Persistent leaderboard, questions loaded from a JSON file, timed quiz bonus and
a selectable quiz language.

## Resume line

> Built a racing and coding-quiz web game in Python/Streamlit with a
> session-state state machine, procedural obstacle generation, custom SVG/CSS
> interface and protection against duplicate button actions.
