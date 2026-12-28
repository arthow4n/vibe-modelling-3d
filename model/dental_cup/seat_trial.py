"""Both flexible seating details. Use the same TPU setup as cushions.py."""

import boot
import cadquery as cq
from cup import box


# Real contact surfaces, height, fillets and root material. Remove only
# the long sleeve, shared base and hollow riser. No marking in a bearing.
def layout():
    h = boot.TOTAL + boot.LIFT
    x, y = boot.TOOTH
    low = h - 1.6
    cap = (
        boot.stand()
        .union(boot.seat())
        .intersect(box(x - 24, x + 24, y - 24, y + 24, low, h + boot.SILL + boot.TUBE[-1][0] + 1))
    )
    upright = boot.sleeve().intersect(box(0, 44, -18, 28, boot.SPLIT - 3, boot.TOP + 1))
    v, w = boot.centre(boot.SPLIT)
    return cq.Compound.makeCompound(
        [
            cap.val().translate((-x, -y, -low)),
            upright.val().translate((47 - v, -w, 3 - boot.SPLIT)),
        ]
    )


result = layout()
