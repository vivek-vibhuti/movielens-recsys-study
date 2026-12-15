# Group Presentation Script — Slides 9 & 10 (Models Explained)

**Speaker:** Vivek Vibhuti · **Slides:** 9 (Classical) and 10 (Deep)
**Suggested timing:** ~3 min for slide 9, ~3 min for slide 10, ~30 s closing.

> How to read HR@10 aloud: "HR at 10 of 0.0584" means *for about 6 out of
> every 100 users, the movie they actually watched next appeared somewhere in
> our top-10 list.* Higher is better.

---

## SLIDE 9 — Classical Models Explained

**[Opening]**
"Thank you. Now I'll take you through the nine models we trained. This slide
covers the six classical ones, and the next slide covers the three deep
learning models. For each model I'll say what it does, how it works, and what
score it got. The score we show is HR@10, that is, how often the hidden movie
appeared in the model's top-10 list."

**1. Popularity (baseline)**
"The simplest baseline: it just recommends the globally most-watched movies to
everyone. There is no personalisation at all. It's like handing everybody the
same box-office top-10. It scores HR@10 of 0.0584, roughly six percent. That's
the floor every real model has to beat."

**2. User-KNN (k = 20)**
"User-KNN is a neighbourhood method. It finds the twenty users whose taste is
most similar to yours, and recommends what those users liked. My example: if
Asha and Ravi both liked *Heat* and *Fargo*, then Ravi's other likes are
suggested to Asha. It scores 0.0945, about nine and a half percent, which is
already a big jump over popularity."

**3. Item-KNN (k = 200)**
"Item-KNN flips the idea. Instead of similar users, we look at similar movies:
movies that were liked by the same people. So if fans of *Toy Story* also liked
*Aladdin*, we suggest *Aladdin*. It scores 0.0743. Interestingly it's a bit
below User-KNN, even with 200 neighbours. In a sparse dataset like MovieLens,
user similarity seems to carry a bit more signal than item similarity."

**4. SVD (rank 32)**
"SVD is a matrix factorisation method. We compress the whole user-movie matrix
into just 32 hidden 'taste' factors. Each user becomes a vector of taste, each
movie becomes a vector of traits, and the score is the dot product of the two.
You can think of one factor as 'action versus romance'. It scores 0.0892. So a
compact latent representation beats both neighbourhood models."

**5. Hybrid (α = 0.25)**
"The Hybrid simply blends the Item-KNN and SVD score lists. The idea is to
combine local similarity with global taste factors. My example: a movie ranked
middling by both can beat a movie ranked high by only one of them. It scores
0.0892, basically the same as SVD here, which tells us the blend didn't add much
on this dataset."

**6. ALS (implicit MF, 12 iterations)**
"ALS is the last classical model. It's also matrix factorisation, but built for
implicit feedback. It alternates between solving the user factors and the movie
factors, and it uses confidence weights: a like is a strong signal, while a
missing rating means 'unknown', not 'disliked'. That last point is important,
because most of the matrix is missing. Across three seeds it scores 0.0888,
about nine percent."

**[Closing slide 9]**
"So to summarise this slide: popularity is the floor at 5.8 percent, the
neighbourhood and factorisation models sit around seven to nine and a half
percent, and User-KNN is the surprise winner among the classical models."

---

## SLIDE 10 — Deep Learning Models Explained

**[Opening]**
"Now the three deep models. Here I show three numbers per model: HR@10, NDCG,
and catalogue coverage. NDCG also rewards ranking the hidden movie *higher*, not
just putting it in the top-10. Coverage is the share of the whole catalogue the
model ever recommends, so higher means more variety."

**7. SASRec (sequential, self-attention)**
"SASRec looks at the user's recent movie sequence, in order, and uses
self-attention to decide which earlier movies matter most for predicting the
next one. My example: after *Alien* and *Aliens*, it expects a sequel or another
sci-fi film. It's our best model: HR@10 0.1316, NDCG 0.0579, coverage 0.54.
That's over 13 percent, more than double the popularity baseline, and it also
has the widest coverage of the models shown here."

**8. BERT4Rec (sequential, bidirectional)**
"BERT4Rec uses the same Transformer idea but bidirectional. It hides a movie in
the sequence, a mask token, and learns to fill it in using context from both the
left and the right. For example, *Toy Story*, a mask, *Toy Story 2* points to a
family animation. It scores HR@10 0.1139, NDCG 0.0557, coverage 0.37. Slightly
below SASRec, but still far above the classical models."

**9. LightGCN (graph convolution)**
"Finally, LightGCN. It treats users and movies as a graph, and spreads
information along the 'liked' links to learn embeddings. Think of it as
messages travelling between users and the movies they watched. It scores HR@10
0.1001, NDCG 0.0491, but look at the coverage: just 0.08, about eight percent.

**[Closing slide 10]**
"And that last number is the key insight of the whole project. LightGCN is
accurate, but it only ever recommends eight percent of the catalogue. Popular
movies have many links, so they dominate the lists. That's exactly the
popularity bias we set out to study, and on the next slides we show our
debiasing re-ranker that recovers coverage without sacrificing accuracy."

---

## Handy numbers to remember (one line each)
- Popularity 5.8% · User-KNN 9.5% · Item-KNN 7.4% · SVD 8.9% · Hybrid 8.9% · ALS 8.9%
- SASRec 13.2% (best) · BERT4Rec 11.4% · LightGCN 10.0% but only 8% coverage
