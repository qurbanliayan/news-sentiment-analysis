
import streamlit as st
import pandas as pd
import feedparser
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

st.set_page_config(
    page_title="News Sentiment Analysis",
    page_icon="📰"
)

st.title("📰 News Sentiment Analysis")
st.write("Analyze news from international news sources.")

analyzer = SentimentIntensityAnalyzer()

news_sources = {
    "BBC News": "https://feeds.bbci.co.uk/news/rss.xml",
    "The Guardian": "https://www.theguardian.com/world/rss",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml"
}

@st.cache_data(ttl=600)
def collect_news():

    news_list = []

    for source, url in news_sources.items():

        feed = feedparser.parse(url)

        for entry in feed.entries:

            title = entry.get("title", "")
            description = entry.get("summary", "")
            link = entry.get("link", "")

            text = title + " " + description

            score = analyzer.polarity_scores(text)["compound"]

            if score >= 0.05:
                sentiment = "Positive"
            elif score <= -0.05:
                sentiment = "Negative"
            else:
                sentiment = "Neutral"

            news_list.append({
                "Source": source,
                "Title": title,
                "Sentiment_Score": score,
                "Sentiment": sentiment,
                "Link": link
            })

    df = pd.DataFrame(news_list)

    if not df.empty:
        df = df.drop_duplicates(subset=["Link"])

    return df


with st.spinner("Collecting and analyzing news..."):

    df = collect_news()

if not df.empty:

    st.success("News analysis completed!")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Positive",
        len(df[df["Sentiment"] == "Positive"])
    )

    col2.metric(
        "Negative",
        len(df[df["Sentiment"] == "Negative"])
    )

    col3.metric(
        "Neutral",
        len(df[df["Sentiment"] == "Neutral"])
    )

    st.subheader("News Articles")

    for _, row in df.iterrows():

        if row["Sentiment"] == "Positive":
            st.success("POSITIVE")

        elif row["Sentiment"] == "Negative":
            st.error("NEGATIVE")

        else:
            st.info("NEUTRAL")

        st.write("**" + row["Title"] + "**")
        st.write("Source:", row["Source"])
        st.write("Sentiment Score:", round(row["Sentiment_Score"], 4))
        st.markdown(f"[Read Full Article]({row['Link']})")

        st.divider()

    st.write("Total News:", len(df))

else:
    st.warning("No news articles were collected.")

st.caption("News automatically refreshes every 10 minutes.")
