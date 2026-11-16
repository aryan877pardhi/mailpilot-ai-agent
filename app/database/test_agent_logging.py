from app.database.email_repository import save_agent_log

email_id = 3

save_agent_log(
    email_id=email_id,
    agent_name="supervisor_test",
    status="completed",
    output_summary="Testing new agent logging integration"
)

save_agent_log(
    email_id=email_id,
    agent_name="response_generator_test",
    status="completed",
    output_summary="Testing response generator logging"
)

print("Agent logging test completed successfully!")