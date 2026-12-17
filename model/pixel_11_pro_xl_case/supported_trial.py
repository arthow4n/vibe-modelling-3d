"""Full-scale top locator with key rail, separate bottom strip and camera insert."""
from model.pixel_11_pro_xl_case import port_support, trial_layout

result = trial_layout.layout(port_support.supported())
