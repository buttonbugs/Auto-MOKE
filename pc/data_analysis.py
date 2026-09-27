import numpy as np
from sklearn.mixture import GaussianMixture

'''
Installation Requirement:
pip install scikit-learn

'''

class FieldAnalysis:

    """
    ## Magnetic Field Analysis

    Analyze magnetic field data:

    - Switching Fields
    - Relative Switching Field
    - Exchange Bias
    - Field Range

    Args:
        x_values (np.ndarray): An array of magnetic field
        y_values (np.ndarray): An array of y values (e.g., resistance, lock-in amplifier voltage, magnetic moment, magnetization, etc.)
    """

    def __init__(self, x_values: np.ndarray | list[float], y_values: np.ndarray | list[float]):

        self.x_values = np.array(x_values, dtype=float)
        self.y_values = np.array(y_values, dtype=float)

        self.center_y = np.average(self.get_gmm_peaks(self.y_values))
        x_intersections = self.get_polygon_horizontal_intersection(self.x_values, self.y_values, self.center_y)

        if len(x_intersections) > 0:
            left_x_intersection = x_intersections[0]
            right_x_intersection = x_intersections[-1]
        else:
            average_x = np.average(self.x_values)
            left_x_intersection = average_x
            right_x_intersection = average_x

        self.switching_fields = x_intersections

        self.switching_field_left = left_x_intersection,
        self.switching_field_right = right_x_intersection,
        self.switching_field_relative = (right_x_intersection - left_x_intersection) / 2,
        self.exchange_bias = (right_x_intersection + left_x_intersection) / 2,
        self.field_range = (np.max(x_values) - np.min(x_values)) / 2

    def get_polygon_horizontal_intersection(self, x: np.ndarray, y: np.ndarray, y_line: float | np.float64):
        """
        Calculate the intersection of a polygon and a horizontal line.`

        Args:
            x (np.ndarray): A numpy array of x values of the polygon.
            y (np.ndarray): A numpy array of y values of the polygon.
            y_line (float | np.float64): The y value of the horizontal line.

        Returns:
            np.ndarray: A numpy array of x values of the intersections in ascending order
        """

        # Ensure the polygon is closed by appending the first point to the end
        x = np.append(x, x[0])
        y = np.append(y, y[0])

        x1 = x[:-1]
        y1 = y[:-1]
        x2 = x[1:]
        y2 = y[1:]

        # Check if (x1, y1) and (x2, y2) are on different side of y_line
        cross_mask = ((y1 >= y_line) != (y2 >= y_line)) & (y1 != y2)

        x1 = x1[cross_mask]
        y1 = y1[cross_mask]
        x2 = x2[cross_mask]
        y2 = y2[cross_mask]

        x_intersections = x1 + (y_line - y1) * (x2 - x1) / (y2 - y1)

        return np.sort(x_intersections)

    def get_gmm_peaks(self, x_values: np.ndarray, num_of_peaks: int = 2, random_state: int = 42):
        """
        Generate the position of the two peaks

        Args:
            x_values (np.ndarray): An 1D numpy array of x values
            num_of_peaks (int): Num of peaks of the Gaussian mixture
            random_state (int): The seed for initial random guess

        Returns:
            np.ndarray: An array of peaks
        """

        x_column = x_values.reshape(-1, 1)
        gmm = GaussianMixture(n_components=num_of_peaks, random_state=random_state)
        gmm.fit(x_column)

        return gmm.means_.flatten()
