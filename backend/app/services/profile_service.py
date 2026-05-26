from sqlalchemy.orm import Session

from app.models import PsychologicalProfile, User


def profile_to_dict(profile: PsychologicalProfile | None) -> dict:
    if profile is None:
        return {}
    return {
        "energy_level": profile.energy_level,
        "stress_level": profile.stress_level,
        "mood_level": profile.mood_level,
        "openness": profile.openness,
        "conscientiousness": profile.conscientiousness,
        "extraversion": profile.extraversion,
        "agreeableness": profile.agreeableness,
        "neuroticism": profile.neuroticism,
        "resilience": profile.resilience,
        "self_efficacy": profile.self_efficacy,
        "main_triggers": profile.main_triggers or [],
        "cognitive_distortions": profile.cognitive_distortions or [],
        "psychological_barriers": profile.psychological_barriers or [],
        "goals": profile.goals or [],
        "motivators": profile.motivators or [],
        "sleep_notes": profile.sleep_notes or {},
        "body_notes": profile.body_notes or {},
        "nutrition_notes": profile.nutrition_notes or {},
        "confidence_json": profile.confidence_json or {},
    }


def ensure_profile(db: Session, user: User) -> PsychologicalProfile:
    if user.profile:
        return user.profile
    profile = PsychologicalProfile(user_id=user.id)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def _blend(old: int, new: int | None, weight: float = 0.35) -> int:
    if new is None:
        return old
    return max(1, min(10, round(old * (1 - weight) + int(new) * weight)))


def _merge_list(existing: list, additions: list | None) -> list:
    result = list(existing or [])
    for item in additions or []:
        if item and item not in result:
            result.append(item)
    return result[:20]


def update_profile_from_analysis(db: Session, user: User, analysis: dict) -> PsychologicalProfile:
    profile = ensure_profile(db, user)
    profile.energy_level = _blend(profile.energy_level, analysis.get("energy_level"))
    profile.stress_level = _blend(profile.stress_level, analysis.get("stress_level"))
    profile.mood_level = _blend(profile.mood_level, analysis.get("mood_level"))
    profile.cognitive_distortions = _merge_list(
        profile.cognitive_distortions, analysis.get("cognitive_distortions")
    )
    profile.psychological_barriers = _merge_list(
        profile.psychological_barriers, analysis.get("psychological_barriers")
    )
    if analysis.get("energy_level", 10) <= 4:
        profile.main_triggers = _merge_list(profile.main_triggers, ["low_energy"])
    if analysis.get("burnout_risk") in {"medium", "high"}:
        profile.main_triggers = _merge_list(profile.main_triggers, ["burnout_risk"])
    profile.confidence_json = {
        **(profile.confidence_json or {}),
        "last_message": analysis.get("confidence", 0.0),
        "burnout_risk": analysis.get("burnout_risk", "low"),
    }
    db.commit()
    db.refresh(profile)
    return profile
