import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";

const USER = process.env.PROFILE_USER || "gouyu-hou";
const TOKEN = process.env.GITHUB_TOKEN || process.env.GH_TOKEN || "";
const ROOT = process.cwd();

function escapeXml(value) {
  return String(value).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

async function api(target) {
  const response = await fetch("https://api.github.com" + target, {
    headers: {
      Accept: "application/vnd.github+json",
      ...(TOKEN ? { Authorization: "Bearer " + TOKEN } : {}),
      "User-Agent": "gouyu-hou-profile-hero"
    }
  });
  if (!response.ok) {
    throw new Error(target + " -> HTTP " + response.status + " " + await response.text());
  }
  return response.json();
}

function shanghaiNow() {
  return new Date(Date.now() + 8 * 60 * 60 * 1000);
}

function stamp(date) {
  const pad = (value) => String(value).padStart(2, "0");
  return date.getUTCFullYear() + "-" + pad(date.getUTCMonth() + 1) + "-" + pad(date.getUTCDate());
}

async function main() {
  const profile = await api("/users/" + USER);
  const merged = await api("/search/issues?q=" + encodeURIComponent("type:pr author:" + USER + " is:merged"));
  const mergedCount = merged.total_count || 0;
  const repoCount = profile.public_repos || 0;
  const updated = stamp(shanghaiNow());
  const svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="168" viewBox="0 0 880 168" role="img" aria-label="' + escapeXml(USER) + ' dynamic profile banner">',
    '<title>' + escapeXml(USER) + ' · dynamic GitHub profile</title>',
    '<desc>动态更新的个人主页横幅，包含已合并 PR、公开仓库和更新时间。</desc>',
    '<defs><linearGradient id="wash" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f5f3ff"/><stop offset="0.55" stop-color="#eef2ff"/><stop offset="1" stop-color="#ecfeff"/></linearGradient><pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#c4b5fd" stroke-opacity="0.18"/></pattern></defs>',
    '<style>text{font-family:ui-sans-serif,-apple-system,Segoe UI,PingFang SC,Microsoft YaHei,Arial,sans-serif}.eyebrow{fill:#6d28d9;font-size:12px;font-weight:700;letter-spacing:.16em}.name{fill:#111827;font-size:42px;font-weight:750}.tagline{fill:#374151;font-size:15px;font-weight:600}.meta{fill:#6b7280;font-size:12px}.panel-title{fill:#4c1d95;font-size:12px;font-weight:700}.panel-text{fill:#4b5563;font-size:11px}@media(prefers-color-scheme:dark){.eyebrow{fill:#c4b5fd}.name{fill:#f9fafb}.tagline{fill:#d1d5db}.meta{fill:#9ca3af}.panel-title{fill:#ddd6fe}.panel-text{fill:#cbd5e1}}</style>',
    '<rect x="0.5" y="0.5" width="879" height="167" rx="18" fill="url(#wash)" stroke="#ddd6fe"/><rect x="0" y="0" width="880" height="168" rx="18" fill="url(#grid)"/>',
    '<circle cx="790" cy="36" r="120" fill="#a78bfa" fill-opacity=".20"/><circle cx="840" cy="142" r="88" fill="#67e8f9" fill-opacity=".18"/>',
    '<path d="M610 20C670 48 720 34 760 62C804 92 822 118 880 108" fill="none" stroke="#8b5cf6" stroke-opacity=".35" stroke-width="2"/><path d="M618 34C680 64 720 60 752 82C790 108 826 126 880 122" fill="none" stroke="#06b6d4" stroke-opacity=".30" stroke-width="2"/>',
    '<rect x="40" y="28" width="10" height="10" rx="3" fill="#7c3aed"/><text class="eyebrow" x="64" y="37">AI AGENT · BACKEND · FULL STACK</text>',
    '<text class="name" x="40" y="82">XIAO HOU</text><text class="tagline" x="40" y="112">Building reliable agents from memory to runtime.</text>',
    '<text class="meta" x="40" y="140">' + escapeXml(USER) + " · updated " + updated + " · data from GitHub API</text>",
    '<rect x="660" y="44" width="166" height="84" rx="14" fill="#ffffff" fill-opacity=".72" stroke="#c4b5fd" stroke-opacity=".65"/>',
    '<text class="panel-title" x="678" y="65">LIVE PROFILE DATA</text>',
    '<circle cx="680" cy="84" r="4" fill="#8b5cf6"/><text class="panel-text" x="692" y="88">merged PRs · ' + mergedCount + '</text>',
    '<circle cx="680" cy="103" r="4" fill="#06b6d4"/><text class="panel-text" x="692" y="107">public repos · ' + repoCount + '</text>',
    '<text class="panel-text" x="678" y="120">refreshes twice daily</text>',
    '</svg>'
  ].join("\n");
  await mkdir(path.join(ROOT, "assets"), { recursive: true });
  await writeFile(path.join(ROOT, "assets", "hero.svg"), svg, "utf8");
  console.log("dynamic hero updated", { mergedCount, repoCount, updated });
}

await main();
