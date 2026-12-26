// The same question from JavaScript. It works in Node, and in a web server.
const server = "http://127.0.0.1:8000";
const send = (path, body) =>
  fetch(server + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((answer) => answer.json());

const session = await send("/apps/parcel_agent/users/ben/sessions", {});
const events = await send("/run", {
  appName: "parcel_agent",
  userId: "ben",
  sessionId: session.id,
  newMessage: { role: "user", parts: [{ text: "What about parcel A103?" }] },
});
console.log(events.length, "events");
console.log(events.at(-1).content.parts[0].text);
