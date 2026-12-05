import pytest
from src.front_end.app_controller import duckdb_path

def test_duckdb_cloud_not_exist(monkeypatch, tmp_path):

    monkeypatch.setattr("src.front_end.app_controller.DB_PATH", tmp_path)

    result = duckdb_path(
        env="prod",
        deployment="cloud"
    )

    assert result == tmp_path / "nutrition_fitness_prod.duckdb"
    assert not result.exists()

def test_duckdb_local_not_exists_raise_exception(monkeypatch, tmp_path):

    monkeypatch.setattr("src.front_end.app_controller.DB_PATH", tmp_path)

    with pytest.raises(FileNotFoundError, match="Database not found"):

        duckdb_path(
            env="dev",
            deployment="local"
        )    

def test_duckdb_local_exists(monkeypatch, tmp_path):

    monkeypatch.setattr("src.front_end.app_controller.DB_PATH", tmp_path)

    db_file = tmp_path / "nutrition_fitness_dev.duckdb"

    db_file.touch()

    result = duckdb_path(
        env="dev",
        deployment="local"
    )

    assert result == db_file
    assert result.is_file()        