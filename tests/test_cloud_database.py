import sys
import os
from unittest.mock import patch

from src.front_end.app_controller import (
    initialise_database,
    select_environment
)

def test_initialise_database(tmp_path):

    db_file = tmp_path / "nutrition_fitness_prod.duckdb"
    project_root = tmp_path

    with patch("subprocess.run") as mock_run:

        initialise_database("prod", db_file, project_root)

        mock_run.assert_called_once_with(
            [
                sys.executable,
                "-m",
                "src.run_pipeline",
                "--env",
                "prod",
                "--pipeline_mode",
                "offline"
            ],
            cwd=project_root,
            check=True
        )

    mock_run.assert_called_once()    


def test_cloud_deployment(monkeypatch):

    monkeypatch.setenv("DEPLOYMENT", "cloud")
    deployment = os.getenv("DEPLOYMENT")

    with patch("streamlit.sidebar.radio") as mock_radio:

        env = select_environment(deployment)

        assert env == "prod"

        mock_radio.assert_not_called()    

def test_local_deployment(monkeypatch):

    monkeypatch.setenv("DEPLOYMENT", "local")
    deployment = os.getenv("DEPLOYMENT")

    with patch("streamlit.sidebar.radio") as mock_radio:

        mock_radio.return_value = "dev"

        env = select_environment(deployment)

        assert env == "dev"

        mock_radio.assert_called_once_with(
            "Environment",
            ["dev", "prod"]
        )        

        