// Plays a server on the laptop. No browser and no model.
import { readFileSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";
import vm from "node:vm";

const patience = vm.runInThisContext(
  readFileSync("waiting.js", "utf8") + "; patience");

async function guest(name, word) {
  console.log(name);
  const start = performance.now();
  const show = (text) => {
    const s = (performance.now() - start) / 1000;
    console.log(s.toFixed(1).padStart(6) + "  " + text);
  };
  const wait = patience(show);
  show("StayDesk is reading ...");
  wait.news();
  await sleep(1500);
  show("Reading our hotel documents ...");
  wait.news();
  await sleep(word * 1000 - 1500);
  wait.stop();
  show("the first word");
}

await guest("a normal answer", 2.7);
await guest("the service is very slow today", 13);
