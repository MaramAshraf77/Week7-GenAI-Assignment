import json


def load_profile():

    with open("profile.json", "r", encoding="utf-8") as file:

        profile = json.load(file)

    return profile

if __name__ == "__main__":

    profile = load_profile()

    print(profile)
    print(profile["name"])
    print(profile["education"])
    print(profile["skills"])