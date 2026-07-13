import importlib.util
import sys
from pathlib import Path


def load_public_data_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "public_cn_market_data.py"
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("public_cn_market_data", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module
