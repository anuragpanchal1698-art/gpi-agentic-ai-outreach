LOCATION_COORDS = {
    "rural bihar": (25.0961, 85.3131),
    "urban delhi": (28.7041, 77.1025),
    "rural up": (26.8467, 80.9462),
    "semi-urban maharashtra": (19.7515, 75.7139),
    "urban mumbai": (19.0760, 72.8777),
    "rural jharkhand": (23.6102, 85.2799),
    "semi-urban kerala": (10.8505, 76.2711),
    "urban hyderabad": (17.3850, 78.4867),
}

def get_coords(location):
    key = str(location).strip().lower()
    if key in LOCATION_COORDS:
        return LOCATION_COORDS[key]
    # fallback: rough center of India with slight random jitter
    import random
    return (22.9734 + random.uniform(-3, 3), 78.6569 + random.uniform(-5, 5))