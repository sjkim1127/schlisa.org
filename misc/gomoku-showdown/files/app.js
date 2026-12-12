"use strict";

const $ = (id) => document.getElementById(id);
const board = $("board");
const size = 15;
const files = "ABCDEFGHIJKLMNO";
const points = [];
const labels = {
  ready: "Ready to play",
  loading: "Setting up the board",
  player_turn: "Your move",
  thinking: "Opponent is thinking",
  won: "You won",
  lost: "Black won",
  draw: "Draw",
  unavailable: "Game unavailable",
  disconnected: "Connection interrupted",
};
const errors = {
  engine_unavailable: "The opponent could not move. Try the move again or start a new game.",
  busy: "All engines are busy. Try again shortly.",
  stale_board: "The board has changed. Choose your next move.",
  occupied: "That intersection is occupied.",
  thinking: "Wait for the opponent to finish its move.",
  finished: "This game is over. Start the next game.",
  game_missing: "This game has expired. Start a new game.",
};
const sessionKey = "gomoku-game";
let sessionId;
let state = null;
let working = false;
let disconnected = false;
let notice = "";
let timer;
let selected = 7 * size + 7;

function coordinate(x, y) {
  return files[x] + (y + 1);
}

for (let i = 0; i < size; i++) {
  const column = document.createElement("span");
  column.textContent = files[i];
  $("columns").append(column);
  const row = document.createElement("span");
  row.textContent = i + 1;
  $("rows").append(row);
}

for (let y = 0; y < size; y++) {
  for (let x = 0; x < size; x++) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "point";
    button.tabIndex = -1;
    button.dataset.x = x;
    button.dataset.y = y;
    if ((x === 7 && y === 7) || ([3, 11].includes(x) && [3, 11].includes(y))) {
      button.classList.add("star");
    }
    button.addEventListener("focus", () => select(y * size + x));
    button.addEventListener("click", () => play(x, y));
    points.push(button);
  }
}
board.append(...points);

function select(index, focus = false) {
  points[selected].tabIndex = -1;
  selected = index;
  points[selected].tabIndex = 0;
  if (focus) points[selected].focus({ preventScroll: true });
}

board.addEventListener("keydown", (event) => {
  const step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key];
  if (!step || !event.target.matches(".point")) return;
  event.preventDefault();
  const clamp = (value) => Math.max(0, Math.min(size - 1, value));
  const x = clamp(selected % size + step[0]);
  const y = clamp(Math.floor(selected / size) + step[1]);
  select(y * size + x, true);
});
select(selected);

function ready() {
  return state?.status === "player_turn" && !working && !disconnected;
}

function paintBoard() {
  const moves = state?.moves ?? [];
  const cells = new Map(moves.map((move) => [move.y * size + move.x, move.color]));
  const wins = new Set((state?.winning_line ?? []).map(([x, y]) => y * size + x));
  const last = moves.at(-1);
  points.forEach((point, index) => {
    const color = cells.get(index);
    if (color) point.dataset.color = color;
    else delete point.dataset.color;
    point.dataset.last = Boolean(last && last.y * size + last.x === index);
    point.dataset.win = wins.has(index);
    point.setAttribute("aria-disabled", String(!ready() || Boolean(color)));
    const mark = color === 1 ? "black" : color === 2 ? "white" : "empty";
    point.setAttribute("aria-label", coordinate(index % size, Math.floor(index / size)) + " " + mark);
  });
}

function paintHistory() {
  const moves = state?.moves ?? [];
  $("empty-history").hidden = moves.length > 0;
  $("moves").hidden = moves.length === 0;
  const start = Math.max(0, moves.length - 6);
  $("moves").replaceChildren(...moves.slice(start).map(({ x, y, color }, index) => {
    const item = document.createElement("li");
    const number = document.createElement("span");
    number.textContent = String(start + index + 1).padStart(2, "0");
    const stone = document.createElement("span");
    stone.className = "piece " + (color === 1 ? "black" : "white");
    stone.setAttribute("role", "img");
    stone.setAttribute("aria-label", color === 1 ? "Black" : "White");
    const place = document.createElement("span");
    place.className = "coord";
    place.textContent = coordinate(x, y);
    item.append(number, stone, place);
    return item;
  }));
}

