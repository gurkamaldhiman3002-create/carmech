from carmech.baseline import predict
from carmech.components import split_components, system_of
from carmech.dataset import build_eval_set, read_complaints
from carmech.evaluate import score

LONG = "When I press the brake pedal there is a loud grinding noise and the car takes longer to stop than it should every time"


def row(odino, comp, text, year="2015", prod="V"):
    cols = [""] * 51
    cols[1], cols[3], cols[4], cols[5], cols[11], cols[19], cols[45] = odino, "HONDA", "CIVIC", year, comp, text, prod
    return "\t".join(cols)


def test_system_mapping():
    assert system_of("SERVICE BRAKES, HYDRAULIC:FOUNDATION COMPONENTS") == "SERVICE BRAKES"
    assert system_of("ENGINE AND ENGINE COOLING:ENGINE") == "ENGINE"
    assert system_of("UNKNOWN OR OTHER") is None


def test_split_keeps_comma_names():
    assert split_components("SERVICE BRAKES, HYDRAULIC, STEERING") == ["SERVICE BRAKES, HYDRAULIC", "STEERING"]


def test_flat_file_groups_by_odino(tmp_path):
    f = tmp_path / "flat.txt"
    f.write_text("\n".join([
        row("1", "SERVICE BRAKES, HYDRAULIC:ABS", LONG),
        row("1", "STEERING:COLUMN", LONG),             # same complaint, second component
        row("2", "TIRES:TREAD", LONG, prod="T"),        # tire product, skipped
        row("3", "ENGINE", "too short"),                # too few words, dropped later
        row("4", "UNKNOWN OR OTHER", LONG),             # not a scored system
    ]), encoding="latin-1")
    rows = build_eval_set(read_complaints(f), n=10)
    assert len(rows) == 1
    assert rows[0]["systems"] == ["SERVICE BRAKES", "STEERING"]


def test_baseline_and_score():
    assert predict(LONG)[0] == "SERVICE BRAKES"
    result = score([{"text": LONG, "systems": ["SERVICE BRAKES"]}], predict)
    assert result["top1"] == 1.0 and result["safety_missed_rate"] == 0.0
