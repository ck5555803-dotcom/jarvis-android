"""
Survival Data Constants
Guide content aur emergency contacts (survival.py se split).
"""

SURVIVAL_GUIDES = {
    "natural_disasters": {
        "title": "Natural Disaster Survival",
        "sections": [
            {
                "topic": "Earthquake",
                "steps": [
                    "Drop, Cover, and Hold On",
                    "Stay under sturdy furniture",
                    "Stay away from windows and glass",
                    "Do not use elevators",
                    "Move to open area after shaking stops"
                ]
            },
            {
                "topic": "Flood",
                "steps": [
                    "Move to higher ground immediately",
                    "Do not walk through moving water",
                    "Turn off electricity at main switch",
                    "Take emergency kit with you",
                    "Listen to emergency broadcasts"
                ]
            },
            {
                "topic": "Cyclone/Hurricane",
                "steps": [
                    "Stay indoors, away from windows",
                    "Board up windows if possible",
                    "Stock up on food, water, medicines",
                    "Keep emergency kit ready",
                    "Follow evacuation orders"
                ]
            },
            {
                "topic": "Fire",
                "steps": [
                    "Stop, Drop, Roll if clothes catch fire",
                    "Crawl low under smoke",
                    "Check doors for heat before opening",
                    "Use stairs, not elevators",
                    "Call fire department from safe location"
                ]
            }
        ]
    },
    "medical_emergency": {
        "title": "Medical Emergency",
        "sections": [
            {
                "topic": "CPR",
                "steps": [
                    "Check if person is responsive",
                    "Call emergency services",
                    "Start chest compressions: 100-120 per minute",
                    "Push hard and fast in center of chest",
                    "Continue until help arrives"
                ]
            },
            {
                "topic": "Bleeding",
                "steps": [
                    "Apply direct pressure with clean cloth",
                    "Elevate injured area above heart",
                    "Do not remove embedded objects",
                    "Apply pressure bandage",
                    "Seek medical help immediately"
                ]
            },
            {
                "topic": "Choking",
                "steps": [
                    "Ask if person can speak or cough",
                    "If cannot speak, perform Heimlich maneuver",
                    "Stand behind person, wrap arms around waist",
                    "Make fist above navel, grasp with other hand",
                    "Perform quick upward abdominal thrusts"
                ]
            }
        ]
    },
    "shelter": {
        "title": "Emergency Shelter",
        "sections": [
            {
                "topic": "Shelter Building",
                "steps": [
                    "Find dry, elevated location",
                    "Use waterproof materials (tarpaulin, plastic)",
                    "Create multiple layers for insulation",
                    "Insulate from ground with leaves/branches",
                    "Make shelter visible to rescuers"
                ]
            },
            {
                "topic": "Water Collection",
                "steps": [
                    "Collect rainwater in clean containers",
                    "Melt snow if needed (boil first)",
                    "Find running water sources",
                    "Boil water before drinking",
                    "Use cloth filter for large particles"
                ]
            }
        ]
    },
    "navigation": {
        "title": "Navigation Without GPS",
        "sections": [
            {
                "topic": "Using Stars",
                "steps": [
                    "Find Polaris (North Star) for North direction",
                    "Sun rises in East, sets in West",
                    "Use Southern Cross for Southern Hemisphere",
                    "Follow landmarks as reference points"
                ]
            },
            {
                "topic": "Compass Alternatives",
                "steps": [
                    "Watch method: point hour hand at sun, halfway is South",
                    "Shadow stick method for East-West line",
                    "Moss grows on North side of trees (Northern Hemisphere)",
                    "Follow water flow downhill for civilization"
                ]
            }
        ]
    },
    "radiation": {
        "title": "Radiation Safety",
        "sections": [
            {
                "topic": "Radiation Protection",
                "steps": [
                    "Stay indoors, close windows and doors",
                    "Use thick barriers (concrete, earth, water)",
                    "Increase distance from radiation source",
                    "Minimize exposure time",
                    "Remove outer clothing if exposed"
                ]
            }
        ]
    },
    "doomsday": {
        "title": "Doomsday Preparedness",
        "sections": [
            {
                "topic": "Emergency Supplies",
                "steps": [
                    "Water: 4 liters per person per day for 3 days",
                    "Food: Non-perishable items, canned goods",
                    "Medical: First aid kit, medications",
                    "Power: Solar chargers, batteries",
                    "Documents: Digital and printed copies"
                ]
            }
        ]
    }
}

EMERGENCY_CONTACTS = {
    "india": {
        "emergency": "112",
        "police": "100",
        "fire": "101",
        "ambulance": "102",
        "disaster": "108",
        "women_helpline": "1091",
        "child_helpline": "1098"
    },
    "global": {
        "usa": "911",
        "uk": "999",
        "canada": "911",
        "australia": "000"
    }
}
