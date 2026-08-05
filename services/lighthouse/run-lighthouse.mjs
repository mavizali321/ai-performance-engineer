#!/usr/bin/env node
/**
 * Runs a Lighthouse audit against a single URL and prints the category
 * scores as JSON on stdout. Invoked as a subprocess by
 * services/lighthouse_runner.py — kept as a standalone Node script since
 * lighthouse + chrome-launcher have no Python equivalent.
 *
 * Usage: node run-lighthouse.mjs <url>
 *
 * On success: writes `{ url, fetchTime, scores }` to stdout, exit code 0.
 * On failure: writes `{ error }` to stderr, exit code 1.
 */

import * as chromeLauncher from "chrome-launcher";
import lighthouse from "lighthouse";

const CATEGORIES = ["performance", "accessibility", "seo", "best-practices"];

async function main() {
  const url = process.argv[2];
  if (!url) {
    throw new Error("Usage: node run-lighthouse.mjs <url>");
  }

  const chrome = await chromeLauncher.launch({
    chromeFlags: ["--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
  });

  try {
    const result = await lighthouse(url, {
      port: chrome.port,
      output: "json",
      onlyCategories: CATEGORIES,
      logLevel: "error",
    });

    if (!result || !result.lhr) {
      throw new Error("Lighthouse did not return a report");
    }

    const { categories, finalUrl, fetchTime } = result.lhr;
    const scores = {};
    for (const key of CATEGORIES) {
      scores[toCamelCase(key)] = categories[key] ? categories[key].score : null;
    }

    process.stdout.write(JSON.stringify({ url: finalUrl, fetchTime, scores }));
  } finally {
    await killChromeSafely(chrome);
  }
}

/**
 * chrome-launcher's cleanup can fail with EPERM on Windows when the OS still
 * holds a lock on the temp Chrome profile directory. That's a best-effort
 * cleanup failure, not an audit failure — the JSON has already been written
 * to stdout by the time this runs, so we log a warning to stderr instead of
 * letting it reject main() and flip the exit code.
 */
async function killChromeSafely(chrome) {
  try {
    await chrome.kill();
  } catch (error) {
    process.stderr.write(
      `warning: failed to clean up Chrome temp profile: ${error?.message ?? String(error)}\n`
    );
  }
}

function toCamelCase(key) {
  return key.replace(/-([a-z])/g, (_match, letter) => letter.toUpperCase());
}

main().catch((error) => {
  process.stderr.write(JSON.stringify({ error: error?.message ?? String(error) }));
  process.exitCode = 1;
});