function paint() {
  const status = disconnected ? "disconnected" : state?.status ?? (working ? "loading" : "ready");
  $("turn").dataset.state = status;
  const label = labels[status];
  if ($("turn-label").textContent !== label) $("turn-label").textContent = label;
  $("ply").textContent = "Move " + (state?.ply ?? 0);
  $("player-black").classList.toggle("is-active", status === "thinking");
  $("player-white").classList.toggle("is-active", status === "player_turn");
  const feedback = notice || errors[state?.error] || "";
  $("feedback").hidden = !feedback;
  $("feedback").textContent = feedback;
  const streak = state?.streak ?? 0;
  const count = `${streak} / ${state?.wins_required ?? 3}`;
  if ($("streak-count").textContent !== count) $("streak-count").textContent = count;
  [...$("streak-track").children].forEach((bar, index) => bar.classList.toggle("is-won", index < streak));
  $("new-game").disabled = working;
  $("new-game-label").textContent = ["won", "lost", "draw"].includes(state?.status)
    ? "Play next game" : state ? "Restart game" : "Start game";
  $("retry").hidden = !disconnected;
  $("retry").disabled = working;
  const flag = state?.flag ?? "";
  $("reward").hidden = !flag;
  if ($("flag").textContent !== flag) {
    $("flag").textContent = flag;
    $("copy-status").textContent = "";
  }
  paintBoard();
  paintHistory();
}

async function api(path, body) {
  const options = { cache: "no-store" };
  if (typeof AbortSignal.timeout === "function") options.signal = AbortSignal.timeout(8000);
  if (body !== undefined) {
    options.method = "POST";
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  const value = await response.json();
  if (!response.ok) throw new Error(value.error);
  return value;
}

function apply(next) {
  state = next;
  sessionId = next.id;
  notice = "";
  disconnected = false;
  try { sessionStorage.setItem(sessionKey, sessionId); } catch { /* Optional session recovery. */ }
}

function schedulePoll() {
  clearTimeout(timer);
  if (!working && !disconnected && state?.status === "thinking") {
    const pending = state;
    timer = setTimeout(() => synchronize(pending), 250);
  }
}

async function synchronize(pending) {
  if (working || state !== pending) return;
  try {
    const next = await api("/api/games/" + pending.id);
    if (working || state !== pending) return;
    apply(next);
  } catch (error) {
    if (working || state !== pending) return;
    disconnected = true;
    notice = errors[error.message] || "Could not read the board. Reconnect to resume.";
  }
  paint();
  schedulePoll();
}

async function openGame({ resume, previous } = {}) {
  if (working) return;
  working = true;
  notice = "";
  clearTimeout(timer);
  paint();
  try {
    let next;
    if (resume) {
      try { next = await api("/api/games/" + resume); }
      catch (error) { if (error.message !== "game_missing") throw error; }
    }
    const request = previous ? { previous: previous.id, round: previous.round } : {};
    apply(next ?? await api("/api/games", request));
  } catch (error) {
    if (error.message === "game_missing") {
      state = null;
      sessionId = undefined;
    }
    notice = errors[error.message] || "Could not reach the game service. Try again.";
    disconnected = true;
  } finally {
    working = false;
    paint();
    schedulePoll();
  }
}

async function play(x, y) {
  if (!ready() || points[y * size + x].dataset.color) return;
  const path = "/api/games/" + state.id;
  const { ply, round } = state;
  working = true;
  notice = "";
  paint();
  try {
    apply(await api(path + "/moves", { x, y, ply, round }));
  } catch (error) {
    const message = errors[error.message] || "Could not play that move.";
    try {
      apply(await api(path));
      if (state.ply === ply) notice = message;
    } catch {
      disconnected = true;
      notice = "Could not confirm your move. Reconnect to resume.";
    }
  } finally {
    working = false;
    paint();
    schedulePoll();
  }
}

$("new-game").addEventListener("click", () => {
  if (state && (state.ply > 1 || state.streak > 0) && ["player_turn", "thinking"].includes(state.status)) {
    $("restart-dialog").showModal();
  } else {
    openGame({ previous: state });
  }
});
$("keep-game").addEventListener("click", () => $("restart-dialog").close());
$("confirm-new").addEventListener("click", () => {
  $("restart-dialog").close();
  openGame({ previous: state });
});
$("retry").addEventListener("click", () => openGame({ resume: sessionId }));
$("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("flag").textContent);
    $("copy-status").textContent = "Copied";
  } catch {
    const range = document.createRange();
    range.selectNodeContents($("flag"));
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
    $("copy-status").textContent = "Selected";
  }
});

try {
  const saved = sessionStorage.getItem(sessionKey);
  if (/^[A-Za-z0-9_-]{43}$/.test(saved ?? "")) sessionId = saved;
} catch { /* Optional session recovery. */ }
if (sessionId) openGame({ resume: sessionId });
else paint();
