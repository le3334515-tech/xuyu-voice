import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";

const root = process.argv[2];
const require = createRequire(join(root, "package.json"));
const compiler = require("typescript");

function load(relativePath) {
  const module = { exports: {} };
  const { outputText } = compiler.transpileModule(readFileSync(join(root, relativePath), "utf8"), {
    compilerOptions: { target: compiler.ScriptTarget.ES2022, module: compiler.ModuleKind.CommonJS },
  });
  const resolve = (specifier) =>
    specifier.startsWith("@/") ? load(specifier.slice(2) + ".ts") : require(specifier);
  new Function("require", "module", "exports", outputText)(resolve, module, module.exports);
  return module.exports;
}

const { generateReplies, clarifySpeech } = load("lib/speech/llm.ts");
const network = globalThis.fetch;

const cases = [
  {
    id: "en-intent",
    ask: () => generateReplies("What would you like for lunch today?", "two servings of tomato pasta, no mushrooms", "en"),
    item: /tomato.*(?:pasta|spaghetti)|(?:pasta|spaghetti).*tomato/i,
    exclude: /without (?:any )?mushrooms|no mushrooms|(?:skip|omit|hold|leave out) (?:the )?mushrooms|(?:free of|without adding) mushrooms|mushroom-free/i,
    quantity: /(?:two|2)\b/i,
  },
  {
    id: "zh-intent",
    ask: () => generateReplies("今天午餐你想吃什么？", "两份番茄意面，不要蘑菇", "zh"),
    item: /番茄.{0,10}(?:意面|意大利面)|(?:意面|意大利面).{0,10}番茄/,
    exclude: /不(?:要|放|加|含|带)[^，。]{0,6}蘑菇|没有蘑菇|去掉蘑菇|无蘑菇/,
    quantity: /(?:两|二|2)\s*(?:份|盘)/,
  },
  {
    id: "en-self",
    ask: () => clarifySpeech("I I want no mushrooms, tomato pasta.", "", "", "en"),
    item: /tomato.*(?:pasta|spaghetti)|(?:pasta|spaghetti).*tomato/i,
    exclude: /without (?:any )?mushrooms|no mushrooms|(?:skip|omit|hold|leave out) (?:the )?mushrooms|(?:free of|without adding) mushrooms|mushroom-free/i,
  },
  {
    id: "zh-self",
    ask: () => clarifySpeech("我我想要番茄意面，不要蘑菇。", "", "", "zh"),
    item: /番茄.{0,10}(?:意面|意大利面)|(?:意面|意大利面).{0,10}番茄/,
    exclude: /不(?:要|放|加|含|带)[^，。]{0,6}蘑菇|没有蘑菇|去掉蘑菇|无蘑菇/,
  },
];

const failures = [];
const requests = [];
globalThis.fetch = async (url, options) => {
  try {
    const response = await network(url, options);
    requests.push(response.status);
    return response;
  } catch (error) {
    requests.push(error.cause?.code || error.name);
    throw error;
  }
};

const selected = process.argv.slice(3);
for (const entry of cases.filter(({ id }) => !selected.length || selected.includes(id))) {
  requests.length = 0;
  const { candidates, ms } = await entry.ask();
  const bad = candidates.filter((candidate) =>
    !entry.item.test(candidate) || !entry.exclude.test(candidate) ||
    (entry.quantity && !entry.quantity.test(candidate)));
  console.log(JSON.stringify({ case: entry.id, requests: [...requests], count: candidates.length, ms, example: candidates[0], bad }));
  if (requests[0] !== 200 || !candidates.length || bad.length) failures.push(entry.id);
}

// Numeric and long candidates shouldn't be corrupted by list-prefix cleanup.
const expected = [
  "-3 degrees is too cold for me.",
  "5.5 centimeters would work as long as you include both extra spacers and keep the original protective cover.",
];
globalThis.fetch = async () => new Response(JSON.stringify({
  choices: [{ message: { content: JSON.stringify(expected) } }],
}));
assert.deepEqual((await generateReplies("What dimensions will work?", "Keep each number as given.", "en")).candidates, expected);
console.log("PASS leading negative, decimal and longer answer remain unchanged");
process.exitCode = failures.length ? 1 : 0;
