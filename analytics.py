import pandas as pd
import matplotlib.pyplot as plt
from database import get_connection


def get_requests_df():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM requests ORDER BY id DESC", conn)
    conn.close()
    return df


def get_inventory_df():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM inventory ORDER BY category", conn)
    conn.close()
    return df


def plot_issues_chart(df):
    fig, ax = plt.subplots(figsize=(5, 2.8))
    counts = df["issue"].value_counts()
    counts.plot(kind="barh", ax=ax, color="#1f77b4")
    ax.set_xlabel("Number of Requests")
    ax.set_ylabel("")
    ax.set_title("Requests by Medical Issue", fontsize=11)
    plt.tight_layout()
    return fig