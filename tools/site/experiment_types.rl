# What an experiment can return: what it counted in one game. The site adds up the objects of all games, and saves only
# the totals. The type decides the chart. Copy this file next to your own code to compile and test your experiments.
import collections.vector
import string

# Parts of a whole. Adding "Red"s in every game that red won, and "Blue"s in the others, gives the share of each.
cls Percentage:
    Vector<String> labels
    Vector<Float> counts
    # What is counted. "games" if it is empty.
    String unit

    fun add(String label):
        self.add(label, 1.0)

    fun add(String label, Float count):
        self.labels.append(label)
        self.counts.append(count)

# How often each number comes up, such as the length of the game.
cls Distribution:
    Vector<Float> values
    # What the numbers are, such as "Moves in a game"
    String x_label
    String unit

    fun add(Float value):
        self.values.append(value)

    fun add(Int value):
        self.values.append(float(value))

# How often each square of a board is used. Column 0, row 0 is at the top left, and there can be 50 of each.
cls Heatmap:
    Vector<Int> columns
    Vector<Int> rows
    Vector<Float> counts
    # The size of the board, always needed. Squares that nobody uses show too.
    Int width
    Int height
    # What is counted. "moves" if it is empty.
    String unit

    fun add(Int column, Int row):
        self.add(column, row, 1.0)

    fun add(Int column, Int row, Float count):
        self.columns.append(column)
        self.rows.append(row)
        self.counts.append(count)

# Two numbers that may belong together. Games with about the same numbers share a dot.
cls Scatterplot:
    Vector<Float> xs
    Vector<Float> ys
    String x_label
    String y_label
    String unit

    fun add(Float x, Float y):
        self.xs.append(x)
        self.ys.append(y)
