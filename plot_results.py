import pandas as pd
import matplotlib.pyplot as plt


def plot_handoffs(log_file="simulation.log"):
    # Load data from log file
    df = pd.read_csv(log_file)

    # Plot signal strength over time
    plt.figure(figsize=(12, 6))
    plt.plot(df['time'], df['signal_strength'], 'b-', label='Signal Strength')
    plt.axhline(y=-80, color='orange', linestyle='--', label='Soft Handoff Threshold')
    plt.axhline(y=-90, color='red', linestyle='--', label='Hard Handoff Threshold')

    # Mark handoff events
    handoffs = df[df['event'].str.contains('handoff')]
    plt.scatter(handoffs['time'], handoffs['signal_strength'], c='red', marker='x', label='Handoff Event')

    plt.title('Signal Strength and Handoff Events')
    plt.xlabel('Time (s)')
    plt.ylabel('Signal Strength (dBm)')
    plt.legend()
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    plot_handoffs()
