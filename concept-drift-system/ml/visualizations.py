import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set modern Seaborn style for "wow" factor
try:
    plt.style.use('seaborn-v0_8-darkgrid')
except:
    pass
sns.set_theme(style="whitegrid", context="talk")

def generate_visualizations():
    # Ensure data directory exists
    os.makedirs('../data', exist_ok=True)
    os.makedirs('data', exist_ok=True) # Just in case script is run from root
    
    out_dir = 'data' if os.path.exists('data') else '../data'

    # --- Generate Synthetic Data for Visuals ---
    np.random.seed(42)
    attempts = np.arange(1, 51)
    
    # S1 Data: A student experiencing concept drift
    # Accuracy starts high, drops around attempt 25
    accuracy = 0.85 - 0.5 * (1 / (1 + np.exp(-(attempts - 25) / 2))) + np.random.normal(0, 0.05, 50)
    accuracy = np.clip(accuracy, 0, 1)
    
    # Time taken starts normal, spikes when accuracy drops
    time_taken = 4 + 3 * (1 / (1 + np.exp(-(attempts - 25) / 2))) + np.random.normal(0, 0.5, 50)
    time_taken = np.clip(time_taken, 1, 15)
    
    # Drift score rises when accuracy drops
    drift_score = 0.1 + 0.8 * (1 / (1 + np.exp(-(attempts - 25) / 2))) + np.random.normal(0, 0.05, 50)
    drift_score = np.clip(drift_score, 0, 1)

    # Risk level distribution data
    risk_levels = ['NORMAL', 'MODERATE', 'HIGH']
    risk_counts = [120, 45, 15]

    # --- Figure 1: 4-Panel Drift Analysis ---
    fig, axs = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle('Concept Drift Detection - Student Performance Analysis', fontsize=20, fontweight='bold', y=0.98)

    # Top-Left: Rolling Accuracy
    ax = axs[0, 0]
    ax.plot(attempts, accuracy, color='#2c3e50', linewidth=2.5, marker='o', markersize=4)
    ax.axhline(0.5, color='#e74c3c', linestyle='--', linewidth=2)
    ax.fill_between(attempts, 0, 0.5, color='#e74c3c', alpha=0.1, label='Drift Zone')
    ax.set_title("Rolling Accuracy (Student S1)", fontsize=14, fontweight='bold')
    ax.set_xlabel("Attempt Number")
    ax.set_ylabel("Accuracy")
    ax.set_ylim(0, 1.05)
    ax.legend(loc='lower left')

    # Top-Right: Solve Time
    ax = axs[0, 1]
    ax.plot(attempts, time_taken, color='#2980b9', linewidth=2.5, marker='s', markersize=4)
    ax.axhline(6, color='#e74c3c', linestyle='--', linewidth=2, label='Threshold (6s)')
    ax.set_title("Average Solve Time (Student S1)", fontsize=14, fontweight='bold')
    ax.set_xlabel("Attempt Number")
    ax.set_ylabel("Time (seconds)")
    ax.legend(loc='upper left')

    # Bottom-Left: Drift Score
    ax = axs[1, 0]
    ax.plot(attempts, drift_score, color='#8e44ad', linewidth=2.5, marker='d', markersize=4)
    ax.axhline(0.7, color='#c0392b', linestyle='--', linewidth=2, label='High Risk (0.7)')
    ax.axhline(0.4, color='#e67e22', linestyle='--', linewidth=2, label='Moderate Risk (0.4)')
    ax.set_title("Drift Score Over Time (Student S1)", fontsize=14, fontweight='bold')
    ax.set_xlabel("Attempt Number")
    ax.set_ylabel("Drift Score")
    ax.set_ylim(0, 1.05)
    ax.legend(loc='upper left')

    # Bottom-Right: Risk Level Distribution
    ax = axs[1, 1]
    colors = ['#2ecc71', '#f39c12', '#e74c3c'] # Green, Orange, Red
    bars = ax.bar(risk_levels, risk_counts, color=colors, edgecolor='black', linewidth=1.5)
    ax.set_title("Current Risk Level Distribution (All Students)", fontsize=14, fontweight='bold')
    ax.set_ylabel("Number of Students")
    
    # Add count labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontweight='bold', fontsize=12)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    f1_path = os.path.join(out_dir, 'drift_analysis.png')
    plt.savefig(f1_path, dpi=300, bbox_inches='tight')
    plt.close()

    # --- Figure 2: Topic Error Rate Heatmap ---
    # Generate mock heatmap data for 20 students and 5 topics
    topics = ['Arrays', 'Graphs', 'DP', 'Sorting', 'Trees']
    students = [f'S{i}' for i in range(1, 21)]
    
    # Create error rates favoring DP and Graphs to be harder (higher error)
    error_rates = np.random.uniform(0.1, 0.6, size=(20, 5))
    error_rates[:, 1] += np.random.uniform(0.1, 0.3, 20) # Graphs
    error_rates[:, 2] += np.random.uniform(0.2, 0.4, 20) # DP
    error_rates = np.clip(error_rates, 0, 0.99)
    
    df_heatmap = pd.DataFrame(error_rates, index=students, columns=topics)

    plt.figure(figsize=(10, 8))
    # 'RdYlGn_r' is Red-Yellow-Green reversed, meaning Green is low error, Red is high error
    ax = sns.heatmap(df_heatmap, annot=True, fmt=".0%", cmap='RdYlGn_r', 
                     cbar_kws={'label': 'Error Rate'}, linewidths=.5, 
                     annot_kws={"size": 10, "weight": "bold"})
    
    plt.title("Topic Error Rates per Student", fontsize=16, fontweight='bold', pad=20)
    plt.ylabel("Student ID", fontweight='bold')
    plt.xlabel("Topic", fontweight='bold')
    plt.yticks(rotation=0)
    
    plt.tight_layout()
    f2_path = os.path.join(out_dir, 'topic_heatmap.png')
    plt.savefig(f2_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Generated Figure 1: {os.path.abspath(f1_path)}")
    print(f"Generated Figure 2: {os.path.abspath(f2_path)}")

if __name__ == "__main__":
    generate_visualizations()
