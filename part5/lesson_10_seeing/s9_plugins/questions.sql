-- Which tool failed most often in the last seven days?
-- For BigQuery. Put in your own project and dataset.
SELECT tool_name, COUNT(*) AS failed,
       COUNT(DISTINCT session_id) AS chats
FROM `my-project.staydesk.v_tool_error`
WHERE timestamp > TIMESTAMP_SUB(
        CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY tool_name
ORDER BY failed DESC;
