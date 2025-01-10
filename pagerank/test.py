from pagerank import transition_model, sample_pagerank

corpus = {"1.html": {"2.html", "3.html"}, "2.html": {"3.html"}, "3.html": {"2.html"}}

print(transition_model(corpus=corpus, page="1.html", damping_factor=0.85))
print(transition_model(corpus={"1.html": {}, "2.html": {"3.html"}, "3.html": {"2.html"}}, page="1.html", damping_factor=0.85))
print(sample_pagerank(corpus=corpus, damping_factor=0.85, n=1000))