// The guest's page: sends one message, shows the answer live.
const chat = document.getElementById("chat");
const form = document.getElementById("form");
const box = document.getElementById("box");
let working = false, count = 0;
const LOST = "The connection was lost. Please send it again.";

function bubble(who, text) {
  const div = document.createElement("div");
  div.className = "bubble " + who;
  div.textContent = text;            // text, never HTML
  chat.append(div);
  div.scrollIntoView({ behavior: "smooth", block: "end" });
  return div;
}

function buttons(id) {
  const row = bubble("choice", "");
  for (const word of ["Yes", "No"]) {
    const button = document.createElement("button");
    button.textContent = word;
    button.onclick = () => { row.remove(); send(word, id); };
    row.append(button);
  }
}

function goOn() {                    // the server was interrupted
  const row = bubble("choice", "");
  const button = document.createElement("button");
  button.textContent = "Go on";
  button.onclick = () => {
    row.remove();
    send("Please answer my last message.");
  };
  row.append(button);
}

async function send(text, answer_to = null) {
  if (working) return;
  working = true;
  bubble("you", text);
  const status = bubble("busy", "StayDesk is reading ...");
  let live = null;
  await stream("/say", { text, answer_to }, (m) => {
    if (m.busy) status.textContent = m.busy;
    if (m.add) {
      live ??= bubble("staydesk", "");
      live.textContent += m.add;
    }
    if (m.text) {                    // the full text, once more
      (live ?? bubble("staydesk", "")).textContent = m.text;
      live = null;
    }
    if (m.ask) { bubble("staydesk", m.ask); buttons(m.id); }
    chat.append(status);             // keep it at the bottom
  }).catch(() => bubble("staydesk", LOST));
  status.remove();
  working = false;
  count = (await load()).length;
}

async function stream(url, body, use) {
  const answer = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!answer.ok) throw new Error(answer.status);
  const reader = answer.body
    .pipeThrough(new TextDecoderStream()).getReader();
  let rest = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) return;
    const lines = (rest + value).split("\n\n");
    rest = lines.pop();              // maybe only half a message
    for (const line of lines) use(JSON.parse(line.slice(6)));
  }
}

const load = async () => (await fetch("/history")).json();

async function redraw() {            // reload, or news from Meera
  if (working) return;
  const all = await load();
  if (all.length === count || working) return;
  chat.replaceChildren();
  for (const m of all)
    bubble(m.who ?? "staydesk", m.text ?? m.ask ?? m.lost);
  if (all.at(-1)?.ask) buttons(all.at(-1).id);
  if (all.at(-1)?.lost) goOn();
  count = all.length;
}

form.onsubmit = (event) => {
  event.preventDefault();
  const text = box.value.trim();
  if (text) { box.value = ""; send(text); }
};
redraw();
setInterval(redraw, 3000);
