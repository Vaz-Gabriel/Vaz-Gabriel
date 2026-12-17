#!/usr/bin/env python3
"""Gera cards de estatísticas do GitHub sem dependências externas.

Variáveis:
  GH_USER  usuário do GitHub (obrigatória)
  GH_TOKEN Personal Access Token opcional; com repo + read:user pode incluir
           repositórios privados e consultar o calendário de contribuições.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
USER = os.getenv("GH_USER", "Vaz-Gabriel").strip()
TOKEN = os.getenv("GH_TOKEN", "").strip()
BG = "#0b1020"
PANEL = "#111827"
BORDER = "#263247"
TEXT = "#f3f4f6"
MUTED = "#aab6c8"
PURPLE = "#a78bfa"
CYAN = "#22d3ee"
LEVELS = ["#202a3b", "#3b3260", "#6548a3", "#8b5cf6", "#22d3ee"]


def api_request(url: str, method: str = "GET", payload: dict | None = None) -> dict | list:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "gabriel-vaz-github-profile-stats")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    if payload is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def safe_api(url: str, default):
    try:
        return api_request(url)
    except Exception as exc:  # GitHub API limits or optional permissions
        print(f"Aviso: não foi possível consultar {url}: {exc}", file=sys.stderr)
        return default


def safe_text(value: str) -> str:
    return escape(str(value))


def svg_doc(width: int, height: int, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<defs>
  <linearGradient id="surface" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#151d31"/><stop offset="100%" stop-color="{BG}"/></linearGradient>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{PURPLE}"/><stop offset="100%" stop-color="{CYAN}"/></linearGradient>
</defs>
{body}
</svg>'''


def card_frame(width: int, height: int) -> str:
    return f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="15" fill="url(#surface)" stroke="{BORDER}"/>'


def get_profile_and_repos() -> tuple[dict, list[dict]]:
    profile = safe_api(f"https://api.github.com/users/{USER}", {})
    repos: list[dict] = []

    # A personal access token owned by this same account can see private repos.
    if TOKEN:
        authenticated = safe_api("https://api.github.com/user", {})
        if authenticated.get("login", "").lower() == USER.lower():
            repos = safe_api(
                "https://api.github.com/user/repos?visibility=all&affiliation=owner&per_page=100&sort=updated",
                [],
            )
    if not repos:
        repos = safe_api(
            f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=updated",
            [],
        )
    if not isinstance(repos, list):
        repos = []
    return profile, repos


def get_contribution_days() -> tuple[dict[str, int], int]:
    if not TOKEN:
        return {}, 0
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=364)
    query = '''query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }'''
    payload = {
        "query": query,
        "variables": {
            "login": USER,
            "from": f"{start.isoformat()}T00:00:00Z",
            "to": f"{today.isoformat()}T23:59:59Z",
        },
    }
    try:
        result = api_request("https://api.github.com/graphql", "POST", payload)
        calendar = result.get("data", {}).get("user", {}).get("contributionsCollection", {}).get("contributionCalendar", {})
        days: dict[str, int] = {}
        for week in calendar.get("weeks", []):
            for item in week.get("contributionDays", []):
                days[item["date"]] = int(item.get("contributionCount", 0))
        return days, int(calendar.get("totalContributions", 0))
    except Exception as exc:
        print(f"Aviso: calendário de contribuições indisponível: {exc}", file=sys.stderr)
        return {}, 0


def get_language_bytes(repos: list[dict]) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)
    for repo in repos:
        # Somente repositórios que informam URL de linguagens.
        url = repo.get("languages_url")
        if not url:
            continue
        languages = safe_api(url, {})
        if isinstance(languages, dict):
            for language, amount in languages.items():
                totals[language] += int(amount or 0)
    return dict(totals)


def intensity(count: int, max_count: int) -> int:
    if count <= 0:
        return 0
    if max_count <= 1:
        return 2
    ratio = count / max_count
    if ratio < 0.25:
        return 1
    if ratio < 0.50:
        return 2
    if ratio < 0.75:
        return 3
    return 4


def write_stats(profile: dict, repos: list[dict], contribution_total: int) -> None:
    stars = sum(int(repo.get("stargazers_count", 0) or 0) for repo in repos)
    forks = sum(int(repo.get("forks_count", 0) or 0) for repo in repos)
    followers = int(profile.get("followers", 0) or 0)
    visibility_note = "incluindo privados" if any(repo.get("private") for repo in repos) else "repositórios públicos"
    values = [
        ("REPOSITÓRIOS", str(len(repos))),
        ("ESTRELAS", str(stars)),
        ("FORKS", str(forks)),
        ("SEGUIDORES", str(followers)),
    ]
    cells = []
    for i, (label, value) in enumerate(values):
        x = 22 + i * 244
        cells.append(f'''<rect x="{x}" y="58" width="226" height="76" rx="11" fill="{BG}" stroke="{BORDER}"/>
<text x="{x+17}" y="84" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10" font-weight="700" letter-spacing="1">{label}</text>
<text x="{x+17}" y="119" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="27" font-weight="800">{value}</text>''')
    body = card_frame(1000, 158) + f'''
<text x="24" y="34" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="17" font-weight="700">Visão geral</text>
<text x="974" y="33" text-anchor="end" fill="{CYAN}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10">{safe_text(visibility_note.upper())}</text>
{''.join(cells)}
<text x="24" y="150" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="9">Contribuições no último ano: {contribution_total:,}</text>'''
    (OUT / "stats.svg").write_text(svg_doc(1000, 160, body), encoding="utf-8")


def write_languages(language_bytes: dict[str, int]) -> None:
    total = sum(language_bytes.values())
    top = sorted(language_bytes.items(), key=lambda item: item[1], reverse=True)[:7]
    if not top or total == 0:
        body = card_frame(1000, 162) + f'''
<text x="24" y="36" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="17" font-weight="700">Linguagens mais utilizadas</text>
<text x="24" y="76" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="13">Não foi possível obter os dados de linguagens nesta execução.</text>'''
        (OUT / "langs.svg").write_text(svg_doc(1000, 164, body), encoding="utf-8")
        return
    palette = [PURPLE, CYAN, "#60a5fa", "#f59e0b", "#34d399", "#f472b6", "#cbd5e1"]
    x0, y0, bar_w, bar_h, gap = 24, 67, 950, 14, 11
    bars = []
    legend = []
    x = x0
    for i, (name, amount) in enumerate(top):
        width = max(4, bar_w * amount / total)
        color = palette[i % len(palette)]
        bars.append(f'<rect x="{x:.1f}" y="{y0}" width="{width:.1f}" height="{bar_h}" fill="{color}"/>')
        x += width
    for i, (name, amount) in enumerate(top):
        col = i % 4
        row = i // 4
        x = 26 + col * 240
        y = 112 + row * 22
        pct = amount / total * 100
        color = palette[i % len(palette)]
        legend.append(f'<circle cx="{x}" cy="{y-4}" r="4" fill="{color}"/><text x="{x+12}" y="{y}" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11">{safe_text(name)}</text><text x="{x+205}" y="{y}" text-anchor="end" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10">{pct:.1f}%</text>')
    body = card_frame(1000, 162) + f'''
<text x="24" y="34" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="17" font-weight="700">Linguagens mais utilizadas</text>
<clipPath id="barclip"><rect x="{x0}" y="{y0}" width="{bar_w}" height="{bar_h}" rx="7"/></clipPath>
<g clip-path="url(#barclip)">{''.join(bars)}</g>
{''.join(legend)}'''
    (OUT / "langs.svg").write_text(svg_doc(1000, 164, body), encoding="utf-8")


def prepare_weeks(days: dict[str, int]) -> tuple[list[list[int]], int]:
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=364)
    start -= timedelta(days=start.weekday())
    end = today
    weeks: list[list[int]] = []
    cursor = start
    max_count = max(days.values(), default=0)
    while cursor <= end:
        week = []
        for day_index in range(7):
            current = cursor + timedelta(days=day_index)
            week.append(int(days.get(current.isoformat(), 0)))
        weeks.append(week)
        cursor += timedelta(days=7)
    return weeks[-53:], max_count


def write_heatmap(days: dict[str, int]) -> None:
    weeks, max_count = prepare_weeks(days)
    cells = []
    x0, y0, cell, gap = 82, 57, 11, 5
    for col, week in enumerate(weeks):
        for row, count in enumerate(week):
            level = intensity(count, max_count)
            x = x0 + col * (cell + gap)
            y = y0 + row * (cell + gap)
            cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{LEVELS[level]}"/>')
    labels = []
    for row, label in enumerate(["Seg", "", "Qua", "", "Sex", "", ""]):
        if label:
            labels.append(f'<text x="24" y="{y0+row*(cell+gap)+9}" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="9">{label}</text>')
    body = card_frame(1000, 164) + f'''
<text x="24" y="31" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="16" font-weight="700">Contribuições — últimos 12 meses</text>
{''.join(labels)}{''.join(cells)}
<text x="790" y="148" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="9">MENOS</text>
{''.join(f'<rect x="{840+i*17}" y="139" width="11" height="11" rx="2" fill="{LEVELS[i]}"/>' for i in range(5))}
<text x="940" y="148" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="9">MAIS</text>'''
    (OUT / "heatmap.svg").write_text(svg_doc(1000, 166, body), encoding="utf-8")


def write_heatmap_3d(days: dict[str, int]) -> None:
    weeks, max_count = prepare_weeks(days)
    shapes = []
    x0, y0 = 73, 142
    bw, dx, dy = 10, 7, 11
    for col, week in enumerate(weeks):
        for row, count in enumerate(week):
            level = intensity(count, max_count)
            if level == 0:
                continue
            height = 3 + level * 3
            x = x0 + col * 17 + row * 1.7
            y = y0 - row * 13
            color = LEVELS[level]
            # Pequena extrusão lateral e face superior para efeito isométrico.
            shapes.append(f'<path d="M{x:.1f},{y-height} l{dx},-{dy} v{height} l-{dx}, {dy} z" fill="#293650" opacity="0.95"/>')
            shapes.append(f'<path d="M{x:.1f},{y-height} l{dx},-{dy} l{bw},0 l-{dx}, {dy} z" fill="{color}"/>')
            shapes.append(f'<rect x="{x:.1f}" y="{y-height}" width="{bw}" height="{height}" fill="{color}" opacity="0.9"/>')
    body = card_frame(1000, 178) + f'''
<text x="24" y="30" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="16" font-weight="700">Atividade em perspectiva</text>
<path d="M 68 150 H 962" stroke="{BORDER}" stroke-width="1"/>
{''.join(shapes)}
<text x="24" y="166" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="9">Altura e intensidade representam o volume diário de contribuições. Dias sem contribuições não exibem coluna.</text>'''
    (OUT / "heatmap-3d.svg").write_text(svg_doc(1000, 180, body), encoding="utf-8")


def main() -> None:
    if not USER:
        raise SystemExit("Defina GH_USER com o usuário GitHub.")
    print(f"Gerando estatísticas para @{USER}...")
    profile, repos = get_profile_and_repos()
    if not profile:
        print("Aviso: perfil não consultado; serão gerados cards com valores zerados.", file=sys.stderr)
    contribution_days, contribution_total = get_contribution_days()
    language_bytes = get_language_bytes(repos)
    write_stats(profile, repos, contribution_total)
    write_languages(language_bytes)
    write_heatmap(contribution_days)
    write_heatmap_3d(contribution_days)
    print(f"Concluído. {len(repos)} repositórios processados.")


if __name__ == "__main__":
    main()
