import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const frontendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const backendDir = path.resolve(frontendDir, "..", "backend");
const backendHost = process.env.BACKEND_HOST || "0.0.0.0";
const backendPort = process.env.BACKEND_PORT || "8000";
const frontendPort = process.env.PORT || "3000";
const uvicorn = path.join(backendDir, ".venv", "bin", "uvicorn");
const npm = process.platform === "win32" ? "npm.cmd" : "npm";

if (!existsSync(uvicorn)) {
  console.error("Backend venv not found. Run: cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt");
  process.exit(1);
}

const children = [];
let stopping = false;
let exitCode = 0;

function signal(child, name) {
  if (child.exitCode !== null || child.signalCode !== null) return;
  if (process.platform === "win32") {
    child.kill(name);
  } else {
    try {
      process.kill(-child.pid, name);
    } catch {
      child.kill(name);
    }
  }
}

function maybeExit() {
  if (stopping && children.every((child) => child.exitCode !== null || child.signalCode !== null)) {
    process.exit(exitCode);
  }
}

function stop(code = 0) {
  if (stopping) return;
  stopping = true;
  exitCode = code;
  for (const child of children) signal(child, "SIGTERM");
  setTimeout(() => {
    for (const child of children) signal(child, "SIGKILL");
    maybeExit();
  }, 3000).unref();
  maybeExit();
}

function start(name, command, args, cwd, env = {}) {
  const child = spawn(command, args, {
    cwd,
    env: { ...process.env, ...env },
    stdio: "inherit",
    detached: process.platform !== "win32",
  });
  children.push(child);
  child.on("error", (error) => {
    console.error(`[${name}] failed to start: ${error.message}`);
    stop(1);
  });
  child.on("exit", (code) => {
    if (stopping) {
      maybeExit();
    } else {
      console.error(`[${name}] exited with code ${code}; stopping the other process`);
      stop(code ?? 1);
    }
  });
}

start("backend", uvicorn, ["app.main:app", "--host", backendHost, "--port", backendPort], backendDir);
start("frontend", npm, ["run", "dev"], frontendDir, {
  PORT: frontendPort,
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || `http://localhost:${backendPort}`,
});

for (const name of ["SIGINT", "SIGTERM"]) {
  process.on(name, () => stop(0));
}
