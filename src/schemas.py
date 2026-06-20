from pydantic import AwareDatetime, BaseModel, Field


class AnalyticsEvent(BaseModel):
    user_id: int = Field(description="Unique identifier of the user who triggered the event", examples=[42])
    event_type: str = Field(
        description="Name of the analytics event, e.g. page_view, click, purchase", examples=["page_view"]
    )
    ts: AwareDatetime = Field(
        description="Event timestamp, must include a UTC offset", examples=["2026-06-18T12:00:00+00:00"]
    )
