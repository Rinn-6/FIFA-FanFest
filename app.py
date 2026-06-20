import streamlit as st
import pandas as pd
import plotly.express as px
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re

st.set_page_config(page_title="World Cup 2026 Analyzer", page_icon="⚽", layout="wide")
st.markdown("""
    <style>
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 700;
        color: #1e3a8a;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.95rem !important;
        color: #4b5563;
        font-weight: 600;
    }
    /* Simple styling helper for dashboard sections */
    .card-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("⚽ FIFA World Cup 2026: Analysis Dashboard")
st.markdown("This dashboard analyzes crowd sentiment and team Analysisn from  Youtube comments in real-time.")

# Load data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("data/worldcup_comments_sentiment.csv")

        if "sentiment_category" not in df.columns:
            analyzer = SentimentIntensityAnalyzer()
            df['sentiment_compound'] = df["comment"].astype(str).apply(lambda x: analyzer.polarity_scores(x) ["compound"])

            def categorize(score):
                if score >= 0.05: return "Positive"
                elif score <= -0.05: return "Negative"
                return "Neutral"
            df["sentiment_category"] = df["sentiment_compound"].apply(categorize)
        return df
    except FileNotFoundError:
        st.error("Could not find your csv file! Please check your file path.")
        return pd.DataFrame()
df = load_data()

# Mention detection
target_mentions = {
    "Messi": r'\bmessi\b|\bleo\b',
    'Ronaldo': r'\bronaldo\b|\bcr7\b',
    'Mbappe': r'\bmbappe\b|\bkylian\b',
    'Neymar': r'\bneymar\b|\bnjr\b',
    'Modric': r'\bmodric\b|\bluka\b',
    'Lewandowski': r'\blewandowski\b|\blewy\b',
    'Haaland': r'\bhaaland\b|\berling\b',
    'Vinicius Jr': r'\bvini\b|\bvinicius\b',
    'Bellingham': r'\bbellingham\b|\bjude\b',
    'De Bruyne': r'\bde bruyne\b|\bkdb\b',
    'Kane': r'\bkane\b|\bharry\b',
    'Salah': r'\bsalah\b|\bmo salah\b',
    #'Argentina': r'\bargentina\b|\bscaloni\b',
    #'USA': r'\busa\b|\bamerica\b|\bchristian pulisic\b',
    #'Mexico': r'\bmexico\b|\bel tri\b',
    #'Canada': r'\bcanada\b'
}

def extract_mentions(text):
    found = []
    text_lower = str(text).lower()
    for entity, pattern in target_mentions.items():
        if re.search(pattern, text_lower):
            found.append(entity)
    return found if found else ['No Specific Mention']

    
if not df.empty:
    df['mentions'] = df["comment"].apply(extract_mentions)
    df_exploded = df.explode('mentions')
    total_comments = len(df)
    positive_comments = (len(df[df["sentiment_category"] == "Positive"]) / total_comments) * 100 
    negative_comments = (len(df[df["sentiment_category"] == "Negative"]) / total_comments) * 100 

    with st.container(border=True):
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Comments Analyzed", f"{total_comments:,}")
        col2.metric("Positive Sentiment", f"{positive_comments:.1f}%", delta="Optimistic")
        col3.metric("Negative Sentiment", f"{negative_comments:.1f}%", delta="-Pessimistic", delta_color="inverse")

    st.markdown(" ")

    # Visualization
    col_pie, col_data, col_bar = st.columns(3)
    with col_pie:
        with st.container(border=True):
            st.markdown(" <div class='card-title'>Sentiment Distribution </div>", unsafe_allow_html=True)
            sentiment_counts = df["sentiment_category"].value_counts().reset_index()
            sentiment_counts.columns = ['Sentiment', 'Count']

            fig_pie = px.pie(sentiment_counts, values='Count', names='Sentiment', color_discrete_map={'Positive': '#2ecc71', 'Neutral': '#95a5a6', 'Negative': '#e74c3c'}, hole=0.4)
            fig_pie.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300)
            st.plotly_chart(fig_pie, width='stretch')

    with col_data:
        with st.container(border=True):
            st.markdown('<div clase="card-title">Filter & Explore Comments </div>', unsafe_allow_html=True)
            selected_sentiment = st.selectbox("Select a sentiment categor to view:",["All", "Positive", "Neutral", "Negative"])

            if selected_sentiment != "All":
                filtered_df = df[df['sentiment_category'] == selected_sentiment]
            else:
                filtered_df = df

            st.dataframe(
                filtered_df[['author', 'comment', 'likes']].head(50),
                width='stretch',
                hide_index=True
            )
            

    with col_bar:
        with st.container(border=True):
            st.markdown('<div class="card-title"> Most Mentioned Players </div>', unsafe_allow_html=True)
            mention_counts = df_exploded[df_exploded['mentions'] != "No Specific Mention"]['mentions'].value_counts().reset_index()
            mention_counts.columns = ['Entity', 'Mention Count']
        fig_bar = px.bar(
            mention_counts, x='Mention Count', y='Entity', orientation='h',
            labels={'Entity': "Players"}, color='Entity', template='plotly_white', #color_discrete_sequence=px.colors.qualitative.Safe
        )
        fig_bar.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300, showlegend=False)
        st.plotly_chart(fig_bar, width='stretch')
    
    st.markdown(" ")

    with st.container(border=True):
        st.markdown('<div class="card-title"> Sentiment Profile per Player </div>', unsafe_allow_html=True)
        mention_sentiment = df_exploded.groupby(["mentions", "sentiment_category"]).size().reset_index(name="Count")
        
    fig_stack = px.bar(
        mention_sentiment, x='mentions', y='Count', color='sentiment_category',
        title="Comparing Sentiment Volume Across Entities",
        labels={'mentions': 'Entity', 'Count': 'Number of Comments', 'sentiment_category': 'Sentiment'},
        color_discrete_map={'Positive': '#2ecc71', 'Neutral': '#95a5a6', 'Negative': '#e74c3c'},
        barmode='stack', template='plotly_white'
    )
    fig_stack.update_layout(margin=dict(t=20, b=20, l=10, r=10), height=350)
    st.plotly_chart(fig_stack, width='stretch')  

       
else:
    st.info("Please run your data collection pipeline to generate the CSV file.")