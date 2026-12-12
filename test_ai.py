
from backend.ai_agent import crop_recommendation

result = crop_recommendation(
    health_status="Moderate",
    height_cm=25,
    notes="Some leaves are yellow"
)

for item in result:
    print("-", item)
