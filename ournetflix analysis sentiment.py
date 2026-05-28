# Netflix Review Mining System with Modern GUI Interface

from google_play_scraper import reviews, Sort
import pandas as pd
from textblob import TextBlob
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import nltk
import warnings
warnings.filterwarnings('ignore')

# Download required NLTK data
try:
    nltk.data.find('corpora/brown')
except LookupError:
    nltk.download('brown', quiet=True)


# ==========================================
# SENTIMENT ANALYSIS FUNCTION
# ==========================================

def get_sentiment(text):
    try:
        analysis = TextBlob(str(text))
        polarity = analysis.sentiment.polarity

        if polarity > 0.1:
            return "Positive"
        elif polarity < -0.1:
            return "Negative"
        else:
            return "Neutral"
    except:
        return "Neutral"


# ==========================================
# RECOMMENDATION FUNCTION
# ==========================================

def generate_recommendation(review):

    review = str(review).lower()

    if "crash" in review or "bug" in review:
        return "Improve app stability and fix software bugs"

    elif "slow" in review or "lag" in review:
        return "Optimize app performance and reduce loading time"

    elif "login" in review or "sign in" in review:
        return "Improve login and authentication system"

    elif "ads" in review:
        return "Reduce advertisement frequency"

    elif "dark mode" in review:
        return "Add dark mode feature"

    elif "notification" in review:
        return "Fix notification system"

    elif "payment" in review or "subscription" in review:
        return "Improve payment and subscription services"

    elif "love" in review or "good" in review:
        return "Maintain current user experience"

    else:
        return "Monitor customer feedback for future improvements"


# ==========================================
# MAIN ANALYSIS FUNCTION
# ==========================================

def analyze_reviews():
    """Run analysis in a separate thread to prevent GUI freezing"""
    thread = threading.Thread(target=_analyze_reviews_background)
    thread.daemon = True
    thread.start()


def _analyze_reviews_background():
    """Background thread for analysis"""
    try:
        status_label.config(text="Collecting reviews...", fg="#FF6B35")
        progress_bar.start()
        root.update()

        # Collect reviews
        result, _ = reviews(
            'com.netflix.mediaclient',
            lang='en',
            country='us',
            sort=Sort.NEWEST,
            count=200
        )

        df = pd.DataFrame(result)
        df = df[['content', 'score', 'at']]

        # Sentiment Analysis
        status_label.config(text="Analyzing sentiments...")
        root.update()

        df['sentiment'] = df['content'].apply(get_sentiment)

        # Recommendations
        status_label.config(text="Generating recommendations...")
        root.update()

        df['recommendation'] = df['content'].apply(generate_recommendation)

        # Clear previous results
        for item in tree.get_children():
            tree.delete(item)

        # Display first 20 rows with colors
        for index, row in df.head(20).iterrows():
            sentiment = row['sentiment']
            tag = f"sentiment_{sentiment.lower()}"
            tree.insert('', tk.END, values=(
                row['sentiment'],
                row['recommendation']
            ), tags=(tag,))

        # Sentiment counts
        sentiment_counts = df['sentiment'].value_counts()

        positive = sentiment_counts.get('Positive', 0)
        negative = sentiment_counts.get('Negative', 0)
        neutral = sentiment_counts.get('Neutral', 0)

        summary_label.config(
            text=f"✓ Positive: {positive}  |  ✗ Negative: {negative}  |  = Neutral: {neutral}",
            fg="#2D6E3E"
        )

        # Save results
        df.to_csv('netflix_sentiment_results.csv', index=False)

        progress_bar.stop()
        status_label.config(text="✓ Analysis Complete!", fg="#2D6E3E")

        # Bar chart
        fig, ax = plt.subplots(figsize=(10, 6))
        sentiment_counts.plot(kind='bar', ax=ax, color=['#2D6E3E', '#DC2626', '#888888'])
        ax.set_title("Netflix App Sentiment Analysis", fontsize=14, fontweight='bold')
        ax.set_xlabel("Sentiment", fontsize=12)
        ax.set_ylabel("Number of Reviews", fontsize=12)
        ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
        plt.tight_layout()
        plt.show()

        messagebox.showinfo(
            "Success",
            "Analysis completed successfully!\n\nResults saved as:\nnetflix_sentiment_results.csv"
        )

    except Exception as e:
        progress_bar.stop()
        status_label.config(text="✗ Error during analysis", fg="#DC2626")
        messagebox.showerror("Error", f"An error occurred:\n\n{str(e)}\n\nMake sure you have internet connection and try again.")


# ==========================================
# GUI INTERFACE - MODERN DESIGN
# ==========================================

# Configure tkinter style
style = ttk.Style()
style.theme_use('clam')

# Colors
PRIMARY_COLOR = "#E50914"  # Netflix Red
SECONDARY_COLOR = "#221F1F"  # Netflix Dark
ACCENT_COLOR = "#2D6E3E"  # Forest Green
BG_COLOR = "#F5F5F5"
TEXT_COLOR = "#333333"

# Configure styles
style.configure("Title.TLabel", font=("Segoe UI", 24, "bold"), background=BG_COLOR, foreground=PRIMARY_COLOR)
style.configure("Heading.TLabel", font=("Segoe UI", 11, "bold"), background=BG_COLOR, foreground=TEXT_COLOR)
style.configure("Normal.TLabel", font=("Segoe UI", 10), background=BG_COLOR, foreground=TEXT_COLOR)
style.configure("Status.TLabel", font=("Segoe UI", 10), background=BG_COLOR, foreground="#888888")
style.configure("Summary.TLabel", font=("Segoe UI", 11, "bold"), background=BG_COLOR, foreground="green")

