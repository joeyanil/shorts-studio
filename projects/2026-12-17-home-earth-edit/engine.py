# HOME: 60 s beat edit of Earth images. MODE = stills | seg ; SEG = 0..3
import os, io, math, random, subprocess, urllib.request
import numpy as np, torch, torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont, ImageFilter
MODE, SEG = "stills", 0
ENV = [0.15, 0.12, 0.09, 0.07, 0.06, 0.1, 0.09, 0.07, 0.1, 0.08, 0.06, 0.05, 0.15, 0.12, 0.1, 0.08, 0.2, 0.16, 0.13, 0.1, 0.08, 0.19, 0.15, 0.14, 0.11, 0.11, 0.21, 0.17, 0.14, 0.11, 0.09, 0.07, 0.16, 0.13, 0.1, 0.12, 0.13, 0.1, 0.29, 0.23, 0.18, 0.15, 0.12, 0.3, 0.24, 0.19, 0.15, 0.12, 0.1, 0.1, 0.08, 0.07, 0.13, 0.1, 0.11, 0.31, 0.36, 0.29, 0.23, 0.19, 0.24, 0.23, 0.18, 0.15, 0.12, 0.09, 0.07, 0.06, 0.33, 0.26, 0.21, 0.17, 0.17, 0.67, 0.54, 0.43, 0.34, 0.66, 0.53, 0.42, 0.34, 0.43, 0.35, 0.28, 0.26, 0.2, 0.16, 0.13, 0.1, 0.08, 0.74, 0.59, 0.47, 0.38, 0.3, 0.24, 0.19, 0.16, 0.12, 0.97, 0.77, 0.62, 0.5, 0.4, 0.32, 0.25, 0.2, 0.46, 0.45, 0.36, 0.29, 0.23, 0.18, 0.15, 0.12, 0.09, 0.93, 0.75, 0.6, 0.48, 0.38, 0.32, 0.26, 0.21, 0.26, 0.76, 0.61, 0.49, 0.39, 1, 0.8, 0.64, 0.51, 0.44, 0.83, 0.66, 0.53, 0.42, 0.34, 0.27, 0.22, 0.17, 0.14, 0.11, 0.09, 0.09, 0.07, 0.09, 0.07, 0.06, 0.07, 0.25, 0.2, 0.16, 0.13, 0.1, 0.08, 0.07, 0.05, 0.07, 0.07, 0.1, 0.08, 0.07, 0.08, 0.06, 0.06, 0.05, 0.22, 0.18, 0.16, 0.13, 0.1, 0.21, 0.17, 0.33, 0.27, 0.32, 0.26, 0.39, 0.31, 0.37, 0.3, 0.24, 0.19, 0.15, 0.17, 0.14, 0.28, 0.22, 0.28, 0.22, 0.28, 0.23, 0.23, 0.19, 0.15, 0.27, 0.26, 0.21, 0.16, 0.3, 0.24, 0.19, 0.3, 0.24, 0.19, 0.15, 0.17, 0.14, 0.11, 0.3, 0.24, 0.19, 0.15, 0.45, 0.36, 0.29, 0.23, 0.19, 0.19, 0.35, 0.29, 0.26, 0.21, 0.17, 0.21, 0.17, 0.22, 0.18, 0.14, 0.46, 0.37, 0.29, 0.24, 0.19, 0.15, 0.12, 0.22, 0.17, 0.14, 0.23, 0.18, 0.14, 0.12, 0.13, 0.27, 0.21, 0.17, 0.14, 0.49, 0.39, 0.31, 0.25, 0.2, 0.18, 0.3, 0.24, 0.19, 0.16, 0.26, 0.21, 0.17, 0.19, 0.16, 0.24, 0.25, 0.31, 0.25, 0.2, 0.19, 0.15, 0.12, 0.29, 0.24, 0.19, 0.15, 0.18, 0.15, 0.12, 0.42, 0.34, 0.27, 0.21, 0.4, 0.32, 0.25, 0.2, 0.16, 0.34, 0.47, 0.38, 0.3, 0.24, 0.19, 0.39, 0.31, 0.25, 0.44, 0.36, 0.28, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.27, 0.43, 0.34, 0.28, 0.22, 0.18, 0.14, 0.11, 0.63, 0.51, 0.4, 0.32, 0.3, 0.24, 0.19, 0.15, 0.12, 0.12, 0.18, 0.14, 0.12, 0.09, 0.08, 0.07, 0.1, 0.25, 0.2, 0.16, 0.15, 0.26, 0.21, 0.17, 0.14, 0.11, 0.56, 0.7, 0.56, 0.45, 0.36, 0.29, 0.23, 0.18, 0.15, 0.12, 0.15, 0.18, 0.15, 0.13, 0.1, 0.15, 0.12, 0.19, 0.2, 0.16, 0.22, 0.18, 0.14, 0.12, 0.15, 0.12, 0.09, 0.15, 0.12, 0.17, 0.18, 0.15, 0.12, 0.09, 0.07, 0.16, 0.13, 0.26, 0.21, 0.17, 0.13, 0.21, 0.17, 0.13, 0.11, 0.13, 0.12, 0.18, 0.14, 0.16, 0.13, 0.11, 0.1, 0.2, 0.17, 0.14, 0.17, 0.16, 0.12, 0.1, 0.08, 0.11, 0.12, 0.11, 0.18, 0.23, 0.18, 0.14, 0.13, 0.11, 0.2, 0.22, 0.17, 0.14, 0.12, 0.19, 0.15, 0.12, 0.13, 0.13, 0.11, 0.14, 0.31, 0.25, 0.2, 0.16, 0.13, 0.12, 0.27, 0.22, 0.18, 0.14, 0.16, 0.13, 0.12, 0.12, 0.1, 0.17, 0.14, 0.33, 0.27, 0.21, 0.17, 0.15, 0.12, 0.23, 0.19, 0.15, 0.12, 0.1, 0.09, 0.13, 0.12, 0.13, 0.1, 0.09, 0.28, 0.26, 0.21, 0.17, 0.13, 0.12, 0.22, 0.19, 0.15, 0.12, 0.1, 0.21, 0.17, 0.26, 0.21, 0.17, 0.16, 0.13, 0.34, 0.27, 0.22, 0.17, 0.36, 0.4, 0.66, 0.53, 0.42, 0.34, 0.27, 0.22, 0.17, 0.14, 0.17, 0.14, 0.11, 0.12, 0.1, 0.08, 0.07, 0.18, 0.14, 0.13, 0.18, 0.14, 0.11, 0.1, 0.22, 0.17, 0.14, 0.11, 0.12, 0.19, 0.15, 0.24, 0.19, 0.15, 0.12, 0.11, 0.31, 0.25, 0.2, 0.16, 0.2, 0.16, 0.13, 0.1, 0.08, 0.19, 0.15, 0.23, 0.22, 0.17, 0.16, 0.13, 0.1, 0.1, 0.11, 0.23, 0.18, 0.15, 0.19, 0.15, 0.12, 0.13, 0.11, 0.11, 0.09, 0.3, 0.24, 0.19, 0.15, 0.16, 0.14, 0.11, 0.37, 0.58, 0.46, 0.37, 0.3, 0.24, 0.19, 0.15, 0.18, 0.15, 0.3, 0.24, 0.21, 0.17, 0.18, 0.17, 0.13, 0.16, 0.23, 0.18, 0.14, 0.17, 0.13, 0.11, 0.09, 0.16, 0.13, 0.23, 0.22, 0.32, 0.32, 0.26, 0.24, 0.26, 0.21, 0.17, 0.27, 0.22, 0.17, 0.28, 0.23, 0.18, 0.23, 0.4, 0.32, 0.26, 0.21, 0.17, 0.14, 0.12, 0.1, 0.18, 0.15, 0.14, 0.35, 0.72, 0.58, 0.46, 0.37, 0.3, 0.24, 0.19, 0.15, 0.24, 0.45, 0.36, 0.29, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.11, 0.2, 0.16, 0.13, 0.61, 0.49, 0.39, 0.52, 0.46, 0.37, 0.29, 0.23, 0.26, 0.21, 0.17, 0.13, 0.2, 0.53, 0.42, 0.34, 0.27, 0.22, 0.24, 0.19, 0.16, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.52, 0.41, 0.33, 0.26, 0.21, 0.17, 0.14, 0.11, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.3, 0.28, 0.23, 0.18, 0.18, 0.24, 0.19, 0.15, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.2, 0.16, 0.13, 0.1, 0.08, 0.52, 0.66, 0.53, 0.42, 0.82, 0.65, 0.52, 0.42, 0.34, 0.27, 0.21, 0.17, 0.14, 0.29, 0.23, 0.19, 0.15, 0.23, 0.19, 0.15, 0.12, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.18, 0.17, 0.14, 0.23, 0.19, 0.15, 0.12, 0.1, 0.85, 0.68, 0.54, 0.43, 0.35, 0.28, 0.22, 0.18, 0.14, 0.12, 0.09, 0.07, 0.16, 0.19, 0.15, 0.12, 0.38, 0.95, 0.86, 0.69, 0.55, 0.44, 0.35, 0.28, 0.22, 0.18, 0.14, 0.12, 0.09, 0.07, 0.06, 0.54, 0.67, 0.53, 0.43, 0.79, 0.63, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.57, 0.45, 0.36, 0.29, 0.23, 0.24, 0.19, 0.15, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.25, 0.57, 0.45, 0.36, 0.29, 0.23, 0.19, 0.15, 0.7, 0.72, 0.58, 0.46, 0.37, 0.3, 0.24, 0.19, 0.15, 0.35, 0.51, 0.41, 0.33, 0.26, 0.24, 0.19, 0.16, 0.21, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.26, 0.21, 0.16, 0.13, 0.13, 0.94, 0.75, 0.6, 0.56, 0.45, 0.36, 0.29, 0.23, 0.2, 0.16, 0.13, 0.1, 0.32, 0.26, 0.21, 0.16, 0.13, 0.33, 0.26, 0.21, 0.75, 0.65, 0.52, 0.41, 0.33, 0.26, 0.21, 0.17, 0.14, 0.13, 0.48, 0.39, 0.31, 0.25, 0.2, 0.16, 0.13, 0.18, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.22, 0.18, 0.14, 0.22, 0.17, 0.14, 0.11, 0.11, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.11, 0.09, 0.07, 0.05, 0.52, 0.66, 0.53, 0.79, 0.63, 0.5, 0.4, 0.32, 0.26, 0.21, 0.16, 0.13, 0.14, 0.52, 0.42, 0.33, 0.27, 0.21, 0.17, 0.14, 0.6, 0.85, 0.68, 0.54, 0.44, 0.35, 0.28, 0.22, 0.18, 0.17, 0.29, 0.23, 0.18, 0.15, 0.12, 0.12, 0.12, 0.1, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.24, 0.42, 0.34, 0.27, 0.22, 0.17, 0.22, 0.17, 0.14, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.15, 0.12, 0.09, 0.08, 0.06, 0.51, 0.77, 0.61, 0.5, 0.76, 0.61, 0.48, 0.39, 0.31, 0.25, 0.2, 0.16, 0.18, 0.57, 0.46, 0.37, 0.29, 0.24, 0.19, 0.15, 0.16, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.55, 0.44, 0.35, 0.28, 0.35, 0.28, 0.23, 0.18, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.14, 0.11, 0.09, 0.11, 0.09, 0.22, 0.2, 0.16, 1, 0.96, 0.77, 0.62, 0.49, 0.39, 0.31, 0.25, 0.2, 0.16, 0.13, 0.16, 0.13, 0.1, 0.39, 0.82, 0.65, 0.52, 0.88, 0.7, 0.56, 0.45, 0.36, 0.29, 0.23, 0.18, 0.15, 0.49, 0.39, 0.31, 0.25, 0.2, 0.16, 0.13, 0.1, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.39, 0.31, 0.25, 0.2, 0.28, 0.22, 0.18, 0.88, 0.7, 0.56, 0.45, 0.36, 0.29, 0.23, 0.18, 0.15, 0.2, 0.46, 0.37, 0.3, 0.24, 0.19, 0.15, 0.12, 0.39, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.23, 0.19, 0.15, 0.2, 0.2, 0.89, 0.71, 0.57, 0.73, 0.58, 0.47, 0.37, 0.3, 0.24, 0.19, 0.15, 0.12, 0.41, 0.33, 0.26, 0.21, 0.17, 0.16, 0.18, 0.15, 0.12, 0.54, 0.43, 0.34, 0.27, 0.22, 0.18, 0.14, 0.11, 0.24, 0.45, 0.36, 0.29, 0.23, 0.18, 0.15, 0.12, 0.09, 0.56, 0.56, 0.45, 0.36, 0.29, 0.23, 0.18, 0.15, 0.12, 0.09, 0.08, 0.11, 0.25, 0.23, 0.18, 0.15, 0.16, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.18, 0.14, 0.12, 0.09, 0.11, 0.6, 0.53, 0.43, 0.65, 0.52, 0.42, 0.33, 0.27, 0.21, 0.17, 0.14, 0.11, 0.35, 0.47, 0.38, 0.3, 0.24, 0.19, 0.15, 0.12, 0.5, 0.76, 0.61, 0.49, 0.39, 0.31, 0.25, 0.2, 0.16, 0.13, 0.48, 0.38, 0.31, 0.25, 0.2, 0.16, 0.13, 0.11, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.22, 0.44, 0.35, 0.28, 0.24, 0.19, 0.2, 0.16, 0.13, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.17, 0.14, 0.11, 0.09, 0.07, 0.8, 0.73, 0.58, 0.47, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.18, 0.2, 0.16, 0.15, 0.12, 0.1, 0.14, 0.11, 0.15, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.51, 0.41, 0.33, 0.26, 0.21, 0.26, 0.21, 0.17, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.27, 0.22, 0.18, 0.2, 0.18, 0.15, 0.12, 0.09, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.11, 0.15, 0.12, 0.11, 0.47, 0.64, 0.51, 0.41, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.15, 0.46, 0.37, 0.29, 0.24, 0.19, 0.15, 0.12, 0.12, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.14, 0.33, 0.27, 0.21, 0.17, 0.23, 0.19, 0.15, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.2, 0.38, 0.3, 0.24, 0.2, 0.17, 0.13, 0.11, 0.63, 0.94, 0.76, 0.6, 0.48, 0.39, 0.31, 0.25, 0.2, 0.16, 0.2, 0.16, 0.13, 0.1, 0.32, 0.97, 0.77, 0.62, 0.99, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.34, 0.44, 0.35, 0.28, 0.22, 0.2, 0.16, 0.13, 0.79, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.17, 0.3, 0.24, 0.19, 0.15, 0.18, 0.14, 0.11, 0.35, 1.0, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.23, 0.19, 0.15, 0.27, 0.22, 0.18, 0.14, 0.4, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.13, 0.1, 0.08, 0.11, 0.81, 0.65, 0.52, 0.77, 0.62, 0.5, 0.4, 0.32, 0.25, 0.2, 0.16, 0.13, 0.39, 0.34, 0.27, 0.23, 0.18, 0.18, 0.14, 0.11, 0.75, 0.6, 0.48, 0.38, 0.31, 0.24, 0.2, 0.16, 0.13, 0.1, 0.66, 0.53, 0.42, 0.34, 0.27, 0.22, 0.17, 0.14, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.21, 0.42, 0.34, 0.27, 0.21, 0.2, 0.16, 0.13, 0.1, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.22, 0.18, 0.14, 0.11, 0.09, 0.47, 0.75, 0.6, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.18, 0.14, 0.11, 0.2, 0.23, 0.21, 0.17, 0.14, 0.21, 0.17, 0.14, 0.21, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.55, 0.44, 0.35, 0.28, 0.22, 0.18, 0.16, 0.13, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.27, 0.22, 0.17, 0.26, 0.28, 0.22, 0.18, 0.14, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.13, 0.11, 0.16, 0.13, 0.1, 0.34, 0.68, 0.54, 0.43, 0.69, 0.55, 0.44, 0.35, 0.28, 0.22, 0.18, 0.14, 0.15, 0.61, 0.49, 0.39, 0.31, 0.25, 0.2, 0.16, 0.13, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.47, 0.38, 0.3, 0.26, 0.21, 0.17, 0.14, 0.11, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.18, 0.57, 0.45, 0.36, 0.29, 0.23, 0.19, 0.15, 0.66, 0.9, 0.72, 0.57, 0.46, 0.37, 0.29, 0.24, 0.19, 0.2, 0.16, 0.13, 0.1, 0.08, 0.21, 1, 0.8, 0.64, 0.87, 0.7, 0.56, 0.45, 0.36, 0.29, 0.23, 0.18, 0.15, 0.52, 0.41, 0.33, 0.26, 0.21, 0.17, 0.14, 0.11, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.3, 0.48, 0.39, 0.31, 0.25, 0.23, 0.18, 0.15, 0.63, 0.65, 0.52, 0.42, 0.33, 0.27, 0.21, 0.17, 0.14, 0.14, 0.11, 0.09, 0.1, 0.08, 0.09, 0.78, 0.63, 0.5, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.23, 0.18, 0.15, 0.3, 0.36, 0.29, 0.23, 0.18, 0.15, 0.14, 0.11, 0.7, 0.81, 0.65, 0.52, 0.41, 0.33, 0.27, 0.21, 0.17, 0.3, 0.29, 0.24, 0.22, 0.18, 0.14, 0.33, 0.26, 0.21, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.43, 0.34, 0.27, 0.23, 0.19, 0.25, 0.2, 0.16, 1, 0.8, 0.64, 0.51, 0.41, 0.33, 0.26, 0.21, 0.17, 0.24, 0.19, 0.15, 0.12, 0.1, 0.53, 0.43, 0.34, 0.27, 0.49, 0.39, 0.31, 0.25]
OUT = os.environ.get("JOB_OUT", "out"); CACHE = "/content/home_cache"
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
W, H, FPS, TOTAL, dev = 1080, 1920, 30, 1800, "cuda"
BASE = "https://raw.githubusercontent.com/joeyanil/Colab-GPU/assets-temp/assets/"
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "x"}), timeout=60).read()
def ten(im): return torch.from_numpy(np.array(im)).to(dev).permute(2, 0, 1)[None].float() / 255

