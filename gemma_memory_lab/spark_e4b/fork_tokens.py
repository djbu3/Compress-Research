"""First different continuation from two generated texts."""
def split(a,b):
    # The original stop id follows each reconstructed text, even when one is a strict prefix.
    for j,(x,y) in enumerate(zip([*a,106],[*b,106])):
        if x!=y:
            return a[:j],(x,y)
    assert a==b
    return None
