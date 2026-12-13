SELECT
    p.player_id,
    p.player_name,
    t.team_name,
    pos.position_name,
    p.now_cost / 10.0 AS price_millions,
    p.total_points,
    s.points_per_game,
    p.goals_scored,
    p.assists,
    p.minutes,
    p.selected_by_percent,
    p.form
FROM analytics.dim_player p
JOIN analytics.dim_team t
    ON p.team_id = t.team_id
JOIN analytics.dim_position pos
    ON p.position_id = pos.position_id
LEFT JOIN LATERAL (
    SELECT fps.points_per_game
    FROM analytics.fact_player_snapshot fps
    WHERE fps.player_id = p.player_id
    ORDER BY fps.snapshot_date DESC
    LIMIT 1
) s ON TRUE
ORDER BY p.total_points DESC;