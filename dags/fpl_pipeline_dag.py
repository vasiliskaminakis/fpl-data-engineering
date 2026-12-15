
from datetime import timedelta
import os

import pendulum
import psycopg2
from dotenv import load_dotenv

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import PythonOperator


PROJECT_DIR = "/opt/airflow/fpl_project"
ENV_FILE = f"{PROJECT_DIR}/.env"


def create_player_snapshot():
    """Save the current player data as a daily historical snapshot."""

    load_dotenv(ENV_FILE)

    connection = psycopg2.connect(
        host="host.docker.internal",
        port=5433,
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO analytics.fact_player_snapshot (
                        snapshot_date,
                        player_id,
                        now_cost,
                        selected_by_percent,
                        form,
                        total_points,
                        points_per_game
                    )
                    SELECT
                        date_trunc('day', CURRENT_TIMESTAMP),
                        id,
                        now_cost,
                        selected_by_percent,
                        form,
                        total_points,
                        points_per_game
                    FROM public.stg_players
                    ON CONFLICT (snapshot_date, player_id)
                    DO NOTHING;
                """)

                print(
                    f"Player snapshot inserted: {cursor.rowcount} rows"
                )
    finally:
        connection.close()


def sync_analytics_dimensions():
    """Synchronise staging data into analytics dimensions."""

    load_dotenv(ENV_FILE)

    connection = psycopg2.connect(
        host="host.docker.internal",
        port=5433,
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )

    try:
        with connection:
            with connection.cursor() as cursor:

                # Synchronise teams
                cursor.execute("""
                    INSERT INTO analytics.dim_team (
                        team_id, team_name, short_name, team_code,
                        played, wins, draws, losses, points, league_position
                    )
                    SELECT id, name, short_name, code,
                           played, win, draw, loss, points, position
                    FROM public.stg_teams
                    ON CONFLICT (team_id) DO UPDATE SET
                        team_name = EXCLUDED.team_name,
                        short_name = EXCLUDED.short_name,
                        team_code = EXCLUDED.team_code,
                        played = EXCLUDED.played,
                        wins = EXCLUDED.wins,
                        draws = EXCLUDED.draws,
                        losses = EXCLUDED.losses,
                        points = EXCLUDED.points,
                        league_position = EXCLUDED.league_position;
                """)

                # Synchronise positions
                cursor.execute("""
                    INSERT INTO analytics.dim_position (
                        position_id, position_name, position_short_name,
                        plural_name, plural_short_name, element_count
                    )
                    SELECT id, singular_name, singular_name_short,
                           plural_name, plural_name_short, element_count
                    FROM public.stg_positions
                    ON CONFLICT (position_id) DO UPDATE SET
                        position_name = EXCLUDED.position_name,
                        position_short_name = EXCLUDED.position_short_name,
                        plural_name = EXCLUDED.plural_name,
                        plural_short_name = EXCLUDED.plural_short_name,
                        element_count = EXCLUDED.element_count;
                """)

                # Synchronise players
                cursor.execute("""
                    INSERT INTO analytics.dim_player (
                        player_id, player_name, first_name, second_name,
                        team_id, position_id, now_cost,
                        now_cost_millions, total_points, goals_scored,
                        assists, minutes, clean_sheets, bonus,
                        selected_by_percent, form, status
                    )
                    SELECT
                        id, web_name, first_name, second_name,
                        team_id, position_id, now_cost,
                        now_cost_millions, total_points, goals_scored,
                        assists, minutes, clean_sheets, bonus,
                        selected_by_percent, form, status
                    FROM public.stg_players
                    ON CONFLICT (player_id) DO UPDATE SET
                        player_name = EXCLUDED.player_name,
                        first_name = EXCLUDED.first_name,
                        second_name = EXCLUDED.second_name,
                        team_id = EXCLUDED.team_id,
                        position_id = EXCLUDED.position_id,
                        now_cost = EXCLUDED.now_cost,
                        now_cost_millions = EXCLUDED.now_cost_millions,
                        total_points = EXCLUDED.total_points,
                        goals_scored = EXCLUDED.goals_scored,
                        assists = EXCLUDED.assists,
                        minutes = EXCLUDED.minutes,
                        clean_sheets = EXCLUDED.clean_sheets,
                        bonus = EXCLUDED.bonus,
                        selected_by_percent = EXCLUDED.selected_by_percent,
                        form = EXCLUDED.form,
                        status = EXCLUDED.status;
                """)

                print("Analytics dimensions synchronised successfully.")

    finally:
        connection.close()



default_args = {
    "owner": "fpl-data-engineering",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="fpl_daily_pipeline",
    default_args=default_args,
    description="Daily Fantasy Premier League data pipeline",
    schedule="0 6 * * *",
    start_date=pendulum.datetime(2026, 11, 22, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    tags=["fpl", "data-engineering"],
) as dag:

    extract_data = BashOperator(
        task_id="extract_fpl_data",
        bash_command="python -m src.fpl_pipeline.extract",
        cwd=PROJECT_DIR,
        env={
            "POSTGRES_HOST": "host.docker.internal",
            "POSTGRES_PORT": "5433",
        },
        append_env=True,
    )

    transform_data = BashOperator(
        task_id="transform_fpl_data",
        bash_command="python -m src.fpl_pipeline.transform",
        cwd=PROJECT_DIR,
    )

    load_data = BashOperator(
        task_id="load_postgres_staging",
        bash_command="python -m src.fpl_pipeline.load_data",
        cwd=PROJECT_DIR,
        env={
            "POSTGRES_HOST": "host.docker.internal",
            "POSTGRES_PORT": "5433",
        },
        append_env=True,
    )

    snapshot_players = PythonOperator(
        task_id="create_player_snapshot",
        python_callable=create_player_snapshot,
    )
    sync_dimensions = PythonOperator(
    task_id="sync_analytics_dimensions",
    python_callable=sync_analytics_dimensions,
    )

    extract_data >> transform_data >> load_data >> sync_dimensions >> snapshot_players
