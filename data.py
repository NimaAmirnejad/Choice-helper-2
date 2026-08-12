QUESTIONS = [

# Openness
{"text": "I often stay up late because I fell down a \"rabbit hole\" learning about a completely new, obscure topic.",
"trait": "O",
"reverse": False},

{"text": "I am drawn to platforms or features that constantly surprise me with unfamiliar content, rather than those showing me things I already know I like.",
"trait": "O",
"reverse": False},

{"text": "I strongly prefer seeing content about topics I am already familiar with, rather than discovering completely new ideas.",
"trait": "O",
"reverse": True},

# Conscientiousness
{"text": "I primarily use online platforms as structured tools to achieve specific, pre-planned goals.",
"trait": "C",
"reverse": False},

{"text": "I frequently open an app meaning to check one specific thing, only to realize an hour has passed in mindless scrolling.",
"trait": "C",
"reverse": True},

{"text": "My social media usage is generally impulsive and unpredictable, rather than a planned part of my daily routine.",
"trait": "C",
"reverse": True},

# Extraversion
{"text": "I frequently post content online specifically to generate comments and visible engagement.",
"trait": "E",
"reverse": False},

{"text": "I feel energized by jumping into busy, public comment sections or live chats where lots of people are interacting at once.",
"trait": "E",
"reverse": False},

{"text": "I heavily prefer to observe, read, and learn online anonymously without anyone knowing I am there.",
"trait": "E",
"reverse": True},

# Agreeableness
{"text": "I regularly go out of my way to leave supportive comments on other people's posts.",
"trait": "A",
"reverse": False},

{"text": "I enjoy the thrill of getting into heated debates with others online.",
"trait": "A",
"reverse": True},

{"text": "I am quick to unfollow, block, or argue with someone if they post an opinion or article that I believe is factually incorrect.",
"trait": "A",
"reverse": True},

# Neuroticism
{"text": "Checking my social media feeds often leaves me feeling anxious or inadequate.",
"trait": "N",
"reverse": False},

{"text": "I frequently consume online content to escape or numb my mind when I am feeling stressed in real life.",
"trait": "N",
"reverse": False},

{"text": "When I log off after a session of browsing, I generally feel calm and emotionally stable.",
"trait": "N",
"reverse": True}]


PLATFORMS = {
    "TikTok": { 
        "O": 85, "C": 30, "E": 55, "A": 50, "N": 60,
        "rationale": "endless novelty and quick dopamine for the curious, impulsive browser" 
    },
    "LinkedIn": { 
        "O": 45, "C": 85, "E": 55, "A": 70, "N": 35,
        "rationale": "career-driven, disciplined professional networking" 
    },
    "YouTube": { 
        "O": 75, "C": 50, "E": 35, "A": 50, "N": 45,
        "rationale": "long-form education and deep rabbit holes for the solitary, curious mind" 
    },
    "Instagram": { 
        "O": 55, "C": 60, "E": 80, "A": 65, "N": 75,
        "rationale": "curated aesthetics and social signaling for the image-conscious networker" 
    },
    "X": { 
        "O": 70, "C": 35, "E": 75, "A": 25, "N": 80,
        "rationale": "rapid-fire debate and real-time news for the argumentative, public broadcaster" 
    },
    "Reddit": { 
        "O": 80, "C": 50, "E": 25, "A": 40, "N": 60,
        "rationale": "anonymous, niche information exchange for the introverted analytical thinker" 
    },
    "Pinterest": { 
        "O": 75, "C": 85, "E": 25, "A": 70, "N": 25,
        "rationale": "visual organization and future planning for the solitary, structured creative" 
    },
    "Facebook": { 
        "O": 35, "C": 65, "E": 70, "A": 55, "N": 50,
        "rationale": "maintaining established real-world ties and local community bonds" 
    }
}
