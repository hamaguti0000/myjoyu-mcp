#!/usr/bin/env node
// Launcher for the myjoyu MCP server.
//
// The server itself is server.py (Python standard library only, stdio
// transport). This wrapper only starts it with the Python 3 interpreter
// found on PATH and forwards stdin/stdout/stderr unchanged, so MCP
// clients can run it via npx. Python 3 must be installed.
"use strict";

const { spawn } = require("node:child_process");
const path = require("node:path");

const serverPy = path.join(__dirname, "..", "server.py");
const candidates = process.platform === "win32" ? ["python", "py"] : ["python3", "python"];

function run(index) {
  const cmd = candidates[index];
  const args = cmd === "py" ? ["-3", serverPy] : [serverPy];
  const child = spawn(cmd, args, { stdio: "inherit" });

  child.on("error", (err) => {
    if (err.code === "ENOENT" && index + 1 < candidates.length) {
      run(index + 1);
      return;
    }
    process.stderr.write(
      "myjoyu-mcp: could not start Python 3 (" + cmd + "): " + err.message + "\n" +
        "Install Python 3 and make sure it is on PATH, or use the Docker image / hosted endpoint instead.\n"
    );
    process.exit(1);
  });

  child.on("exit", (code, signal) => {
    if (signal) {
      process.kill(process.pid, signal);
    } else {
      process.exit(code === null ? 1 : code);
    }
  });
}

run(0);