# ---------- assets: AI upscale (GPU) + depth ----------
def upscale_model():
    from transformers import AutoImageProcessor, Swin2SRForImageSuperResolution
    return Swin2SRForImageSuperResolution.from_pretrained("caidas/swin2SR-realworld-sr-x4-64-bsrgan-psnr").to(dev).eval()
SR_M = DEPTH = None
def prepare(n):
    global SR_M, DEPTH
    p = f"{CACHE}/{n}_hd.png"
    src = Image.open(io.BytesIO(get(BASE + f"{n}.jpg"))).convert("RGB")
    if not os.path.exists(p):
        try:
            SR_M = SR_M or upscale_model()
            x = ten(src); h, w = x.shape[-2:]; T, P = 256, 16
            out = torch.zeros(1, 3, h * 2, w * 2, device=dev)
            for y in range(0, h, T):
                for xx_ in range(0, w, T):
                    y0, x0 = max(y - P, 0), max(xx_ - P, 0); y1, x1 = min(y + T + P, h), min(xx_ + T + P, w)
                    tile = x[:, :, y0:y1, x0:x1]; th, tw = tile.shape[-2:]
                    tile = F.pad(tile, (0, (-tw) % 8, 0, (-th) % 8), mode="replicate")
                    with torch.no_grad(): r = SR_M(pixel_values=tile).reconstruction[:, :, :th * 4, :tw * 4]
                    r = F.interpolate(r, scale_factor=.5, mode="area")
                    h2, w2 = min(T, h - y) * 2, min(T, w - xx_) * 2
                    out[:, :, y*2:y*2+h2, xx_*2:xx_*2+w2] = r[:, :, (y-y0)*2:(y-y0)*2+h2, (xx_-x0)*2:(xx_-x0)*2+w2]
            hd = Image.fromarray((out.clamp(0, 1)[0].permute(1, 2, 0) * 255).byte().cpu().numpy())
        except Exception as e:
            print("upscale off:", e); hd = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
        hd.save(p)
    hd = Image.open(p).convert("RGB")
    dep = torch.zeros(1, 1, 64, 36, device=dev)
    try:
        if DEPTH is None:
            from transformers import pipeline
            DEPTH = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
        d = DEPTH(src)["predicted_depth"].float().to(dev); d = d.reshape(1, 1, *d.shape[-2:])
        dep = (d - d.min()) / (d.max() - d.min() + 1e-6) - .5
        dep = F.avg_pool2d(F.interpolate(dep, (512, 288), mode="bilinear"), 9, 1, 4)
    except Exception as e: print("depth off:", e)
    return ten(hd), dep

