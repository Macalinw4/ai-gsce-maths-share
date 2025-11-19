# backend/topics_catalog.py

# Maths-Genie-style topic tree for GCSE (9–1).
# Keep it simple and opinionated for MVP. You can refine names/keys later.

TOPIC_TREE = [
    {
        "category": "Number",
        "slug": "number",
        "grades": {
            "1-3": [
                {"key": "number.fractions.basics", "name": "Fractions (basics)"},
                {"key": "number.decimals.rounding", "name": "Rounding & Place Value"},
                {"key": "number.percent.basic", "name": "Percentages (of an amount)"},
            ],
            "4-6": [
                {"key": "number.fractions.operations", "name": "Add/Subtract/Multiply/Divide Fractions"},
                {"key": "number.ratio.basic", "name": "Ratio (basic)"},
                {"key": "number.percent.change", "name": "Percentage Change"},
                {"key": "number.standard_form", "name": "Standard Form"},
                {"key": "number.powers_roots", "name": "Powers & Roots"},
            ],
            "7-9": [
                {"key": "number.surds", "name": "Surds"},
                {"key": "number.indices.laws", "name": "Laws of Indices"},
                {"key": "number.error_bounds", "name": "Bounds & Error Intervals"},
            ],
        },
    },
    {
        "category": "Algebra",
        "slug": "algebra",
        "grades": {
            "1-3": [
                {"key": "algebra.expressions.simplify", "name": "Simplifying Expressions"},
                {"key": "algebra.equations.one_step", "name": "One-Step Equations"},
            ],
            "4-6": [
                {"key": "algebra.equations.two_step", "name": "Two-Step/Linear Equations"},
                {"key": "algebra.expand.factorise", "name": "Expand & Factorise"},
                {"key": "algebra.graphs.linear", "name": "Straight Line Graphs"},
                {"key": "algebra.sequences.nth", "name": "Sequences & nth Term"},
                {"key": "algebra.inequalities", "name": "Inequalities"},
            ],
            "7-9": [
                {"key": "algebra.quadratics.solve", "name": "Solving Quadratics"},
                {"key": "algebra.quadratics.complete_square", "name": "Complete the Square"},
                {"key": "algebra.simultaneous", "name": "Simultaneous Equations"},
                {"key": "algebra.functions", "name": "Functions & Composite"},
                {"key": "algebra.rearranging", "name": "Rearranging Complex Formulae"},
            ],
        },
    },
    {
        "category": "Ratio, Proportion & Rates",
        "slug": "ratio",
        "grades": {
            "1-3": [
                {"key": "ratio.simplify", "name": "Simplifying Ratios"},
                {"key": "ratio.share", "name": "Sharing in a Given Ratio"},
            ],
            "4-6": [
                {"key": "ratio.direct_proportion", "name": "Direct Proportion"},
                {"key": "ratio.best_buys", "name": "Best Buys & Unit Rates"},
            ],
            "7-9": [
                {"key": "ratio.inverse_proportion", "name": "Inverse Proportion"},
                {"key": "ratio.compound_measures", "name": "Compound Measures (speed/density/pressure)"},
            ],
        },
    },
    {
        "category": "Geometry & Measure",
        "slug": "geometry",
        "grades": {
            "1-3": [
                {"key": "geometry.angles.basics", "name": "Basic Angle Facts"},
                {"key": "geometry.perimeter_area", "name": "Perimeter & Area (2D)"},
            ],
            "4-6": [
                {"key": "geometry.triangles.pythagoras", "name": "Pythagoras"},
                {"key": "geometry.trigonometry.basic", "name": "Right-Angled Trigonometry"},
                {"key": "geometry.transformations", "name": "Transformations"},
                {"key": "geometry.circles.arcs", "name": "Arc Length & Sector Area"},
                {"key": "geometry.bearings", "name": "Bearings"},
                {"key": "geometry.surface_volume", "name": "Surface Area & Volume"},
            ],
            "7-9": [
                {"key": "geometry.circles.theorems", "name": "Circle Theorems"},
                {"key": "geometry.vectors", "name": "Vectors"},
                {"key": "geometry.trigonometry.non_right", "name": "Sine/Cosine Rule & Area of Triangle"},
            ],
        },
    },
    {
        "category": "Probability",
        "slug": "probability",
        "grades": {
            "1-3": [
                {"key": "prob.basic", "name": "Basic Probability"},
            ],
            "4-6": [
                {"key": "prob.two_way_tables", "name": "Two-Way Tables"},
                {"key": "prob.tree_diagrams", "name": "Tree Diagrams (independent)"},
            ],
            "7-9": [
                {"key": "prob.conditional", "name": "Conditional Probability"},
            ],
        },
    },
    {
        "category": "Statistics",
        "slug": "statistics",
        "grades": {
            "1-3": [
                {"key": "stats.mean_median_mode", "name": "Mean/Median/Mode & Range"},
                {"key": "stats.bar_pie_line", "name": "Bar/Pie/Line Charts"},
            ],
            "4-6": [
                {"key": "stats.frequency_tables", "name": "Averages from Tables"},
                {"key": "stats.scatter", "name": "Scatter Graphs & Correlation"},
            ],
            "7-9": [
                {"key": "stats.box_plots_cumfreq", "name": "Box Plots & Cumulative Frequency"},
                {"key": "stats.histograms", "name": "Histograms"},
            ],
        },
    },
]

# (Optional) a quick lookup for a topic’s suggested grade band (for filtering)
TOPIC_TO_BAND = {
    item["key"]: band
    for block in TOPIC_TREE
    for band, topics in block["grades"].items()
    for item in topics
}
