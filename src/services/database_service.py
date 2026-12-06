import duckdb
import streamlit as st
import subprocess
import sys
import logging

from pathlib import Path

logger = logging.getLogger(__name__)

def get_db_connection(db_path):

    db_path = str(db_path)

    if (
        "db_conn" not in st.session_state
        or st.session_state.get("db_path") != db_path
    ):
        old_conn = st.session_state.get("db_conn")

        if old_conn is not None:
            old_conn.close()

        st.session_state.db_conn = duckdb.connect(
            db_path,
            read_only=False
        )

        st.session_state.db_path = db_path

    return st.session_state.db_conn

def is_database_initialised(db_file: Path) -> bool:

    if not db_file.is_file():
        return False

    try:
        with duckdb.connect(str(db_file), read_only=True) as conn:

            conn.execute("""
                SELECT 1
                FROM marts.fitness_activities
                LIMIT 1
            """)

        return True

    except duckdb.CatalogException:
        logger.warning("Database schema is incomplete")
        return False

def initialise_database_service(env: str, db_file: Path, project_root: Path):

    logger.info("Checking database initialisation: %s", db_file)

    if db_file.exists():

        if is_database_initialised(db_file):
            logger.info("Database already initialised")
            return

        logger.warning("Removing incomplete database: %s", db_file)
        db_file.unlink()

        db_file.parent.mkdir(parents=True, exist_ok=True)

        logger.info("Initialising database")
        logger.info("Environment: %s", env)
        logger.info("Database path: %s", db_file)
        logger.info("Project root: %s", project_root)

        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.pipeline.run_pipeline",
                    "--env",
                    env,
                    "--pipeline_mode",
                    "offline"
                ],
                cwd=project_root,
                check=True,
                capture_output=True,
                text=True
            )

            logger.info("Pipeline output:\n%s", result.stdout)
            logger.info("Pipeline stderr:\n%s", result.stderr)

        except subprocess.CalledProcessError as exc:

            logger.error("Pipeline exit code: %s", exc.returncode)
            logger.error("Pipeline output:\n%s", exc.stdout)
            logger.error("Pipeline error:\n%s", exc.stderr)

            raise

        if not is_database_initialised(db_file):
            raise RuntimeError("Database initialisation incomplete")

        logger.info("Database successfully initialised")
    