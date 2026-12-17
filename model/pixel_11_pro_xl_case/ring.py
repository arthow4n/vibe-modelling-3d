"""PETG bed layout. Assemble the hinge after printing."""
from model.pixel_11_pro_xl_case import grip

result = grip.plate(bore=grip.fit.BORE, inner=grip.INNER)
