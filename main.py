# import re
# from gensim.models import FastText
# from gensim.test.utils import datapath

# import random

# corpus_file = 'articles_and_bible.txt'
# corpus = []

# with open(corpus_file, 'r', encoding='utf-8') as f:
#     lines = f.readlines()


# random.shuffle(lines)
# lines = [line.strip().lower() for line in lines if line.strip()]

# tokenized_corpus = []

# for line in lines:
#     if line.strip():
#         tokens = re.findall(r'[\w-]+|[^\w\s]', line.strip().lower())
#         tokenized_corpus.append(tokens)

# # vector_size=100:  The number of dimensions (100 is good for small data)
# # window=5:         Look 5 words to the left and right for context
# # min_count=1:      Don't ignore rare words
# # epochs=10:        Read the news site 10 times to learn better
# model = FastText(sentences=tokenized_corpus, vector_size=100, window=5, min_count=2, epochs=20, sg=1)
# model.save("tarifit.bin")
# print("✅ Model trained!")

from gensim.models import FastText
model = FastText.load("tarifit.bin")

while True:
    word = input("Enter a word to get its vector (or 'exit' to quit): ").strip().lower()
    if word == 'exit':
        break
    if word in model.wv:
        for similar_word, score in model.wv.most_similar(word, topn=10):
            print(f"- {similar_word}: {score:.2f}")
    else:
        print("Word '{}' not found in vocabulary.".format(word))

    
