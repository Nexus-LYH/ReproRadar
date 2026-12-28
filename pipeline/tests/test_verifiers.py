from licenses import classify_commercial_use
from verifiers.github_verifier import evaluate_tree
from verifiers.hf_verifier import _weight_bytes


def test_coming_soon_repo_is_rejected():
    files = [{"path": "README.md", "size": 80}, {"path": "LICENSE", "size": 20}]
    verified, placeholder, count, _ = evaluate_tree(files, "Code coming soon. Stay tuned.")
    assert verified is False
    assert placeholder is True
    assert count == 0


def test_real_python_repo_passes():
    files = [
        {"path": "README.md", "size": 200},
        {"path": "train.py", "size": 2048},
        {"path": "infer.py", "size": 1500},
    ]
    verified, placeholder, count, inference = evaluate_tree(files, "Run python inference demo")
    assert verified is True
    assert placeholder is False
    assert count == 2
    assert inference is True


def test_hf_weight_size_threshold():
    assert _weight_bytes([{"rfilename": "model.safetensors", "size": 11 * 1024 * 1024}]) > 10 * 1024 * 1024
    assert _weight_bytes([{"rfilename": "config.json", "size": 100}]) == 0


def test_license_classification():
    assert classify_commercial_use("MIT") == "yes"
    assert classify_commercial_use("Apache-2.0") == "yes"
    assert classify_commercial_use("CC-BY-NC-4.0") == "restricted"
    assert classify_commercial_use("Llama-3") == "restricted"
    assert classify_commercial_use(None) == "unknown"
    assert classify_commercial_use("NOASSERTION") == "unknown"
