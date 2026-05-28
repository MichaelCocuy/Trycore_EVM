from decimal import Decimal

from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.models.activity import Activity
from app.models.project import Project


def seed_if_empty() -> None:
    with SessionLocal() as session:
        count = session.scalar(select(func.count(Project.id))) or 0
        if count > 0:
            print("Database already has data, skipping seed.")
            return
        project = Project(
            name="Sistema de Facturación 2026",
            description="Demo project showing the three canonical EVM scenarios.",
        )
        session.add(project)
        session.flush()

        session.add_all(
            [
                Activity(
                    project_id=project.id,
                    name="Análisis y diseño",
                    bac=Decimal("10000.00"),
                    planned_percent=Decimal("0.5000"),
                    actual_percent=Decimal("0.5000"),
                    actual_cost=Decimal("4800.00"),
                ),
                Activity(
                    project_id=project.id,
                    name="Desarrollo backend",
                    bac=Decimal("20000.00"),
                    planned_percent=Decimal("0.6000"),
                    actual_percent=Decimal("0.4000"),
                    actual_cost=Decimal("13000.00"),
                ),
                Activity(
                    project_id=project.id,
                    name="Pruebas y QA",
                    bac=Decimal("8000.00"),
                    planned_percent=Decimal("0.3000"),
                    actual_percent=Decimal("0.4000"),
                    actual_cost=Decimal("2200.00"),
                ),
            ]
        )
        session.commit()
        print("Seeded demo project with 3 activities.")


if __name__ == "__main__":
    seed_if_empty()
