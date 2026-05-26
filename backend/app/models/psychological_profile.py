from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PsychologicalProfile(Base):
    __tablename__ = "psychological_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    energy_level: Mapped[int] = mapped_column(Integer, default=5)
    stress_level: Mapped[int] = mapped_column(Integer, default=5)
    mood_level: Mapped[int] = mapped_column(Integer, default=5)
    openness: Mapped[int] = mapped_column(Integer, default=5)
    conscientiousness: Mapped[int] = mapped_column(Integer, default=5)
    extraversion: Mapped[int] = mapped_column(Integer, default=5)
    agreeableness: Mapped[int] = mapped_column(Integer, default=5)
    neuroticism: Mapped[int] = mapped_column(Integer, default=5)
    resilience: Mapped[int] = mapped_column(Integer, default=5)
    self_efficacy: Mapped[int] = mapped_column(Integer, default=5)
    main_triggers: Mapped[list] = mapped_column(JSON, default=list)
    cognitive_distortions: Mapped[list] = mapped_column(JSON, default=list)
    psychological_barriers: Mapped[list] = mapped_column(JSON, default=list)
    goals: Mapped[list] = mapped_column(JSON, default=list)
    motivators: Mapped[list] = mapped_column(JSON, default=list)
    sleep_notes: Mapped[dict] = mapped_column(JSON, default=dict)
    body_notes: Mapped[dict] = mapped_column(JSON, default=dict)
    nutrition_notes: Mapped[dict] = mapped_column(JSON, default=dict)
    confidence_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="profile")
