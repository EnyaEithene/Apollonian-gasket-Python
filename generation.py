import math
from scipy.stats import linregress
import numpy as np
import matplotlib.pyplot as plt

from circle import Circle, validate, isTangent, color_for_depth
from geometry import descartes, complexDescartes
from hausdorff import curvature_counting

def mousePressed(queue, allCircles, axes, epsilon=1e-6):
    """
    Handles mouse press events by generating new circles tangent to existing ones.

    Args:
        queue (list): Queue of entries [c1, c2, c3, depth], where the circles
                    define tangency points and depth is their generation level.
        allCircles (list): List of all circles currently in the visual representation. 
                        Used for validation and updating the processing queue.
        axes (matplotlib.axes.Axes): The axes instance associated with the event with which the circles are drawn.

    Returns:
        list: New queue entries containing a circle triple and its generation depth.
    """

    nextQueue = []

    for c1, c2, c3, depth in queue:
        # Increment the depth for the new circles generated from this triple.
        new_depth = depth + 1

        # Find the new circles using the newly found k4 curvature
        k4 = descartes(c1, c2, c3)
        newCircles = complexDescartes(c1, c2, c3, k4)

        # We check that each circle is tangent with the circles we already have
        # Draw them and add them to the queue if true
        for newCircle in newCircles:
            if validate(newCircle, [c1, c2, c3], allCircles, epsilon):
                allCircles.append(newCircle)
                color = color_for_depth(new_depth)
                newCircle.draw(axes, color=color)

                nextQueue.append([c1, c2, newCircle, new_depth])
                nextQueue.append([c1, c3, newCircle, new_depth])
                nextQueue.append([c2, c3, newCircle, new_depth])

    axes.figure.canvas.draw_idle()
    return nextQueue 

def generate_gasket(queue, allCircles, epsilon = 1e-6, max_depth = 15, axes=None):

    dimension_history = []

    for depth in range(max_depth):

        nextQueue = []

        for c1, c2, c3, current_depth in queue:

            new_depth = current_depth + 1

            k4 = descartes(c1, c2, c3)
            newCircles = complexDescartes(c1, c2, c3, k4)

            for newCircle in newCircles:

                if validate(
                    newCircle,
                    [c1, c2, c3],
                    allCircles,
                    epsilon
                ):

                    allCircles.append(newCircle)

                    if axes is not None:
                        newCircle.draw(
                            axes,
                            color=color_for_depth(new_depth)
                        )

                    nextQueue.extend([
                        [c1, c2, newCircle, new_depth],
                        [c1, c3, newCircle, new_depth],
                        [c2, c3, newCircle, new_depth]
                    ])

        queue = nextQueue

        # Estimate dimension after each generation
        if len(allCircles) >= 10:

            results = curvature_counting(
                allCircles,
                num_thresholds=100,
                fit_start=0.2,
                fit_end=0.9,
                plot=False
            )

            dimension_history.append({
                "generation": depth + 1,
                "num_circles": len(allCircles),
                "dimension": results["dimension"],
                "r_squared": results["r_squared"]
            })

        print(
            f"Generation {depth + 1}: "
            f"{len(allCircles)} circles"
        )

        if not queue:
            break

    return allCircles, dimension_history