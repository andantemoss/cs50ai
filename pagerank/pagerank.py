import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """
    # raise NotImplementedError
    N = len(corpus)
    probability_dist = dict.fromkeys(list(corpus.keys()), 0)

    links = corpus[page]
    random_factor = (1 - damping_factor)/N

    for somepage in probability_dist:
        if len(links) > 0:
            probability_dist[somepage] += random_factor

            if somepage in links:
                # add only if page is linked
                probability_dist[somepage] += damping_factor/len(links)
            
        else: 
            # each page can be visited with equal probability 
            probability_dist[somepage] = 1/N
    
    return probability_dist
       
       
def sample_pagerank(corpus, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    # raise NotImplementedError
    page_ranks = dict.fromkeys(list(corpus.keys()), 0)

    # add first sample
    sample = random.choice(list(corpus.keys()))
    page_ranks[sample] += 1
    
    for j in range(n-1):
        probabilities = transition_model(corpus, sample, damping_factor)
        sample = random.choices(list(probabilities.keys()), weights=probabilities.values(), k=1)[0]
        page_ranks[sample] += 1
    
    page_ranks = {page_name: (page_rank/n) for page_name, page_rank in page_ranks.items()}
    
    return page_ranks


def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    # raise NotImplementedError
    N = len(corpus)
    initial_rank = 1/N

    starting_pagerank = dict.fromkeys(list(corpus.keys()), initial_rank)
    final_pagerank = dict.fromkeys(list(corpus.keys()), initial_rank)

    changed = True
    random_factor = (1 - damping_factor)/N

    while changed:
        changed = False

        for page in final_pagerank:
            surf_factor = 0

            for some_page in corpus:
                if page in corpus[some_page]: 
                    # linked to our page
                    surf_factor += starting_pagerank[some_page] / len(corpus[some_page])
                
                elif len(corpus[some_page]) == 0: 
                    # no linked pages
                    surf_factor += starting_pagerank[some_page] / N

            new_pagerank = random_factor + (damping_factor * surf_factor)
            final_pagerank[page] = new_pagerank
        
            if abs(final_pagerank[page] - starting_pagerank[page]) > 0.001:
                changed = True
        
        if changed == True:
            # modify existing one
            starting_pagerank = final_pagerank.copy()
    
    return final_pagerank


if __name__ == "__main__":
    main()
