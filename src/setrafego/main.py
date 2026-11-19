"""Ponto de entrada do SE-TRAFEGO."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from setrafego import __version__
from setrafego.domain.facts import validate_facts
from setrafego.inference.audit import audit_files
from setrafego.inference.calibration import (
    apply_calibration,
    calibrate,
    load_feedback,
    render_calibration_report,
    write_rules,
)
from setrafego.inference.engine import InferenceEngine
from setrafego.inference.knowledge import (
    DEFAULT_MEASURES,
    DEFAULT_RULES,
    find_conflicting_rules,
    load_measures,
    load_rules,
)
from setrafego.ingestao import ingest
from setrafego.sources.osm import (
    fetch_elements,
    load_response,
    parse_elements,
    pending_attributes,
)
from setrafego.sources.survey import merge_with_base, read_survey, write_case
from setrafego.ui.interview import collect_facts
from setrafego.ui.relatorio_md import write_markdown
from setrafego.ui.report import render_report

CF_ACCEPT = 0.5


def _condition_text(condition) -> str:
    """Renderizar uma condicao de forma legivel para a listagem das regras."""
    target = condition.expression if condition.expression is not None else condition.value
    return f"{condition.attribute} {condition.operator} {target}"


def build_engine(rules_path: Path, measures_path: Path) -> InferenceEngine:
    """Carregar base de conhecimento e montar o motor de inferencia."""
    rules = load_rules(rules_path)
    conflicts = find_conflicting_rules(rules)
    if conflicts:
        print(
            "Aviso: regras com condicoes identicas e conclusoes diferentes: "
            + ", ".join(f"{a} x {b}" for a, b in conflicts),
            file=sys.stderr,
        )
    return InferenceEngine(rules, load_measures(measures_path))


def cmd_diagnostico(args: argparse.Namespace) -> int:
    """Diagnostico a partir de um arquivo de caso."""
    engine = build_engine(args.regras, args.medidas)
    with args.caso.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    facts = payload.get("fatos", payload)
    result = engine.run(validate_facts(facts), top_measures=args.top)
    print(render_report(result, show_explanation=args.explicar))
    return 0


def cmd_entrevista(args: argparse.Namespace) -> int:
    """Diagnostico por entrevista interativa."""
    engine = build_engine(args.regras, args.medidas)
    facts = collect_facts(engine.rules, args.assunto)
    result = engine.run(facts, top_measures=args.top)
    print(render_report(result, show_explanation=args.explicar))
    return 0


def cmd_regras(args: argparse.Namespace) -> int:
    """Listar a base de conhecimento."""
    rules = load_rules(args.regras)
    for rule in rules:
        if args.assunto and rule.assunto != args.assunto:
            continue
        conditions = "; ".join(_condition_text(c) for c in rule.all_conditions)
        print(f"{rule.id} [{rule.assunto}] se {conditions} -> {rule.conclusion} (CF {rule.cf})")
        if rule.fonte:
            print(f"    fonte: {rule.fonte}")
    print(f"\nTotal: {len(rules)} regra(s)")
    return 0


def cmd_validar(args: argparse.Namespace) -> int:
    """Validar o sistema contra casos com diagnostico esperado por especialista."""
    engine = build_engine(args.regras, args.medidas)
    cases = sorted(args.casos.glob("*.json"))
    if not cases:
        print("Nenhum caso encontrado em", args.casos)
        return 1

    total_expected = 0
    total_hit = 0
    for case in cases:
        with case.open(encoding="utf-8") as handle:
            payload = json.load(handle)
        result = engine.run(payload["fatos"])
        adopted = {d.conclusion for d in result.diagnoses if d.cf >= CF_ACCEPT}
        expected = set(payload["diagnosticos_esperados"])
        hits = expected & adopted
        extra = adopted - expected
        total_expected += len(expected)
        total_hit += len(hits)
        print(f"{case.name}: {len(hits)}/{len(expected)} diagnosticos esperados recuperados")
        if extra:
            print(f"    extras: {', '.join(sorted(extra))}")

    accuracy = total_hit / total_expected if total_expected else 0.0
    print(f"\nPrecisao global: {accuracy:.2f} ({total_hit}/{total_expected})")
    return 0 if accuracy >= 0.8 else 1


def cmd_ingestar(args: argparse.Namespace) -> int:
    """Converter a planilha do especialista em base de regras JSON."""
    total = ingest(args.csv, args.out)
    print(f"{total} regra(s) convertidas para {args.out}")
    return 0


def cmd_calibrar(args: argparse.Namespace) -> int:
    """Calibrar os fatores de certeza com o feedback do especialista."""
    rules = load_rules(args.regras)
    feedback = load_feedback(args.feedback)
    calibrations = calibrate(rules, feedback)
    calibrated = apply_calibration(rules, calibrations)
    print(render_calibration_report(calibrations))
    total = write_rules(calibrated, args.out)
    print(f"\nBase calibrada escrita em {args.out} ({total} regras)")
    return 0


def cmd_relatorio(args: argparse.Namespace) -> int:
    """Gerar um relatorio Markdown do diagnostico de um caso."""
    engine = build_engine(args.regras, args.medidas)
    with args.caso.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    result = engine.run(validate_facts(payload.get("fatos", payload)))
    name = payload.get("nome", args.caso.stem)
    path = write_markdown(result, name, args.out, payload.get("fontes"))
    print(f"Relatório de '{name}' salvo em {path}")
    return 0


def cmd_auditar(args: argparse.Namespace) -> int:
    """Auditar a consistencia da base de conhecimento."""
    report = audit_files(args.regras, args.medidas)
    text = report.render()
    print(text)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"\nRelatorio salvo em {args.out}")
    return 0 if report.blocking_count == 0 else 1


def cmd_origem(args: argparse.Namespace) -> int:
    """Importar fatos observables de uma intersecao real do OpenStreetMap."""
    try:
        elements = (
            load_response(args.from_json) if args.from_json else fetch_elements(args.lat, args.lon)
        )
    except RuntimeError as exc:
        print(f"Não foi possível consultar o OpenStreetMap: {exc}", file=sys.stderr)
        print("Salve a resposta em um JSON e use --from-json, ou preencha o levantamento.")
        return 1

    facts = parse_elements(elements)
    if not facts:
        print("Nenhum atributo util encontrado nas proximidades do ponto informado.")
        return 1
    sources = {name: "OpenStreetMap (Overpass)" for name in facts}
    write_case(args.nome, facts, sources, args.out, pending_attributes(facts))
    print(f"Intersecao '{args.nome}': fatos importados -> {', '.join(sorted(facts))}")
    print(f"Pendentes para levantamento de campo: {len(pending_attributes(facts))}")
    return 0


def cmd_levantamento(args: argparse.Namespace) -> int:
    """Combinar um levantamento de campo (CSV) com uma base de fatos existente."""
    facts, sources = read_survey(args.csv)
    if args.base:
        merged = merge_with_base(args.base, facts, sources)
        name, facts, sources = merged["nome"], merged["fatos"], merged["fontes"]
    else:
        name = args.nome
    write_case(name, facts, sources, args.out)
    print(f"Caso '{name}' escrito em {args.out} com {len(facts)} fatos.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Montar a interface de linha de comando do sistema."""
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--regras",
        type=Path,
        default=DEFAULT_RULES,
        help="arquivo de regras (JSON ou CSV) [default: base embarcada]",
    )
    common.add_argument(
        "--medidas", type=Path, default=DEFAULT_MEASURES, help="arquivo de medidas (JSON)"
    )

    parser = argparse.ArgumentParser(
        prog="setrafego",
        description="Sistema especialista de diagnostico de intersecoes semaforizadas",
    )
    parser.add_argument("--version", action="version", version=f"SE-TRAFEGO {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_diag = sub.add_parser(
        "diagnostico", help="diagnostico a partir de um arquivo de caso", parents=[common]
    )
    p_diag.add_argument("--caso", type=Path, required=True)
    p_diag.add_argument("--explicar", action="store_true", help="mostrar a cadeia de raciocinio")
    p_diag.add_argument("--top", type=int, default=12, help="maximo de recomendacoes")
    p_diag.set_defaults(func=cmd_diagnostico)

    p_ent = sub.add_parser(
        "entrevista", help="diagnostico por entrevista interativa", parents=[common]
    )
    p_ent.add_argument(
        "--assunto",
        choices=("demanda", "timing", "pedestre", "seguranca", "geometria"),
    )
    p_ent.add_argument("--explicar", action="store_true")
    p_ent.add_argument("--top", type=int, default=12)
    p_ent.set_defaults(func=cmd_entrevista)

    p_reg = sub.add_parser("regras", help="listar a base de conhecimento", parents=[common])
    p_reg.add_argument("--assunto")
    p_reg.set_defaults(func=cmd_regras)

    p_val = sub.add_parser(
        "validar", help="comparar saidas com diagnostico de especialista", parents=[common]
    )
    p_val.add_argument("--casos", type=Path, default=Path("data/casos"))
    p_val.set_defaults(func=cmd_validar)

    p_ing = sub.add_parser(
        "ingestar", help="converter CSV do especialista em rules.json", parents=[common]
    )
    p_ing.add_argument("--csv", type=Path, default=Path("data/regras_experto.csv"))
    p_ing.add_argument("--out", type=Path, default=Path("data/rules.json"))
    p_ing.set_defaults(func=cmd_ingestar)

    p_cal = sub.add_parser(
        "calibrar", help="ajustar CFs com feedback do especialista", parents=[common]
    )
    p_cal.add_argument("--feedback", type=Path, default=Path("data/feedback_especialista.csv"))
    p_cal.add_argument("--out", type=Path, default=Path("data/rules_calibradas.json"))
    p_cal.set_defaults(func=cmd_calibrar)

    p_rep = sub.add_parser(
        "relatorio", help="gerar relatorio Markdown de um caso", parents=[common]
    )
    p_rep.add_argument("--caso", type=Path, required=True)
    p_rep.add_argument("--out", type=Path, default=Path("docs/relatorio.md"))
    p_rep.set_defaults(func=cmd_relatorio)

    p_aud = sub.add_parser(
        "auditar", help="auditar a consistencia da base de regras", parents=[common]
    )
    p_aud.add_argument("--out", type=Path, help="salvar o relatorio em um arquivo de texto")
    p_aud.set_defaults(func=cmd_auditar)

    p_org = sub.add_parser("origem", help="importar fatos de uma intersecao real do OpenStreetMap")
    p_org.add_argument("--lat", type=float, required=True)
    p_org.add_argument("--lon", type=float, required=True)
    p_org.add_argument("--nome", default="Intersecao OSM")
    p_org.add_argument("--from-json", type=Path, help="resposta Overpass salva em disco")
    p_org.add_argument("--out", type=Path, default=Path("data/casos/caso_draft.json"))
    p_org.set_defaults(func=cmd_origem)

    p_sur = sub.add_parser("levantamento", help="mesclar CSV de levantamento de campo")
    p_sur.add_argument("--csv", type=Path, default=Path("data/levantamento_campo.csv"))
    p_sur.add_argument("--base", type=Path, help="caso base gerado pelo comando origem")
    p_sur.add_argument("--nome", default="Intersecao levantada")
    p_sur.add_argument("--out", type=Path, default=Path("data/casos/caso_levantamento.json"))
    p_sur.set_defaults(func=cmd_levantamento)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Executar o comando solicitado pelo usuario."""
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
