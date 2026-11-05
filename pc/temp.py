import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Method 1

# # Generate sample data
# x = np.linspace(-3, 3, 100)
# y = np.linspace(-3, 3, 100)
# X, Y = np.meshgrid(x, y)
# Z = np.sin(X) * np.cos(Y)

# mask = (X**2 + Y**2) > 3.0**2
# Z_masked = np.ma.masked_where(mask, Z)
# print(Z_masked)

# # Continuously filled contour plot
# plt.contourf(X, Y, Z, levels=100, cmap='viridis')
# plt.colorbar()
# plt.show()

# Mothod 2

# # 1. Generate random points within a non-rectangular (e.g., triangular) region
# n_points = 2000
# x = np.random.uniform(-2, 2, n_points)
# y = np.random.uniform(-2, 2, n_points)

# # Filter points to only keep a specific irregular shape (e.g., a triangle slice)
# inside_shape = x**2 + y**2 < 4
# x_clean = x[inside_shape]
# # These are your irregular lists of coordinates
# y_clean = y[inside_shape]  
# z_clean = np.cos(x_clean) * np.sin(y_clean)

# 2. Plot using tricontourf (no meshgrid required)

moke_data_path = "pc/example_data/A686K_Mo_CFB(1.46)_MokePerp_2D.txt"
moke_data_frame = pd.read_csv(moke_data_path, keep_default_na=False, sep='\t')      # keep_default_na = True: return NaN if empty; keep_default_na = False: return '' if empty
moke_data = moke_data_frame.to_dict(orient='list')

x = moke_data["Postion X (step)"]
y = moke_data["Postion Y (step)"]
z = moke_data["Relative Switching Field (kG)"]

# Increase the number of levels to make it smoother
levels = np.linspace(np.min(z), np.max(z), len(z) * 2)

plt.figure(figsize=(6, 5))
plt.axis('equal')     # Set x:y = 1:1
plt.gca().invert_xaxis()
contour = plt.tricontourf(x, y, z, levels=levels, cmap='rainbow')
plt.colorbar(contour)
plt.show()
