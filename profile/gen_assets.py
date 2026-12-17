#!/usr/bin/env python3
"""Gera os SVGs estáticos do README do perfil de Gabriel Franco Vaz."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
BG = "#0b1020"
PANEL = "#111827"
BORDER = "#263247"
TEXT = "#f3f4f6"
MUTED = "#aab6c8"
PURPLE = "#a78bfa"
CYAN = "#22d3ee"


def save(name: str, svg: str) -> None:
    (OUT / name).write_text(svg, encoding="utf-8")


def base(width: int, height: int, body: str, defs: str = "") -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
  <defs>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{PURPLE}"/><stop offset="100%" stop-color="{CYAN}"/></linearGradient>
    <linearGradient id="surface" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#151d31"/><stop offset="100%" stop-color="{BG}"/></linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>
    {defs}
  </defs>
  {body}
</svg>'''


def title(index: str, label: str) -> str:
    body = f'''
    <rect x="0" y="6" width="1000" height="42" rx="10" fill="{BG}"/>
    <rect x="0" y="6" width="5" height="42" rx="2.5" fill="url(#accent)"/>
    <text x="22" y="34" fill="{PURPLE}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="17" font-weight="700" letter-spacing="2">{escape(index)}</text>
    <text x="94" y="34" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="19" font-weight="700" letter-spacing="1.1">{escape(label.upper())}</text>
    <path d="M 500 27 H 980" stroke="{BORDER}" stroke-width="1"/>
    '''
    return base(1000, 54, body)


def project_card(title_text: str, category: str, description: str, stack: str, accent: str = PURPLE) -> str:
    body = f'''
    <rect x="1" y="1" width="518" height="158" rx="15" fill="url(#surface)" stroke="{BORDER}"/>
    <rect x="1" y="1" width="5" height="158" rx="2.5" fill="{accent}"/>
    <text x="25" y="31" fill="{accent}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10" font-weight="700" letter-spacing="2">{escape(category.upper())}</text>
    <text x="25" y="64" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="20" font-weight="700">{escape(title_text)}</text>
    <text x="25" y="94" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="12">{escape(description)}</text>
    <text x="25" y="130" fill="#d1d5db" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11" letter-spacing="0.6">{escape(stack)}</text>
    <circle cx="488" cy="29" r="7" fill="{accent}" opacity="0.9"/>
    '''
    return base(520, 160, body)


def make_static_assets() -> None:
    header = f'''
    <rect width="1200" height="260" rx="22" fill="url(#surface)" stroke="{BORDER}"/>
    <circle cx="1020" cy="70" r="110" fill="{PURPLE}" opacity="0.12" filter="url(#glow)"/>
    <circle cx="1110" cy="200" r="105" fill="{CYAN}" opacity="0.10" filter="url(#glow)"/>
    <path d="M 0 208 C 240 170 410 260 650 205 S 990 145 1200 190" stroke="url(#accent)" stroke-width="2" fill="none" opacity="0.65"/>
    <text x="64" y="84" fill="{CYAN}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="13" font-weight="700" letter-spacing="4">PORTFÓLIO • GITHUB</text>
    <text x="60" y="145" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="43" font-weight="800">GABRIEL FRANCO VAZ</text>
    <text x="64" y="184" fill="{PURPLE}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="18" font-weight="700" letter-spacing="2">DESENVOLVEDOR QA</text>
    <text x="64" y="222" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="14">21 anos  ·  Bacharel em Sistemas de Informação</text>
    <rect x="1045" y="34" width="100" height="100" rx="24" fill="none" stroke="url(#accent)" stroke-width="2" transform="rotate(12 1095 84)"/>
    <path d="M 1071 84 L 1090 103 L 1124 63" fill="none" stroke="url(#accent)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
    '''
    save("header.svg", base(1200, 260, header))

    about = f'''
    <rect x="1" y="1" width="998" height="186" rx="16" fill="url(#surface)" stroke="{BORDER}"/>
    <rect x="1" y="1" width="5" height="186" rx="2.5" fill="url(#accent)"/>
    <text x="30" y="38" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="20" font-weight="700">Olá, eu sou o Gabriel! 👋</text>
    <text x="30" y="69" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="13">Bacharel em Sistemas de Informação, 21 anos, com foco em desenvolvimento</text>
    <text x="30" y="91" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="13">e qualidade de software. Gosto de entender regras de negócio, investigar falhas</text>
    <text x="30" y="113" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="13">e validar soluções para contribuir com entregas mais confiáveis.</text>
    <path d="M 30 137 H 970" stroke="{BORDER}"/>
    <text x="30" y="163" fill="{PURPLE}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11" font-weight="700" letter-spacing="1.2">DESENVOLVIMENTO</text>
    <text x="330" y="163" fill="{CYAN}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11" font-weight="700" letter-spacing="1.2">QUALIDADE DE SOFTWARE</text>
    <text x="690" y="163" fill="{PURPLE}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11" font-weight="700" letter-spacing="1.2">MELHORIA CONTÍNUA</text>
    '''
    save("about-card.svg", base(1000, 190, about))

    focus = f'''
    <rect x="1" y="1" width="998" height="188" rx="16" fill="url(#surface)" stroke="{BORDER}"/>
    <text x="28" y="37" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="17" font-weight="700">Qualidade pensada durante todo o desenvolvimento</text>
    <text x="28" y="61" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="12">Meu foco profissional está em construir, validar e evoluir software com consistência.</text>
    <g font-family="Inter,Segoe UI,Arial,sans-serif">
      <rect x="26" y="84" width="222" height="76" rx="11" fill="{BG}" stroke="{BORDER}"/>
      <text x="44" y="111" fill="{PURPLE}" font-size="11" font-weight="700">01 / PLANEJAMENTO</text>
      <text x="44" y="136" fill="{TEXT}" font-size="13">Cenários e casos de teste</text>
      <rect x="265" y="84" width="222" height="76" rx="11" fill="{BG}" stroke="{BORDER}"/>
      <text x="283" y="111" fill="{CYAN}" font-size="11" font-weight="700">02 / VALIDAÇÃO</text>
      <text x="283" y="136" fill="{TEXT}" font-size="13">Funcional e regressiva</text>
      <rect x="504" y="84" width="222" height="76" rx="11" fill="{BG}" stroke="{BORDER}"/>
      <text x="522" y="111" fill="{PURPLE}" font-size="11" font-weight="700">03 / AUTOMAÇÃO</text>
      <text x="522" y="136" fill="{TEXT}" font-size="13">Testes e integração contínua</text>
      <rect x="743" y="84" width="230" height="76" rx="11" fill="{BG}" stroke="{BORDER}"/>
      <text x="761" y="111" fill="{CYAN}" font-size="11" font-weight="700">04 / CONFIABILIDADE</text>
      <text x="761" y="136" fill="{TEXT}" font-size="13">Evidências e análise de falhas</text>
    </g>
    '''
    save("focus-card.svg", base(1000, 190, focus))

    titles = {
        "title-about.svg": ("01", "Sobre mim"),
        "title-focus.svg": ("02", "Qualidade de software"),
        "title-projects.svg": ("03", "Projetos em destaque"),
        "title-stack.svg": ("04", "Tecnologias e ferramentas"),
        "title-stats.svg": ("05", "Atividade no GitHub"),
        "title-contact.svg": ("06", "Contato"),
    }
    for filename, (number, label) in titles.items():
        save(filename, title(number, label))

    projects = {
        "project-etiquetas.svg": ("Modelos_Etiquetas", "WEB • UTILITÁRIO", "Modelos de impressoras e etiquetas para consultar", "JavaScript  /  HTML  /  CSS", PURPLE),
        "project-chat-furia.svg": ("Chat-Furia", "WEB • COMUNIDADE", "Chat criado para fãs do time de CS da FURIA", "JavaScript", CYAN),
        "project-webvenda.svg": ("WebVenda_Espetos_Simples", "WEB • COMERCIAL", "Projeto web para fluxo simples de vendas", "HTML  /  CSS", PURPLE),
        "project-crypto.svg": ("CRYPTO-FARM-SIMULATOR", "SIMULADOR", "Projeto de simulação desenvolvido em JavaScript", "JavaScript", CYAN),
        "project-motosvz.svg": ("MotosVZ", "WEB • PROJETO PESSOAL", "Projeto web desenvolvido com HTML", "HTML", PURPLE),
        "project-03devs.svg": ("03devs_site", "WEB • INTERFACE", "Projeto de interface desenvolvido em CSS", "CSS", CYAN),
    }
    for filename, values in projects.items():
        save(filename, project_card(*values))

    footer = f'''
    <rect x="1" y="1" width="998" height="92" rx="14" fill="url(#surface)" stroke="{BORDER}"/>
    <path d="M 24 25 H 976" stroke="url(#accent)" stroke-width="2" opacity="0.8"/>
    <text x="500" y="58" text-anchor="middle" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="14" font-weight="700" letter-spacing="2">BUILD WITH CARE  ·  TEST WITH PURPOSE</text>
    <text x="500" y="79" text-anchor="middle" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10">Obrigado pela visita ao meu perfil.</text>
    '''
    save("footer.svg", base(1000, 95, footer))

    placeholder = f'''
    <rect x="1" y="1" width="998" height="144" rx="15" fill="url(#surface)" stroke="{BORDER}"/>
    <text x="28" y="42" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="18" font-weight="700">Estatísticas do GitHub</text>
    <text x="28" y="75" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="13">Os dados serão atualizados automaticamente após executar o workflow.</text>
    <text x="28" y="108" fill="{PURPLE}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11" font-weight="700">GITHUB ACTIONS  /  PROFILE METRICS</text>
    '''
    save("stats.svg", base(1000, 146, placeholder))
    save("langs.svg", base(1000, 146, placeholder.replace("Estatísticas do GitHub", "Linguagens mais utilizadas")))

    heatmap = f'''
    <rect x="1" y="1" width="998" height="170" rx="15" fill="url(#surface)" stroke="{BORDER}"/>
    <text x="24" y="32" fill="{TEXT}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="15" font-weight="700">Contribuições — últimos 12 meses</text>
    <text x="24" y="66" fill="{MUTED}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="12">O calendário será preenchido na primeira execução do workflow.</text>
    '''
    save("heatmap.svg", base(1000, 172, heatmap))
    save("heatmap-3d.svg", base(1000, 172, heatmap.replace("Contribuições — últimos 12 meses", "Contribuições em perspectiva")))


if __name__ == "__main__":
    make_static_assets()
    print(f"SVGs gerados em: {OUT}")
