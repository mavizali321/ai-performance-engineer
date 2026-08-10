#!/usr/bin/env node
/**
 * Runs a Lighthouse audit against a single URL and prints the category
 * scores plus failing audit detail as JSON on stdout. Invoked as a
 * subprocess by services/lighthouse_runner.py — kept as a standalone Node
 * script since lighthouse + chrome-launcher have no Python equivalent.
 *
 * Usage: node run-lighthouse.mjs <url>
 *
 * On success: writes `{ url, fetchTime, scores, audits }` to stdout, exit
 * code 0. `audits` is the worst-scoring failing audits across all four
 * categories (title, description, score, human-readable savings), capped at
 * MAX_AUDITS, so downstream consumers (e.g. the AI analysis agent) have
 * concrete findings to reason about instead of just the four category
 * scores.
 * On failure: writes `{ error }` to stderr, exit code 1.
 */

import * as chromeLauncher from "chrome-launcher";
import lighthouse from "lighthouse";

const CATEGORIES = ["performance", "accessibility", "seo", "best-practices"];
const AUDIT_SCORE_THRESHOLD = 0.9;
const MAX_AUDITS = 15;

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
    const audits = extractFailingAudits(result.lhr);

    process.stdout.write(JSON.stringify({ url: finalUrl, fetchTime, scores, audits }));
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

/**
 * Collects the worst-scoring failing audits across all audited categories,
 * deduped (an audit can be referenced by only one category in practice, but
 * dedupe defensively), sorted worst-first, capped at MAX_AUDITS. Includes
 * "opportunity" audits (e.g. render-blocking resources) even though they
 * carry zero category weight, since their displayValue (e.g. "Potential
 * savings of 340 ms") is exactly the concrete detail a downstream analysis
 * step needs.
 */
function extractFailingAudits(lhr) {
  const seen = new Set();
  const audits = [];

  for (const category of Object.values(lhr.categories)) {
    for (const ref of category.auditRefs) {
      if (seen.has(ref.id)) continue;
      const audit = lhr.audits[ref.id];
      if (!audit || typeof audit.score !== "number" || audit.score >= AUDIT_SCORE_THRESHOLD) {
        continue;
      }
      seen.add(ref.id);
      audits.push({
        id: audit.id,
        category: category.title,
        title: audit.title,
        description: audit.description,
        score: audit.score,
        displayValue: audit.displayValue ?? null,
      });
    }
  }

  audits.sort((a, b) => a.score - b.score);
  return audits.slice(0, MAX_AUDITS);
}

function toCamelCase(key) {
  return key.replace(/-([a-z])/g, (_match, letter) => letter.toUpperCase());
}

main().catch((error) => {
  process.stderr.write(JSON.stringify({ error: error?.message ?? String(error) }));
  process.exitCode = 1;
});