# ---------- timeline (seconds are real beat times of the track) ----------
# start, image, cam0 (x,y,zoom), cam1, roll0, roll1, transition in, label
S = [
 (0.00, 9, (.50,.72,1.55), (.50,.56,1.30), 0, 0, "fade", None),
 (6.83, 9, (.49,.45,2.00), (.49,.47,1.55), -2, 1, "iris", None),
 (11.40, 3, (.50,.49,1.00), (.50,.49,1.28), -6, 2, "flash", None),
 (16.02, 4, (.51,.45,1.05), (.51,.43,1.85), 0, 14, "zoom", None),
 (19.64, 4, (.51,.42,2.00), (.51,.42,3.40), 14, 34, "none", None),
 (21.50, 1, (.50,.40,1.45), (.50,.43,1.06), 0, 0, "flash", "EARTH"),
 (23.82, 2, (.34,.66,2.10), (.46,.68,1.75), -3, 0, "whip", "EUROPE"),
 (26.12, 2, (.50,.50,1.00), (.50,.54,1.22), 0, 0, "zoom", None),
 (28.44, 6, (.30,.27,2.10), (.34,.33,1.65), 4, 0, "shatter", "THE AMERICAS"),
 (30.77, 3, (.54,.47,2.20), (.46,.50,1.80), 0, -5, "spin", "ASIA"),
 (33.07, 5, (.36,.50,1.60), (.62,.66,1.45), -8, 4, "whip", "CITY LIGHTS"),
 (35.36, 7, (.50,.60,1.05), (.42,.53,1.55), 0, 0, "halftone", None),
 (37.66, 0, (.50,.50,1.0), (.50,.50,1.0), 0, 0, "glitch", None),     # card collage
 (40.57, 8, (.50,.22,1.55), (.50,.34,1.35), 0, 0, "flash", "LOOK UP"),
 (43.47, 8, (.55,.45,1.10), (.48,.68,1.45), 3, -3, "none", None),
 (46.35, 5, (.56,.38,2.10), (.52,.40,1.40), 6, 0, "zoom", None),
 (48.65, 6, (.50,.50,1.45), (.46,.50,1.00), -6, 0, "iris", None),
]
# one-beat rapid cuts
for i, (t, n, c, z) in enumerate([(50.97,1,.38,2.0),(51.53,2,.70,1.8),(52.11,7,.41,1.9),(52.69,3,.50,1.25),
                                   (53.27,8,.75,1.6),(53.85,5,.70,1.9),(54.43,4,.42,2.3),(55.01,9,.45,2.2)]):
    cx = {1:.50,2:.40,7:.45,3:.52,8:.50,5:.45,4:.51,9:.49}[n]
    S.append((t, n, (cx, c, z), (cx, c, z * .84), (-1)**i * 4, 0, ["glitch","whip","zoom","spin"][i % 4], None))
