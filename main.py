"""
Apollonian Gasket Fractal Visualization

This module creates an interactive visualization of the Apollonian gasket fractal using
matplotlib. When the user clicks on the plot, the ``mousePressed`` function processes
the click, computes a new circle tangent to two existing circles, and adds it to the
drawing queue. The script sets up a fixed enclosing circle, randomly generates
initial circles, and runs an event loop that updates the visualization on each
mouse press.

Functions
--------
main
- Initializes the figure, draws the initial three circles, and starts the
  interactive event loop.

random_inner_circles
- Generates two random circles inside a given enclosing circle, ensuring that they
  are tangent to the enclosing circle and to each other.

color_for_depth
- Returns a color for a given depth level in the fractal generation, using
  golden-ratio spacing to ensure distinct hues for neighboring depths.

mousePressed
- Processes a mouse‑press event. It receives the current processing queue,
  the list of all circles, and the matplotlib axes. For each queued circle
  triple and its generation depth, it computes new tangent circles via
  ``descartes`` and ``complexDescartes``. Validated circles are colored by
  depth, added to the queue, and drawn on the plot.

Dependencies
------------
- matplotlib: for plotting and interactive canvas
- math: for more advanced mathematical operations
- random: to randomly generate coordinates for the first three circles
- circle: custom module providing a Circle class with a ``draw`` method
- geometry: provides ``descartes`` and ``complexDescartes`` utilities
"""

import matplotlib.pyplot as plt
import math
import random

from circle import Circle, validate, isTangent, color_for_depth
from geometry import descartes, complexDescartes
from hausdorff import curvature_counting
from generation import generate_gasket, mousePressed

# Global variables
random.seed(42)                     # Seed for reproducibility
epsilon = 1e-6                      # Error 
width = 1600                         # Width and Height of canvas
height = 1400
max_depth = 100                      # Depth of fractal generation

def random_inner_circles(c1):
    R = c1.radius

    # c2 - First circle inside c1
    r2 = random.uniform(20, R / 2)
    angle = random.uniform(0, 2 * math.pi)

    d2 = R - r2

    x2 = c1.center.a + d2 * math.cos(angle)
    y2 = c1.center.b + d2 * math.sin(angle)

    c2 = Circle(x2, y2, 1 / r2)

    # c3 - Second circle inside c1, tangent to c1 and c2
    # Choose the angle between the directions to c2 and c3.
    theta = random.uniform(math.radians(20), math.radians(160))
    cos_theta = math.cos(theta)

    # Calculate r3 using the tangency conditions.
    r3 = (R * (R - r2) * (1 - cos_theta)
            / (R + r2 - (R - r2) * cos_theta))

    d3 = R - r3

    # Choose which side of c2 to place c3 on.
    direction = random.choice([-1, 1])
    angle3 = angle + direction * theta

    x3 = c1.center.a + d3 * math.cos(angle3)
    y3 = c1.center.b + d3 * math.sin(angle3)
    c3 = Circle(x3, y3, 1 / r3)

    return c2, c3


def main():
    # ===== Randomly generating the first three circles =====
    # The dimensions for the circles 
    R = width / 2
    cx, cy = width / 2, height / 2

    circleOption = input("Do you want to use the default circle configuration (D) or generate random inner circles (R)? [D/R]: ").strip().upper()

    # Invalid option handling
    if circleOption not in ['D', 'R']:
        print("Invalid option. Please enter 'D' for default or 'R' for random.")
        return

    # Default configuration: fixed enclosing circle and two fixed circles outside it
    if circleOption == 'D':
        # c1 - Fixed enclosing circle; has a positive radius, so the other circles are drawn inside it
        # c2, c3 - Fixed circles outside c1
        c1 = Circle(cx, cy, 1 / R)
        c2 = Circle(cx + math.sqrt(3) * R, cy + R, 1 / R)
        c3 = Circle(cx + math.sqrt(3) * R, cy - R, 1 / R)

    # Random configuration: fixed enclosing circle and two random circles inside it
    if circleOption == 'R':
        # c1 - Fixed enclosing circle; has a negative radius, so it is drawn outside the other circles
        # c2, c3 - Randomly generated circles inside c1
        c1 = Circle(cx, cy, -1 / R)
        c2, c3 = random_inner_circles(c1)

    # ===== Finding the circles based on the fractal rules =====
    # Setup for multiple circles
    allCircles = [c1, c2, c3]
    queue = [[c1, c2, c3, 0]]

    # Create one figure for all circles
    figure, axes = plt.subplots()

    # Draw every circle on the same axes (the first three circles)
    for circle in allCircles:
        circle.draw(axes, color=color_for_depth(0))

    # ===== Drawing the rest of the circles =====
    # Configure the plot
    axes.set_aspect("equal")
    axes.set_xlim(0, width)
    axes.set_ylim(0, height)
    axes.set_title("Apollonian gasket")

    generationOption = input("Do you want to generate the gasket automatically (A) or manually (M)? [A/M]: ").strip().upper()

    # Invalid option handling
    if generationOption not in ['A', 'M']:
        print("Invalid option. Please enter 'A' for automatic or 'M' for manual.")
        return

    # Create circles on mouse click
    if generationOption == 'M':
   
        def on_mouse_press(event):
            nonlocal queue

            if event.inaxes == axes:
                queue = mousePressed(queue, allCircles, axes, epsilon)

        figure.canvas.mpl_connect(
            "button_press_event",
            on_mouse_press
        )

    # Generate circles automatically
    if generationOption == 'A':
        print("\n===== Apollonian Gasket generation =====",width,"x",height,"canvas =====")
        allCircles, dimension_history = generate_gasket(
            queue,
            allCircles,
            epsilon,
            max_depth,
            axes
        )

        # ===== Print dimension history =====

        print("\n===== Hausdorff Dimension History =====",width,"x",height,"canvas =====")

        print(
            f"{'Generation':<12}"
            f"{'Circles':<15}"
            f"{'Dimension':<20}"
            f"{'R²':<15}"
        )

        print("-" * 62)

        for entry in dimension_history:
            print(
                f"{entry['generation']:<12}"
                f"{entry['num_circles']:<15}"
                f"{entry['dimension']:<20.8f}"
                f"{entry['r_squared']:<15.8f}"
            )

        # ===== Plot linear regression for the final generation =====
        results = curvature_counting(
            allCircles,
            num_thresholds=100,
            fit_start=0.2,
            fit_end=0.9,
            plot=True
        )

        print("\n===== Final Results =====")
        print(f"Hausdorff dimension: {results['dimension']:.8f}")
        print(f"R²: {results['r_squared']:.8f}")
        print(f"Standard error: {results['stderr']:.8f}")

    # Show plot
    plt.show()

if __name__ == "__main__":
    main()
