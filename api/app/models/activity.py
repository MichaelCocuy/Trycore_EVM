from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PgUUID  # noqa: N811
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, new_uuid


class Activity(Base, TimestampMixin):
    __tablename__ = "activities"
    __table_args__ = (
        CheckConstraint("bac >= 0", name="ck_activity_bac_nonneg"),
        CheckConstraint("planned_percent BETWEEN 0 AND 1", name="ck_activity_planned"),
        CheckConstraint("actual_percent BETWEEN 0 AND 1", name="ck_activity_actual"),
        CheckConstraint("actual_cost >= 0", name="ck_activity_ac_nonneg"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=new_uuid)
    project_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    bac: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    planned_percent: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    actual_percent: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    actual_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    project: Mapped["Project"] = relationship(back_populates="activities")


from app.models.project import Project  # noqa: E402