S += [(55.59, 4, (.51,.43,2.3), (.50,.48,1.02), 24, 0, "flash", "HOME"),]
WORDS = [(2.32, 6.83, "BEFORE ALL ELSE", 86, 370), (7.38, 11.3, "THERE WAS LIGHT", 86, 370),
         (11.45, 15.9, "AND ONE SMALL WORLD", 70, 350), (16.05, 19.6, "THE ONLY", 110, 1150), (17.81, 19.6, "PLACE WE KNOW", 82, 1260),
         (57.3, 60.0, "LOOK AFTER IT", 76, 1240)]
def fr(t): return int(round(t * FPS))

yy, xx = torch.meshgrid(torch.arange(H, device=dev) - H / 2 + .5, torch.arange(W, device=dev) - W / 2 + .5, indexing="ij")
nx_, ny_ = xx / (W / 2), yy / (H / 2)
base_grid = torch.stack([nx_, ny_], -1)[None]
IM = {}

def ease(u):  # speed ramp: fast in, slow middle, fast out
    u = min(max(u, -.15), 1.15); return u + .12 * math.sin(2 * math.pi * u)

def smooth(a, b, x):
    t = ((x - a) / (b - a)).clamp(0, 1); return t * t * (3 - 2 * t)

def living(n, X, Y, sw, sh, u):   # moves parts of the picture itself
    if n == 3:                    # rotate the globe as a real sphere
        cx, cy, R = .501 * sw, .489 * sh, .340 * sw
        ax, ay = (X - cx) / R, (Y - cy) / R; r = torch.sqrt(ax*ax + ay*ay)
        az = torch.sqrt((1 - r*r).clamp(min=0)); cl = torch.sqrt((1 - ay*ay).clamp(min=0))
        lon = torch.atan2(ax, az) + .34 * (u - .5)
        lon = torch.where(lon > 1.5708, 3.1416 - lon, lon); lon = torch.where(lon < -1.5708, -3.1416 - lon, lon)
        m = 1 - smooth(.86, .99, r)
        X = X + (cx + cl * torch.sin(lon) * R - X) * m
    if n == 4:                    # swirl the cloud vortex around the planet
        cx, cy, R = .509 * sw, .422 * sh, .142 * sw
        ax, ay = X - cx, Y - cy; r = torch.sqrt(ax*ax + ay*ay)
        ang = .30 * (u - .5) * smooth(1.35 * R, 2.4 * R, r) * torch.exp(-r / (9 * R))
        c, s = torch.cos(ang), torch.sin(ang)
        X, Y = cx + c * ax - s * ay, cy + s * ax + c * ay
    return X, Y

