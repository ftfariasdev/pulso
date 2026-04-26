from typing import Literal

CIDADES_VIZINHAS: dict[str, set[str]] = {
    "Sao Paulo": {"Guarulhos", "Santo Andre", "Sao Caetano", "Osasco"},
    "Guarulhos": {"Sao Paulo", "Santo Andre"},
    "Santo Andre": {"Sao Paulo", "Sao Caetano", "Guarulhos"},
    "Sao Caetano": {"Sao Paulo", "Santo Andre", "Cubatao"},
    "Osasco": {"Sao Paulo"},
    "Cubatao": {"Santos", "Sao Vicente", "Sao Caetano"},
    "Santos": {"Sao Vicente", "Cubatao", "Guaruja"},
    "Sao Vicente": {"Santos", "Cubatao"},
    "Guaruja": {"Santos"},
    "Campinas": {"Valinhos", "Sumare", "Hortolandia"},
    "Valinhos": {"Campinas"},
    "Sumare": {"Campinas", "Hortolandia"},
    "Hortolandia": {"Campinas", "Sumare"},
}


def skills_to_set(s: str | list) -> set[str]:
    if isinstance(s, list):
        return set(s)
    return set(s.split(";")) if s else set()


def cidades_vizinhas(cidade: str) -> set[str]:
    return CIDADES_VIZINHAS.get(cidade, set())


def match_skill(skills_vol: set[str], skills_dem: set[str]) -> float:
    if not skills_dem:
        return 0.0
    return len(skills_vol & skills_dem) / len(skills_dem)


def score_prox(cidade_vol: str, cidade_dem: str) -> float:
    if cidade_vol == cidade_dem:
        return 1.0
    if cidade_vol in cidades_vizinhas(cidade_dem):
        return 0.7
    return 0.1


def match_disp(disponibilidade: str, urgencia: str) -> float:
    tabela = {
        ("imediata", "rotina"): 1.0,
        ("imediata", "urgente"): 1.0,
        ("imediata", "emergencia"): 1.0,
        ("flexivel", "rotina"): 0.8,
        ("flexivel", "urgente"): 0.8,
        ("flexivel", "emergencia"): 0.8,
        ("semana", "rotina"): 0.6,
        ("semana", "urgente"): 0.6,
        ("semana", "emergencia"): 0.3,
        ("fim_semana", "rotina"): 0.6,
        ("fim_semana", "urgente"): 0.3,
        ("fim_semana", "emergencia"): 0.2,
    }
    return tabela.get((disponibilidade, urgencia), 0.0)


def score_voluntario(
    voluntario: dict,
    demanda: dict,
    modo: Literal["paz", "crise"],
) -> dict:
    skills_vol = skills_to_set(voluntario["skills"])
    skills_dem = skills_to_set(demanda["skills_necessarias"])

    sk = match_skill(skills_vol, skills_dem)
    pr = score_prox(voluntario["cidade"], demanda["cidade"])
    di = match_disp(voluntario["disponibilidade"], demanda["urgencia"])

    if modo == "paz":
        score = 0.5 * sk + 0.2 * pr + 0.3 * di
    else:
        score = 0.3 * sk + 0.5 * pr + 0.2 * di

    score = round(score, 4)

    parts = []
    if sk >= 1.0:
        parts.append(f"Skill perfeita ({sk:.1f})")
    elif sk > 0:
        parts.append(f"Skill parcial ({sk:.1f})")
    else:
        parts.append(f"Sem skill compativel ({sk:.1f})")

    if pr >= 1.0:
        parts.append(f"mesma cidade da demanda ({pr:.1f})")
    elif pr >= 0.7:
        parts.append(f"cidade vizinha ({pr:.1f})")
    else:
        parts.append(f"cidade distante ({pr:.1f})")

    if di >= 1.0:
        parts.append(f"disponibilidade imediata compativel com {demanda['urgencia']} ({di:.1f})")
    elif di > 0:
        parts.append(f"disponibilidade {voluntario['disponibilidade']} parcialmente compativel ({di:.1f})")
    else:
        parts.append(f"disponibilidade incompativel ({di:.1f})")

    return {
        "voluntario_id": voluntario["id"],
        "nome": voluntario["nome"],
        "score": score,
        "componentes": {
            "match_skill": round(sk, 4),
            "score_prox": round(pr, 4),
            "match_disp": round(di, 4),
        },
        "justificativa": "; ".join(parts),
    }
