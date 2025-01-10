import csv
import itertools
import sys

PROBS = {

    # Unconditional probabilities for having gene
    "gene": {
        2: 0.01,
        1: 0.03,
        0: 0.96
    },

    "trait": {

        # Probability of trait given two copies of gene
        2: {
            True: 0.65,
            False: 0.35
        },

        # Probability of trait given one copy of gene
        1: {
            True: 0.56,
            False: 0.44
        },

        # Probability of trait given no gene
        0: {
            True: 0.01,
            False: 0.99
        }
    },

    # Mutation probability
    "mutation": 0.01
}


def main():

    # Check for proper usage
    if len(sys.argv) != 2:
        sys.exit("Usage: python heredity.py data.csv")
    people = load_data(sys.argv[1])

    # Keep track of gene and trait probabilities for each person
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

    # Loop over all sets of people who might have the trait
    names = set(people)
    for have_trait in powerset(names):

        # Check if current set of people violates known information
        fails_evidence = any(
            (people[person]["trait"] is not None and
             people[person]["trait"] != (person in have_trait))
            for person in names
        )
        if fails_evidence:
            continue

        # Loop over all sets of people who might have the gene
        for one_gene in powerset(names):
            for two_genes in powerset(names - one_gene):

                # Update probabilities with new joint probability
                p = joint_probability(people, one_gene, two_genes, have_trait)
                update(probabilities, one_gene, two_genes, have_trait, p)

    # Ensure probabilities sum to 1
    normalize(probabilities)

    # Print results
    for person in people:
        print(f"{person}:")
        for field in probabilities[person]:
            print(f"  {field.capitalize()}:")
            for value in probabilities[person][field]:
                p = probabilities[person][field][value]
                print(f"    {value}: {p:.4f}")


def load_data(filename):
    """
    Load gene and trait data from a file into a dictionary.
    File assumed to be a CSV containing fields name, mother, father, trait.
    mother, father must both be blank, or both be valid names in the CSV.
    trait should be 0 or 1 if trait is known, blank otherwise.
    """
    data = dict()
    with open(filename) as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["name"]
            data[name] = {
                "name": name,
                "mother": row["mother"] or None,
                "father": row["father"] or None,
                "trait": (True if row["trait"] == "1" else
                          False if row["trait"] == "0" else None)
            }
    return data


def powerset(s):
    """
    Return a list of all possible subsets of set s.
    """
    s = list(s)
    return [
        set(s) for s in itertools.chain.from_iterable(
            itertools.combinations(s, r) for r in range(len(s) + 1)
        )
    ]


def joint_probability(people, one_gene, two_genes, have_trait):
    """
    Compute and return a joint probability.

    The probability returned should be the probability that
        * everyone in set `one_gene` has one copy of the gene, and
        * everyone in set `two_genes` has two copies of the gene, and
        * everyone not in `one_gene` or `two_gene` does not have the gene, and
        * everyone in set `have_trait` has the trait, and
        * everyone not in set` have_trait` does not have the trait.
    """
    joint_probability = 1
    # raise NotImplementedError
    for person in people:
        num_affected_genes = 2 if person in two_genes else 1 if person in one_gene else 0

        inherit_prob = 1 * PROBS['trait'][num_affected_genes][person in have_trait]
        father, mother = people[person]['father'], people[person]['mother']

        if mother is None or father is None:
            # not inherited, spontaneous
            inherit_prob *= PROBS['gene'][num_affected_genes] 
        else:
            # inherited
            father_prob = 1-PROBS['mutation'] if father in two_genes else 0.5 if father in one_gene else PROBS['mutation']
            mother_prob = 1-PROBS['mutation'] if mother in two_genes else 0.5 if mother in one_gene else PROBS['mutation']

            if num_affected_genes == 0: 
                # none of the parents gave gene
                inherit_prob *= (1 - father_prob) * (1 - mother_prob)
            elif num_affected_genes == 1:
                # only 1 of the parents gave gene
                inherit_prob *= (1 - father_prob) * mother_prob + father_prob * (1 - mother_prob)
            else: 
                # 2 parents gave gene
                inherit_prob *= father_prob * mother_prob
        
        joint_probability *= inherit_prob
        
    return joint_probability


def update(probabilities, one_gene, two_genes, have_trait, p):
    """
    Add to `probabilities` a new joint probability `p`.
    Each person should have their "gene" and "trait" distributions updated.
    Which value for each distribution is updated depends on whether
    the person is in `have_gene` and `have_trait`, respectively.
    """
    # raise NotImplementedError
    for person in probabilities:
        if person in one_gene:
            probabilities[person]["gene"][1] += p
        elif person in two_genes:
            probabilities[person]["gene"][2] += p
        else:
            # no genes
            probabilities[person]["gene"][0] += p
        
        probabilities[person]["trait"][person in have_trait] += p
        

def normalize(probabilities):
    """
    Update `probabilities` such that each probability distribution
    is normalized (i.e., sums to 1, with relative proportions the same).
    """
    # raise NotImplementedError
    for person in probabilities:
        # normalise genes
        gene_probs = probabilities[person]['gene']
        total_gene_prob = gene_probs[2] + gene_probs[1] + gene_probs[0]
        
        scaling_factor = 1 / (total_gene_prob) if total_gene_prob != 0 else 1

        gene_probs[0] *= scaling_factor
        gene_probs[1] *= scaling_factor
        gene_probs[2] *= scaling_factor

        # normalise traits
        trait_probs = probabilities[person]['trait']
        total_trait_prob = trait_probs[True] + trait_probs[False]

        scaling_factor = 1 / (total_trait_prob) if total_trait_prob != 0 else 1
                
        trait_probs[True] *= scaling_factor
        trait_probs[False] *= scaling_factor


if __name__ == "__main__":
    main()
