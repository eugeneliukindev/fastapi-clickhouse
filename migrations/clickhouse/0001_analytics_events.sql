CREATE TABLE IF NOT EXISTS analytics_events
(
    user_id UInt64,
    event_type String,
    ts DateTime
)
ENGINE = MergeTree
ORDER BY (event_type, ts);
