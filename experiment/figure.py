"""Draw a cross section and the full displacement field for a single mesh."""

import numpy as np


def draw(actual, estimate, row):
    n = len(actual)
    error = np.abs(actual - estimate)
    col = int(np.argmax(error[row]))
    y_axis = np.linspace(-1, 1, n)
    ink, teal, amber = "#123e45", "#007869", "#ac4212"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 510" '
             'width="960" height="510" role="img" aria-labelledby="heading desc">',
             '<title id="heading">A local peak lost in reconstruction</title>',
             '<desc id="desc">A cross section through the bump compares input and '
             'reconstructed heights. A map shows where the two surfaces differ.</desc>',
             '<rect width="960" height="510" fill="#f6f8f4" rx="16"/>',
             '<g font-family="Arial, sans-serif">']

    def label(x, y, text, size=16, fill=ink, weight=400, align="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                     f'font-weight="{weight}" text-anchor="{align}">{text}</text>')

    def line(x1, y1, x2, y2, color, width=1, dash="none"):
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                     f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    label(34, 34, "SYNTHETIC SURFACE  01    /    10 PRINCIPAL COMPONENTS", 14, teal, 700)
    label(33, 78, "A low average error hides a missing peak", 33, ink, 700)
    label(36, 125, f"Height along the cut at y = {y_axis[row]:.4f}", 19, ink, 700)
    label(632, 125, "Absolute error by vertex", 19, ink, 700)

    def px(i):
        return round(74 + 485 * i / (n - 1), 2)

    def py(z):
        return round(380 - z * 440, 2)

    for tick in [0, 0.1, 0.2, 0.3, 0.4, 0.5]:
        line(74, py(tick), 559, py(tick), "#cfdcd8")
        label(65, py(tick) + 5, f"{tick:.1f}", 15, align="end")
    for i in range(0, n, 8):
        label(px(i), 425, f"{y_axis[i]:g}", 15, align="middle")
    label(578, 425, "x", 16, ink, 700)
    for surface, color, dash in [(actual, teal, "none"), (estimate, amber, "9 5")]:
        points = " ".join(f"{px(i)},{py(z)}" for i, z in enumerate(surface[row]))
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                     f'stroke-dasharray="{dash}" stroke-width="4" stroke-linejoin="round"/>')
    low, high = py(estimate[row, col]), py(actual[row, col])
    line(px(col), low, px(col), high, ink, 1.5, "4 3")
    label(px(col) + 34, (low + high)/2, f"gap {error[row,col]:.4f}", 17, ink, 700)
    line(74, 465, 110, 465, teal, 4)
    label(122, 471, "Input", 18, teal, 700)
    line(244, 465, 284, 465, amber, 4, "9 5")
    label(296, 471, "Reconstruction", 18, amber, 700)

    stops = ["#123e45", "#17575a", "#1f7571", "#238878", "#47a086",
             "#76b98e", "#adce92", "#d9e498", "#fff4aa"]
    for j in range(n):
        for i in range(n):
            color = stops[min(8, int(9 * error[j, i] / 0.20))]
            parts.append(f'<rect x="{632+i*8}" y="{152+(n-j-1)*8}" width="8" '
                         f'height="8" fill="{color}"/>')
    cut = 156 + (n-row-1)*8
    line(623, cut, 905, cut, "#fff", 1.6, "6 4")
    for i, color in enumerate(stops):
        parts.append(f'<rect x="{632+i*29}" y="437" width="29" height="11" fill="{color}"/>')
    label(632, 470, "0", 15)
    label(893, 470, "0.20", 15, align="end")
    label(762, 470, "grid units", 15, align="middle")
    return "\n".join(parts + ["</g></svg>", ""])