style.configure("Accent.TButton", font=("Segoe UI", 11, "bold"))
style.map("Accent.TButton",
    background=[('pressed', ACCENT_COLOR), ('active', PRIMARY_COLOR)])

# Root window
root = tk.Tk()
root.title("Netflix Review Mining System")
root.geometry("1000x700")
root.configure(bg=BG_COLOR)
root.resizable(True, True)

# ========== HEADER SECTION ==========
header_frame = tk.Frame(root, bg=SECONDARY_COLOR, height=80)
header_frame.pack(fill=tk.X, side=tk.TOP)
header_frame.pack_propagate(False)

title_label = tk.Label(
    header_frame,
    text="🎬 Netflix Review Mining & Analysis",
    font=("Segoe UI", 20, "bold"),
    bg=SECONDARY_COLOR,
    fg=PRIMARY_COLOR
)
title_label.pack(pady=15)

subtitle_label = tk.Label(
    header_frame,
    text="Real-time sentiment analysis and recommendations from Google Play reviews",
    font=("Segoe UI", 9),
    bg=SECONDARY_COLOR,
    fg="#CCCCCC"
)
subtitle_label.pack()

# ========== MAIN CONTENT FRAME ==========
main_frame = tk.Frame(root, bg=BG_COLOR)
main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

# ========== CONTROL PANEL ==========
control_frame = tk.Frame(main_frame, bg=BG_COLOR)
control_frame.pack(fill=tk.X, pady=(0, 20))

analyze_button = tk.Button(
    control_frame,
    text="▶ Start Analysis",
    font=("Segoe UI", 12, "bold"),
    command=analyze_reviews,
    bg=PRIMARY_COLOR,
    fg="white",
    padx=30,
    pady=10,
    relief=tk.FLAT,
    cursor="hand2"
)
analyze_button.pack(side=tk.LEFT)

# ========== STATUS SECTION ==========
status_frame = tk.Frame(main_frame, bg="white", relief=tk.FLAT, bd=1)
status_frame.pack(fill=tk.X, pady=(0, 15))

status_label = tk.Label(
    status_frame,
    text="Ready to analyze Netflix reviews...",
    font=("Segoe UI", 10),
    bg="white",
    fg="#888888",
    anchor="w",
    padx=15,
    pady=8
)
status_label.pack(fill=tk.X)

progress_bar = ttk.Progressbar(
    status_frame,
    mode='indeterminate',
    length=400,
    style="TProgressbar"
)
progress_bar.pack(fill=tk.X, padx=15, pady=(0, 10))

# ========== SUMMARY SECTION ==========
summary_frame = tk.Frame(main_frame, bg="white", relief=tk.FLAT, bd=1)
summary_frame.pack(fill=tk.X, pady=(0, 15))

summary_title = tk.Label(
    summary_frame,
    text="Analysis Results Summary",
    font=("Segoe UI", 11, "bold"),
    bg="white",
    fg=TEXT_COLOR,
    anchor="w",
    padx=15
)
summary_title.pack(fill=tk.X, pady=(10, 5))

summary_label = tk.Label(
    summary_frame,
    text="No analysis yet",
    font=("Segoe UI", 10, "bold"),
    bg="white",
    fg="#888888",
    anchor="w",
    padx=15
)
summary_label.pack(fill=tk.X, pady=(0, 10))

# ========== TABLE SECTION ==========
table_frame = tk.Frame(main_frame, bg=BG_COLOR)
table_frame.pack(fill=tk.BOTH, expand=True)

table_title = tk.Label(
    table_frame,
    text="Review Analysis (Latest 20)",
    font=("Segoe UI", 11, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR,
    anchor="w"
)
table_title.pack(fill=tk.X, pady=(0, 10))

# Create treeview with custom styling
columns = ('Sentiment', 'Recommendation')
tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)

# Configure column headings
tree.heading('Sentiment', text='Sentiment')
tree.heading('Recommendation', text='Recommendation')
tree.column('Sentiment', width=120, anchor='center')
tree.column('Recommendation', width=400, anchor='w')

# Configure tags for color coding
tree.tag_configure('sentiment_positive', foreground='#2D6E3E', font=("Segoe UI", 10, "bold"))
tree.tag_configure('sentiment_negative', foreground='#DC2626', font=("Segoe UI", 10, "bold"))
tree.tag_configure('sentiment_neutral', foreground='#888888', font=("Segoe UI", 10))

# Add scrollbar
scrollbar = ttk.Scrollbar(table_frame, orient='vertical', command=tree.yview)
tree.configure(yscroll=scrollbar.set)

tree.pack(side='left', fill=tk.BOTH, expand=True)
scrollbar.pack(side='right', fill='y')

# ========== FOOTER ==========
footer_frame = tk.Frame(root, bg=SECONDARY_COLOR, height=40)
footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
footer_frame.pack_propagate(False)

footer_label = tk.Label(
    footer_frame,
    text="Results saved to: netflix_sentiment_results.csv | Powered by Google Play Scraper",
    font=("Segoe UI", 9),
    bg=SECONDARY_COLOR,
    fg="#888888"
)
footer_label.pack(pady=10)

# Run App
root.mainloop()

