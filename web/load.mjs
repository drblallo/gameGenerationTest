// Starts the compiled game. It can print and nothing else, as on the website.
import * as rl from "./game.mjs";

export default async function load() {
  let exports;
  const memory = () => new DataView(exports.memory.buffer);
  const calls = {
    fd_write(file, parts, count, written) {
      let size = 0;
      for (let i = 0; i < count; i++) {
        const [at, length] = [0, 4].map((offset) => memory().getUint32(parts + i * 8 + offset, true));
        const text = new TextDecoder().decode(new Uint8Array(exports.memory.buffer, at, length));
        // Rulebook prints the line of the game before it stops at a bug.
        if (text.trim()) console.info(text.trimEnd());
        size += length;
      }
      memory().setUint32(written, size, true);
      return 0;
    },
    proc_exit(code) {
      throw new Error(`The game stopped with code ${code}. The console says where.`);
    },
  };
  // 8 is "bad file descriptor", so files can't be opened
  const system = new Proxy({}, { get: (_, name) => calls[name] ?? (() => 8) });
  const { instance } = await WebAssembly.instantiateStreaming(fetch("game.wasm"), { wasi_snapshot_preview1: system });
  exports = instance.exports;
  // fills the constant tables, and has to run once
  exports._initialize();
  const module = Object.fromEntries(Object.entries(exports).map(([name, value]) => [`_${name}`, value]));
  Object.defineProperty(module, "HEAPU8", { get: () => new Uint8Array(exports.memory.buffer) });
  await rl.load(module);
  return rl;
}
