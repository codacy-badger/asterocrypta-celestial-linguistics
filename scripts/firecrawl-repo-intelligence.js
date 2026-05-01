#!/usr/bin/env node
/**
 * firecrawl-repo-intelligence.js
 *
 * Crawls the Asterocrypta Celestial Linguistics repository documentation,
 * analyzes repository health, and writes structured reports:
 *   - reports/repo-intelligence-report.md   (markdown health report)
 *   - reports/repo-intelligence-report.json (machine-readable data)
 *   - reports/repo-intelligence-checklist.md (actionable checklist)
 *
 * Usage:
 *   node scripts/firecrawl-repo-intelligence.js
 *
 * Environment variables:
 *   FIRECRAWL_API_KEY  – required; Firecrawl API key
 *   REPO_OWNER         – optional; GitHub owner (default: GoodshytGroup)
 *   REPO_NAME          – optional; GitHub repo name (default: asterocrypta-celestial-linguistics)
 */

"use strict";

const fs = require("fs");
const path = require("path");
const https = require("https");

// ---------------------------------------------------------------------------
// Configuration
// ---------------------------------------------------------------------------

const FIRECRAWL_API_KEY = process.env.FIRECRAWL_API_KEY;
if (!FIRECRAWL_API_KEY) {
  console.error(
    "Error: FIRECRAWL_API_KEY environment variable is not set.\n" +
      "Copy .env.example to .env and fill in your key, or export it in your shell:\n" +
      "  export FIRECRAWL_API_KEY=fc-...",
  );
  process.exit(1);
}

const REPO_OWNER = process.env.REPO_OWNER || "GoodshytGroup";
const REPO_NAME =
  process.env.REPO_NAME || "asterocrypta-celestial-linguistics";
const REPO_BASE_URL = `https://github.com/${REPO_OWNER}/${REPO_NAME}`;
const FIRECRAWL_BASE_URL = "https://api.firecrawl.dev/v2";
const REPORTS_DIR = path.join(process.cwd(), "reports");

// URLs to crawl for documentation intelligence
const DOC_URLS = [
  `${REPO_BASE_URL}#readme`,
  `${REPO_BASE_URL}/blob/main/README.md`,
  `${REPO_BASE_URL}/blob/main/SKILL.md`,
  `${REPO_BASE_URL}/blob/main/CODE_OF_CONDUCT.md`,
];

// Known repo health indicators
const EXPECTED_FILES = [
  "README.md",
  "SKILL.md",
  "CODE_OF_CONDUCT.md",
  "SECURITY.md",
  "CONTRIBUTING.md",
  "CHANGELOG.md",
  "CODEOWNERS",
  ".github/ISSUE_TEMPLATE",
  ".github/PULL_REQUEST_TEMPLATE.md",
  "LICENSE",
];

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

/**
 * Perform a simple HTTPS POST and return parsed JSON.
 */
function httpsPost(url, headers, body) {
  return new Promise((resolve, reject) => {
    const bodyStr = JSON.stringify(body);
    const urlObj = new URL(url);
    const options = {
      hostname: urlObj.hostname,
      path: urlObj.pathname + urlObj.search,
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Content-Length": Buffer.byteLength(bodyStr),
        ...headers,
      },
    };

    const req = https.request(options, (res) => {
      let data = "";
      res.on("data", (chunk) => (data += chunk));
      res.on("end", () => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          try {
            resolve(JSON.parse(data));
          } catch {
            resolve({ raw: data });
          }
        } else {
          reject(
            new Error(`HTTP ${res.statusCode}: ${data.slice(0, 200)}`),
          );
        }
      });
    });

    req.on("error", reject);
    req.write(bodyStr);
    req.end();
  });
}

/**
 * Scrape a single URL via Firecrawl /scrape and return markdown content.
 */
async function scrapeUrl(url) {
  try {
    const result = await httpsPost(
      `${FIRECRAWL_BASE_URL}/scrape`,
      { Authorization: `Bearer ${FIRECRAWL_API_KEY}` },
      { url, formats: ["markdown"], onlyMainContent: true },
    );
    return result?.data?.markdown || result?.markdown || "";
  } catch (err) {
    console.warn(`  Warning: could not scrape ${url}: ${err.message}`);
    return "";
  }
}

/** Ensure the reports directory exists. */
function ensureReportsDir() {
  if (!fs.existsSync(REPORTS_DIR)) {
    fs.mkdirSync(REPORTS_DIR, { recursive: true });
  }
}

/** Write a file, logging the path. */
function writeReport(filename, content) {
  const filePath = path.join(REPORTS_DIR, filename);
  fs.writeFileSync(filePath, content, "utf-8");
  console.log(`  Written: ${path.relative(process.cwd(), filePath)}`);
}

// ---------------------------------------------------------------------------
// Analysis
// ---------------------------------------------------------------------------

/**
 * Analyze scraped markdown content and return structured intelligence.
 */
