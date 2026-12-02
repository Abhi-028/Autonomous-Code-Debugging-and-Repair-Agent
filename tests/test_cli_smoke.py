from typer.testing import CliRunner

from autonomous_code_debugger import __version__
from autonomous_code_debugger.cli import app

runner = CliRunner()


def test_version_defined() -> None:
    assert __version__ == "0.1.0"


def test_cli_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Autonomous Code Debugging and Repair Agent CLI" in result.stdout
