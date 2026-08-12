import math
import data


def question_contribution(question, answer):
    """Return this answer's contribution to the trait, flipping it if the question is reverse."""
    # skill 4: if the question's "reverse" is True, return 6 - answer
    #          otherwise, return answer
    if question["reverse"]:
        flipped = 6 - answer
    else:
        flipped = answer
    return flipped

def user_score(answers):
    totals = {"O": [], "C": [], "E": [], "A": [], "N": []}

    for question, answer in zip(data.QUESTIONS, answers):
        contribution = question_contribution(question, answer)
        totals[question["trait"]].append(contribution)

    user = {}
    for trait, values in totals.items():
        average = sum(values) / len(values)
        user[trait] = (average - 1) / 4 * 100

    return user

def rank_platforms(user_profile):
    results = []
    for name, profile in data.PLATFORMS.items():
        squared_sum = 0
        for trait in user_profile:
            diff = user_profile[trait] -  profile[trait]
            squared_sum = squared_sum + diff * diff

        distance = math.sqrt(squared_sum)           
        results.append((distance, name))
    results.sort()
    return results


ARCHETYPES = {
    "OE": ("The Show Stopper", "You chase fresh ideas and crave an audience for them."),
    "OC": ("The Polymath", "Curious and collected — you learn deeply, then build."),
    "OA": ("The Idealist", "Open-hearted and open-minded, you dream in colour and act with warmth."),
    "ON": ("The Sensitive Dreamer", "Your imagination runs deep and so do your feelings."),
    "CE": ("The Goal-Getter", "Structured on the outside, social engine on the inside."),
    "CA": ("The Steady Companion", "Reliable, kind and quietly excellent."),
    "CN": ("The Anxious Achiever", "High standards, sharp mind, racing heart."),
    "EA": ("The People Magnet", "You light up a room and genuinely care who's in it."),
    "EN": ("The Passionate Voice", "You feel everything loudly and share it boldly."),
    "AN": ("The Empath", "You absorb the room's emotions and give warmth back."),
}

FALLBACK = {
    "O": ("The Curious Explorer", "You're pulled toward novelty, ideas and unexpected rabbit holes."),
    "C": ("The Calm Architect", "You turn chaos into structure and plans into progress."),
    "E": ("The Social Spark", "You recharge in the middle of the conversation, not outside it."),
    "A": ("The Warm Bridge", "You build harmony wherever you land."),
    "N": ("The Deep Feeler", "You experience the world vividly — the lows teach you, the highs move you."),
}

def personality_archetype(user_profile):
    """Return a (title, description) archetype based on the two strongest traits."""
    ordered = sorted(user_profile.items(), key=lambda item: item[1], reverse=True)
    top, second = ordered[0][0], ordered[1][0]
    pair = top + second
    if pair in ARCHETYPES:
        return ARCHETYPES[pair]
    return FALLBACK.get(top, ("The Balanced Mind", "A rich, layered personality that adapts to any feed."))


if __name__ == "__main__":
    answers = [3] * 15
    profile = user_score(answers)
    print("profile:", profile)
    for distance, name in rank_platforms(profile):
        print(f"{distance:7.1f}  {name}")





