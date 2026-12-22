"""Pure geometry and input state helpers; no screen or network access."""
def popup_position(x,y,w,h,bounds,gap=22):
    l,t,r,b=bounds
    px=x+gap if x+gap+w<=r else x-gap-w
    py=y+gap if y+gap+h<=b else y-gap-h
    return max(l,min(px,r-w)),max(t,min(py,b-h))

class ClickEdge:
    def __init__(self): self.down=False
    def update(self,down):
        fire=bool(down) and not self.down
        self.down=bool(down)
        return fire
