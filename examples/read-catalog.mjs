// Offline example. Run from any directory with Node.js 18 or newer.
import { readFile } from "node:fs/promises"

const file = new URL("../dist/catalog.json", import.meta.url)
const data = JSON.parse(await readFile(file, "utf8"))
if (data.schema_version !== "1.0.0") {
  throw new Error("Check the catalog schema before importing this version")
}

const bpm = Number(process.argv[2] ?? 84)
if (!Number.isSafeInteger(bpm) || bpm < 1) {
  console.error("Pass one positive integer, such as 84.")
  process.exitCode = 2
} else {
  const matches = data.templates.filter(({ bpm_range, editor }) => {
    const [low, high] = bpm_range.split("-").map(Number)
    return editor.instrumental && low <= bpm && bpm <= high
  })
  console.log(JSON.stringify(matches.map(({ id, use, editor }) => ({ id, use, editor })), null, 2))
}
