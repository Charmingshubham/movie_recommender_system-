import pandas as pd
import numpy as np
import streamlit as st
import pickle as pkl
import requests

#load precomputed data
movies_dict = pkl.load(open('movies_dict.pkl','rb')) #dictionary of movies
similarity = pkl.load(open('similarity.pkl','rb'))

#convert movies dict to dataframe
movies = pd.DataFrame(movies_dict)

# TMDb API Key (Replace with your own)
API_KEY = "413bc70f34f724b5a02ccf5c08d921dd"


# Function to fetch movie poster
def get_movie_poster(movie_name):
    search_url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_name}"
    response = requests.get(search_url).json()

    if response['results']:
        movie_id = response['results'][0]['id']
        movie_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
        movie_details = requests.get(movie_url).json()

        poster_path = movie_details.get('poster_path', '')
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
    return "https://via.placeholder.com/200x300?text=No+Image"  # Placeholder if no image


#funtction to reccomend movies
def recommend(movie):
    movie_index = movies[movies['title']==movie].index[0]
    distance = similarity[movie_index]
    movie_list = sorted(enumerate(distance),reverse=True,key=lambda x:x[1])[1:6]

    recommendations = []
    posters = []
    for i in movie_list:
        movie_title = movies.iloc[i[0]].title
        recommendations.append(movies.iloc[i[0]].title)
        posters.append(get_movie_poster(movie_title))
    return recommendations, posters

# Streamlit UI
st.title('🎬 Movie Recommendation System')

selected_movie_name = st.selectbox("Choose a movie:", movies['title'].values)
if st.button("Recommend"):
    recommended_movies, movie_posters = recommend(selected_movie_name)

    # Display movies with posters in a grid
    cols = st.columns(5)  # Create 5 columns for 5 recommendations
    for idx, col in enumerate(cols):
        with col:
            st.image(movie_posters[idx], width=150)
            st.write(recommended_movies[idx])
