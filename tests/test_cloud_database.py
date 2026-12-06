import sys
import pytest
import os
from unittest.mock import patch

from src.front_end.app_controller import (
    initialise_database,
    select_environment
)

def test_initialise_database(tmp_path):

    db_file = tmp_path / "nutrition_fitness_prod.duckdb"
    project_root = tmp_path

    with patch("subprocess.run") as mock_run, \
        patch(
            "src.services.database_service.is_database_initialised",
            return_value=True
        ) as mock_validation:

        initialise_database("prod", db_file, project_root)

        mock_run.assert_called_once_with(
            [
                sys.executable,
                "-m",
                "src.pipeline.run_pipeline",
                "--env",
                "prod",
                "--pipeline_mode",
                "offline"
            ],
            cwd=project_root,
            check=True,
            capture_output=True,
            text=True
        )

        mock_validation.assert_called_once_with(db_file)   

def test_initialise_database_incomplete(tmp_path):

    db_file = tmp_path / "nutrition_fitness_prod.duckdb"
    project_root = tmp_path

    with patch("subprocess.run") as mock_run, \
         patch(
             "src.services.database_service.is_database_initialised",
             return_value=False
         ):

        with pytest.raises(
            RuntimeError,
            match="Database initialisation incomplete"
        ):

            initialise_database("prod", db_file, project_root)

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

        