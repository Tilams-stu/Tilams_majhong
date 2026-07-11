#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");
const Client = require("./tensoul/client.js");
const MJSoul = require("mjsoul");

const ROOT = path.resolve(__dirname, "..", "..");
const DEFAULT_BASE = "https://game.maj-soul.com/1";
const DEFAULT_UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 " +
  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36";

function loadDotEnv(filePath) {
  if (!fs.existsSync(filePath)) {
    return;
  }
  const lines = fs.readFileSync(filePath, "utf8").split(/\r?\n/);
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) {
      continue;
    }
    const index = trimmed.indexOf("=");
    if (index < 0) {
      continue;
    }
    const key = trimmed.slice(0, index).trim();
    let value = trimmed.slice(index + 1).trim();
    if (
      (value.startsWith('"') && value.endsWith('"')) ||
      (value.startsWith("'") && value.endsWith("'"))
    ) {
      value = value.slice(1, -1);
    }
    if (!process.env[key]) {
      process.env[key] = value;
    }
  }
}

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--id") {
      args.id = argv[++i];
    } else if (arg === "--out") {
      args.out = argv[++i];
    } else if (arg === "--help" || arg === "-h") {
      args.help = true;
    } else if (!args.id) {
      args.id = arg;
    } else {
      throw new Error(`unexpected argument: ${arg}`);
    }
  }
  return args;
}

function extractPaipuId(value) {
  const text = String(value || "").trim();
  const queryMatch = text.match(/[?&]paipu=([^&#]+)/);
  if (queryMatch) {
    return decodeURIComponent(queryMatch[1]);
  }
  const idMatch = text.match(/\b\d{6}-[0-9a-fA-F-]{36}_a\d+\b/);
  if (idMatch) {
    return idMatch[0];
  }
  const rawMatch = text.match(/\b\d{6}-[0-9a-fA-F-]{36}\b/);
  if (rawMatch) {
    return rawMatch[0];
  }
  throw new Error(`cannot parse Mahjong Soul paipu id from: ${text}`);
}

function buildConfig() {
  const accessToken = process.env.MJSOUL_ACCESS_TOKEN || process.env.ACCESS_TOKEN;
  const account = process.env.MJSOUL_ACCOUNT;
  const password = process.env.MJSOUL_PASSWORD;
  if (!accessToken && (!account || !password)) {
    throw new Error(
      "missing Mahjong Soul login. Fill MJSOUL_ACCOUNT/MJSOUL_PASSWORD or MJSOUL_ACCESS_TOKEN in .env.",
    );
  }

  const proxy = process.env.MJSOUL_HTTPS_PROXY;
  if (proxy) {
    process.env.https_proxy = proxy;
  } else if (process.env.MJSOUL_IGNORE_SYSTEM_PROXY !== "0") {
    delete process.env.HTTPS_PROXY;
    delete process.env.https_proxy;
    delete process.env.HTTP_PROXY;
    delete process.env.http_proxy;
  }

  const baseConfig = {
    userAgent: process.env.MJSOUL_USER_AGENT || DEFAULT_UA,
    mjsoul: {
      base: process.env.MJSOUL_BASE || process.env.MJS_BASE || DEFAULT_BASE,
      gateway: process.env.MJSOUL_GATEWAY || process.env.MJS_GATEWAY || null,
      timeout: Number(process.env.MJSOUL_TIMEOUT_MS || 15000),
    },
    forceReLoginIntervalMs: 0,
  };

  const device = {
    hardware: "pc",
    is_browser: true,
    os: "windows",
    os_version: "win10",
    platform: "pc",
    sale_platform: "web",
    software: "Chrome",
  };

  if (accessToken) {
    return {
      ...baseConfig,
      loginMethod: "oauth2Login",
      login: {
        type: 10,
        access_token: accessToken,
        device,
        random_key: "1a5675c3-fcaf-495e-a147-320050388cd0",
        reconnect: false,
      },
    };
  }

  return {
    ...baseConfig,
    loginMethod: "login",
    login: {
      account,
      password: MJSoul.prototype.hash(password),
      device,
      random_key: "1a5675c3-fcaf-495e-a147-320050388cd0",
      reconnect: false,
      gen_access_token: false,
    },
  };
}

async function main() {
  loadDotEnv(path.join(ROOT, ".env"));
  loadDotEnv(path.join(ROOT, ".env.local"));

  const args = parseArgs(process.argv);
  if (args.help || !args.id || !args.out) {
    console.error("Usage: node tools/majsoul/fetch_tenhou_log.js --id PAIPU_ID --out FILE");
    return args.help ? 0 : 2;
  }

  const paipuId = extractPaipuId(args.id);
  const outputPath = path.resolve(process.cwd(), args.out);
  fs.mkdirSync(path.dirname(outputPath), { recursive: true });

  const client = new Client(buildConfig());
  await client.init();
  const tenhouLog = await client.tenhouLogFromMjsoulID(paipuId);
  fs.writeFileSync(outputPath, `${JSON.stringify(tenhouLog)}\n`, "utf8");
  console.error(`saved ${outputPath}`);
  return 0;
}

main()
  .then((code) => process.exit(code))
  .catch((err) => {
    console.error(err.stack || err.message || err);
    process.exit(1);
  });
