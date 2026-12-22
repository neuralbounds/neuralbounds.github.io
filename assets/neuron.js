// A single leaky integrate-and-fire neuron with editable input spikes.
const INPUT = [
  "001100100000100000100010",
  "101111010011010000001000",
  "100000010001001001110100",
  "100000000100000001000001",
  "100000001010100000000100",
].map((row) => [...row].map(Number));
const WEIGHTS = [0.55, 0.4, 0.35, 0.25, -0.45];
const LEAK = 0.8;
const THRESHOLD = 1;
const STEPS = 24;
// The input [channel, step] flips that bring the output down to 3 spikes.
const EXAMPLE = [[4, 1], [1, 4], [4, 7]];

export function simulate(input) {
  const potential = [], spikes = [];
  let v = 0;
  for (let t = 0; t < STEPS; t++) {
    v = LEAK * v + WEIGHTS.reduce((sum, weight, i) => sum + weight * input[i][t], 0);
    potential.push(v);
    // Potentials often land exactly on the threshold; the slack absorbs float rounding.
    const fires = v >= THRESHOLD - 1e-9;
    spikes.push(fires ? 1 : 0);
    if (fires) v = 0;
  }
  return { potential, spikes };
}

export { INPUT, STEPS };

function start(root) {
  const TOP = 2.2, BOTTOM = -0.9, HEIGHT = 160;
  const y = (v) => (HEIGHT * (TOP - Math.min(TOP, Math.max(BOTTOM, v)))) / (TOP - BOTTOM);
  const input = INPUT.map((row) => [...row]);
  const grid = root.querySelector(".cells");
  const trace = root.querySelector(".trace");
  const output = root.querySelector(".output");
  const status = root.querySelector(".status");
  const cells = [];

  input.forEach((row, i) => {
    const line = document.createElement("div");
    line.className = "row";
    const label = document.createElement("span");
    label.textContent = (WEIGHTS[i] < 0 ? "−" : "+") + Math.abs(WEIGHTS[i]).toFixed(2);
    line.append(label);
    cells.push(row.map((_, t) => {
      const cell = document.createElement("button");
      cell.type = "button";
      cell.tabIndex = i === 0 && t === 0 ? 0 : -1;
      cell.addEventListener("click", () => {
        input[i][t] ^= 1;
        focusCell(i, t);
        draw();
      });
      cell.addEventListener("keydown", (event) => {
        const move = { ArrowLeft: [0, -1], ArrowRight: [0, 1], ArrowUp: [-1, 0], ArrowDown: [1, 0] }[event.key];
        if (!move) return;
        event.preventDefault();
        focusCell(
          Math.min(input.length - 1, Math.max(0, i + move[0])),
          Math.min(STEPS - 1, Math.max(0, t + move[1])),
        );
      });
      line.append(cell);
      return cell;
    }));
    grid.append(line);
  });

  function focusCell(i, t) {
    cells.flat().forEach((cell) => { cell.tabIndex = -1; });
    cells[i][t].tabIndex = 0;
    cells[i][t].focus();
  }

  function draw() {
    let flips = 0;
    input.forEach((row, i) => row.forEach((bit, t) => {
      const was = INPUT[i][t];
      if (bit !== was) flips++;
      cells[i][t].className = bit === was ? (bit ? "on" : "") : bit ? "added" : "removed";
      cells[i][t].setAttribute("aria-pressed", String(bit === 1));
      cells[i][t].setAttribute("aria-label", `Input ${i + 1}, step ${t + 1}`);
    }));
    const { potential, spikes } = simulate(input);
    trace.innerHTML = potential.map((v, t) => {
      const top = y(Math.max(v, 0)), height = Math.max(1.5, y(Math.min(v, 0)) - top);
      return `<rect rx="2" class="${spikes[t] ? "fired" : "quiet"}" x="${t * 10 + 1.5}" y="${top.toFixed(1)}" width="7" height="${height.toFixed(1)}"/>`;
    }).join("") + `<line x1="0" x2="240" y1="${y(THRESHOLD)}" y2="${y(THRESHOLD)}"/>`;
    output.innerHTML = "<span>Out</span>" + spikes.map((s) => `<i class="${s ? "on" : ""}"></i>`).join("");
    const count = spikes.reduce((a, b) => a + b, 0);
    status.textContent = `${count} output ${count === 1 ? "spike" : "spikes"}, ${flips} ${flips === 1 ? "flip" : "flips"} from the original input`;
  }

  root.querySelector(".example").addEventListener("click", () => {
    INPUT.forEach((row, i) => { input[i] = [...row]; });
    EXAMPLE.forEach(([i, t]) => { input[i][t] ^= 1; });
    draw();
  });
  root.querySelector(".reset").addEventListener("click", () => {
    INPUT.forEach((row, i) => { input[i] = [...row]; });
    draw();
  });
  root.hidden = false;
  draw();
}

if (typeof document !== "undefined") start(document.querySelector(".neuron"));
