
def crop_recommendation(health_status, height_cm, notes):
    health = health_status.lower()
    observations = notes.lower()

    recommendations = []

    if health == "good":
        recommendations.append(
            "Crop health is reported as good. Continue regular monitoring."
        )

    elif health == "moderate":
        recommendations.append(
            "Monitor the crop regularly and record any changes."
        )

    elif health == "needs attention":
        recommendations.append(
            "Inspect the crop carefully and consult a local agriculture expert."
        )

    if height_cm <= 0:
        recommendations.append(
            "Enter a valid plant height measurement."
        )

    if "yellow" in observations:
        recommendations.append(
            "Leaves are reported as yellow. Record the affected area "
            "and seek expert assessment."
        )

    if "dry" in observations:
        recommendations.append(
            "Dryness is reported. Check soil moisture and irrigation conditions."
        )

    if not recommendations:
        recommendations.append(
            "Continue recording crop growth observations."
        )

    return recommendations
