import { spawn, spawnSync } from "node:child_process";
import { existsSync, readFileSync, unlinkSync, writeFileSync } from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const frontendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const backendDir = path.resolve(frontendDir, "..", "backend");
const backendHost = process.env.BACKEND_HOST || "0.0.0.0";
const backendPort = process.env.BACKEND_PORT || "8000";
const frontendPort = process.env.PORT || "3000";
const apiUrl = process.env.NEXT_PUBLIC_API_URL || `http://localhost:${backendPort}`;
const healthUrl = `http://127.0.0.1:${backendPort}/health`;
const uvicorn = path.join(backendDir, ".venv", "bin", "uvicorn");
const electron = path.join(frontendDir, "node_modules", "electron", "dist", "electron");
const npm = process.platform === "win32" ? "npm.cmd" : "npm";
const webOnly = process.env.BOOTH_WEB === "1";
const skipBuild = process.env.BOOTH_SKIP_BUILD === "1";
const pidFile = process.env.BOOTH_PID_FILE || path.join(os.tmpdir(), "tsa-budka.pid");

function fail(message) {
  console.error(`[booth] ${message}`);
  process.exit(1);
}

function alreadyRunning() {
  try {
    const pid = Number(readFileSync(pidFile, "utf8").trim());
    if (!pid || pid === process.pid) return false;
    process.kill(pid, 0);
    return existsSync(`/proc/${pid}`) && readFileSync(`/proc/${pid}/cmdline`, "utf8").includes("start-booth.mjs");
  } catch {
    return false;
  }
}

if (alreadyRunning()) {
  console.log("[booth] production booth is already running");
  process.exit(0);
}

if (!existsSync(uvicorn)) {
  fail("backend venv not found. Run: cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt");
}

if (!webOnly && !existsSync(electron)) {
  fail("Electron binary not found. Run: cd frontend && npm install (or node node_modules/electron/install.js)");
}

if (skipBuild && !existsSync(path.join(frontendDir, ".next", "BUILD_ID"))) {
  fail(".next build not found. Unset BOOTH_SKIP_BUILD or run: cd frontend && npm run build");
}

if (!skipBuild) {
  console.log("[booth] building production frontend");
  const build = spawnSync(npm, ["run", "build"], {
    cwd: frontendDir,
    stdio: "inherit",
    env: { ...process.env, NODE_ENV: "production", NEXT_PUBLIC_API_URL: apiUrl },
  });
  if (build.status !== 0) fail(`frontend build failed with code ${build.status ?? 1}`);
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

function cleanupPidFile() {
  try {
    if (readFileSync(pidFile, "utf8").trim() === String(process.pid)) unlinkSync(pidFile);
  } catch {}
}

function maybeExit() {
  if (stopping && children.every((child) => child.exitCode !== null || child.signalCode !== null)) {
    cleanupPidFile();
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
  }, 5000).unref();
  maybeExit();
}

function start(name, command, args, cwd, env = {}) {
  console.log(`[booth] starting ${name}`);
  const child = spawn(command, args, {
    cwd,
    env: { ...process.env, ...env },
    stdio: "inherit",
    detached: process.platform !== "win32",
  });
  children.push(child);
  child.on("error", (error) => {
    console.error(`[booth] ${name} failed to start: ${error.message}`);
    stop(1);
  });
  child.on("exit", (code) => {
    if (stopping) {
      maybeExit();
    } else {
      console.error(`[booth] ${name} exited with code ${code}; stopping the booth`);
      stop(code ?? 1);
    }
  });
  return child;
}

function waitForBackend(timeoutMs = 90000) {
  const startedAt = Date.now();
  return new Promise((resolve, reject) => {
    const probe = () => {
      const request = http.get(healthUrl, (response) => {
        response.resume();
        resolve();
      });
      request.on("error", () => {
        if (Date.now() - startedAt > timeoutMs) {
          reject(new Error(`backend did not become healthy at ${healthUrl}`));
        } else {
          setTimeout(probe, 500);
        }
      });
    };
    probe();
  });
}

writeFileSync(pidFile, String(process.pid));

start("backend", uvicorn, ["app.main:app", "--host", backendHost, "--port", backendPort], backendDir);

try {
  await waitForBackend();
} catch (error) {
  console.error(`[booth] ${error.message}`);
  stop(1);
}

if (!stopping) {
  console.log("[booth] backend is healthy");
  if (webOnly) {
    start("frontend", npm, ["run", "start", "--", "-p", String(frontendPort)], frontendDir, {
      PORT: String(frontendPort),
      NODE_ENV: "production",
      NEXT_PUBLIC_API_URL: apiUrl,
    });
  } else {
    start("kiosk", electron, [".", "--no-sandbox"], frontendDir, {
      BOOTH_DEV: "0",
      PORT: String(frontendPort),
      NEXT_PUBLIC_API_URL: apiUrl,
    });
  }
  console.log(`[booth] ready at http://localhost:${frontendPort}`);
}

for (const name of ["SIGINT", "SIGTERM"]) {
  process.on(name, () => stop(0));
}

process.on("exit", cleanupPidFile);
