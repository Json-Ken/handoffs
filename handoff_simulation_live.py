import simpy
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import yaml

# Load configuration
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

SIM_TIME = config["simulation"]["sim_time"]
MOBILE_SPEED = config["simulation"]["mobile_speed"]
USE_SOFT_HANDOFF = config["simulation"]["soft_handoff"]
BS_COORDINATES = [(bs["x"], bs["y"]) for bs in config["base_stations"]]
INTERVAL = config["animation"]["interval"]

# Initialize figure
fig, ax = plt.subplots()
ax.set_xlim(0, config["animation"]["x_axis_limit"])
ax.set_ylim(-10, config["animation"]["y_axis_limit"])
ax.set_title("Live Handoff Simulation")
ax.set_xlabel("X Position (m)")
ax.set_ylabel("Y Position (m)")
ax.grid(True)

# Plot base stations
bs_plots = ax.scatter(
    [bs[0] for bs in BS_COORDINATES],
    [bs[1] for bs in BS_COORDINATES],
    c='red', s=100, label="Base Stations"
)

# Initialize mobile node and annotations
mobile_plot, = ax.plot([], [], 'bo', markersize=10, label="Mobile Node")
handoff_text = ax.text(5, -8, "", fontsize=10, color='black')


class BaseStation:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.connected = False

    def signal_strength(self, mobile_x, mobile_y):
        distance = np.sqrt((self.x - mobile_x) ** 2 + (self.y - mobile_y) ** 2)
        return -60 - 10 * np.log10(distance + 1e-9)


class MobileNode:
    def __init__(self, env, bs_list):
        self.env = env
        self.bs_list = bs_list
        self.current_bs = None
        self.x = 0
        self.y = 0

    def move(self):
        while True:
            self.x += MOBILE_SPEED
            yield self.env.timeout(1)

    def handoff_process(self):
        while True:
            best_bs = max(
                self.bs_list,
                key=lambda bs: bs.signal_strength(self.x, self.y)
            )

            if best_bs != self.current_bs:
                # Update handoff text
                handoff_text.set_text(
                    f"{'SOFT' if USE_SOFT_HANDOFF else 'HARD'} Handoff\n"
                    f"From: {self.current_bs.x if self.current_bs else 'None'}\n"
                    f"To: {best_bs.x}"
                )

                # Update connection
                if self.current_bs:
                    self.current_bs.connected = False
                best_bs.connected = True
                self.current_bs = best_bs

            yield self.env.timeout(0.1)


def animate(frame):
    """Update the plot for each animation frame."""
    global env, mobile, bs_list
    env.run(until=env.now + 1)  # Advance simulation by 1 second

    # Update mobile node position
    mobile_plot.set_data([mobile.x], [mobile.y])

    # Update base station colors
    colors = ['green' if bs.connected else 'red' for bs in bs_list]
    bs_plots.set_color(colors)

    return mobile_plot, bs_plots, handoff_text


if __name__ == "__main__":
    # Initialize simulation
    env = simpy.rt.RealtimeEnvironment(factor=1.0)
    bs_list = [BaseStation(x, y) for x, y in BS_COORDINATES]
    mobile = MobileNode(env, bs_list)
    env.process(mobile.move())
    env.process(mobile.handoff_process())

    # Run animation
    ani = animation.FuncAnimation(
        fig, animate, frames=SIM_TIME, interval=INTERVAL, blit=True
    )
    plt.legend()
    plt.show()
