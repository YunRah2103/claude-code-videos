"""Frame ranges for the Rev A edit, shared by Blender and mastering."""
FPS = 30
FRAMES = 753
SHOTS = {
    # Seconds: 0, 1.6, 3.8, 5.7, 7.1, 8.9, 10.6, 12.2, 14.0, 16.4, 18.3, 20.0, 21.7.
    "walk": (0, 48, "hero", True),
    "hook": (48, 114, "hero", True),
    "lean": (114, 171, "cabin", True),
    "cabin": (171, 213, "cabin", False),
    "factory": (213, 267, "factory", True),
    "lineup": (267, 318, "factory", False),
    "orders": (318, 366, "orders", True),
    "phone": (366, 420, "phone", True),
    "price": (420, 492, "receipt", True),
    "receipt": (492, 549, "receipt", False),
    "departure": (549, 600, "hero", True),
    "front": (600, 651, "road", False),
    "rear": (651, FRAMES, "road", False),
}
