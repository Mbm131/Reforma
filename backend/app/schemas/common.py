from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class UserRead(BaseModel):
    id: int
    telegram_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    language_code: str | None = None
    hrf_balance: int
    created_at: datetime
    last_active_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ProfileRead(BaseModel):
    energy_level: int
    stress_level: int
    mood_level: int
    openness: int
    conscientiousness: int
    extraversion: int
    agreeableness: int
    neuroticism: int
    resilience: int
    self_efficacy: int
    main_triggers: list[Any]
    cognitive_distortions: list[Any]
    psychological_barriers: list[Any]
    goals: list[Any]
    motivators: list[Any]
    sleep_notes: dict[str, Any]
    body_notes: dict[str, Any]
    nutrition_notes: dict[str, Any]
    confidence_json: dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class ProfilePatch(BaseModel):
    energy_level: int | None = None
    stress_level: int | None = None
    mood_level: int | None = None
    goals: list[str] | None = None
    motivators: list[str] | None = None


class TaskRead(BaseModel):
    id: int
    title: str
    description: str
    task_type: str
    status: str
    scheduled_at: datetime
    completed_at: datetime | None = None
    hrf_reward: int

    model_config = ConfigDict(from_attributes=True)


class BalanceRead(BaseModel):
    balance: int
    earned_today: int


class TransactionRead(BaseModel):
    id: int
    amount: int
    reason: str
    related_task_id: int | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CheckInSessionRead(BaseModel):
    id: int
    status: str
    current_step: int
    result_json: dict[str, Any]
    created_at: datetime
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class CheckInAnswerIn(BaseModel):
    answer_value: str
