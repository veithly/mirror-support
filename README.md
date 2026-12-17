# Mirror Support

An exact index for a finite set of signed integers. A target t supports x if
both x and t−x belong to the set. Query the smallest and largest supported
point, or get one point distinguishing two target columns.

    >>> from mirror_support import SupportIndex
    >>> index = SupportIndex([1, 2, 4, 5])
    >>> index.bounds(5)
    SupportBounds(minimum=1, maximum=4)
    >>> index.separator(5, 6)
    Separation(point=5, first_has_point=False, second_has_point=True)
    >>> index.separator(0, 20) is None
    True

Each nonempty column is symmetric about t/2. Thus its maximum is t minus its
minimum, and two distinct targets cannot have the same nonempty column. If
a<b and the minimum p of column a is also present in column b, b−p is in
column b and exceeds the maximum a−p of column a. Otherwise p already
separates them. If the first column is empty, the other minimum suffices
unless both columns are empty.

Construction sorts the distinct input points. The first query for a target
scans the eligible lower-half candidates with exact hash membership checks;
subsequent queries reuse cached bounds. The cache retains one entry per
target queried. A separator for two targets needs at most two bounds
queries and never materializes complete support sets. Counts, products and
all comparisons are exact, including arbitrarily large integers.

Python 3.10+, no dependencies. Run `python -B -m unittest` and
`python -B -m doctest README.md`. The differential suite checks 57,600
ordered queries against direct support construction.