function analyzeContent(scrapedPages) {
  const combined = scrapedPages.join("\n\n---\n\n").toLowerCase();

  // Build a purpose-detection pattern from the repository name so the script
  // remains reusable across different repositories.
  const repoTerms = REPO_NAME.replace(/-/g, "|");
  const purposePattern = new RegExp(`${repoTerms}|purpose`, "i");

  const checks = {
    hasPurposeDescription: purposePattern.test(combined),
    hasSetupInstructions:
      /install|setup|getting started|quick start/i.test(combined),
    hasArchitectureNotes: /architecture|component|diagram|flow/i.test(combined),
    hasContributingGuide: /contributing|contribution/i.test(combined),
    hasSecurityPolicy: /security|vulnerability|cve/i.test(combined),
    hasChangelog: /changelog|release notes|version history/i.test(combined),
    hasLicense: /license|mit|apache|gpl/i.test(combined),
    hasCodeOfConduct: /code of conduct|behavior|harassment/i.test(combined),
    hasCIWorkflows: /github actions|workflow|ci\/cd|continuous/i.test(combined),
    hasExamples: /example|demo|sample|tutorial/i.test(combined),
    hasApiDocs: /api|endpoint|reference|schema/i.test(combined),
    hasTestingInfo: /test|pytest|jest|coverage/i.test(combined),
  };

  return checks;
}

/**
 * Compute a health score (0–100) from analysis checks.
 */
function computeScore(checks) {
  const weights = {
    hasPurposeDescription: 15,
    hasSetupInstructions: 12,
    hasArchitectureNotes: 10,
    hasContributingGuide: 8,
    hasSecurityPolicy: 10,
    hasChangelog: 8,
    hasLicense: 8,
    hasCodeOfConduct: 7,
    hasCIWorkflows: 8,
    hasExamples: 6,
    hasApiDocs: 4,
    hasTestingInfo: 4,
  };

  let total = 0;
  let max = 0;
  for (const [key, weight] of Object.entries(weights)) {
    max += weight;
    if (checks[key]) total += weight;
  }
  return Math.round((total / max) * 100);
}

// ---------------------------------------------------------------------------
// Report generators
// ---------------------------------------------------------------------------

function buildMarkdownReport(score, checks, missingFiles, timestamp) {
  const lines = [
    "# Asterocrypta Celestial Linguistics — Repository Intelligence Report",
    "",
    `> Generated: ${timestamp}`,
    `> Repository: [${REPO_OWNER}/${REPO_NAME}](${REPO_BASE_URL})`,
    "",
    "## Overall Health Score",
    "",
    `**${score} / 100**`,
    "",
    score >= 80
      ? "🟢 Repository is in good health."
      : score >= 50
        ? "🟡 Repository needs some attention."
        : "🔴 Repository needs significant improvement.",
    "",
    "## Documentation Checks",
    "",
    "| Check | Status |",
    "|---|---|",
  ];

  const labels = {
    hasPurposeDescription: "Purpose / description present",
    hasSetupInstructions: "Setup instructions present",
    hasArchitectureNotes: "Architecture notes present",
    hasContributingGuide: "Contributing guide present",
    hasSecurityPolicy: "Security policy present",
    hasChangelog: "Changelog present",
    hasLicense: "License present",
    hasCodeOfConduct: "Code of Conduct present",
    hasCIWorkflows: "CI/CD workflows present",
    hasExamples: "Examples / demos present",
    hasApiDocs: "API documentation present",
    hasTestingInfo: "Testing information present",
  };

  for (const [key, label] of Object.entries(labels)) {
    lines.push(`| ${label} | ${checks[key] ? "✅" : "❌"} |`);
  }

  lines.push(
    "",
    "## Missing Key Files",
    "",
  );

  if (missingFiles.length === 0) {
    lines.push("All expected files are present. ✅");
  } else {
    for (const f of missingFiles) {
      lines.push(`- \`${f}\``);
    }
  }

  lines.push(
    "",
    "## Recommendations",
    "",
  );

  if (!checks.hasSecurityPolicy)
    lines.push(
      "- Add a `SECURITY.md` file describing how to report vulnerabilities.",
    );
  if (!checks.hasContributingGuide)
    lines.push(
      "- Add a `CONTRIBUTING.md` file with contribution guidelines.",
    );
  if (!checks.hasChangelog)
    lines.push(
      "- Add a `CHANGELOG.md` to track notable changes between releases.",
    );
  if (!checks.hasLicense)
    lines.push(
      "- Add a `LICENSE` file to clarify the terms under which this project is shared.",
    );
  if (!checks.hasTestingInfo)
    lines.push("- Document how to run tests in `README.md`.");

  if (missingFiles.includes("CODEOWNERS"))
    lines.push(
      "- Add a `CODEOWNERS` file to designate reviewers for pull requests.",
    );
  if (missingFiles.includes(".github/PULL_REQUEST_TEMPLATE.md"))
    lines.push("- Add a pull request template to guide contributors.");
  if (missingFiles.includes(".github/ISSUE_TEMPLATE"))
    lines.push("- Add issue templates to standardise bug reports and feature requests.");

  lines.push(
    "",
    "---",
    "",
    "_This report was generated automatically by the Firecrawl Repo Intelligence workflow._",
  );

  return lines.join("\n") + "\n";
}

