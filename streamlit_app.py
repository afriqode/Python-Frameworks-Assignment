import streamlit_app as st
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent
CLEANED = ROOT / "metadata_cleaned.csv"

st.set_page_config(layout="wide", page_title="CORD-19 metadata explorer")

st.title("CORD-19 metadata — Explorer")
st.write("Load cleaned metadata.csv and interactively explore basic analyses.")

if not CLEANED.exists():
    st.error(f"Cleaned file not found: {CLEANED}. Run frameworks_assignment.py first to create it.")
else:
    df = pd.read_csv(CLEANED, low_memory=False)
    st.sidebar.header("Filters")
    years = df["year"].dropna().unique().tolist() if "year" in df.columns else []
    years = sorted([int(y) for y in years if not pd.isna(y)])
    year_sel = st.sidebar.slider("Year range", min_value=min(years) if years else 0, max_value=max(years) if years else 0, value=(min(years) if years else 0, max(years) if years else 0))
    journal_choices = df["journal"].replace("", pd.NA).dropna().value_counts().head(50).index.tolist() if "journal" in df.columns else []
    journal_sel = st.sidebar.multiselect("Journals (top 50)", journal_choices, default=journal_choices[:5])

    # apply filters
    if years:
        df = df[df["year"].between(year_sel[0], year_sel[1])]
    if journal_sel:
        df = df[df["journal"].isin(journal_sel)]

    st.header("Sample of data")
    st.dataframe(df.head(100))

    st.header("Publications by year")
    if "year" in df.columns:
        pubs = df["year"].dropna().astype(int).value_counts().sort_index()
        fig, ax = plt.subplots()
        sns.lineplot(x=pubs.index, y=pubs.values, marker="o", ax=ax)
        ax.set_xlabel("Year")
        ax.set_ylabel("Count")
        st.pyplot(fig)

    st.header("Top journals")
    if "journal" in df.columns:
        top_j = df["journal"].replace("", pd.NA).dropna().value_counts().head(20)
        fig, ax = plt.subplots(figsize=(8,6))
        sns.barplot(y=top_j.index, x=top_j.values, ax=ax)
        st.pyplot(fig)

    st.header("Title word frequencies (top 30)")
    if "title" in df.columns:
        from collections import Counter
        import re
        stopwords = {"the","and","of","in","to","for","on","with","a","an"}
        words = Counter()
        for t in df["title"].dropna().astype(str):
            toks = re.findall(r"[A-Za-z']{2,}", t.lower())
            for w in toks:
                if w in stopwords:
                    continue
                words[w] += 1
        top = words.most_common(30)
        st.table(pd.DataFrame(top, columns=["word","count"]))