def view(n, cam, roll, u, gx=xx, gy=yy, outw=W, outh=H):
    img, dep = IM[n]; sh, sw = img.shape[-2:]
    cx, cy, z = cam; sc = max(outw / sw, outh / sh) * max(z, 1.0)
    a = math.radians(roll); c, s = math.cos(a), math.sin(a)
    hw, hh = outw / 2 / sc, outh / 2 / sc
    px = min(max(cx * sw, hw), sw - hw) if 2 * hw <= sw else sw / 2
    py = min(max(cy * sh, hh), sh - hh) if 2 * hh <= sh else sh / 2
    X = (c * gx - s * gy) / sc + px; Y = (s * gx + c * gy) / sc + py
    d = F.grid_sample(dep, torch.stack([X / sw * 2 - 1, Y / sh * 2 - 1], -1)[None], align_corners=False)[0, 0]
    X = X + d * sw * .030 * (u - .5); Y = Y + d * sh * .010 * math.sin(math.pi * u)
    X, Y = living(n, X, Y, sw, sh, u)
    g = torch.stack([X / sw * 2 - 1, Y / sh * 2 - 1], -1)[None]
    out = F.grid_sample(img, g, padding_mode="reflection", align_corners=False)
    return out, (px, py, sc, a)

stars = None
def star_layer():
    g = torch.Generator(device=dev).manual_seed(11)
    s = torch.zeros(1, 1, H + 300, W + 300, device=dev)
    ys = torch.randint(0, H + 300, (700,), generator=g, device=dev); xs = torch.randint(0, W + 300, (700,), generator=g, device=dev)
    s[0, 0, ys, xs] = torch.rand(700, generator=g, device=dev) ** 3 * 3
    return (F.avg_pool2d(s, 3, 1, 1) * 2.6).clamp(0, 1)

