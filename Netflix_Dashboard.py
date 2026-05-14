import streamlit as st
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import seaborn as sns

st.markdown(
    """ <style>
    .dataframe tbody tr td {
    font-siz: 18px !important; }
    
    .dataframe thead tr th {
    font-size: 18px !important; }
    
    </style> """,
    unsafe_allow_html= True
)


st.set_page_config(layout="wide")
st.title(":red[Netflix Data Analysis Dashboard]")


df = pd.read_csv("mymoviedb.csv", lineterminator = "\n")
# Changing the data type of Release_Date column for extraction of year.
df["Release_Date"] = pd.to_datetime(df["Release_Date"])


# Now only extracting the year:
df["Release_Date"] = df["Release_Date"].dt.year
#df["Release_Date"].dtypes  # Now integer because only year is present thst is: 2022,2023.. so these are int

# Dropping Extra columns:
Extra = ["Overview", "Original_Language", "Poster_Url"]
df.drop(Extra, axis = 1, inplace = True)

# Categorizing data columns into 4 labels:
def categorize_column(df, column, labels):
   # Edges are made for the category / boundary of creating labels
    edges = [
        df[column].describe()["min"],
        df[column].describe()["25%"],
        df[column].describe()["50%"],
        df[column].describe()["75%"],
        df[column].describe()["max"]
    ]
  
    df[column] = pd.cut(df[column], edges, labels = labels, duplicates = "drop")
    return df

labels = ["Not_Popular", "Below_Avg", "Average", "Popular"]
categorize_column(df, "Vote_Average", labels)

# To check which category has how much counts?

df["Vote_Average"].value_counts()

print(df.isna().sum())
df.dropna(inplace = True)
print("After Dropping Null Values:")
df.isna().sum()

# We will split genre into a list and then explode our dataframe to have only one genre per row for each movie
df["Genre"] = df["Genre"].str.split(", ")  # Now datatype of genre is a list
df.head()

df = df.explode("Genre").reset_index(drop = True) # drop = True (Old Index is discarded)
df.head()

# Casting column into category:

df["Genre"] = df["Genre"].astype("category")

#df["Genre"].dtypes # Now all the genres have become categories 

df.nunique()

## Data Processing is completed ##


## STREAMLIT Started:

# Displaying Cleaned data on streamlit:

st.sidebar.header("Filters")

# Filter by Genre
selected_genres = st.sidebar.multiselect("Select Genres:", options=df["Genre"].unique(), default=df["Genre"].unique())

# Filter by Year
selected_years = st.sidebar.slider("Select Release Year Range:", int(df["Release_Date"].min()), int(df["Release_Date"].max()), (int(df["Release_Date"].min()), int(df["Release_Date"].max())))

# Filter by Vote Category
selected_votes = st.sidebar.multiselect("Select Vote Category:", options=df["Vote_Average"].unique(), default=df["Vote_Average"].unique())

# Apply filters to df
filtered_df = df[
    (df["Genre"].isin(selected_genres)) &
    (df["Release_Date"].between(selected_years[0], selected_years[1])) &
    (df["Vote_Average"].isin(selected_votes))
]

st.subheader("Key Performance Indicators (KPIs)")

total_movies = filtered_df.shape[0]
most_popular_genre = filtered_df["Genre"].mode()[0]
highest_vote_movie = filtered_df.loc[filtered_df["Vote_Average"].idxmax()]["Title"]
most_film_year = filtered_df["Release_Date"].value_counts().idxmax()

col1, col2, col3, col4= st.columns(4)
col1.metric("Total Movies", total_movies)
col2.metric("Most Popular Genre", most_popular_genre)
col3.metric("Highest Vote Movie", highest_vote_movie)
col4.metric("Year with Most Movies", most_film_year)







st.header(":red[Cleaned Data Preview:]")
df.style.set_table_styles(
    [ { "selector": "td", "props":[("font-size", "100px")] } ]
)
st.dataframe(df.head(10))


Q1, Q2 = st.columns(2)
# Q1 What is the most frequent genre of movies released on netflix

with Q1:
    st.subheader(":red[Genre Frequency]")
    fig1, ax1 = plt.subplots(figsize = (6,4))
    red_palette = sns.color_palette("Reds", n_colors=3)
    sns.countplot(y="Genre", data = df, order=df["Genre"].value_counts().index, palette= red_palette, ax =ax1, )
    sns.set_style("white") 

    ax1.set_title("Graph for Genre Frequency")
    ax1.set_xlabel("Count")
    ax1.set_ylabel("Genre")
    

    st.pyplot(fig1)

# Pie Chart for genre frequency  in ax1[1]
genre_count = df["Genre"].value_counts()
with Q2:
    st.subheader(":red[Genre Frequency Pie Chart]")
    fig = px.pie(df, names="Genre",  color_discrete_sequence=px.colors.sequential.Reds)

    st.plotly_chart(fig, use_container_width=True)




# Q3 Which movie has the highest popularity AND What is its genre
st.subheader(":red[Most Popular Movie]")
st.write(df[df["Popularity"] == df["Popularity"].max()])

# Q4 Which movie got the lowest popularity and what is its genre

st.subheader(":red[Least Popular Movie]")
st.write(df[df["Popularity"] == df["Popularity"].min()])

# Q5  Which Year has the most filmed movies:

Q5, Q6 = st.columns(2)
with Q5:
    st.subheader(":red[Most filmed movies w.r.t Year]")
    fig3 , ax3 = plt.subplots(figsize = (7,4))

    movie_counts = df["Release_Date"].value_counts() # Shows which year has how much no. of movies
    ax3.hist(df["Release_Date"], bins = 15, color = "#DC462CE4", edgecolor = "#000000")
    ax3.set_title("Years with most filmed movies")
    st.pyplot(fig3)


# Q2 Which has highest votes in vote average column:

with Q6:
    st.subheader(":red[Highest Vote Average]")

    fig2, ax2 = plt.subplots(figsize = (8,5))
    sns.countplot(y="Vote_Average", data = df, stat="count", order=df["Vote_Average"].value_counts().index, color = "#DC462CE4",edgecolor = "#000000", ax =ax2 )
    ax2.set_title("Highest Votes")

    st.pyplot(fig2)


# No of releases per Year

st.subheader(":red[No Of Releases per Year:]")
movies_per_year = df["Release_Date"].value_counts()

st.line_chart(data =  movies_per_year, x =None, y = None, x_label="Release Year", color = "#DC462CE4")
