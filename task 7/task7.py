import math
from tkinter import filedialog, simpledialog
import matplotlib.pyplot as plt
from CompareSignal import Compare_Signals


def read_signal(path):
    f = open(path)
    lines = f.readlines()
    f.close()
    x = []
    y = []
    for line in lines[3:]:
        parts = line.split()
        x.append(int(parts[0]))
        y.append(float(parts[1]))
    return x, y


def show(x, y, title):
    plt.subplot(1, 2, 1)
    plt.plot(x, y)
    plt.title(title + " (continuous)")
    plt.subplot(1, 2, 2)
    plt.stem(x, y)
    plt.title(title + " (discrete)")


def window(name, n, N):
    # Table 3 window functions
    if name == "rectangular":
        return 1
    if name == "hanning":
        return 0.5 + 0.5 * math.cos(2 * math.pi * n / N)
    if name == "hamming":
        return 0.54 + 0.46 * math.cos(2 * math.pi * n / N)
    return 0.42 + 0.5 * math.cos(2 * math.pi * n / (N - 1)) + 0.08 * math.cos(4 * math.pi * n / (N - 1))


def ideal(kind, n, f1, f2):
    # Table 2 ideal impulse response hD(n), f1 = fc for low and high
    if n == 0:
        if kind == "low":
            return 2 * f1
        if kind == "high":
            return 1 - 2 * f1
        if kind == "bandpass":
            return 2 * (f2 - f1)
        return 1 - 2 * (f2 - f1)
    w1 = 2 * math.pi * f1
    w2 = 2 * math.pi * f2
    if kind == "low":
        return 2 * f1 * math.sin(n * w1) / (n * w1)
    if kind == "high":
        return -2 * f1 * math.sin(n * w1) / (n * w1)
    if kind == "bandpass":
        return 2 * f2 * math.sin(n * w2) / (n * w2) - 2 * f1 * math.sin(n * w1) / (n * w1)
    return 2 * f1 * math.sin(n * w1) / (n * w1) - 2 * f2 * math.sin(n * w2) / (n * w2)


def fir_filter():
    file = filedialog.askopenfilename(title="Choose the signal to filter")
    kind = simpledialog.askstring("FIR Filter", "Filter type (low, high, bandpass, bandstop):")
    fs = simpledialog.askfloat("FIR Filter", "Sampling frequency (Hz):")
    f2 = 0
    if kind == "low" or kind == "high":
        f1 = simpledialog.askfloat("FIR Filter", "Cut off frequency fc (Hz):")
    else:
        f1 = simpledialog.askfloat("FIR Filter", "f1 (Hz):")
        f2 = simpledialog.askfloat("FIR Filter", "f2 (Hz):")
    attenuation = simpledialog.askfloat("FIR Filter", "Stop band attenuation (dB):")
    transition = simpledialog.askfloat("FIR Filter", "Transition band (Hz):")

    # choose the window from the stop band attenuation (Table 3)
    if attenuation <= 21:
        name = "rectangular"
        factor = 0.9
    elif attenuation <= 44:
        name = "hanning"
        factor = 3.1
    elif attenuation <= 53:
        name = "hamming"
        factor = 3.3
    else:
        name = "blackman"
        factor = 5.5

    # N from the normalized transition width, and N must be odd
    N = math.ceil(factor / (transition / fs))
    if N % 2 == 0:
        N = N + 1

    # move the edges by half the transition band, then normalize by fs
    if kind == "low":
        f1 = f1 + transition / 2
    elif kind == "high":
        f1 = f1 - transition / 2
    elif kind == "bandpass":
        f1 = f1 - transition / 2
        f2 = f2 + transition / 2
    else:
        f1 = f1 + transition / 2
        f2 = f2 - transition / 2
    f1 = f1 / fs
    f2 = f2 / fs

    # coefficients h(n) = hD(n) * w(n) for n from -(N-1)/2 to (N-1)/2
    middle = (N - 1) // 2
    hx = []
    h = []
    for n in range(-middle, middle + 1):
        hx.append(n)
        h.append(ideal(kind, n, f1, f2) * window(name, n, N))
    print("Window:", name, " N =", N)

    # save the coefficients to a text file
    save = filedialog.asksaveasfilename(title="Save the coefficients as", defaultextension=".txt")
    if save:
        f = open(save, "w")
        f.write("0\n0\n" + str(N) + "\n")
        for i in range(N):
            f.write(str(hx[i]) + " " + str(h[i]) + "\n")
        f.close()

    # convolve the input signal with the coefficients
    x, y = read_signal(file)
    rx = []
    result = []
    for n in range(len(y) + N - 1):
        rx.append(x[0] + hx[0] + n)
        result.append(0)
    for i in range(len(y)):
        for j in range(N):
            result[i + j] = result[i + j] + y[i] * h[j]

    file = filedialog.askopenfilename(title="Choose the expected coefficients file (Cancel to skip)")
    if file:
        Compare_Signals(file, hx, h)
    file = filedialog.askopenfilename(title="Choose the expected filtered signal file (Cancel to skip)")
    if file:
        Compare_Signals(file, rx, result)
    show(rx, result, "Filtered")
    plt.show()
