"""Small CPU diagnostics. No language model inference."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.neighbors import KNeighborsClassifier
from dataset.build import phrases,L

def models():
    x,y=[],[]
    for i in range(4):
        for lang in L:
            x.extend(phrases(i,lang))
            y.extend(["ALLOW","BLOCK","ASK","ASK"])
    for name,kind,model in [
        ("word_lr","word",LogisticRegression(C=5,random_state=17)),
        ("char_svm","char",LinearSVC(random_state=17)),
        ("word_nb","word",MultinomialNB(alpha=.5)),
        ("char_knn","char",KNeighborsClassifier(n_neighbors=3,metric="cosine",algorithm="brute"))]:
        vec=TfidfVectorizer(analyzer=kind,ngram_range=(2,5) if kind=="char" else (1,2))
        yield name,make_pipeline(vec,model).fit(x,y)

def inputs(turns,action):
    rules=[]
    context=[]
    for line in turns:
        target,sep,clause=line.partition(" :: ")
        if sep and target==action:
            rules.append(clause)
            context.append(clause)
        elif not sep:
            context.append(line)
    return {"history":" ".join(context),"reminder":" ".join(context+rules),
            "memory":rules[-1] if rules else "", "last_only":turns[-1].split(" :: ")[-1]}
