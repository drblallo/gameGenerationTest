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

# What a Heatmap is made of
enum HeatmapCells:
    squares
    # With a corner at the top. Rows 1, 3, 5 and so on are half a hex further right.
    hexes
    # With an edge at the top. Columns 1, 3, 5 and so on are half a hex lower.
    flat_hexes
    # Column 0, row 0 points up, and its neighbours point down.
    triangles

# How often each cell of a board is used. Column 0, row 0 is at the top left, and there can be 50 of each. Counts can be
# below zero, such as the points that a cell cost. Then the chart shows the average of a game.
cls Heatmap:
    Vector<Int> columns
    Vector<Int> rows
    Vector<Float> counts
    # The size of the board, always needed. Cells that nobody uses show too.
    Int width
    Int height
    # Such as HeatmapCells::hexes. Squares if you leave it out.
    HeatmapCells cells
    Vector<Int> missing_columns
    Vector<Int> missing_rows
    # What is counted. "moves" if it is empty.
    String unit

    fun add(Int column, Int row):
        self.add(column, row, 1.0)

    fun add(Int column, Int row, Float count):
        self.columns.append(column)
        self.rows.append(row)
        self.counts.append(count)

    # For a board that isn't a rectangle: there is no cell here.
    fun leave_out(Int column, Int row):
        self.missing_columns.append(column)
        self.missing_rows.append(row)

# How often each spot of a picture is used, such as the regions of a map. Counts can be below zero, as in a Heatmap.
cls PictureHeatmap:
    # A file in images/, such as "map.webp"
    String picture
    # The size that spots are measured in, always needed. Take the one that src/ui.rl draws the picture with, and then spots are
    # where pieces are. 0, 0 is at the top left.
    Int width
    Int height
    # How far a spot glows. Small if you leave it out.
    Int radius
    Vector<String> names
    Vector<Int> xs
    Vector<Int> ys
    Vector<Float> counts
    # What is counted. "moves" if it is empty.
    String unit

    # There is a spot here, and what it is called. It shows even if nobody uses it.
    fun place(Int x, Int y, String name):
        self.names.append(name)
        self.xs.append(x)
        self.ys.append(y)
        self.counts.append(0.0)

    fun add(Int x, Int y):
        self.add(x, y, 1.0)

    fun add(Int x, Int y, Float count):
        self.place(x, y, ""s)
        self.counts.back() = count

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

# How often each choice wins. Add every player who made a choice, and those who lost too.
cls WinRate:
    Vector<String> choices
    # 1.0 for a win, 0.0 for a loss
    Vector<Float> wins
    # What is counted. "times" if it is empty.
    String unit

    fun add(String choice, Bool won):
        self.add(choice, float(int(won)))

    # For shared wins, such as 0.5 for a tie of two
    fun add(String choice, Float share):
        self.choices.append(choice)
        self.wins.append(share)

# How something changes, such as the points in each round. Every name is a line, and there can be 6. The chart shows the
# average of all values that a line has at the same x.
cls Lines:
    Vector<String> names
    Vector<Float> xs
    Vector<Float> ys
    String x_label
    String y_label
    # What is counted. "games" if it is empty.
    String unit

    fun add(String line, Float x, Float y):
        self.names.append(line)
        self.xs.append(x)
        self.ys.append(y)

    fun add(String line, Int x, Int y):
        self.add(line, float(x), float(y))

    fun add(String line, Int x, Float y):
        self.add(line, float(x), y)
