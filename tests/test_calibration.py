"""Testes da calibracao dos fatores de certeza pelo feedback do especialista."""

from __future__ import annotations

from pathlib import Path

import pytest

from setrafego.inference.calibration import (
    apply_calibration,
    calibrate,
    load_feedback,
    write_rules,
)
from setrafego.inference.engine import InferenceEngine
from setrafego.inference.knowledge import DEFAULT_RULES, load_rules

FEEDBACK = Path("data/feedback_especialista.csv")


def test_feedback_confirm_aumenta_cf():
    rules = load_rules(DEFAULT_RULES)
    feedback = [item for item in load_feedback(FEEDBACK) if item.rule_id in {"R001", "R003"}]
    result = {c.rule_id: c for c in calibrate(rules, feedback)}
    assert result["R001"].cf_calibrated > result["R001"].cf_original


def test_feedback_contradiz_diminui_cf():
    rules = load_rules(DEFAULT_RULES)
    feedback = [item for item in load_feedback(FEEDBACK) if item.rule_id == "R002"]
    result = {c.rule_id: c for c in calibrate(rules, feedback)}
    assert result["R002"].cf_calibrated < result["R002"].cf_original


def test_regra_sem_feedback_nao_muda():
    rules = load_rules(DEFAULT_RULES)
    calibration = next(c for c in calibrate(rules, []) if c.rule_id == "R001")
    assert calibration.cf_calibrated == calibration.cf_original
    assert calibration.evidence == 0.0


def test_cf_calibrado_nunca_e_certezas_absolutas():
    rules = load_rules(DEFAULT_RULES)
    calibrations = calibrate(rules, load_feedback(FEEDBACK))
    assert all(c.cf_calibrated <= 0.95 for c in calibrations)


def test_veredito_invalido():
    with pytest.raises(ValueError):
        _load_bad_verdict()


def _load_bad_verdict():
    bad = Path("data/feedback_invalido.csv")
    bad.write_text("id,caso_id,regra_id,veredito,observacao\n1,c1,R001,talvez,\n", encoding="utf-8")
    try:
        load_feedback(bad)
    finally:
        bad.unlink()


def test_calibracao_elimina_diagnostico_fraco(base_facts):
    """R013 e contraditada duas vezes: o CF cai abaixo do limiar de relevancia."""
    rules = load_rules(DEFAULT_RULES)
    calibrated = apply_calibration(rules, calibrate(rules, load_feedback(FEEDBACK)))
    result = InferenceEngine(calibrated, {}).run(base_facts)
    assert "falta_coordenacao" not in result.beliefs


def test_base_calibrada_escrevida_e_carregavel(tmp_path):
    rules = load_rules(DEFAULT_RULES)
    calibrated = apply_calibration(rules, calibrate(rules, load_feedback(FEEDBACK)))
    out = tmp_path / "rules_calibradas.json"
    assert write_rules(calibrated, out) == len(rules)
    reloaded = load_rules(out)
    assert len(reloaded) == len(rules)
    deltas = {new.id: new.cf - old.cf for new, old in zip(reloaded, rules, strict=True)}
    assert any(value > 0 for value in deltas.values())
    assert any(value < 0 for value in deltas.values())
    untouched = next(rule for rule in reloaded if rule.id == "R040")
    assert untouched.cf == next(rule.cf for rule in rules if rule.id == "R040")
