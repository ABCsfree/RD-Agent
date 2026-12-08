import os
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from jinja2 import Template
import yaml


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT = ROOT / "rdagent/scenarios/qlib/experiment"
STANDARD = "~/.qlib/qlib_data/cn_data"
FULL = "~/.qlib/qlib_data/cn_data_full"


class QlibDeployment(unittest.TestCase):
    def test_factor_and_model_templates_use_the_prepared_default(self):
        for kind in ("factor", "model"):
            for path in (EXPERIMENT / f"{kind}_template").glob("conf_*.yaml"):
                block = path.read_text(encoding="utf-8").split("\n\n", 1)[0]
                template = Template(block)
                with self.subTest(config=path.name):
                    self.assertEqual(yaml.safe_load(template.render())["qlib_init"]["provider_uri"], STANDARD)
                    rendered = template.render(QLIB_PROVIDER_URI=FULL)
                    self.assertEqual(yaml.safe_load(rendered)["qlib_init"]["provider_uri"], FULL)

    def test_provider_uses_standard_data_until_full_data_is_available(self):
        from rdagent.utils.qlib_data import provider_uri

        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            standard = home / "qlib_data/cn_data"
            standard.mkdir(parents=True)
            self.assertEqual(provider_uri(home), STANDARD)
            (home / "qlib_data/cn_data_full").mkdir()
            self.assertEqual(provider_uri(home), FULL)

    @unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "requires POSIX Bash")
    def test_wsl_launchers_parse_and_request_lf_on_checkout(self):
        paths = ["deploy/run.sh", "deploy/conda-shim.sh"]
        for name in paths:
            with self.subTest(script=name):
                subprocess.run(["bash", "-n", str(ROOT / name)], check=True, capture_output=True)
        if not (ROOT / ".git").exists():
            return
        attributes = subprocess.check_output(["git", "check-attr", "eol", "--", *paths], cwd=ROOT, text=True)
        self.assertEqual(attributes.splitlines(), [f"{name}: eol: lf" for name in paths])
