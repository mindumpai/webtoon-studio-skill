# Place reference sheet: market-lane

Status: locked. Version: 1. Place_id: market-lane.

Map: stalls both sides, bell at the far end, lane entrance behind camera. Entrances are fixed on this sheet and never move
between panels. Light and palette are locked per time of day.
Fixed elements: market stalls, storm bell, lane entrance. Scale anchors are locked against the cast.
Screen direction is locked; travel never reverses without a beat.

State: time: night, weather: dry before the storm, damage: none, props: ['market stalls', 'storm bell'], crowd: market crowd thinning for the night, layout: stalls both sides, bell at the far end, lane entrance behind camera. A panel or shot changes time, weather, damage,
props, crowd, or layout only with a story_beat/change_reason.

Background rule: every panel lists visible background elements with
a relevance reason. Nothing irrelevant or random is added in
generation; if an element has no reason, it is removed.

Version history: v1 locked before generation. Per generation,
select only the shown place view (minimal reference_selection,
why recorded, cap held); never attach the whole place library.
Change = new version + registry bump, keep v1.