function buildJsonReport(score, checks, missingFiles, scrapedUrls, timestamp) {
  return JSON.stringify(
    {
      generated: timestamp,
      repository: { owner: REPO_OWNER, name: REPO_NAME, url: REPO_BASE_URL },
      score,
      checks,
      missingFiles,
      crawledUrls: scrapedUrls,
    },
    null,
    2,
  ) + "\n";
}

function buildChecklist(checks, missingFiles, timestamp) {
  const lines = [
    "# Asterocrypta Repo Intelligence — Actionable Checklist",
    "",
    `> Generated: ${timestamp}`,
    "",
    "## Documentation",
    "",
    `- [${checks.hasPurposeDescription ? "x" : " "}] Project purpose is clearly described`,
    `- [${checks.hasSetupInstructions ? "x" : " "}] Setup / installation instructions exist`,
    `- [${checks.hasArchitectureNotes ? "x" : " "}] Architecture overview is documented`,
    `- [${checks.hasExamples ? "x" : " "}] Examples or demos are provided`,
    `- [${checks.hasApiDocs ? "x" : " "}] API documentation is available`,
    `- [${checks.hasTestingInfo ? "x" : " "}] Testing instructions are documented`,
    "",
    "## Community & Governance",
    "",
    `- [${checks.hasContributingGuide ? "x" : " "}] \`CONTRIBUTING.md\` exists`,
    `- [${checks.hasCodeOfConduct ? "x" : " "}] \`CODE_OF_CONDUCT.md\` exists`,
    `- [${checks.hasLicense ? "x" : " "}] \`LICENSE\` file exists`,
    `- [${!missingFiles.includes("CODEOWNERS") ? "x" : " "}] \`CODEOWNERS\` file exists`,
    `- [${!missingFiles.includes(".github/PULL_REQUEST_TEMPLATE.md") ? "x" : " "}] Pull request template exists`,
    `- [${!missingFiles.includes(".github/ISSUE_TEMPLATE") ? "x" : " "}] Issue templates exist`,
    "",
    "## Security",
    "",
    `- [${checks.hasSecurityPolicy ? "x" : " "}] \`SECURITY.md\` / security policy exists`,
    `- [${checks.hasChangelog ? "x" : " "}] \`CHANGELOG.md\` tracks notable changes`,
    "",
    "## Automation & CI",
    "",
    `- [${checks.hasCIWorkflows ? "x" : " "}] CI/CD workflows are configured`,
    "- [ ] Review GitHub Actions permissions follow least-privilege",
    "- [ ] Dependabot or Renovate is configured for dependency updates",
    "",
    "## AI Readiness",
    "",
    "- [ ] Prompt files are validated in CI",
    "- [ ] Firecrawl integration is documented",
    "- [ ] GitHub Models assistant is configured",
    "",
    "---",
    "",
    "_Generated by the Firecrawl Repo Intelligence workflow._",
  ];

  return lines.join("\n") + "\n";
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------

async function main() {
  console.log("🔍 Firecrawl Repository Intelligence");
  console.log(`   Repository: ${REPO_BASE_URL}`);
  console.log(`   Reports dir: ${REPORTS_DIR}`);
  console.log("");

  ensureReportsDir();

  const timestamp = new Date().toISOString();

  // 1. Crawl documentation pages
  console.log("📡 Crawling documentation pages via Firecrawl...");
  const scrapedPages = [];
  const crawledUrls = [];

  for (const url of DOC_URLS) {
    console.log(`  Scraping: ${url}`);
    const content = await scrapeUrl(url);
    if (content) {
      scrapedPages.push(content);
      crawledUrls.push(url);
    }
  }

  console.log(`  Crawled ${crawledUrls.length} / ${DOC_URLS.length} pages.`);
  console.log("");

  // 2. Detect missing files (best-effort local check)
  console.log("📂 Checking for key repository files...");
  const repoRoot = process.cwd();
  const missingFiles = EXPECTED_FILES.filter(
    (f) => !fs.existsSync(path.join(repoRoot, f)),
  );
  if (missingFiles.length > 0) {
    console.log(`  Missing files: ${missingFiles.join(", ")}`);
  } else {
    console.log("  All expected files present.");
  }
  console.log("");

  // 3. Analyse content
  console.log("🧠 Analyzing scraped content...");
  const checks = analyzeContent(scrapedPages);
  const score = computeScore(checks);
  console.log(`  Health score: ${score} / 100`);
  console.log("");

  // 4. Write reports
  console.log("📝 Writing reports...");
  writeReport(
    "repo-intelligence-report.md",
    buildMarkdownReport(score, checks, missingFiles, timestamp),
  );
  writeReport(
    "repo-intelligence-report.json",
    buildJsonReport(score, checks, missingFiles, crawledUrls, timestamp),
  );
  writeReport(
    "repo-intelligence-checklist.md",
    buildChecklist(checks, missingFiles, timestamp),
  );

  console.log("");
  console.log(`✅ Done. Repository health score: ${score} / 100`);
}

main().catch((err) => {
  console.error("Fatal error:", err.message);
  process.exit(1);
});
