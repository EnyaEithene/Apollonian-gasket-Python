import math
from scipy.stats import linregress
import numpy as np
import matplotlib.pyplot as plt

from circle import Circle, validate, isTangent
from geometry import descartes, complexDescartes

def curvature_counting(
    allCircles,
    num_thresholds=100,
    fit_start=0.2,
    fit_end=0.9,
    plot=True
):
    """
    Estimate the Apollonian gasket Hausdorff dimension
    using the curvature-counting method.

    Parameters:
        allCircles: Generated Circle objects.
        num_thresholds: Number of curvature thresholds.
        fit_start: Starting fraction of the log-log data.
        fit_end: Ending fraction of the log-log data.
        plot: Whether to display the regression plot.

    Returns:
        Dictionary containing the estimated dimension
        and regression statistics.
    """

    # Extract positive curvatures
    curvatures = np.array([
        circle.curvature
        for circle in allCircles
        if circle.curvature > 0
    ])

    if len(curvatures) < 10:
        raise ValueError("Insufficient circles.")

    # Sort curvatures
    curvatures.sort()

    # Generate logarithmically spaced thresholds
    thresholds = np.geomspace(
        curvatures.min(),
        curvatures.max(),
        num_thresholds
    )

    # Count circles below each threshold
    counts = np.searchsorted(
        curvatures,
        thresholds,
        side="right"
    )

    # Logarithmic transformation
    log_T = np.log(thresholds)
    log_N = np.log(counts)

    # Select regression interval
    start = int(len(log_T) * fit_start)
    end = int(len(log_T) * fit_end)

    x_fit = log_T[start:end]
    y_fit = log_N[start:end]

    # Linear regression
    regression = linregress(x_fit, y_fit)

    dimension = regression.slope

    if plot:
        fig, ax = plt.subplots(figsize=(9, 6))

        ax.scatter(
            log_T,
            log_N,
            label="Curvature counting"
        )

        ax.plot(
            x_fit,
            regression.intercept + dimension * x_fit,
            color="red",
            label=f"Estimated dimension = {dimension:.8f}"
        )

        ax.axvspan(
            x_fit[0],
            x_fit[-1],
            alpha=0.1,
            color="green",
            label="Regression interval"
        )

        ax.set_xlabel(r"$\log(T)$")
        ax.set_ylabel(r"$\log(N(T))$")
        ax.set_title("Apollonian Gasket - Curvature Counting")

        ax.legend()
        ax.grid(alpha=0.3)

        plt.show()

    return {
        "dimension": dimension,
        "r_squared": regression.rvalue ** 2,
        "stderr": regression.stderr,
        "num_circles": len(curvatures),
        "thresholds": thresholds,
        "counts": counts
    }



