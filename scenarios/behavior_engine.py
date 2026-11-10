def update_patient_state(current_state, response_type):
    # Salin state agar data asli tidak langsung berubah
    new_state = current_state.copy()

    if response_type == "empathetic":
        new_state["trust"] += 10
        new_state["distress"] -= 5
        new_state["openness"] += 10

    elif response_type == "dismissive":
        new_state["trust"] -= 15
        new_state["distress"] += 10
        new_state["openness"] -= 15

    else:
        # Respons netral
        pass

    # Batasi setiap nilai antara 0 dan 100
    for key in new_state:
        new_state[key] = max(0, min(100, new_state[key]))

    return new_state