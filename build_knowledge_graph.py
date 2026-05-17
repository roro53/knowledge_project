# path: build_knowledge_graph.py

import pandas as pd
from rdflib import Graph, Literal, RDF, RDFS, OWL, Namespace, URIRef, XSD
from rdflib.plugins.sparql import prepareQuery
import streamlit as st

# Step 1: Load cleaned data
movies_df = pd.read_csv("clean/movies_clean.csv")
ratings_df = pd.read_csv("clean/ratings_clean.csv")

# Step 2: Setup RDF Graph and Namespaces
g = Graph()
EX = Namespace("http://example.org/movies#")
g.bind("ex", EX)
g.bind("rdf", RDF)
g.bind("rdfs", RDFS)
g.bind("owl", OWL)
g.bind("xsd", XSD)

# Step 3: Define Ontology Classes
g.add((EX.Movie, RDF.type, OWL.Class))
g.add((EX.Genre, RDF.type, OWL.Class))
g.add((EX.User, RDF.type, OWL.Class))
g.add((EX.Rating, RDF.type, OWL.Class))

# Step 4: Define Ontology Properties
g.add((EX.hasTitle, RDF.type, OWL.DatatypeProperty))
g.add((EX.hasTitle, RDFS.domain, EX.Movie))
g.add((EX.hasTitle, RDFS.range, XSD.string))

g.add((EX.hasGenre, RDF.type, OWL.ObjectProperty))
g.add((EX.hasGenre, RDFS.domain, EX.Movie))
g.add((EX.hasGenre, RDFS.range, EX.Genre))

g.add((EX.ratedBy, RDF.type, OWL.ObjectProperty))
g.add((EX.ratedBy, RDFS.domain, EX.Rating))
g.add((EX.ratedBy, RDFS.range, EX.User))

g.add((EX.ratesMovie, RDF.type, OWL.ObjectProperty))
g.add((EX.ratesMovie, RDFS.domain, EX.Rating))
g.add((EX.ratesMovie, RDFS.range, EX.Movie))

g.add((EX.hasRatingValue, RDF.type, OWL.DatatypeProperty))
g.add((EX.hasRatingValue, RDFS.domain, EX.Rating))
g.add((EX.hasRatingValue, RDFS.range, XSD.float))

# Step 5: Add data from movies_clean.csv.
for _, row in movies_df.iterrows():
    movie_id = int(row['movieId'])
    title = row['title']
    genres = eval(row['genres']) if isinstance(row['genres'], str) else []

    movie_uri = EX[f"movie{movie_id}"]
    g.add((movie_uri, RDF.type, EX.Movie))
    g.add((movie_uri, EX.hasTitle, Literal(title, datatype=XSD.string)))

    for genre in genres:
        genre_uri = EX[genre.replace(" ", "_")]
        g.add((genre_uri, RDF.type, EX.Genre))
        g.add((movie_uri, EX.hasGenre, genre_uri))

# Step 6: Add data from ratings_clean.csv
for _, row in ratings_df.iterrows():
    user_id = int(row['userId'])
    movie_id = int(row['movieId'])
    rating_val = row['rating']
    rating_id = f"rating_{user_id}_{movie_id}"

    user_uri = EX[f"user{user_id}"]
    movie_uri = EX[f"movie{movie_id}"]
    rating_uri = EX[rating_id]

    g.add((user_uri, RDF.type, EX.User))
    g.add((rating_uri, RDF.type, EX.Rating))
    g.add((rating_uri, EX.ratedBy, user_uri))
    g.add((rating_uri, EX.ratesMovie, movie_uri))
    g.add((rating_uri, EX.hasRatingValue, Literal(rating_val, datatype=XSD.float)))

# Step 7: Serialize the RDF graph to a file
g.serialize(destination="movies_ontology.rdf", format="xml")

# Step 8: Streamlit interface
st.title("MovieLens Knowledge Graph Viewer")

user_ids = sorted([int(uid) for uid in ratings_df['userId'].unique().tolist()])
selected_user = int(st.selectbox("Select a user:", user_ids))

user_uri = EX[f"user{selected_user}"]

st.write("🔍 Checking if user URI exists in graph:", user_uri)
st.write("Total Triples in Graph:", len(g))

for s, p, o in g.triples((None, EX.ratedBy, user_uri)):
    st.write("✅ Found triple:", s, p, o)
    break

count = 0
for s, p, o in g:
    if "user" in str(o):
        st.write("👤", s, p, o)
        count += 1
        if count > 5:
            break

query = prepareQuery("""
PREFIX ex: <http://example.org/movies#>
SELECT ?title ?rating
WHERE {
  ?ratingInst a ex:Rating ;
              ex:ratedBy ?user ;
              ex:ratesMovie ?movie ;
              ex:hasRatingValue ?rating .
  ?movie ex:hasTitle ?title .
}
""")

results = list(g.query(query, initBindings={"user": user_uri}))

if results:
    st.subheader(f"Movies rated by user {selected_user}:")
    for title, rating in results:
        st.write(f"🎬 {title} — ⭐ {rating}")
else:
    st.warning("No ratings found for this user.")
