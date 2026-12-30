// The customs office. Another language, no ADK, and no model. Start: node server.mjs
import { createServer } from "node:http";
import { randomUUID } from "node:crypto";

const CARD = {
  name: "customs_office",
  description: "Knows how much customs you pay for a thing from another country. Needs the thing, its price in euros, and the country.",
  version: "1.0.0",
  supportedInterfaces: [{ url: "http://localhost:8002", protocolBinding: "JSONRPC", protocolVersion: "1.0" }],
  capabilities: { streaming: false },
  defaultInputModes: ["text/plain"],
  defaultOutputModes: ["text/plain"],
  skills: [{ id: "customs", name: "customs", description: "Says how much customs you pay.", tags: ["customs"],
             examples: ["lamp, 48 euros, from Japan"] }],
};

// Invented numbers, only for this lesson
function answer(text) {
  const price = Number((text.match(/(\d+([.,]\d+)?) ?(€|euros?)/i) ?? [])[1]?.replace(",", "."));
  if (!price) return "Please tell me the price in euros, for example: lamp, 48 euros, from Japan.";
  if (price <= 150) return `Nothing to pay. Up to 150 euros, there are no customs. Your price: ${price} euros.`;
  return `Customs: ${(price * 0.04).toFixed(2)} euros. That is 4 percent of ${price} euros.`;
}

createServer(async (request, response) => {
  const json = (data) => response.writeHead(200, { "Content-Type": "application/json" }).end(JSON.stringify(data));
  if (request.url === "/.well-known/agent-card.json") return json(CARD);

  let body = "";
  for await (const piece of request) body += piece;
  const { id, params } = JSON.parse(body);
  const text = params.message.parts.map((part) => part.text ?? "").join(" ");
  console.log("question:", text);
  json({ jsonrpc: "2.0", id, result: { message: {
    messageId: randomUUID(), role: "ROLE_AGENT", contextId: params.message.contextId ?? randomUUID(), parts: [{ text: answer(text) }] } } });
}).listen(8002, () => console.log("The customs office is open: http://localhost:8002"));
