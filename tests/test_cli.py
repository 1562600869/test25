"""Tests for CLI module."""

from pathlib import Path

from click.testing import CliRunner

from csvclean.cli import main


class TestCLI:
    """Tests for CLI functionality."""

    def test_version(self) -> None:
        """Test version command."""
        runner = CliRunner()
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output

    def test_clean_command_success(self, test_csv_dir: Path, tmp_path: Path) -> None:
        """Test clean command with valid input."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"
        output_file = tmp_path / "output.csv"

        result = runner.invoke(
            main,
            [
                "clean",
                str(input_file),
                "-o",
                str(output_file),
                "-v",
            ],
        )

        assert result.exit_code == 0
        assert output_file.exists()
        assert "Cleaned data saved to" in result.output

    def test_clean_command_without_output(self, test_csv_dir: Path) -> None:
        """Test clean command without output option."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"

        result = runner.invoke(main, ["clean", str(input_file)])

        assert result.exit_code != 0
        assert "Missing option" in result.output

    def test_clean_command_nonexistent_input(self, tmp_path: Path) -> None:
        """Test clean command with nonexistent input."""
        runner = CliRunner()
        output_file = tmp_path / "output.csv"

        result = runner.invoke(
            main,
            ["clean", "/nonexistent/file.csv", "-o", str(output_file)],
        )

        assert result.exit_code != 0
        assert "Error" in result.output or result.exit_code == 2

    def test_clean_command_with_options(self, test_csv_dir: Path, tmp_path: Path) -> None:
        """Test clean command with various options."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"
        output_file = tmp_path / "output.csv"
        stats_file = tmp_path / "stats.json"

        result = runner.invoke(
            main,
            [
                "clean",
                str(input_file),
                "-o",
                str(output_file),
                "--no-dedup",
                "--fill-strategy",
                "median",
                "--json-stats",
                str(stats_file),
            ],
        )

        assert result.exit_code == 0
        assert output_file.exists()
        assert stats_file.exists()

    def test_validate_command_success(
        self,
        test_csv_dir: Path,
        tmp_path: Path,
        valid_schema_file: Path,
    ) -> None:
        """Test validate command with valid input."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"

        result = runner.invoke(
            main,
            [
                "validate",
                str(input_file),
                "--schema",
                str(valid_schema_file),
            ],
        )

        assert result.exit_code == 0 or result.exit_code == 1

    def test_validate_command_without_schema(self, test_csv_dir: Path) -> None:
        """Test validate command without schema option."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"

        result = runner.invoke(main, ["validate", str(input_file)])

        assert result.exit_code != 0
        assert "Missing option" in result.output

    def test_validate_command_verbose(
        self,
        test_csv_dir: Path,
        valid_schema_file: Path,
        tmp_path: Path,
    ) -> None:
        """Test validate command with verbose option."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"
        report_file = tmp_path / "report.json"

        result = runner.invoke(
            main,
            [
                "validate",
                str(input_file),
                "--schema",
                str(valid_schema_file),
                "-v",
                "--json-report",
                str(report_file),
            ],
        )

        assert result.exit_code in (0, 1)

    def test_summarize_command_success(
        self,
        test_csv_dir: Path,
        tmp_path: Path,
    ) -> None:
        """Test summarize command with valid input."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"
        output_file = tmp_path / "report.html"

        result = runner.invoke(
            main,
            [
                "summarize",
                str(input_file),
                "-o",
                str(output_file),
                "-v",
            ],
        )

        assert result.exit_code == 0
        assert output_file.exists()
        assert "HTML report saved to" in result.output

    def test_summarize_command_without_output(self, test_csv_dir: Path) -> None:
        """Test summarize command without output option."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"

        result = runner.invoke(main, ["summarize", str(input_file)])

        assert result.exit_code != 0
        assert "Missing option" in result.output

    def test_summarize_command_with_json_summary(
        self,
        test_csv_dir: Path,
        tmp_path: Path,
    ) -> None:
        """Test summarize command with JSON summary."""
        runner = CliRunner()
        input_file = test_csv_dir / "sample.csv"
        output_file = tmp_path / "report.html"
        json_file = tmp_path / "summary.json"

        result = runner.invoke(
            main,
            [
                "summarize",
                str(input_file),
                "-o",
                str(output_file),
                "--json-summary",
                str(json_file),
            ],
        )

        assert result.exit_code == 0
        assert output_file.exists()
        assert json_file.exists()

    def test_summarize_command_nonexistent_input(self, tmp_path: Path) -> None:
        """Test summarize command with nonexistent input."""
        runner = CliRunner()
        output_file = tmp_path / "report.html"

        result = runner.invoke(
            main,
            ["summarize", "/nonexistent/file.csv", "-o", str(output_file)],
        )

        assert result.exit_code != 0

    def test_help_command(self) -> None:
        """Test help command."""
        runner = CliRunner()
        result = runner.invoke(main, ["--help"])

        assert result.exit_code == 0
        assert "Commands:" in result.output
        assert "clean" in result.output
        assert "validate" in result.output
        assert "summarize" in result.output

    def test_clean_help(self) -> None:
        """Test clean command help."""
        runner = CliRunner()
        result = runner.invoke(main, ["clean", "--help"])

        assert result.exit_code == 0
        assert "Clean a CSV file" in result.output

    def test_validate_help(self) -> None:
        """Test validate command help."""
        runner = CliRunner()
        result = runner.invoke(main, ["validate", "--help"])

        assert result.exit_code == 0
        assert "Validate a CSV file" in result.output

    def test_summarize_help(self) -> None:
        """Test summarize command help."""
        runner = CliRunner()
        result = runner.invoke(main, ["summarize", "--help"])

        assert result.exit_code == 0
        assert "Generate field statistics" in result.output

    def test_clean_command_with_type_changes(self, tmp_path: Path) -> None:
        """Test clean command with type inference changes."""
        runner = CliRunner()
        input_file = tmp_path / "input.csv"
        output_file = tmp_path / "output.csv"

        input_file.write_text("id,value,date\n1,100,2023-01-01\n2,200,2023-01-02\n")

        result = runner.invoke(
            main,
            [
                "clean",
                str(input_file),
                "-o",
                str(output_file),
                "-v",
            ],
        )

        assert result.exit_code == 0
        assert output_file.exists()

    def test_validate_command_failed(
        self,
        tmp_path: Path,
        valid_schema_file: Path,
    ) -> None:
        """Test validate command with invalid data."""
        runner = CliRunner()
        input_file = tmp_path / "invalid.csv"
        input_file.write_text("id,name,age,score,is_active\n-1,,200,90.5,True\n")

        result = runner.invoke(
            main,
            [
                "validate",
                str(input_file),
                "--schema",
                str(valid_schema_file),
                "-v",
            ],
        )

        assert result.exit_code == 1
        assert "Validation failed" in result.output

    def test_validate_command_fail_fast(
        self,
        tmp_path: Path,
        valid_schema_file: Path,
    ) -> None:
        """Test validate command with fail-fast option."""
        runner = CliRunner()
        input_file = tmp_path / "invalid.csv"
        input_file.write_text("id,name,age,score,is_active\n-1,Alice,25,90.5,True\n-2,Bob,30,85.0,True\n")

        result = runner.invoke(
            main,
            [
                "validate",
                str(input_file),
                "--schema",
                str(valid_schema_file),
                "--fail-fast",
            ],
        )

        assert result.exit_code == 1
