
def initialize_patient_state(case: dict) -> dict:
    """
    Membuat initial state dari patient profile.
    """
    return case["initial_state"].copy()


def clamp(value: float, minimum: float = 0, maximum: float = 100):
    """
    Membatasi nilai agar tetap dalam rentang 0-100.
    """
    return max(minimum, min(value, maximum))


def update_patient_state(
    case: dict,
    current_state: dict,
    response_type: str
) -> dict:
    """
    Memperbarui state pasien berdasarkan kategori
    komunikasi mahasiswa.

    Semua perubahan merupakan heuristik simulasi,
    bukan pengukuran klinis.
    """

    transitions = case["state_model"]["transitions"]

    allowed_types = set(transitions.keys()) | {"neutral"}

    if response_type not in allowed_types:
        raise ValueError(
            f"Unknown response type: {response_type}"
        )

    initial_state = case["initial_state"]

    if set(current_state) != set(initial_state):
        raise ValueError("Patient state schema mismatch")

    changes = transitions.get(response_type, {})

    updated_state = {}

    for key, current_value in current_state.items():
        change = changes.get(key, 0)

        updated_state[key] = clamp(
            current_value + change
        )

    return updated_state


def get_state_changes(
    previous_state: dict,
    updated_state: dict
) -> dict:
    """
    Menghitung perubahan state setelah interaksi.
    """
    return {
        key: updated_state[key] - previous_state[key]
        for key in previous_state
    }
