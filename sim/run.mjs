// node run.mjs            tests projects/electric_revamp/jail_electric.js
// node run.mjs OTHER.js   tests another copy of that script (for example the installed one)
import { copyFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
const here = dirname(fileURLToPath(import.meta.url));
copyFileSync(process.argv[2] ? resolve(process.argv[2]) : join(here, "../projects/electric_revamp/jail_electric.js"), join(here, "_script_under_test.js"));
await import("./electric_revamp.test.mjs");
