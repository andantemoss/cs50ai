from heredity import normalize

people = ["john", "kenny"]

probabilities = {
    person: {
        "gene": {
            2: 0,
            1: 0,
            0: 0
        },
        "trait": {
            True: 0,
            False: 0
        }
    }
    for person in people
}


print(probabilities)

# {'john': {'gene': {2: 0, 1: 0, 0: 0}, 'trait': {True: 0, False: 0}}, 'kenny': {'gene': {2: 0, 1: 0, 0: 0}, 'trait': {True: 0, False: 0}}}

probabilities['john']['gene'][2] += 0.33
probabilities['john']['gene'][1] += 0.43

print(probabilities)
normalize(probabilities)
print(probabilities)

people = {
  'Harry': {'name': 'Harry', 'mother': 'Lily', 'father': 'James', 'trait': None},
  'James': {'name': 'James', 'mother': None, 'father': None, 'trait': True},
  'Lily': {'name': 'Lily', 'mother': None, 'father': None, 'trait': False}
}