def segment_dist(x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0; l = vx*vx + vy*vy + 1e-6
    t = (((xx - x0) * vx + (yy - y0) * vy) / l).clamp(0, 1)
    return torch.sqrt((xx - x0 - t * vx) ** 2 + (yy - y0 - t * vy) ** 2), t

def meteors(img, t):
    g = random.Random(5); add = torch.zeros(H, W, device=dev)
    for i in range(14):
        born = g.uniform(40.4, 46.2); x = g.uniform(-200, 620); y = g.uniform(-960, -250); L = g.uniform(160, 420)
        a = (t - born) / .7
        if 0 <= a <= 1:
            hx, hy = x - a * 640, y + a * 540
            d, s = segment_dist(hx + L * .76, hy - L * .65, hx, hy)
            add += torch.exp(-d / 2.6) * s ** 2 * math.sin(math.pi * a) * 1.4
    return img + add[None, None] * torch.tensor([.8, .9, 1.], device=dev).view(1, 3, 1, 1)

SUNS = {1: [(.504, .378)], 9: [(.484, .449), (.484, .556)], 5: [(.56, .355)], 7: [(.49, .405)]}
def flares(img, n, st, power):
    if n not in SUNS: return img
    sh, sw = IM[n][0].shape[-2:]; px, py, sc, a = st
    for k, (u, v) in enumerate(SUNS[n]):
        dx, dy = (u * sw - px) * sc, (v * sh - py) * sc
        x, y = math.cos(a) * dx + math.sin(a) * dy, -math.sin(a) * dx + math.cos(a) * dy
        r = torch.sqrt((xx - x) ** 2 + (yy - y) ** 2); p = power * (1 if k == 0 else .5)
        glow = torch.exp(-r / (45 + 60 * p)) * .28 * p + torch.exp(-((yy - y) / 3.5) ** 2) * torch.exp(-(xx - x).abs() / (280 + 320 * p)) * .4 * p
        col = torch.tensor([.55, .75, 1.] if n == 7 else [1., .66, .32], device=dev).view(1, 3, 1, 1)
        img = 1 - (1 - img.clamp(0, 1)) * (1 - (glow[None, None] * col).clamp(0, 1))
    return img

def cards(f):   # pop-up photo cards on each beat
    t = f / FPS
    bg, _ = view(2, (.5, .55, 1.3 + .05 * (t - 37.66)), 0, .5)
    bg = F.interpolate(F.avg_pool2d(F.interpolate(bg, scale_factor=.25, mode="bilinear"), 9, 1, 4), (H, W), mode="bilinear") * .42
    for n, at, x, y, w, h, rot, cam in [(1, 37.66, -240, -560, 460, 620, -6, (.5,.4,1.3)), (6, 38.27, 250, -270, 460, 620, 5, (.35,.3,1.4)),
                                        (7, 38.85, -235, 180, 470, 640, 4, (.45,.55,1.5)), (8, 39.43, 245, 480, 470, 640, -5, (.5,.4,1.2)),
                                        (3, 39.98, 0, -20, 620, 820, 0, (.5,.49,1.5))]:
        if t < at: continue
        a = min((t - at) / .22, 1); s = 1 + .5 * (1 - a) ** 3 - .06 * math.sin(math.pi * a)
        r = math.radians(rot + 14 * (1 - a) ** 2)
        lx = (math.cos(r) * (xx - x) + math.sin(r) * (yy - y)) / s; ly = (-math.sin(r) * (xx - x) + math.cos(r) * (yy - y)) / s
        inside = ((w / 2 - lx.abs()).clamp(0, 1) * (h / 2 - ly.abs()).clamp(0, 1))[None, None]
        shadow = (((w / 2 + 50 - lx.abs()) / 60).clamp(0, 1) * ((h / 2 + 50 - ly.abs()) / 60).clamp(0, 1))[None, None]
        bg = bg * (1 - .55 * shadow * a)
        ph, _ = view(n, (cam[0], cam[1], cam[2] + .12 * (t - at)), 0, .5, lx, ly, w, h)
        border = ((torch.minimum(w / 2 - lx.abs(), h / 2 - ly.abs())) < 10)[None, None]
        ph = torch.where(border, torch.full_like(ph, .95), ph)
        bg = bg * (1 - inside) + ph * inside
    return bg

def shot(i, f):
    s = S[i]; a = fr(s[0]); b = fr(S[i + 1][0]) if i + 1 < len(S) else TOTAL
    t = f / FPS; n = s[1]
    if n == 0: return cards(f)
    k = ENV[min(f, TOTAL - 1)]; hard = 21.5 <= t < 55.6
    acc = 0; st = None
    for o in (-.25, 0, .25):
        u = (f + o - a) / max(b - a, 1); r = ease(u) if hard else min(max(u, -.1), 1.1)
        cam = [s[2][j] + (s[3][j] - s[2][j]) * r for j in range(3)]
        since = max(f + o - a, 0) / FPS
        shake = math.exp(-since * 6) if hard else 0
        cam[2] *= 1 + (.06 if hard else .012) * k
        cam[0] += .012 * shake * math.sin((f + o) * 2.7) + .0025 * math.sin(t * 1.7)
        cam[1] += .007 * shake * math.sin((f + o) * 3.9) + .0018 * math.sin(t * 1.3)
        roll = s[4] + (s[5] - s[4]) * r + 1.5 * shake * math.sin((f + o) * 2.1)
        v, st = view(n, cam, roll, min(max(u, 0), 1)); acc = acc + v
    img = acc / 3
    dx, dy = int(150 + 90 * math.sin(t * .11)), int(150 + 90 * math.cos(t * .09))
    dark = (1 - img.mean(1, keepdim=True) * 7).clamp(0, 1)
    tw = .7 + .3 * math.sin(t * 5)
    img = img + stars[:, :, dy:dy + H, dx:dx + W] * dark * .55 * tw
    if n == 8 and 40.4 <= t < 46.9: img = meteors(img, t)
    return flares(img, n, st, .35 + .65 * k)

def radial(img, amt, spin=0.):
    acc = 0
    for i in range(10):
        q = i / 9; sc = 1 + amt * q; a = spin * (q - .5); c, s = math.cos(a), math.sin(a)
        X, Y = (c * xx - s * yy) / sc / (W / 2), (s * xx + c * yy) / sc / (H / 2)
        acc = acc + F.grid_sample(img, torch.stack([X, Y], -1)[None], padding_mode="reflection", align_corners=False)
    return acc / 10

def whip(img, shift, blur):
    acc = 0
    for i in range(12):
        g = torch.stack([nx_ + shift + blur * (i / 11 - .5), ny_], -1)[None]
        acc = acc + F.grid_sample(img, g, padding_mode="reflection", align_corners=False)
    return acc / 12

def rgb(img, k):
    k = int(k)
    return img if k == 0 else torch.cat([torch.roll(img[:, :1], k, 3), img[:, 1:2], torch.roll(img[:, 2:], -k, 3)], 1)

SHARDS = []
def make_shards():
    g = random.Random(3); GX, GY = 4, 7
    P = {(i, j): ((i / GX + (g.uniform(-.08, .08) if 0 < i < GX else 0)) * W, (j / GY + (g.uniform(-.05, .05) if 0 < j < GY else 0)) * H)
         for i in range(GX + 1) for j in range(GY + 1)}
    for i in range(GX):
        for j in range(GY):
            q = [P[i, j], P[i+1, j], P[i+1, j+1], P[i, j+1]]
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(tri, fill=255)
                SHARDS.append((ten(m.convert("RGB"))[:, :1], sum(p[0] for p in tri) / 1.5 / W - 1, sum(p[1] for p in tri) / 1.5 / H - 1,
                               g.uniform(-70, 70), g.uniform(.8, 1.5)))

def shatter(A, B, p):
    out = B; e = p ** 1.6
    for m, cx, cy, spin, sp in SHARDS:
        a = math.radians(spin * e); c, s = math.cos(a), math.sin(a)
        X, Y = (nx_ - cx - cx * e * 1.5 * sp) * W / 2, (ny_ - cy - cy * e * sp - e * e) * H / 2
        g = torch.stack([(c * X + s * Y) / (W / 2) + cx, (-s * X + c * Y) / (H / 2) + cy], -1)[None]
        r = F.grid_sample(torch.cat([A, m], 1), g, align_corners=False)
        out = out * (1 - r[:, 3:]) + r[:, :3] * r[:, 3:]
    return out

def halftone(A, B, p):
    c = 58.0; u, v = (xx + yy) * .7071, (xx - yy) * .7071
    d = torch.sqrt((torch.remainder(u, c) - c / 2) ** 2 + (torch.remainder(v, c) - c / 2) ** 2)
    rad = (p * 1.9 - (yy / H + .5) * .9).clamp(0, 1) * c * .76
    m = (rad - d).clamp(0, 1)[None, None]; e = ((rad + 5 - d).clamp(0, 1)[None, None] - m).clamp(0, 1)
    return (A * (1 - m) + B * m) * (1 - e) + torch.tensor([1., .7, .3], device=dev).view(1, 3, 1, 1) * e

GOLD = None; LABELS = []
def make_text():
    p = f"{CACHE}/cinzel.ttf"
    if not os.path.exists(p): open(p, "wb").write(get("https://raw.githubusercontent.com/google/fonts/main/ofl/cinzel/Cinzel%5Bwght%5D.ttf"))
    def make(text, size, y):
        while True:
            font = ImageFont.truetype(p, size)
            try: font.set_variation_by_name("Bold")
            except Exception: pass
            box = font.getbbox(text)
            if box[2] - box[0] <= 760: break
            size -= 4
        m = Image.new("L", (W, H)); ImageDraw.Draw(m).text((W / 2, y), text, font=font, anchor="mm", fill=255)
        sh = m.filter(ImageFilter.GaussianBlur(14))
        return ten(m.convert("RGB"))[:, :1], ten(sh.convert("RGB"))[:, :1], y / H * 2 - 1
    for a, b, t, size, y in WORDS: LABELS.append((a, b, *make(t, size, y)))
    for i, s in enumerate(S):
        if s[7]:
            end = S[i + 1][0] if i + 1 < len(S) else 60
            big = 210 if s[7] in ("EARTH", "HOME") else 100
            LABELS.append((s[0] + .05, end - .05, *make(s[7], big, 430 if s[7] != "HOME" else 390)))

def text(img, t):
    g = ((yy / H + .5) * 1.0)
    gold = torch.stack([1.0 - .08 * g, .90 - .25 * g, .66 - .35 * g])[None]
    for a, b, m, sh, cy in LABELS:
        if not a <= t < b: continue
        u = min((t - a) / .45, 1); al = min(u * 1.6, 1, (b - t) / .15)
        sc = 1 + .35 * (1 - u) ** 3 + .025 * (t - a)
        gr = torch.stack([nx_ / sc, (ny_ - cy) / sc + cy], -1)[None]
        mm = F.grid_sample(m, gr, align_corners=False) * al; ss = F.grid_sample(sh, gr, align_corners=False) * al
        img = img * (1 - (1.5 * ss).clamp(0, .8))
        img = img * (1 - mm) + gold * mm + (ss * .22) * gold
    return img

lw = torch.tensor([.299, .587, .114], device=dev).view(1, 3, 1, 1)
vig = 1 - .3 * ((nx_ ** 2 + ny_ ** 2) / 2) ** 1.5
def grade(img, f):
    img = img.clamp(0, 1); img = img + .28 * (img * img * (3 - 2 * img) - img)
    l = (img * lw).sum(1, keepdim=True); img = l + (img - l) * 1.1
    s = F.interpolate((img - .62).clamp(0, 1), scale_factor=.125, mode="bilinear")
    for _ in range(3): s = F.avg_pool2d(s, 9, 1, 4)
    img = 1 - (1 - img.clamp(0, 1)) * (1 - (F.interpolate(s, (H, W), mode="bilinear") * .8).clamp(0, 1))
    g = torch.Generator(device=dev).manual_seed(f)
    return img * vig + torch.randn(1, 1, H, W, generator=g, device=dev) * .016

def frame(f):
    t = f / FPS
    i = max(n for n, s in enumerate(S) if fr(s[0]) <= f)
    s = S[i]; a = fr(s[0]); since = f - a; kind = s[6]
    img = shot(i, f)
    if i + 1 < len(S):
        left = fr(S[i + 1][0]) - f; nk = S[i + 1][6]
        if nk == "zoom" and left <= 5: img = radial(img, .6 * (1 - (left - 1) / 5) ** 1.5)
        if nk == "whip" and left <= 5: q = 1 - (left - 1) / 5; img = whip(img, q * q * .9, q * .8)
        if nk == "spin" and left <= 5: q = 1 - (left - 1) / 5; img = radial(img, .25 * q, .7 * q)
    if i > 0:
        if kind == "zoom" and since < 6: img = radial(img, .5 * (1 - since / 6))
        if kind == "whip" and since < 6: q = 1 - since / 6; img = whip(img, -q * q * .9, q * .8)
        if kind == "spin" and since < 7: q = 1 - since / 7; img = radial(img, .25 * q, -.7 * q)
        if kind == "shatter" and since < 13: img = shatter(shot(i - 1, a - 1), img, (since + 1) / 14)
        if kind == "halftone" and since < 11: img = halftone(shot(i - 1, a - 1), img, (since + 1) / 12)
        if kind == "iris" and since < 14:
            q = (since + 1) / 15; rad = (q ** 2.2) * 1150 + 20
            r = torch.sqrt(xx * xx + yy * yy)
            m = ((rad - r) / 4).clamp(0, 1)[None, None]
            img = shot(i - 1, a - 1) * (1 - m) + img * m + torch.exp(-((r - rad) / 14) ** 2)[None, None] * .8 * (1 - q)
        if kind == "glitch" and since < 4:
            g = random.Random(f)
            for _ in range(12):
                y = g.randrange(0, H - 120); h = g.randrange(14, 120)
                img[:, :, y:y + h] = torch.roll(img[:, :, y:y + h].clone(), g.randrange(-120, 120), 3)
            img = rgb(img, 26 * (1 - since / 4))
    img = grade(img, f)
    if 21.5 <= t < 55.6: img = rgb(img, 9 * max(ENV[f] - .45, 0))
    img = text(img, t)
    if kind == "flash" and since < 12: img = img + (1 - since / 12) ** 2.2 * (1.0 if t < 22 else .7)
    fade = min(1, t / 1.6, (60 - t) / 1.2)
    img = img * max(fade, 0)
    return (img.clamp(0, 1)[0].permute(1, 2, 0) * 255).byte().cpu().numpy()

with torch.no_grad():
    for n in range(1, 10): IM[n] = prepare(n)
    SR_M = DEPTH = None; torch.cuda.empty_cache()
    stars = star_layer(); make_shards(); make_text()
    if MODE == "stills":
        ts = [3.5, 7.1, 9, 11.8, 14, 17.5, 20.8, 22.5, 24.5, 27, 28.6, 29.8, 31.8, 34, 35.55, 36.8, 40.4, 41.8, 44.5, 47, 48.8, 52.3, 56.5, 58.8]
        sheet = Image.new("RGB", (1620, 1920))
        for k, t in enumerate(ts):
            sheet.paste(Image.fromarray(frame(fr(t))).resize((270, 480), Image.LANCZOS), (k % 6 * 270, k // 6 * 480))
        sheet.save(f"{OUT}/stills.jpg", quality=85)
    else:
        out = f"{OUT}/seg{SEG}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-c:v", "h264_nvenc", "-preset", "p6", "-b:v", "10M", "-maxrate", "11M", "-bufsize", "20M", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for f in range(SEG * 450, (SEG + 1) * 450): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); assert p.wait() == 0
        print("segment", SEG, round(os.path.getsize(out) / 1e6, 1), "MB")
